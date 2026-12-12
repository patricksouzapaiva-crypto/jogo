"""Recorta só a fala dela (depois de "Diga apenas") usando os tempos de palavra do Whisper local.
uso: python3 recortar_fala.py ENTRADA.wav SAIDA.wav"""
import sys
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

ent, sai = sys.argv[1], sys.argv[2]
a, sr = sf.read(ent)
a16 = resample_poly(a, 16000, sr).astype(np.float32)
segs, _ = WhisperModel("small", compute_type="int8").transcribe(a16, language="pt", word_timestamps=True)
pal = [w for s in segs for w in s.words]
i = max(k for k, w in enumerate(pal) if "apenas" in w.word.lower())
ini = max(pal[i].end + 0.05, pal[i + 1].start - 0.15)
# fim: primeiro trecho quieto depois da última palavra. O TTS às vezes solta um
# estalo/chiado alto no fim do arquivo; o corte para antes dele.
fim = pal[-1].end
jan = int(0.01 * sr)
for k in range(int((pal[-1].end - 0.05) * sr), min(len(a), int((pal[-1].end + 0.4) * sr)) - jan, jan):
    if 20 * np.log10(np.sqrt((a[k:k + jan] ** 2).mean()) + 1e-9) < -45:
        fim = k / sr
        break
# começa no primeiro ponto quieto depois de "apenas"
j0, j1 = int(pal[i].end * sr), int(pal[i + 1].start * sr)
if j1 > j0:
    jan = int(0.02 * sr)
    en = [np.abs(a[k:k + jan]).mean() for k in range(j0, j1 - jan, jan // 2)] or [0]
    ini = (j0 + int(np.argmin(en)) * (jan // 2)) / sr
corte = a[int(ini * sr):int(fim * sr)].copy()
f = int(0.01 * sr); corte[:f] *= np.linspace(0, 1, f)
g = min(int(0.04 * sr), len(corte)); corte[-g:] *= np.linspace(1, 0, g)
corte = np.concatenate([corte, np.zeros(int(0.3 * sr))])  # respiro de silêncio no fim
sf.write(sai, corte, sr)
print(sai, f"{len(corte) / sr:.2f} s:", " ".join(w.word.strip() for w in pal[i + 1:]))
