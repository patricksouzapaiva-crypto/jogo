"""Nivela a trilha da Raposa: tira os sobe-e-desce de volume sem mexer na música.
Calcula o volume em janelas de 1 s, puxa os trechos baixos e segura os altos em direção à média (taxa 5:1),
com a curva de ganho bem suavizada (~2 s) para não "bombear". Mantém o crescendo final (+3 dB a partir do clímax).

Uso: python3 nivelar_trilha.py ENTRADA.wav SAIDA.wav [inicio_climax_s]
"""
import sys
import numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d


def main(ent, sai, climax=28.0):
    y, sr = sf.read(ent, dtype="float32", always_2d=True)
    m = y.mean(1)
    hop = sr // 20                                   # 50 ms
    n = len(m) // hop
    win = int(1.0 * sr)
    db = np.empty(n)
    for i in range(n):
        c = i * hop + hop // 2
        s = m[max(0, c - win // 2):c + win // 2]
        db[i] = 10 * np.log10(np.mean(s ** 2) + 1e-12)
    t = np.arange(n) * hop / sr
    ativo = db > -50                                 # ignora silêncio do começo/fim
    alvo = np.median(db[ativo])
    alvo_t = alvo + np.where(t >= float(climax), 3.0, 0.0)
    alvo_t = gaussian_filter1d(alvo_t, 40)           # o degrau do clímax vira rampa de ~4 s
    ganho = (alvo_t - db) * (1 - 1 / 5)              # compressão 5:1 em direção ao alvo
    ganho = np.clip(ganho, -8, 16)
    ganho[~ativo] = 0
    ganho = gaussian_filter1d(ganho, 12)             # suaviza (~0,6 s de sigma): sem bombeamento
    g = np.interp(np.arange(len(m)), np.arange(n) * hop + hop // 2, 10 ** (ganho / 20)).astype(np.float32)
    sf.write(sai, y * g[:, None], sr, subtype="FLOAT")
    print("ok", sai, f"alvo {alvo:.1f} dB, ganho {ganho.min():.1f}..{ganho.max():.1f} dB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
