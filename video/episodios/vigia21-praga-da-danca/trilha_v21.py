"""Trilha do Vigia 21 (A Praga da Dança), 15/12. Só gravações reais e livres: VSCO-2 Community Edition (CC0) —
violino solo, naipes de cordas, contrabaixo, harpa, flauta e percussão (bumbo e tímpano, sempre baixos).

A BATIDA é o personagem. Um pulso grave e lento (bumbo abafado + tímpano pp) que:
  b1 gancho/cidade     aparece de longe, quase não se ouve, sob um bordão de contrabaixo; o violino toca, lento e
                       distante, uma dança modal (ré dórico) — a música que "ninguém mais ouvia"
  b2 Troffea/contágio  fica mais nítido; a cada minuto entra mais uma voz (pizz, violas): o contágio crescendo
  b3 cura/mortos       a dança vira a música da cidade (flauta + violino + tambor), lenta e azeda;
                       em "Quantos morreram?" fica só o bordão e a harpa
  b4 silêncio/ciência  O TAMBOR SOME (a proibição). Só cordas — as únicas permitidas em 1518
  b5 teoria/fecho      o pulso volta, muito baixo, e vai ficando mais denso enquanto a teoria cresce; o fecho é só o
                       bordão e três batidas lentas que não terminam a frase
Nada de susto: velocidade baixa e quase constante, crescendos lentos. Nunca silêncio digital.
Uso: python3 trilha_v21.py saida.wav"""
import subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
from orquestra import Orquestra  # noqa: E402

NAR = Path("/tmp/claude-0/v21/narracao")
BLOCOS = ["b1_gancho", "b2_troffea", "b3_cura", "b4_silencio", "b5_teoria"]
rng = np.random.default_rng(1518)


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


T0, D = {}, {}; t = 1.0
for b in BLOCOS:
    D[b] = dur(NAR / f"{b}.wav"); T0[b] = t; t += D[b] + (3.2 if b != BLOCOS[-1] else 1.6)
TOTAL = t - 1.6 + 8.0

