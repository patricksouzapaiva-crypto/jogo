"""Tilintar de moedas sintetizado (sem arquivo de som): parciais metálicos com decaimento rápido."""
import sys, numpy as np, soundfile as sf
sr = 48000; dur = float(sys.argv[2]); out = np.zeros(int(sr * dur))
rng = np.random.default_rng(5)
for _ in range(int(sys.argv[3])):
    t0 = float(sys.argv[4]) + rng.random() * float(sys.argv[5]); n = int(sr * 0.35)
    tt = np.arange(n) / sr; f = rng.uniform(2800, 5200); s = np.zeros(n)
    for m, a in ((1, 1), (2.76, .5), (5.4, .25), (8.9, .12)):
        s += a * np.sin(2 * np.pi * f * m / 2.76 * tt) * np.exp(-tt * rng.uniform(14, 30) * m ** .5)
    i = int(t0 * sr); out[i:i + n] += s[:len(out) - i] * rng.uniform(.05, .14)
sf.write(sys.argv[1], np.clip(out, -1, 1), sr)
