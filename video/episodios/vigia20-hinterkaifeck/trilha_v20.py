"""Trilha do Vigia 20 (Hinterkaifeck), 12/12. Só gravações reais e livres: VSCO-2 Community Edition (CC0) — violino
solo, naipes de cordas (sustentado, trêmulo, pizzicato), contrabaixo, harpa, piano de armário, glockenspiel (a caixinha
de música) e órgão de tubos.

Um TEMA: uma valsa bávara lenta (Ländler) em ré menor, como se viesse de uma caixinha de música esquecida na casa.
Ela volta em cada capítulo com outra roupa. Nada de susto: sem golpe forte, volume quase constante, crescendos lentos.

Capítulos (bloco da narração → cor):
  b1 gancho/fazenda   bordão de contrabaixo, trêmulo pp nos violoncelos, a caixinha de música toca o tema ao longe
  b2 sinais/um dia    passos no sótão: pizzicato grave lento, dois a dois; o violino diz o tema; harpa rara
  b3 quatro dias      a valsa no piano de armário velho, desafinado e lento; trêmulo de violas; pizz como relógio
  b4 investigação     órgão de tubos (o enterro em Waidhofen), contrabaixo; depois o tema nos violoncelos
  b5 fecho            só a caixinha de música e o bordão; o tema fica sem resolver
Uso: python3 trilha_v20.py saida.wav   (tempos dos blocos lidos dos .wav da narração)"""
import subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
from orquestra import Orquestra  # noqa: E402

NAR = Path("/tmp/claude-0/v20/narracao")
BLOCOS = ["b1_gancho", "b2_sinais", "b3_quatro_dias", "b4_investigacao", "b5_fecho"]
rng = np.random.default_rng(1922)


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


T0, D = {}, {}; t = 1.0
for b in BLOCOS:
    D[b] = dur(NAR / f"{b}.wav"); T0[b] = t; t += D[b] + (3.2 if b != BLOCOS[-1] else 1.6)
TOTAL = t - 1.6 + 8.0

# o tema: (nota, tempos de valsa) — ré menor, 3/4
TEMA = [("A4", 2), ("D5", 1), ("C#5", 2), ("A4", 1), ("Bb4", 1), ("A4", 1), ("G4", 1), ("A4", 3),
        ("F4", 2), ("G4", 1), ("A4", 2), ("Bb4", 1), ("A4", 1), ("G4", 1), ("E4", 1), ("D4", 3)]
BAIXO = ["D3", "A2", "G2", "A2", "D3", "Bb2", "A2", "D3"]      # um por compasso (8 compassos)


def tema(o, g, t0, bpm, vel, oit=0, toque=True, din="p", pan=0.0):
    b = 60 / bpm; t = t0
    for n, k in TEMA:
        nn = n[:-1] + str(int(n[-1]) + oit)
        if toque: o.toque(g, nn, t + rng.uniform(-0.03, 0.05), vel * rng.uniform(0.85, 1.0), pan=pan, din=din)
        else: o.nota(g, nn, t, k * b * 0.95, vel, ataque=0.25, solta=0.9, pan=pan, din=din)
        t += k * b
    return t


def bordao(o, g, n, t0, d, v=0.5, pan=0.0):
    while d > 0.5:
        k = min(d, 24.0); o.cresc(g, n, t0, k + 2, v * 0.6, v, pan); t0 += k; d -= k


def secao_b1(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.55); bordao(o, "vc_trem", "A2", t0 + 6, d - 4, 0.28, -0.3)
    t = t0 + 4
    while t < t0 + d - 20:
        t = tema(o, "glock", t, 58, 0.16, oit=1, pan=0.4) + rng.uniform(10, 18)


def secao_b2(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.5); bordao(o, "vla", "F3", t0 + 20, d - 25, 0.18, 0.3)
    t = t0 + 2
    while t < t0 + d:                                         # passos lá em cima: dois, pausa
        for k in range(2): o.toque("vc_pizz", "D2" if k == 0 else "C#2", t + k * 0.75, 0.55, pan=-0.2)
        t += rng.uniform(4.5, 7.5)
    t = t0 + 18
    while t < t0 + d - 25:
        t = tema(o, "vln", t, 50, 0.32, toque=False, pan=0.15) + rng.uniform(14, 24)
    for k in range(int(d // 22)): o.toque("harpa", rng.choice(["D3", "A3", "F3"]), t0 + 10 + k * 22, 0.3, pan=-0.4)


def secao_b3(o, t0, d):
    bordao(o, "cb", "D2", t0 - 1, d + 3, 0.5); bordao(o, "vla_trem", "A3", t0 + 8, d - 10, 0.16, 0.25)
    t = t0 + 3; b = 60 / 54
    while t < t0 + d - 12:                                    # a valsa no piano velho
        t1 = t
        for c, bx in enumerate(BAIXO):
            o.toque("piano", bx, t1 + c * 3 * b, 0.3, desafina=0.18, pan=-0.2)
            for j in (1, 2): o.toque("piano", {"D3": "F3", "A2": "E3", "G2": "Bb3", "Bb2": "F3"}.get(bx, "F3"), t1 + (c * 3 + j) * b, 0.14, desafina=0.18, pan=-0.1)
        for n, k in TEMA:
            nn = n[:-1] + str(int(n[-1]))
            o.toque("piano", nn, t1 + rng.uniform(-0.02, 0.06), 0.26, desafina=0.22, pan=0.1); t1 += k * b
        t += 24 * b + rng.uniform(8, 14)
    t = t0
    while t < t0 + d:                                         # relógio: pizz seco, bem baixo
        o.toque("vlns_pizz", "A4", t, 0.07, pan=0.5); t += 2.0


def secao_b4(o, t0, d):
    meio = t0 + d * 0.45
    for n, v in (("D3", 0.22), ("A3", 0.16), ("F3", 0.14)): bordao(o, "orgao", n, t0 + 1, meio - t0, v)
    bordao(o, "orgao_ped", "D2", t0 + 1, meio - t0, 0.25)
    bordao(o, "cb", "D2", meio - 2, t0 + d - meio + 5, 0.5); bordao(o, "vc_trem", "A2", meio + 4, t0 + d - meio, 0.22, -0.3)
    t = meio + 6
    while t < t0 + d - 20:
        t = tema(o, "vc", t, 46, 0.3, oit=-1, toque=False, pan=-0.1) + rng.uniform(10, 16)


def secao_b5(o, t0, d):
    bordao(o, "cb", "D2", t0 - 2, d + 12, 0.45)
    tema(o, "glock", t0 + 2, 52, 0.2, oit=1, pan=0.3)
    o.toque("glock", "A5", t0 + d + 4, 0.12, pan=0.3)       # a última nota não resolve


if __name__ == "__main__":
    o = Orquestra(TOTAL)
    for b, f in zip(BLOCOS, (secao_b1, secao_b2, secao_b3, secao_b4, secao_b5)):
        f(o, T0[b] - 1.5, D[b] + 3.0); print("ok", b, round(T0[b], 1), flush=True)
    for b in BLOCOS[1:]:                                      # transição de capítulo: harpa grave, nada de golpe
        o.toque("harpa", "D2", T0[b] - 2.4, 0.4, pan=-0.3)
    print(o.salvar(sys.argv[1], rev=0.36, corte=TOTAL))
