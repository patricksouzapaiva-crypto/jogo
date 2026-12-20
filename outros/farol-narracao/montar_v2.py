"""Farol v2: áudio todo refeito, SEM o som original do vídeo (que tinha um chiado de rádio falhando).
Camadas: narração (uma frase por cena) + música própria (ACE-Step) com ducking sob a voz + efeitos do banco Sonniss.

Uso: python3 montar_v2.py VIDEO.mp4 NARRACAO.wav MUSICA.flac SAIDA.mp4
"""
import subprocess, sys
import numpy as np, soundfile as sf, librosa
from scipy.ndimage import uniform_filter1d
import montar as M
from gerar_narracao import LINHAS

SR = M.SR
SFX = "/dev/shm/farol/sfx"

# efeito: (arquivo, início no vídeo s, trecho do arquivo (ini, dur) s, ganho dB, fade_in, fade_out)
# cortes de cena: 3,47 | 8,57 | 13,10 | 17,47 | 24,97 ; clarões: 1,0 · 3,4 · 20,0 · 22,5 · 25,0 · 27,4 · 29,9
# v4: sem os sininhos (textura de papel/alumínio que soava como chiado) e sem o whoosh "buffet" (tremulado).
EFEITOS = [  # inícios calculados para o PICO de cada efeito cair no corte/clarão
    ("ondas", 0.0, (5.0, 3.9), -14, 0.3, 0.8),          # mar ao pôr do sol
    ("whoosh_1", 3.17, (0.0, 0.81), -12, 0.02, 0.2),    # clarão -> planta da lente (pico 0,3 s -> 3,47)
    ("brilho", 4.25, (0.0, 1.5), -24, 0.0, 0.6),        # a lâmpada acende (pico -> 4,55)
    ("whoosh_1", 8.27, (0.0, 0.81), -12, 0.02, 0.2),    # -> conjunto de lentes (pico 0,3 s -> 8,57)
    ("engrenagem_mini", 8.7, (2.0, 4.4), -21, 0.5, 0.8),   # lentes girando
    ("whoosh_1", 12.80, (0.0, 0.81), -12, 0.02, 0.2),   # -> mapa (13,10)
    ("ondas", 13.2, (30.0, 4.3), -24, 0.8, 0.6),        # o mar, distante, no mapa
    ("whoosh_lento", 15.1, (0.0, 2.8), -15, 0.4, 0.4),  # -> convés (pico 2,36 s -> 17,47)
    ("ondas", 17.3, (40.0, 20.2), -15, 0.6, 3.0),       # mar à noite, do barco, até o fim do encerramento
    ("corda_barco", 17.5, (10.0, 7.6), -17, 0.8, 1.0),  # madeira e corda do barco
    ("whoosh_1", 24.67, (0.0, 0.81), -13, 0.02, 0.2),   # -> farol (24,97)
]


def estica(p, taxa):
    """O phase vocoder (librosa) deixava a voz oca, 'de dentro de um copo'. Rubberband com formantes preservados."""
    sf.write("/dev/shm/farol/_e_in.wav", p, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/dev/shm/farol/_e_in.wav", "-af",
                    f"rubberband=tempo={taxa:.4f}:formant=preserved:pitchq=quality:window=standard",
                    "-c:a", "pcm_f32le", "/dev/shm/farol/_e_out.wav"], check=True)
    print(f"   (esticada {taxa:.3f}x)")
    return sf.read("/dev/shm/farol/_e_out.wav", dtype="float32")[0]


# tratamento da voz: tira o "encaixotado" (250–450 Hz), dá presença, suaviza o s, compressão leve
EQ_VOZ = ("highpass=f=75,equalizer=f=320:t=q:w=1.1:g=-3,equalizer=f=150:t=q:w=1:g=1,"
          "equalizer=f=4200:t=q:w=1.0:g=2.5,highshelf=f=9000:g=1.5,deesser=i=0.4,"
          "acompressor=threshold=0.125:ratio=2.5:attack=8:release=150:knee=4")


def trata_voz(v):
    sf.write("/dev/shm/farol/_v_in.wav", v, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/dev/shm/farol/_v_in.wav", "-af", EQ_VOZ,
                    "-c:a", "pcm_f32le", "/dev/shm/farol/_v_out.wav"], check=True)
    return sf.read("/dev/shm/farol/_v_out.wav", dtype="float32")[0][:len(v)]


def carrega(nome, ini, dur):
    y, sr = librosa.load(f"{SFX}/{nome}.flac", sr=SR, mono=True, offset=ini, duration=dur)
    return y.astype(np.float32)


# encerramento: a última imagem (quadro calmo, depois do clarão) segura com zoom lento e escurece; frase final por cima
FECHO_WAV = "/dev/shm/farol/voz/fecho_Sadaltager.wav"   # "Da próxima vez que você vir um farol piscando… lembre: ele nunca apagou."
FECHO_T, QUADRO_FINAL, EXTRA, XF = 30.45, 28.7, 7.5, 0.8
# a frase final saiu do modelo TTS alternativo (o principal estourou o limite diário): é um pouco mais escura -> EQ casando o brilho
EQ_FECHO = "equalizer=f=3000:t=q:w=1.5:g=3,highshelf=f=6000:g=2.5"


