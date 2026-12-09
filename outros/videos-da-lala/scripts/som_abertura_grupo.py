"""Som da abertura do grupo (abertura_grupo.py): vinheta própria com instrumentos reais (kawaii.py)
+ efeitos sintetizados (som_abertura.py), tudo travado nos cortes da animação.

Ré maior, 136 bpm: cada cartão de integrante dura 1,5 tempo (0,66 s) e cada letra de ILLIT meio tempo.
uso: python3 som_abertura_grupo.py [saida.wav]
"""
import os, sys, math
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, os.path.dirname(__file__))
from kawaii import Kawaii
import som_abertura as S

# tempos da animação (mesmos valores de abertura_grupo.py, sem importar as imagens)
T_BORA, T_DESFILE, T_MEMB, D_MEMB = 0.40, 1.15, 2.05, 0.66
T_LETRAS = T_MEMB + D_MEMB * 5
D_LETRA = 0.22
T_FOTO = T_LETRAS + D_LETRA * 5 + 0.1
T_TUNEL, T_CORTES, D_CORTE = 7.25, 7.65, 0.45
T_LOGO = T_CORTES + 4 * D_CORTE
DUR = T_LOGO + 1.15

SAIDA = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/outros/videos-da-lala/grupo/som_abertura_grupo.wav"
b = D_MEMB / 1.5; c = b / 2

ACORDES = [["D4", "F#4", "A4"], ["B3", "D4", "F#4"], ["G3", "B3", "D4"], ["A3", "C#4", "E4"], ["D4", "F#4", "A4"]]
RAIZES = ["D2", "B1", "G1", "A1", "D2"]


def oit(n, k):
    return n[:-1] + str(int(n[-1]) + k)


k = Kawaii(DUR + 3, seed=21)

# ---- 0–0.40 fitas: glissando de glockenspiel subindo
for i, n in enumerate(["D5", "E5", "F#5", "A5", "B5", "D6"]):
    k.tocar("glock_k", n, 0.03 + i * 0.055, 0.25 + i * 0.04, din="p", pan=-0.4 + i * 0.15)

# ---- 0.40 BORA!
k.golpe("prato", T_BORA, 0.45); k.bater("bumbo_k", T_BORA, 0.95); k.bater("palma", T_BORA, 0.6)
k.acorde("piano_k", ["D3", "A3", "D4", "F#4", "A4", "D5"], T_BORA, 0.5, din="f", dur=0.7, arpejo=0.006)
k.tocar("glock_k", "D6", T_BORA, 0.5, din="m")
k.tocar("vibra", "A5", T_BORA + 0.02, 0.3)

# ---- 1.15–2.05 desfile: baixinho saltitante + marimba
for s in range(5):
    t = T_DESFILE + s * c * 1.0
    k.tocar("cb_pizz", ["D2", "A2", "D3", "A2", "F#2"][s], t, 0.6)
    k.tocar("marimba", ["D5", "F#5", "A5", "F#5", "D6"][s], t, 0.4, pan=0.2)
    k.bater("chimbal", t, 0.18, pan=0.3)
k.bater("pandeiro", T_DESFILE + 0.5, 0.3, pan=-0.3)

# ---- 2.05–5.35 cartões: groove + acorde novo a cada integrante
t = T_MEMB
while t < T_TUNEL - 0.01:
    k.bater("bumbo_k", t, 0.75)
    k.bater("chimbal", t + c, 0.2, pan=0.35)
    t += b
for i in range(5):
    t0 = T_MEMB + i * D_MEMB
    k.bater("palma", t0, 0.5, pan=0.1)
    k.acorde("piano_k", [oit(n, 1) for n in ACORDES[i]], t0, 0.34, din="m", dur=D_MEMB * 0.9, arpejo=0.006)
    k.acorde("vibra", ACORDES[i], t0, 0.18, pan=-0.25, arpejo=0.015)
    k.tocar("glock_k", ["A5", "B5", "D6", "E6", "F#6"][i], t0 + 0.02, 0.38, din="m", pan=0.25)
    for s in range(3):  # baixo em colcheias pontuadas
        k.tocar("cb_pizz", RAIZES[i] if s != 1 else oit(RAIZES[i], 1), t0 + s * c, 0.65 if s == 0 else 0.45)
        k.sub(RAIZES[i], t0 + s * c, c * 0.9, 0.8 if s == 0 else 0.5)

# ---- 5.35 I-L-L-I-T: xilofone + glock sobem uma nota por letra
for j, n in enumerate(["D5", "F#5", "A5", "B5", "D6"]):
    t0 = T_LETRAS + j * D_LETRA
    k.tocar("xilo", n, t0, 0.5, pan=-0.3 + j * 0.15)
    k.tocar("glock_k", oit(n, 1) if j == 4 else n, t0, 0.3, din="m")
    k.bater("palma", t0, 0.3 + j * 0.05)
    k.tocar("cb_pizz", "D2" if j % 2 == 0 else "A2", t0, 0.55)

