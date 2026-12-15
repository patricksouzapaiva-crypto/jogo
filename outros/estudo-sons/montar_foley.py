"""Junta os trechos gerados pelo HunyuanVideo-Foley num áudio só e põe no vídeo.

Uso: python3 montar_foley.py PASTA_WAV ESCOLHA VIDEO SAIDA.mp4
  ESCOLHA: semente de cada trecho, ex. "1,2,1,1,2" (s0..s4)
Cada trecho dura exatamente o pedaço do vídeo (cortes 0 / 7,5 / 12,5 / 20,62 / 26,25 / 31,5 s);
emenda com crossfade de 0,15 s; mixagem leve: corta só abaixo de 40 Hz, limitador e -16 LUFS
(nada de passa-altas forte nem loudnorm agressivo, que deixavam o som fino e chiado). Fade de 0,3 s
no começo e 1,5 s no fim.
"""
import subprocess, sys
import numpy as np, soundfile as sf

pasta, esc, video, saida = sys.argv[1:5]
esc = [int(x) for x in esc.split(",")]
cortes = [0, 7.5, 12.5, 20.62, 26.25, 31.5]
SR, XF = 48000, 0.15
y = np.zeros((int(cortes[-1] * SR) + SR, 2))
for i, s in enumerate(esc):
    x, sr = sf.read(f"{pasta}/s{i}_s{s}.wav", always_2d=True)
    assert sr == SR, sr
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    n = int((cortes[i + 1] - cortes[i] + (XF if i < len(esc) - 1 else 0)) * SR)
    x = x[:n]
    f = int(XF * SR)
    if i:
        x[:f] *= np.linspace(0, 1, f)[:, None]
    if i < len(esc) - 1:
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    a = int(cortes[i] * SR)
    y[a:a + len(x)] += x
y = y[:int(cortes[-1] * SR)]
fi, fo = int(0.3 * SR), int(1.5 * SR)
y[:fi] *= np.linspace(0, 1, fi)[:, None]
y[-fo:] *= np.linspace(1, 0, fo)[:, None]
tmp = saida + ".wav"
sf.write(tmp, y, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "highpass=f=40,loudnorm=I=-16:TP=-1.5:LRA=14,alimiter=limit=0.89:level=false",
                "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida], check=True)
print("ok", saida)
