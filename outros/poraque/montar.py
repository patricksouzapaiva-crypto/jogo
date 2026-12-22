"""Poraquê: narração (uma frase por cena) + música própria (ACE-Step) com ducking + sons de água reais (Sonniss).
Sem whoosh, chiado, rádio ou glitch; a água passa por um filtro grave para nunca lembrar estática.
Voz: nunca phase vocoder; só rubberband com formantes preservados, e só se a frase não couber (máx. 8%).

Uso: python3 montar.py VIDEO.mp4 NARRACAO.wav MUSICA.flac SAIDA.mp4
"""
import re, subprocess, sys, unicodedata
import numpy as np, soundfile as sf, librosa
from scipy.ndimage import uniform_filter1d
from gerar_narracao import LINHAS

SR = 48000
B = "/tmp/claude-0/outros/poraque-narracao"
SFX = f"{B}/sfx"

# (arquivo, início no vídeo s, trecho do arquivo (ini, dur) s, ganho dB, fade_in, fade_out)
EFEITOS = [
    ("rio", 0.0, (2.0, 12.4), -33, 0.4, 0.8),
    ("baque", 0.02, (0.0, 1.6), -21, 0.01, 0.7), ("zumbido", 0.0, (2.0, 1.2), -30, 0.05, 0.4),   # abre já na descarga
    ("baque", 2.2, (0.0, 1.8), -23, 0.02, 0.8), ("zumbido", 2.2, (4.0, 2.4), -31, 0.1, 0.4),
    ("bolhas", 5.6, (2.0, 2.0), -29, 0.3, 0.6),                                                    # o corpo se abre
    ("bolha", 14.35, (0.0, 0.6), -25, 0.01, 0.2), ("bolha", 14.75, (0.0, 0.6), -27, 0.01, 0.2),     # o sódio entra
    ("baque", 26.55, (0.0, 1.8), -19, 0.01, 0.8), ("zumbido", 26.55, (6.0, 2.4), -29, 0.05, 0.4),  # todas disparam
    ("zumbido", 30.6, (2.0, 6.8), -32, 2.2, 0.7), ("baque", 33.6, (0.0, 1.8), -23, 0.05, 0.8),      # o ponteiro sobe
    ("rio", 37.6, (18.0, 16.6), -32, 0.5, 0.8), ("nado", 38.0, (0.0, 1.6), -27, 0.2, 0.6),
    ("baque", 40.05, (0.0, 2.0), -17, 0.01, 0.9), ("zumbido", 40.05, (9.0, 2.0), -28, 0.05, 0.4),
    ("baque", 43.25, (0.0, 1.8), -20, 0.01, 0.8), ("zumbido", 43.25, (4.0, 1.9), -30, 0.05, 0.4),   # a presa trava
    ("vira", 45.3, (0.0, 0.8), -22, 0.02, 0.3), ("bolhas", 45.8, (6.0, 1.6), -25, 0.05, 0.6),       # engole
    ("bolha", 48.65, (0.0, 0.6), -28, 0.01, 0.25), ("bolha", 50.1, (0.0, 0.6), -28, 0.01, 0.25), ("bolha", 51.55, (0.0, 0.6), -28, 0.01, 0.25),
    ("lago", 53.8, (8.0, 5.9), -28, 0.5, 0.9), ("respingo", 56.2, (0.15, 1.8), -22, 0.03, 0.9),     # chega à superfície
    ("rio", 59.2, (6.0, 6.0), -34, 0.6, 1.5),
]

EQ_VOZ = ("highpass=f=75,equalizer=f=320:t=q:w=1.1:g=-3,equalizer=f=150:t=q:w=1:g=1,"
          "equalizer=f=4200:t=q:w=1.0:g=2.5,highshelf=f=9000:g=1.5,deesser=i=0.4,"
          "acompressor=threshold=0.125:ratio=2.5:attack=8:release=150:knee=4")


def norm(s):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def palavras(voz16):
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", compute_type="int8").transcribe(voz16, language="pt", word_timestamps=True)
    return [(w.start, w.end, norm(w.word)) for s in segs for w in s.words]