# ---- 6.55 foto do grupo: acorde cheio
k.golpe("prato", T_FOTO, 0.3, pan=0.2)
k.acorde("piano_k", ["G3", "D4", "G4", "B4", "D5"], T_FOTO, 0.42, din="m", dur=0.65)
k.acorde("vibra", ["B4", "D5", "G5"], T_FOTO, 0.25, arpejo=0.03)
k.tocar("cb_pizz", "G1", T_FOTO, 0.7); k.sub("G1", T_FOTO, 0.5, 0.9)
k.bater("sinos_vento", T_FOTO + 0.05, 0.3, pan=0.4)

# ---- 7.25 túnel: rufo de caixa acelerando + marimba subindo
n = 12
for s in range(n):
    k.bater("caixa_k", T_TUNEL + s * 0.4 / n, 0.12 + 0.3 * s / n)
for s, nt in enumerate(["A4", "C#5", "E5", "A5", "C#6", "E6"]):
    k.tocar("marimba", nt, T_TUNEL + s * 0.06, 0.32, pan=0.3)

# ---- 7.65 cortes rápidos: batida seca em cada corte
for i in range(4):
    t0 = T_CORTES + i * D_CORTE
    k.bater("bumbo_k", t0, 0.9); k.bater("pandeiro", t0 + 0.02, 0.35, pan=-0.3)
    k.tocar("cb_pizz", ["D2", "F#2", "G2", "A2"][i], t0, 0.7)
    k.sub(["D2", "F#2", "G2", "A2"][i], t0, 0.4, 0.8)
    k.bater("chimbal", t0 + D_CORTE / 2, 0.22, pan=0.35)

# ---- 9.45 logo: acorde final com tudo
k.golpe("prato", T_LOGO, 0.5); k.bater("bumbo_k", T_LOGO, 0.95)
k.acorde("piano_k", ["D3", "A3", "D4", "F#4", "A4", "D5", "F#5"], T_LOGO, 0.48, din="f", dur=1.4, arpejo=0.01)
k.acorde("vibra", ["F#4", "A4", "D5"], T_LOGO, 0.3, arpejo=0.04)
k.tocar("cb_pizz", "D2", T_LOGO, 0.8); k.sub("D2", T_LOGO, 1.0, 1.0)
for i, nt in enumerate(["D6", "F#6", "A6", "D7"]):
    k.tocar("glock_k", nt, T_LOGO + 0.12 + i * 0.07, 0.3, din="p", pan=0.3 - i * 0.2)
k.bater("sinos_vento", T_LOGO + 0.1, 0.35, pan=-0.3)

tmp = SAIDA.replace(".wav", "_musica.wav")
k.salvar(tmp, rev=0.22, sala=1.1, brilho=10000, fade_out=0.25, corte=DUR)
mus, sr = sf.read(tmp)

# ---- efeitos (48 kHz em som_abertura) — recria o buffer com a duração desta abertura
S.L = np.zeros(int(S.SR * DUR)); S.R = np.zeros_like(S.L)
S.por(0.0, S.whoosh(0.4), 0.16)
S.por(T_BORA, S.pop(500, 0.12), 0.25)
S.por(T_BORA + 0.5, S.whoosh(0.35), 0.22)
S.por(T_DESFILE + 0.05, S.boing(300, 700, 0.4), 0.18)
for j in range(7):
    S.por(T_DESFILE + 0.1 + j * 0.1, S.pop(900 + 90 * j, 0.06), 0.1, pan=math.sin(j))
for i in range(5):
    t0 = T_MEMB + i * D_MEMB
    S.por(t0 - 0.12, S.whoosh(0.18), 0.12, pan=-0.5 if i % 2 == 0 else 0.5)
    S.por(t0 + 0.13, S.pop(1100, 0.06), 0.14)
    S.por(t0 + 0.05, S.brilho(0.5, 5, 3500, 6000), 0.07)
for j in range(5):
    S.por(T_LETRAS + j * D_LETRA, S.pop(650 + 90 * j, 0.08), 0.16)
S.por(T_FOTO, S.brilho(0.6, 10, 2500, 6000), 0.12)
S.por(T_TUNEL, S.whoosh(0.42), 0.2)
for i in range(4):  # chiado curtinho de TV entre os cortes
    ru = np.random.default_rng(i).standard_normal(int(0.07 * S.SR)) * 0.5
    S.por(T_CORTES + i * D_CORTE, ru, 0.05)
S.por(T_LOGO + 0.05, S.brilho(0.9, 14, 2200, 6000), 0.15)
fx = np.stack([S.L, S.R], 1)
fx = resample_poly(fx, sr, S.SR, axis=0)

n = min(len(mus), len(fx))
y = mus[:n] * 0.85 + fx[:n] * 0.9
y = np.tanh(y * 1.2) / np.tanh(1.2)
y *= 0.9 / (np.abs(y).max() + 1e-9)
sf.write(SAIDA, y.astype(np.float32), sr)
os.remove(tmp)
print("ok", SAIDA, round(n / sr, 2), "s")
