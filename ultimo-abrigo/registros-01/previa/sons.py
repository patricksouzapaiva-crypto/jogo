"""Efeitos e trilha sintetizados da prévia (tudo original, gerado aqui). 48 kHz mono float.
v2: a v1 tinha efeitos altos e nenhuma tensão. Agora tudo fica sobre um leito escuro e constante (subgrave que
bate devagar, ar de sala, cluster de cordas bem baixo); os efeitos são discretos; antes de cada revelação vem uma
subida que corta seco no silêncio, e a revelação é um impacto grave, não um estalo."""
import math
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
RNG = np.random.default_rng(42)


def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def ruido(d): return RNG.normal(0, 1, int(d * SR))
def env(n, a, r):
    e = np.ones(n); na, nr = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def norm(x, pk=0.9): m = np.abs(x).max(); return x / m * pk if m > 0 else x
def nota(n): return 440 * 2 ** ((n - 69) / 12)


# ------------------------------------------------------------------ efeitos (todos discretos)
def caneta(d=0.55):
    x = bp(ruido(d), 1800, 6500); t = tt(d)
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * t + RNG.uniform(0, 3))) ** 0.5
    return norm(x * am * env(len(t), 0.03, 0.12)) * 0.07


def impacto():
    """revelação: subgrave que cai, com cauda longa, sem clique na frente"""
    t = tt(3.0); f = 32 + 34 * np.exp(-t * 5)
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.4) * env(len(t), 0.012, 0.5)
    ar = lp(ruido(3.0), 260) * np.exp(-t * 2.2) * 0.6
    metal = bp(ruido(3.0), 300, 1200) * np.exp(-t * 3) * 0.12
    return norm(corpo + ar + metal) * 0.55


pancada = impacto


def sobe(d=3.2):
    """subida de tensão que termina seca (põe-se antes do silêncio da revelação)"""
    t = tt(d); k = t / d
    f = 180 + 900 * k ** 2.2
    tom = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) / m for m in (1, 1.06, 1.5))
    x = (lp(tom, 2500) * 0.5 + (bp(ruido(d), 400, 1200) * (1 - k) + bp(ruido(d), 2500, 7000) * k) * 0.8) * k ** 2.5
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return norm(x) * 0.22


def fita(d=0.8):
    t = tt(d); f = 250 + 900 * (t / d) ** 0.6
    whir = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(ruido(d), 900, 4000) * 0.7
    return norm(whir * env(len(t), 0.04, 0.12)) * 0.12


def chiado(d, nivel=0.02):
    return hp(lp(ruido(d), 9000), 1500) * nivel


def estalo():
    """a chama da lamparina nascendo: fósforo baixinho"""
    t = tt(0.7); crack = bp(ruido(0.7), 2500, 8000) * np.exp(-t * 70)
    sopro = lp(ruido(0.7), 600) * np.sin(np.pi * np.clip(t / 0.6, 0, 1)) * 0.6
    return norm(crack * 0.6 + sopro) * 0.14


def carimbo():
    t = tt(0.8); baque = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)
    papel = bp(ruido(0.8), 700, 4000) * np.exp(-t * 40)
    return norm(baque + 0.6 * papel) * 0.42


def liga():
    t = tt(1.2); clique = bp(ruido(1.2), 500, 5000) * np.exp(-t * 90)
    estatica = bp(ruido(1.2), 1000, 7000) * np.exp(-t * 5) * 0.3
    zumbido = np.sin(2 * np.pi * 7800 * t) * 0.03 * np.exp(-t * 1.5)
    return norm(clique + estatica + zumbido) * 0.22


def clique():
    """o interruptor da luminária"""
    t = tt(0.25); c = bp(ruido(0.25), 1200, 6000) * np.exp(-t * 160) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120) * 0.4
    return norm(c) * 0.3


