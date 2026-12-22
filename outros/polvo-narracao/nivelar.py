"""Sobe devagar só a introdução baixa da faixa (curva de vários segundos, sem emenda). Uso: nivelar.py ENTRADA SAIDA"""
import sys, numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d
y, sr = sf.read(sys.argv[1], dtype="float32", always_2d=True)
h = sr // 10; n = len(y) // h
e = np.array([np.mean(y[i * h:(i + 1) * h] ** 2) for i in range(n)])
db = 10 * np.log10(gaussian_filter1d(e, 15) + 1e-9)
alvo = np.median(db[120:500]) - 3
g = np.clip(alvo - db, 0, 14); g[500:] = 0          # o final some naturalmente
g = gaussian_filter1d(g, 12)
y *= (10 ** (np.interp(np.arange(len(y)), np.arange(n) * h + h / 2, g) / 20))[:, None]
sf.write(sys.argv[2], y, sr); print("ganho por s:", [round(float(v), 1) for v in g[::10]])