def cortes(ws, voz, sr):
    """Começo de cada frase = primeira palavra dela (número vira palavra vazia no Whisper: "300" -> ""); o corte fica no ponto mais silencioso entre as frases."""
    ini, k = [], 0
    for _, _, t in LINHAS:
        alvo = [norm(p) for p in t.split()][:2]
        while k < len(ws) - 1 and not (ws[k][2][:4] == alvo[0][:4] and (len(alvo) < 2 or ws[k + 1][2][:3] == alvo[1][:3] or ws[k + 1][2] == "")):
            k += 1
        ini.append(k); k += 1
    pts = [0]
    for j in ini[1:]:
        a, b = ws[j - 1][1], ws[j][0]
        i0, i1 = int(a * sr), max(int(b * sr), int(a * sr) + 1)
        h = int(0.02 * sr)
        e = [np.mean(voz[i:i + h] ** 2) for i in range(i0, max(i1 - h, i0 + 1), h // 2)] or [0]
        pts.append(i0 + int(np.argmin(e)) * (h // 2) + h // 2)
    return pts + [len(voz)]


def apara(x, sr, lim=-45):
    on = np.where(20 * np.log10(np.abs(x) + 1e-9) > lim)[0]
    return x[max(0, on[0] - int(0.03 * sr)):min(len(x), on[-1] + int(0.12 * sr))]


def ff(x, filtro, nome):
    sf.write(f"/dev/shm/poraque_{nome}_in.wav", x, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"/dev/shm/poraque_{nome}_in.wav", "-af", filtro, "-c:a", "pcm_f32le",
                    f"/dev/shm/poraque_{nome}_out.wav"], check=True)
    return sf.read(f"/dev/shm/poraque_{nome}_out.wav", dtype="float32")[0]


def main(video, narr, musica, saida):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout)
    n = int(dur * SR)
    voz, sr = sf.read(narr, dtype="float32")
    voz = librosa.resample(voz, orig_sr=sr, target_sr=SR, res_type="soxr_vhq")
    pts = cortes(palavras(librosa.resample(voz, orig_sr=SR, target_sr=16000)), voz, SR)
    tv = np.zeros(n, np.float32); masc = np.zeros(n, np.float32)
    for i, (t0, t1, txt) in enumerate(LINHAS):
        p = apara(voz[pts[i]:pts[i + 1]], SR)
        if len(p) / SR > (t1 - t0) * 1.03:
            taxa = min(1.08, len(p) / SR / (t1 - t0))
            p = ff(p, f"rubberband=tempo={taxa:.4f}:formant=preserved:pitchq=quality:window=standard", "e")
            print(f"   (esticada {taxa:.3f}x)")
        fi, fo = int(0.01 * SR), int(0.04 * SR)
        p[:fi] *= np.linspace(0, 1, fi); p[-fo:] *= np.linspace(1, 0, fo)
        a = int(t0 * SR); b = min(n, a + len(p))
        tv[a:b] += p[:b - a]; masc[a:b] = 1
        print(f"{i + 1}: {t0:5.2f}-{t0 + len(p) / SR:5.2f} (cena até {t1:5.2f})  {txt}")
    tv = ff(tv, EQ_VOZ, "v")[:n]
    tv /= np.sqrt(np.mean(tv[masc > 0] ** 2)) + 1e-9
    tv *= 10 ** (-18 / 20)
    mus, sr = sf.read(musica, dtype="float32", always_2d=True)
    mus = librosa.resample(mus.T, orig_sr=sr, target_sr=SR).T[:n]
    if len(mus) < n: mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    # nivelador lento: a música não pode ficar "abaixando e aumentando sem sentido"
    mus = ff(mus, "acompressor=threshold=0.05:ratio=3:attack=200:release=1500:knee=6", "m")[:n]
    mus /= np.sqrt(np.mean(mus[: int(min(dur, 30) * SR)] ** 2)) + 1e-9
    duck = 1 - 0.6 * np.clip(uniform_filter1d(masc, int(0.6 * SR)) * 1.6, 0, 1)
    f = int(2.0 * SR); env = np.ones(n, np.float32); env[-f:] = np.linspace(1, 0, f) ** 1.5
    env[: int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
    mus *= (10 ** (-26 / 20) * duck * env)[:, None]
    fx = np.zeros(n, np.float32)
    for nome, t, (ini, d), g, fi, fo in EFEITOS:
        y, _ = librosa.load(f"{SFX}/{nome}.flac", sr=SR, mono=True, offset=ini, duration=d)
        G = {"zumbido": 700, "baque": 1600}.get(nome, 6000)
        y = librosa.resample(librosa.resample(y, orig_sr=SR, target_sr=G), orig_sr=G, target_sr=SR)  # água só até 3 kHz; zumbido e baque só graves
        y = np.pad(y, (0, max(0, int(d * SR) - len(y))))[: int(d * SR)].astype(np.float32); y /= np.sqrt(np.mean(y ** 2)) + 1e-9
        a_, b_ = int(fi * SR), int(fo * SR)
        if a_: y[:a_] *= np.linspace(0, 1, a_) ** 1.5
        if b_: y[-b_:] *= np.linspace(1, 0, b_)
        a = int(t * SR); b = min(n, a + len(y))
        fx[a:b] += y[:b - a] * 10 ** ((g - 18) / 20)
    fx *= 1 - 0.35 * np.clip(uniform_filter1d(masc, int(0.4 * SR)) * 1.6, 0, 1)
    fx[-f:] *= np.linspace(1, 0, f)
    mix = mus + (tv + fx)[:, None]
    sf.write(f"/dev/shm/poraque_mix.wav", mix, SR, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"/dev/shm/poraque_mix.wav", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", f"/dev/shm/poraque_mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", f"highpass=f=30,volume={-14 - lufs:.2f}dB,alimiter=limit=0.80:level=false",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", saida], check=True)
    print("ok", saida, f"{dur:.1f} s, {lufs:.1f} LUFS -> -14")


if __name__ == "__main__":
    main(*sys.argv[1:5])