def datilografia(n_car, cps=24):
    d = n_car / cps + 0.3; x = np.zeros(int(d * SR))
    k = 0.0
    for i in range(n_car):
        k += 1 / cps * RNG.uniform(0.6, 1.4)
        if RNG.random() < 0.12: continue                      # espaço
        p = int(k * SR); t = tt(0.04)
        c = bp(ruido(0.04), 1500, 6000) * np.exp(-t * 160) + np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 90) * 0.3
        if p + len(c) < len(x): x[p:p + len(c)] += c * RNG.uniform(0.6, 1)
    return norm(x) * 0.08


def corte():
    t = tt(0.35); return norm(bp(ruido(0.35), 300, 3000) * np.sin(np.pi * t / 0.35) ** 2) * 0.1


EFEITOS = {"caneta": caneta, "pancada": impacto, "impacto": impacto, "sobe": sobe, "fita": fita, "estalo": estalo,
           "carimbo": carimbo, "liga": liga, "corte": corte, "clique": clique}


# ------------------------------------------------------------------ trilhas (geradas no tamanho do trecho)
def _harm(f, t, n=8, vib=0.0):
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5 * t))) / SR if np.ndim(f) else 2 * np.pi * f * t * (1 + 0 * t)
    return sum(np.sin(k * ph) / k for k in range(1, n + 1))


def drone(d, base=55.0, coracao=False):
    t = tt(d); x = 0
    for f, a in [(base, 1), (base * 1.5, 0.5), (base * 2.003, 0.4), (base * 0.5, 0.6)]:
        x = x + a * _harm(np.full(len(t), f), t, 6)
    x = lp(x, 400) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t))
    x = norm(x) * 0.5 + lp(ruido(d), 200) * 0.03
    if coracao:
        for k, b in enumerate(np.arange(0.5, d, 1.25)):
            g = max(0.0, 1 - b / max(8.0, d * 0.8))
            for off, a in [(0, 1), (0.22, 0.6)]:
                p = int((b + off) * SR); s = tt(0.3); h = np.sin(2 * np.pi * 50 * s) * np.exp(-s * 18) * a * g * 0.7
                if p + len(s) < len(x): x[p:p + len(s)] += h
    return x


def cordas(d):
    t = tt(d); x = np.zeros(len(t)); notas = [38, 41, 45, 36, 34, 38, 43, 41]
    for i, st in enumerate(np.arange(0, d, 6.0)):
        n = int(min(8.0, d - st) * SR); s = np.arange(n) / SR; f = nota(notas[i % len(notas)])
        v = (_harm(np.full(n, f), s, 10, vib=0.004) + 0.6 * _harm(np.full(n, f * 2.0), s, 6, vib=0.005))
        v = lp(v, 900) * env(n, 1.8, 2.2); p = int(st * SR); x[p:p + n] += v[:len(x) - p]
    x = norm(x) * 0.5
    for st in np.arange(3.5, d - 1, 7.3):                       # cravo distante e desafinado (Karplus-Strong)
        f = nota(int(RNG.choice([62, 65, 69, 74]))) * 2 ** (RNG.uniform(-0.3, 0.3) / 12)
        n = int(1.6 * SR); per = int(SR / f); buf = RNG.uniform(-1, 1, per); y = np.zeros(n)
        for i in range(n):
            y[i] = buf[i % per]; buf[i % per] = 0.497 * (buf[i % per] + buf[(i + 1) % per])
        p = int(st * SR); y = lp(y, 3500) * 0.18; x[p:p + n] += y[:len(x) - p]
    return x


def zumbido(d, sobe=False):
    t = tt(d); k = (t / d) if sobe else np.zeros(len(t))
    f = 120 * (1 + 0.06 * k)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) / m ** 0.7 for m in [1, 2, 3, 5, 7])
    x = x + 0.2 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    x = lp(x, 1800) * (0.25 + 0.75 * (k ** 1.5 if sobe else 0.35))
    return norm(x) * (0.25 + 0.35 * (1 if sobe else 0)) * (0.4 + 0.6 * k if sobe else 1)


