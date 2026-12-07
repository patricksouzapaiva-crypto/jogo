"""Troca o "Arquivado." mal pronunciado em e8 ("Araquivado") e g8 ("Parquevado") pelo do d7 (mesma voz, mesma sessão).
O ponto de emenda é o vale de energia entre a penúltima e a última palavra (tempos do Whisper na própria fala).
Rodar depois de recortar.py (que regrava e8/g8 a partir dos blocos)."""
import wave
import numpy as np
from faster_whisper import WhisperModel
from narrar import N

SR = 24000
m = WhisperModel("small", compute_type="int8")


def ler(f):
    w = wave.open(str(N / f)); return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0


def palavras(a):
    a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
    seg, _ = m.transcribe(a16, language="pt", word_timestamps=True)
    return [(w.word, w.start, w.end) for s in seg for w in s.words]


def vale(a, t0, t1):
    f = int(0.01 * SR); i0, i1 = int(t0 * SR), int(t1 * SR)
    e = [np.sqrt(np.mean(a[i:i + f] ** 2)) for i in range(i0, i1, f)]
    return i0 + int(np.argmin(e)) * f


d7 = ler("d7.wav"); pw = palavras(d7)
arq = d7[vale(d7, pw[-2][2] - 0.05, pw[-1][1] + 0.05):]
for fid in ("e8", "g8"):
    a = ler(f"{fid}.wav"); pw = palavras(a)
    seg = np.concatenate([a[:vale(a, pw[-2][2] - 0.05, pw[-1][1] + 0.05)], arq])
    with wave.open(str(N / f"{fid}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    print(fid, palavras(seg))
