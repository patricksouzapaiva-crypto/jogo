"""Troca o "Arquivado." mal pronunciado em e8 e g8 pelo do d7 (mesma voz, mesma gravação), mantendo a pausa real."""
import wave, numpy as np
from narrar import N
from recortar import silencios, PASSO, SR


def ler(f):
    w = wave.open(str(N / f)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; return a


def partes(a):
    s = silencios(a); j = len(s) - 1
    while j > 0 and s[j]: j -= 1            # fim da última palavra
    while j > 0 and not s[j]: j -= 1        # começo dela
    fim_sil = j; k = j
    while k > 0 and s[k]: k -= 1            # o silêncio entre "lamparinas." e "Arquivado."
    return int((k + 1) * PASSO * SR), int((fim_sil + 1) * PASSO * SR)


d7 = ler("d7_v1.wav") if (N / "d7_v1.wav").exists() else ler("d7.wav")
_, arq0 = partes(d7); arq = d7[arq0 - int(0.03 * SR):]
for fid in ("e8", "g8"):
    a = ler(f"{fid}.wav"); p0, p1 = partes(a)
    gap = a[p0:p1]; seg = np.concatenate([a[:p1], arq])
    with wave.open(str(N / f"{fid}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    print(fid, f"{len(a) / SR:.2f}s -> {len(seg) / SR:.2f}s (pausa {len(gap) / SR:.2f}s)")