def piano(d):
    t = tt(d); x = np.zeros(len(t))
    for i, st in enumerate(np.arange(0.3, d - 0.5, 1.6)):
        f = nota(57 if i % 2 == 0 else 58); n = int(2.5 * SR); s = np.arange(n) / SR
        v = (np.sin(2 * np.pi * f * s) + 0.4 * np.sin(4 * np.pi * f * s) + 0.15 * np.sin(6 * np.pi * f * s)) * np.exp(-s * 2.2)
        p = int(st * SR); x[p:p + n] += lp(v, 700)[:len(x) - p]
    return norm(x) * 0.4


def sino(f, n, decai=1.8):
    s = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * s) + 0.35 * np.sin(2 * np.pi * f * 2.76 * s) * np.exp(-s * 6)
            + 0.2 * np.sin(2 * np.pi * f * 5.4 * s) * np.exp(-s * 10)) * np.exp(-s * decai)


def caixinha(d):
    t = tt(d); x = np.zeros(len(t)); frase = [76, 79, 81, 83, 81, 79, 76, 74, 76, 79, 76, 71]
    k, i = 0.4, 0
    while k < d - 0.5:
        f = nota(frase[i % len(frase)]) * 2 ** (RNG.uniform(-0.25, 0.25) / 12)
        n = int(1.5 * SR); p = int(k * SR); x[p:p + n] += sino(f, n, 3.0)[:len(x) - p]
        k += 0.48 * (1.15 if i % 4 == 3 else 1); i += 1
    return norm(x) * 0.28


def pulso(d):
    x = np.zeros(int(d * SR))
    for b in np.arange(0.2, d, 1.0):
        s = tt(0.35); p = int(b * SR)
        v = np.sin(2 * np.pi * 52 * s) * np.exp(-s * 14) + bp(ruido(0.35), 2500, 6000) * np.exp(-s * 120) * 0.4
        x[p:p + len(s)] += v[:len(x) - p]
    return norm(x) * 0.45


def tique(d):
    x = np.zeros(int(d * SR))
    for i, b in enumerate(np.arange(0.2, d, 1.0)):
        s = tt(0.06); p = int(b * SR)
        v = bp(ruido(0.06), 2500 if i % 2 else 3200, 7000) * np.exp(-s * 140)
        x[p:p + len(s)] += v[:len(x) - p]
    return norm(x) * 0.3


def theremin(d):
    t = tt(d); alvo = np.zeros(len(t)); k = 0.0; n0 = 69
    while k < d:
        dur = RNG.uniform(1.4, 2.6); n0 = int(np.clip(n0 + RNG.choice([-5, -3, -2, 2, 3, 4, 5]), 62, 79))
        alvo[int(k * SR):int((k + dur) * SR)] = nota(n0); k += dur
    alvo[alvo == 0] = nota(n0)
    f = lp(alvo, 1.2, 1)                                             # portamento
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))) / SR)
    return norm(x) * 0.16 + drone(d, 49) * 0.5


def bip(d):
    t = tt(d); x = np.zeros(len(t))
    for b in np.arange(0.3, d, 1.15):
        s = tt(0.13); p = int(b * SR); v = np.sin(2 * np.pi * 880 * s) * env(len(s), 0.005, 0.03)
        for eco, g in [(0, 1), (0.23, 0.3), (0.46, 0.1)]:
            q = p + int(eco * SR); x[q:q + len(s)] += (v * g)[:max(0, len(x) - q)]
    sus = bp(ruido(d), 300, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t) * np.sin(2 * np.pi * 0.13 * t)) ** 4
    return norm(lp(x, 3000)) * 0.12 + sus * 0.05


def plano(d):
    t = tt(d); return np.sin(2 * np.pi * 880 * t) * env(len(t), 0.01, 0.2) * 0.12


def celesta(d):
    t = tt(d); x = np.zeros(len(t)); mel = [81, 76, 79, 77, 76, 74, 76, 72, 74, 71, 72, 69]
    k, i = 0.3, 0
    while k < d - 0.3:
        frac = k / d; passo = 0.42 + 0.7 * frac ** 1.6                # a corda acabando
        f = nota(mel[i % len(mel)]) * (1 - 0.02 * frac ** 2)
        n = int(2.0 * SR); p = int(k * SR); x[p:p + n] += sino(f, n, 2.2)[:len(x) - p]
        k += passo; i += 1
    return norm(x) * 0.26