# a dança (original, ré dórico): (nota, tempos)
DANCA = [("D4", 1), ("F4", 1), ("G4", 1), ("A4", 2), ("G4", 1), ("F4", 1), ("E4", 1), ("D4", 2),
         ("A4", 1), ("C5", 1), ("A4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("D4", 3)]


def danca(o, g, t0, bpm, vel, oit=0, toque=False, pan=0.0, desafina=0.0):
    b = 60 / bpm; t = t0
    for n, k in DANCA:
        nn = n[:-1] + str(int(n[-1]) + oit)
        if toque: o.toque(g, nn, t + rng.uniform(-0.03, 0.05), vel * rng.uniform(0.85, 1.0), pan=pan, desafina=desafina)
        else: o.nota(g, nn, t, k * b * 0.95, vel, ataque=0.2, solta=0.8, pan=pan)
        t += k * b
    return t


def bordao(o, g, n, t0, d, v=0.5, pan=0.0):
    while d > 0.5:
        k = min(d, 24.0); o.cresc(g, n, t0, k + 2, v * 0.6, v, pan); t0 += k; d -= k


def pulso(o, t0, t1, bpm, v0, v1, timp=True):
    """a batida: bumbo abafado (+ tímpano), volume indo de v0 a v1"""
    b = 60 / bpm; t = t0
    while t < t1:
        p = (t - t0) / max(1, t1 - t0); v = v0 + (v1 - v0) * p
        o.golpe("bumbo", t + rng.uniform(-0.01, 0.02), v, k=int(rng.integers(0, 4)))
        if timp: o.golpe("timp", t + 0.01, v * 0.5, k=0, transp=-12)
        t += b


def secao_b1(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.5)
    pulso(o, t0 + 3, t0 + d, 56, 0.05, 0.10)
    t = t0 + 6
    while t < t0 + d - 15:
        t = danca(o, "vln", t, 48, 0.22, pan=0.35) + rng.uniform(10, 16)


def secao_b2(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.5)
    pulso(o, t0, t0 + d, 58, 0.10, 0.18)
    for k, (g, n, pan) in enumerate((("vc_trem", "A2", -0.3), ("vla", "F3", 0.3), ("vlns_trem", "D4", 0.1))):
        ini = t0 + 8 + k * d / 3.5
        bordao(o, g, n, ini, t0 + d - ini, 0.14 + 0.03 * k, pan)
    t = t0 + 4
    while t < t0 + d:                                         # o contágio: pizz que vai se juntando
        n = int(1 + 3 * (t - t0) / d)
        for j in range(n): o.toque("vc_pizz", rng.choice(["D2", "A2", "F2"]), t + j * 0.52, 0.32, pan=rng.uniform(-0.4, 0.4))
        t += rng.uniform(3.5, 5.5)


def secao_b3(o, t0, d, meio):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.5)
    pulso(o, t0, meio, 60, 0.18, 0.22)
    t = t0 + 2
    while t < meio - 12:                                      # a música da cidade: lenta e azeda
        danca(o, "flauta", t, 60, 0.2, pan=0.2)
        t = danca(o, "vln", t + 0.05, 60, 0.18, oit=-1, pan=-0.15) + rng.uniform(4, 8)
    bordao(o, "vc", "A2", meio, t0 + d - meio, 0.16, -0.2)  # quantos morreram? só bordão e harpa
    for k in range(int((t0 + d - meio) // 9)): o.toque("harpa", rng.choice(["D3", "A2", "F3"]), meio + 3 + k * 9, 0.25, pan=-0.4)


def secao_b4(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.45)                # o tambor proibido: só cordas
    bordao(o, "vla", "A3", t0 + 4, d - 4, 0.14, 0.3); bordao(o, "vc", "F2", t0 + 10, d - 10, 0.14, -0.3)
    t = t0 + 14
    while t < t0 + d - 20:
        t = danca(o, "vc", t, 40, 0.22, oit=-1, pan=-0.1) + rng.uniform(12, 18)
    for k in range(int(d // 20)): o.toque("harpa", rng.choice(["D3", "A3"]), t0 + 8 + k * 20, 0.22, pan=0.4)


def secao_b5(o, t0, d, fecha, fim_voz):
    bordao(o, "cb", "D2", t0 - 2, d + 14, 0.5)
    bordao(o, "vc_trem", "A2", t0 + 20, fecha - t0 - 20, 0.18, -0.3)
    bordao(o, "vlns_trem", "D5", t0 + 60, fecha - t0 - 60, 0.07, 0.3)
    pulso(o, t0 + 18, fecha, 58, 0.06, 0.24)                  # a batida volta e cresce com a teoria
    pulso(o, fecha + 6, fim_voz - 4, 50, 0.08, 0.08, timp=False)   # fecho: lento, longe
    for k in range(3): o.golpe("bumbo", fim_voz + 1.0 + k * 1.3, 0.12, k=k)   # três batidas, a frase não termina
    danca(o, "vln", fecha + 2, 44, 0.16, pan=0.35)


if __name__ == "__main__":
    import json, re, unicodedata, difflib
    def norm(w):
        w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))
    def ancora(b, frase):
        ws = json.load(open(NAR / f"{b}.json")); alvo = [norm(x) for x in frase.split()]
        r, i = max((difflib.SequenceMatcher(None, alvo, [norm(w[0]) for w in ws[i:i + len(alvo)]]).ratio(), i) for i in range(len(ws)))
        return T0[b] + ws[i][1]
    o = Orquestra(TOTAL)
    secao_b1(o, T0["b1_gancho"] - 1.5, D["b1_gancho"] + 3)
    secao_b2(o, T0["b2_troffea"] - 1.5, D["b2_troffea"] + 3)
    secao_b3(o, T0["b3_cura"] - 1.5, D["b3_cura"] + 3, ancora("b3_cura", "Aqui é preciso tomar cuidado") - 2)
    secao_b4(o, T0["b4_silencio"] - 1.5, D["b4_silencio"] + 3)
    fim_voz = T0["b5_teoria"] + D["b5_teoria"]
    secao_b5(o, T0["b5_teoria"] - 1.5, D["b5_teoria"] + 3, ancora("b5_teoria", "E fechou"), fim_voz)
    for b in BLOCOS[1:]: o.toque("harpa", "D2", T0[b] - 2.4, 0.35, pan=-0.3)
    print(o.salvar(sys.argv[1], rev=0.4, corte=TOTAL))
