"""Trilha e efeitos sintetizados da abertura (sem direitos autorais), sincronizados com abertura.py."""
import math, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 6.5
saida = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/outros/videos-da-lala/abertura/som.wav"
L = np.zeros(int(SR * DUR)); R = np.zeros_like(L)
rng = np.random.default_rng(3)


def hz(nota):  # 'C5', 'F#4'
    nomes = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    return 440 * 2 ** ((nomes[nota[:-1]] + 12 * (int(nota[-1]) + 1) - 69) / 12)


def por(t, sinal, vol=1.0, pan=0.0):
    i = int(t * SR); sinal = sinal[: max(0, len(L) - i)]
    L[i:i + len(sinal)] += sinal * vol * (1 - max(0, pan))
    R[i:i + len(sinal)] += sinal * vol * (1 + min(0, pan))


def sino(f, dur=1.2):  # caixinha de música / glockenspiel
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 5) * np.minimum(1, t * 400)
    return env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
                  + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14))


def baixo(f, dur=0.4):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t * 200) * np.exp(-t * 4)
    return env * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t))


def pad(fs, dur):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.5)
    return env * sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 4 * t) * 0.3) for f in fs) / len(fs)


def pop(f=900, dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    return np.exp(-t * 60) * np.sin(2 * np.pi * (f + 1800 * np.exp(-t * 50)) * t)


def boing(f0=260, f1=760, dur=0.55):
    t = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 7))
    vib = 1 + 0.05 * np.sin(2 * np.pi * 22 * t)
    return np.exp(-t * 4.5) * np.sin(2 * np.pi * np.cumsum(f * vib) / SR)


def brilho(dur=0.8, n=14, f0=2000, f1=5200):
    out = np.zeros(int(dur * SR))
    for k in range(n):
        s = sino(f0 + (f1 - f0) * k / n, 0.4) * 0.5
        i = int(k / n * (dur - 0.4) * SR)
        out[i:i + len(s)] += s[: len(out) - i]
    return out


def whoosh(dur=0.7):
    x = rng.standard_normal(int(dur * SR))
    t = np.arange(len(x)) / SR
    out = np.zeros_like(x)
    for k in range(8):  # filtro que sobe
        a, b = int(k * len(x) / 8), int((k + 1) * len(x) / 8)
        sos = butter(2, [300 + k * 500, 900 + k * 900], btype="band", fs=SR, output="sos")
        out[a:b] = sosfilt(sos, x)[a:b]
    return out * np.sin(np.pi * t / dur) ** 2


if __name__ == "__main__":
    # 0–1.3 s: caixinha de música calma + pad
    por(0.0, pad([hz("C4"), hz("E4"), hz("G4")], 1.4), 0.10)
    for k, n in enumerate(["C6", "E6", "G6", "E6", "C7", "G6"]):
        por(0.05 + k * 0.2, sino(hz(n)), 0.16, pan=0.3 * math.sin(k))
    # 1.25 flash da TV, 1.32 pulo, 1.45 explosão de corações
    por(1.22, brilho(0.5, 8, 3000, 6000), 0.18)
    por(1.30, boing(), 0.28)
    for k in range(8):
        por(1.45 + k * 0.035, pop(700 + 130 * k), 0.16, pan=rng.uniform(-0.6, 0.6))

    # 2.45–5.6 s: musiquinha animada (I–V–vi–IV em C, 150 bpm)
    b = 60 / 150
    acordes = [("C3", ["C5", "E5", "G5"]), ("G2", ["B4", "D5", "G5"]), ("A2", ["C5", "E5", "A5"]), ("F2", ["C5", "F5", "A5"])]
    melodia = ["E6", "G6", "C7", "G6", "D6", "G6", "B6", "G6", "E6", "A6", "C7", "A6", "F6", "A6", "C7", "E7"]
    t0 = 2.45
    for c in range(4):
        raiz, notas = acordes[c]
        for k in range(2):
            por(t0 + (c * 2 + k) * b, baixo(hz(raiz)), 0.22)
        por(t0 + c * 2 * b, pad([hz(n) for n in notas], 2 * b + 0.1), 0.07)
    for k, n in enumerate(melodia):
        por(t0 + k * b / 2, sino(hz(n), 0.6), 0.14, pan=0.25 * math.sin(k * 1.3))
    # "꺄아" do balão: um brilhinho
    por(2.6, brilho(0.45, 6, 2500, 4500), 0.14)
    por(2.95, pop(1200), 0.2)

    # 3.9–4.6 s: letras caindo (um pop por letra, subindo o tom)
    for k in range(6):
        por(3.9 + k * 0.045 + 0.35, pop(600 + 60 * k, 0.07), 0.13, pan=-0.4 + k * 0.08)
    for k in range(10):
        por(4.05 + k * 0.045 + 0.35, pop(800 + 70 * k, 0.07), 0.13, pan=-0.4 + k * 0.08)
    por(4.6, brilho(0.9, 16, 2200, 6000), 0.17)

    # 5.55–6.5 s: coração cobre a tela + acorde final
    por(5.55, whoosh(0.75), 0.22)
    for n in ["C5", "E5", "G5", "C6", "E6"]:
        por(6.22, sino(hz(n), 0.3), 0.12)

    st = np.stack([L, R], 1)
    fim = np.linspace(1, 0, int(0.25 * SR)); st[-len(fim):] *= fim[:, None]
    st = np.tanh(st * 1.4) / np.tanh(1.4) * 0.9  # cola e evita estouro
    sf.write(saida, st, SR)
    print("ok", saida, round(np.abs(st).max(), 2))
