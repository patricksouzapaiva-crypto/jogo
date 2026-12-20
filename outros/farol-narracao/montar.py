"""Encaixa a narração no vídeo do farol: separa a fala (uma chamada só do TTS) em frases pelos tempos de palavra
do Whisper, põe cada frase no início da sua cena e abaixa o som original do vídeo embaixo da voz (ducking suave).

Uso: python3 montar.py VIDEO.mp4 NARRACAO.wav SAIDA.mp4
"""
import subprocess, sys, re, unicodedata
import numpy as np, soundfile as sf, librosa
from gerar_narracao import LINHAS

SR = 48000


def norm(s):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def palavras(voz16):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", compute_type="int8")
    segs, _ = m.transcribe(voz16, language="pt", word_timestamps=True)
    return [(w.start, w.end, norm(w.word)) for s in segs for w in s.words]


def cortes(ws, voz, sr):
    """Começo de cada frase = primeira palavra dela; o corte fica no ponto mais silencioso entre as frases."""
    ini = []
    k = 0
    for _, _, t in LINHAS:
        alvo = [norm(p) for p in t.split()][:2]
        while k < len(ws) - 1 and not (ws[k][2] == alvo[0] and (len(alvo) < 2 or ws[k + 1][2][:3] == alvo[1][:3])):
            k += 1
        ini.append(k); k += 1
    pts = [0]
    for j in ini[1:]:
        a, b = ws[j - 1][1], ws[j][0]
        i0, i1 = int(a * sr), max(int(b * sr), int(a * sr) + 1)
        h = int(0.02 * sr)
        e = [np.mean(voz[i:i + h] ** 2) for i in range(i0, max(i1 - h, i0 + 1), h // 2)] or [0]
        pts.append(i0 + int(np.argmin(e)) * (h // 2) + h // 2)
    pts.append(len(voz))
    return pts


def apara(x, sr, lim=-45):
    db = 20 * np.log10(np.abs(x) + 1e-9)
    on = np.where(db > lim)[0]
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.12 * sr))
    return x[a:b]


def main(video, narr, saida):
    voz, sr = sf.read(narr, dtype="float32")
    voz = librosa.resample(voz, orig_sr=sr, target_sr=SR); sr = SR
    ws = palavras(librosa.resample(voz, orig_sr=SR, target_sr=16000))
    pts = cortes(ws, voz, sr)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout)
    trilha = np.zeros(int(dur * sr), np.float32)
    mascara = np.zeros_like(trilha)
    for i, (t0, t1, txt) in enumerate(LINHAS):
        p = apara(voz[pts[i]:pts[i + 1]], sr)
        cabe = t1 - t0
        if len(p) / sr > cabe:  # só acelera se não couber, no máximo 15 %
            f = min(1.15, len(p) / sr / cabe)
            p = librosa.effects.time_stretch(p, rate=f)
        f_in, f_out = int(0.01 * sr), int(0.04 * sr)
        p[:f_in] *= np.linspace(0, 1, f_in); p[-f_out:] *= np.linspace(1, 0, f_out)
        a = int(t0 * sr); b = min(len(trilha), a + len(p))
        trilha[a:b] += p[:b - a]; mascara[a:b] = 1
        print(f"{i + 1}: {t0:5.2f}-{t0 + len(p) / sr:5.2f} (cena até {t1:5.2f})  {txt}")
    # ducking: som original desce ~9 dB sob a voz, com rampas de 0,25 s
    from scipy.ndimage import uniform_filter1d
    g = 1 - 0.645 * np.clip(uniform_filter1d(mascara, int(0.5 * sr)) * 2, 0, 1)
    sf.write("/dev/shm/farol/voz_posta.wav", trilha, sr, subtype="FLOAT")
    sf.write("/dev/shm/farol/ganho.wav", g.astype(np.float32), sr, subtype="FLOAT")
    # voz com leve EQ de presença e compressão; original * ganho; mistura e -14 LUFS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", "/dev/shm/farol/voz_posta.wav", "-i",
                    "/dev/shm/farol/ganho.wav", "-filter_complex",
                    "[0:a]aresample=48000,aformat=channel_layouts=stereo[o];[2:a]aformat=channel_layouts=stereo[g];"
                    "[o][g]amultiply[od];"
                    "[1:a]highpass=f=80,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3:attack=5:release=120,"
                    "volume=2.2,aformat=channel_layouts=stereo[v];"
                    "[od][v]amix=inputs=2:normalize=0[m]", "-map", "[m]", "-c:a", "pcm_f32le", "/dev/shm/farol/mix.wav"],
                   check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/dev/shm/farol/mix.wav", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", "/dev/shm/farol/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.89:level=false",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida], check=True)
    print("ok", saida, f"{lufs:.1f} LUFS -> -14")


if __name__ == "__main__":
    main(*sys.argv[1:4])