def vento(d):
    t = tt(d); x = lp(ruido(d), 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1)) ** 2
    for st in np.arange(2.0, d - 1, 6.5):
        s = tt(0.9); p = int(st * SR); f = 70 + 30 * np.sin(2 * np.pi * 1.3 * s)
        r = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(len(s), 0.1, 0.4) * 0.15
        x[p:p + len(s)] += lp(r, 900)[:len(x) - p]
    return norm(x) * 0.3


def leito(d, base=41.2):
    """o chão de tudo: dois subgraves que batem devagar, ar de sala e um cluster de cordas muito baixo que respira"""
    t = tt(d)
    sub = np.sin(2 * np.pi * base * t) + np.sin(2 * np.pi * (base * 1.012) * t) + 0.4 * np.sin(2 * np.pi * base * 2.01 * t)
    sub *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t + 1.3)
    sala = lp(ruido(d), 180) * 6 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.031 * t))
    cl = 0
    for n, a in [(50, 1), (51, 0.8), (57, 0.5)]:                    # ré, mi bemol, lá: segunda menor + trítono
        cl = cl + a * _harm(np.full(len(t), nota(n)), t, 7, vib=0.003)
    cl = lp(cl, 700) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.023 * t + 2)) ** 2
    return norm(sub) * 0.55 + norm(sala) * 0.2 + norm(cl) * 0.22


def coracao(d, bpm0=52, bpm1=64):
    x = np.zeros(int(d * SR)); b = 0.6
    while b < d:
        k = b / d; per = 60 / (bpm0 + (bpm1 - bpm0) * k)
        for off, a in [(0, 1), (0.24, 0.55)]:
            p = int((b + off) * SR); s = tt(0.35); h = np.sin(2 * np.pi * (48 - 8 * s) * s) * np.exp(-s * 16) * a
            x[p:p + len(s)] += h[:max(0, len(x) - p)]
        b += per
    return lp(x, 160)


def vidro(d):
    """nota aguda de metal friccionado, desafinando devagar (tensão alta, bem baixa no volume)"""
    t = tt(d); f = nota(86) * (1 - 0.012 * (t / d)) * (1 + 0.002 * np.sin(2 * np.pi * 0.3 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.059) / SR)
    return x * env(len(t), min(4.0, d / 3), min(3.0, d / 3)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))


def _cam(d, camada, g=0.35, b=41.2):
    return leito(d, b) + norm(camada) * g if np.abs(camada).max() > 0 else leito(d, b)


TRILHAS = {"drone": lambda d: _cam(d, vidro(d), 0.08),
           "coracao": lambda d: _cam(d, coracao(d), 0.7),
           "cordas": lambda d: _cam(d, cordas(d), 0.25),
           "zumbido": lambda d: _cam(d, zumbido(d), 0.12),
           "zumbido_sobe": lambda d: _cam(d, zumbido(d, True) + vidro(d) * 0.4, 0.3),
           "piano": lambda d: _cam(d, piano(d), 0.3),
           "caixinha": lambda d: _cam(d, caixinha(d), 0.22),
           "pulso": lambda d: _cam(d, coracao(d, 56, 72), 0.6),
           "tique": lambda d: _cam(d, tique(d), 0.2),
           "theremin": lambda d: _cam(d, theremin(d), 0.2),
           "bip": lambda d: _cam(d, bip(d), 0.25),
           "plano": lambda d: _cam(d, plano(d), 0.3),
           "celesta": lambda d: _cam(d, celesta(d), 0.22),
           "vento": lambda d: _cam(d, vento(d), 0.35, 36.7),
           "vidro": lambda d: _cam(d, vidro(d), 0.12),
           "leito": leito,
           "drone_cordas": lambda d: _cam(d, cordas(d) + vidro(d) * 0.3, 0.25)}
