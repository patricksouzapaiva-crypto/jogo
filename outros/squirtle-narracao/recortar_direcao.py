"""O modelo de voz às vezes lê a direção de atuação em voz alta antes do texto. Corta tudo até depois de "Texto:",
no ponto mais silencioso antes da 1ª palavra da narração. Uso: python3 recortar_direcao.py ENTRADA.wav SAIDA.wav"""
import sys
import numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel

ent, sai = sys.argv[1:3]
y, sr = sf.read(ent, dtype="float32")
segs, _ = WhisperModel("small", compute_type="int8").transcribe(librosa.resample(y, orig_sr=sr, target_sr=16000),
                                                                  language="pt", word_timestamps=True)
ws = [w for s in segs for w in s.words]
ks = [i for i, w in enumerate(ws) if "texto" in w.word.lower()]
c = 0
if ks:
    k = ks[-1]; a, b = ws[k].end, ws[k + 1].start
    i0, i1 = int(a * sr), int(b * sr); h = int(0.01 * sr)
    e = [np.mean(y[i:i + h] ** 2) for i in range(i0, max(i1 - h, i0 + 1), h)]
    c = i0 + int(np.argmin(e)) * h
sf.write(sai, y[c:], sr)
print(f"corte em {c / sr:.2f} s -> {len(y[c:]) / sr:.1f} s:", "".join(w.word for w in ws if w.start >= c / sr))