def main(video, narr, musica, saida):
    dur_v = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                 capture_output=True, text=True).stdout)
    dur = dur_v + EXTRA
    n = int(dur * SR)
    # 1) voz
    voz, sr = sf.read(narr, dtype="float32")
    voz = librosa.resample(voz, orig_sr=sr, target_sr=SR, res_type="soxr_vhq")
    pts = M.cortes(M.palavras(librosa.resample(voz, orig_sr=SR, target_sr=16000)), voz, SR)
    trilha_voz = np.zeros(n, np.float32); mascara = np.zeros(n, np.float32)
    for i, (t0, t1, txt) in enumerate(LINHAS):
        p = M.apara(voz[pts[i]:pts[i + 1]], SR)
        if len(p) / SR > (t1 - t0) * 1.03:  # só em último caso, e com rubberband (preserva o timbre); nunca o phase vocoder
            p = estica(p, min(1.08, len(p) / SR / (t1 - t0)))
        fi, fo = int(0.01 * SR), int(0.04 * SR)
        p[:fi] *= np.linspace(0, 1, fi); p[-fo:] *= np.linspace(1, 0, fo)
        a = int(t0 * SR); b = min(n, a + len(p))
        trilha_voz[a:b] += p[:b - a]; mascara[a:b] = 1
        print(f"{i + 1}: {t0:5.2f}-{t0 + len(p) / SR:5.2f} (cena até {t1:5.2f})  {txt}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", FECHO_WAV, "-af", EQ_FECHO, "-ar", str(SR), "-c:a", "pcm_f32le",
                    "/dev/shm/farol/_fecho.wav"], check=True)
    fe = M.apara(sf.read("/dev/shm/farol/_fecho.wav", dtype="float32")[0], SR)
    a = int(FECHO_T * SR); trilha_voz[a:a + len(fe)] += fe; mascara[a:a + len(fe)] = 1
    print(f"fecho: {FECHO_T:5.2f}-{FECHO_T + len(fe) / SR:5.2f}")
    trilha_voz = trata_voz(trilha_voz)
    trilha_voz /= np.sqrt(np.mean(trilha_voz[mascara > 0] ** 2)) + 1e-9   # voz em RMS 1 (0 dB de referência)
    trilha_voz *= 10 ** (-18 / 20)
    # 2) música (estéreo), ducking de ~8 dB sob a voz, rampas suaves
    mus, sr = sf.read(musica, dtype="float32", always_2d=True)
    mus = librosa.resample(mus.T, orig_sr=sr, target_sr=SR).T[:n]
    if len(mus) < n: mus = np.pad(mus, ((0, n - len(mus)), (0, 0)))
    mus /= np.sqrt(np.mean(mus[: int(min(dur, 25) * SR)] ** 2)) + 1e-9
    duck = 1 - 0.6 * np.clip(uniform_filter1d(mascara, int(0.6 * SR)) * 1.6, 0, 1)
    f = int(2.5 * SR); env = np.ones(n, np.float32); env[-f:] = np.linspace(1, 0, f) ** 1.5; env[: int(0.2 * SR)] = np.linspace(0, 1, int(0.2 * SR))
    mus *= (10 ** (-27 / 20) * duck * env)[:, None]
    # 3) efeitos
    fx = np.zeros(n, np.float32)
    for nome, t, (ini, d), g, fi, fo in EFEITOS:
        y = carrega(nome, ini, d)
        y /= np.sqrt(np.mean(y ** 2)) + 1e-9
        a_, b_ = int(fi * SR), int(fo * SR)
        if a_: y[:a_] *= np.linspace(0, 1, a_)
        if b_: y[-b_:] *= np.linspace(1, 0, b_)
        a = int(t * SR); b = min(n, a + len(y))
        fx[a:b] += y[:b - a] * 10 ** ((g - 18) / 20)
    fx *= (1 - 0.35 * np.clip(uniform_filter1d(mascara, int(0.4 * SR)) * 1.6, 0, 1))  # efeitos cedem um pouco à voz
    fx[-f:] *= np.linspace(1, 0, f)
    mix = mus + (trilha_voz + fx)[:, None]
    sf.write("/dev/shm/farol/mix_v2.wav", mix, SR, subtype="FLOAT")
    sf.write("/dev/shm/farol/voz_v2.wav", trilha_voz, SR, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "/dev/shm/farol/mix_v2.wav", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(QUADRO_FINAL), "-i", video, "-frames:v", "1",
                    "/dev/shm/farol/quadro_final.png"], check=True)
    fps = 30
    nz = int((EXTRA + XF) * fps)
    filtro = (f"[1:v]scale=2160:3840,zoompan=z='1+0.06*on/{nz}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={nz}:s=1080x1920:fps={fps},format=yuv420p,setsar=1[z];"
              f"[0:v]fps={fps},format=yuv420p,setsar=1[a];"
              f"[a][z]xfade=transition=fade:duration={XF}:offset={dur_v - XF:.3f},"
              f"fade=t=out:st={dur - 1.8:.2f}:d=1.8[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-loop", "1", "-i", "/dev/shm/farol/quadro_final.png",
                    "-i", "/dev/shm/farol/mix_v2.wav", "-filter_complex", filtro, "-map", "[v]", "-map", "2:a",
                    "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-t", f"{dur:.3f}", "-af",
                    f"highpass=f=30,volume={-14 - lufs:.2f}dB,alimiter=limit=0.89:level=false",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida], check=True)
    print("ok", saida, f"{dur:.1f} s, {lufs:.1f} LUFS -> -14")


if __name__ == "__main__":
    main(*sys.argv[1:5])
