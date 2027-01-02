"""Trilha ORIGINAL do Vigia 23 (A Hora de Dormir), 02/01. SÓ INSTRUMENTOS REAIS GRAVADOS (VSCO-2 CE, CC0).
TEMA — "Canção de Ninar do Playcare": ninar lento em lá menor, composto pra este episódio (o da amostra aprovada),
tocado no glockenspiel como caixinha de música levemente desafinada (desvio fixo por nota).
  lá-dó-mi-dó | si-mi-sol#-si | lá-dó-mi-lá | sol#-mi-si-mi
O SINO do alto-falante: três notas de glockenspiel (mi-dó-sol) antes de cada hora; na Hora da Alegria, desafinado.
Arco:
  CUIDADORA    a caixinha baixinha, com harpa grave a cada compasso
  VIGIA        cordas graves (violoncelo, viola, contrabaixo) mudando de acorde devagar; nada parado
  12h          do "ajustavam o corpo" ao "Não fecha os olhos": trêmulo subindo devagar; depois só o contrabaixo
  18h          a estátua: viola com uma dissonância de meio-tom que não resolve
  21h          violinos em trêmulo bem baixo, lá em cima (a fumaça)
  Alegria      tuba e trombone graves, quase sem ataque; violoncelo em trêmulo
  Fora do jogo piano de verdade, notas soltas, e viola
  Fim          a caixinha toca o tema uma última vez, desacelerando, e PARA no meio da nota
Nunca silêncio digital; nada de susto; volumes sobem e descem devagar.
Uso: python3 trilha_v23.py saida.wav"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas")); sys.path.insert(0, str(AQUI))
from orquestra import Orquestra, midi  # noqa: E402
import montar as M  # noqa: E402

rng = np.random.default_rng(1995)
o = Orquestra(M.TOTAL)
for g in ("glock", "harpa", "piano", "vc", "vla", "cb", "vla_trem", "vc_trem", "vlns_trem", "tuba", "trombone"): assert g in o.tab, g

TEMA = ["A5", "C6", "E6", "C6", "B5", "E5", "G#5", "B5", "A5", "C6", "E6", "A6", "G#6", "E6", "B5", "E5"]
DESV = {n: rng.uniform(-0.18, 0.18) for n in set(TEMA)}
HARM = [("A2", "E3", "C4"), ("E2", "B2", "G#3"), ("A2", "E3", "C4"), ("E2", "B2", "G#3")]
HARM_V = [("A2", "E3", "C4"), ("F2", "C3", "A3"), ("D2", "A2", "F3"), ("E2", "B2", "G#3")]
U = 0.62


def caixinha(t0, t1, vel=0.2, u=U, desacel=0.0, para=None):
    t = t0; k = 0
    while t < t1:
        if para is not None and t >= para: return
        n = TEMA[k % len(TEMA)]
        o.toque("glock", midi(n) + DESV[n], t + rng.normal(0, 0.008), vel * rng.uniform(0.85, 1.0), pan=0.15, molhado=1.3)
        if k % 4 == 0: o.toque("harpa", HARM[(k // 4) % 4][0], t, vel * 0.9, pan=-0.25)
        t += u * (1 + desacel * k); k += 1


def sino(t0, vel=0.55, desafina=0.0, lento=1.0):
    for i, n in enumerate(["E6", "C6", "G5"]):
        o.toque("glock", midi(n) + desafina * (1 + 0.4 * i), t0 + i * 0.45 * lento, vel, molhado=1.3)


def cordas(t0, t1, comp=6.0, vel=0.14):
    t = t0; i = 0
    while t < t1:
        b, q, te = HARM_V[i % 4]; d = min(comp, t1 - t) + 0.8
        o.nota("vc", b, t, d, vel, ataque=1.2, solta=1.5, pan=-0.3)
        o.nota("vla", q, t + 0.2, d, vel * 0.75, ataque=1.4, solta=1.5, pan=0.2)
        if i % 2: o.nota("vla", te, t + 0.4, d, vel * 0.5, ataque=1.5, solta=1.5, pan=0.35)
        if i % 4 == 0: o.nota("cb", b[:-1] + str(int(b[-1]) - 1), t, d * 2, vel * 0.8, ataque=2.0, solta=2.0)
        t += comp; i += 1


T0, TF = M.T0, M.TF
# os sinos (um pouco depois de o relógio aparecer)
for b in ("CUIDADORA_06h_1", "CUIDADORA_08h_1", "CUIDADORA_12h_1", "CUIDADORA_18h_1", "CUIDADORA_21h_1"):
    sino(T0[b] - (4.4 if b != "CUIDADORA_06h_1" else 3.9))
sino(T0["VIGIA_alegria_1"] - 5.0, 0.5, desafina=-0.7, lento=1.35)
sino(T0["VIGIA_fim_1"] - 4.9, 0.45)
sino(M.FIM_VOZ + 0.3, 0.42, desafina=-0.9, lento=1.5)

# abertura: a caixinha longe, sob o aviso e o relógio
caixinha(1.0, 4.4, 0.12, u=U * 1.1)
for b in M.WSA:
    t0, t1 = T0[b], TF[b]
    if b == "CUIDADORA_fim_1": continue
    if b.startswith("CUIDADORA"):
        caixinha(t0 - 0.4, t1 + 0.8, 0.16 if "alegria" not in b else 0.0)
    elif b not in ("VIGIA_fora_1",):
        cordas(t0 - 1.2, t1 + 1.0, 6.0, 0.13)

# 12h: do "ajustavam o corpo" ao "Não fecha os olhos": trêmulo subindo; depois só o contrabaixo
B = "VIGIA_12h_1"; ts = M.a(B, "Depois quando não dava mais"); tf = M.a(B, "Não fecha os olhos", ant=0.0)
for n, g, p in (("A2", "vc_trem", -0.3), ("E3", "vla_trem", 0.1), ("C4", "vlns_trem", 0.3), ("D#4", "vlns_trem", 0.4)):
    o.cresc(g, n, ts, tf - ts + 1.2, 0.04, 0.3, pan=p)
o.nota("cb", "A1", tf + 0.6, 10, 0.22, ataque=1.5, solta=3.0)
# 18h: a estátua virada pra dentro — meio-tom que não resolve
B = "VIGIA_18h_1"; te = M.a(B, "Mas o 1170 não estava")
o.cresc("vla", "E3", te, 14, 0.02, 0.2, pan=-0.2); o.cresc("vla", "F3", te + 1.5, 12.5, 0.02, 0.17, pan=0.25)
# 21h: a fumaça — violinos em trêmulo lá em cima, bem baixo
B = "CUIDADORA_21h_1"; tf0 = M.a(B, "Vocês vão sentir")
o.cresc("vlns_trem", "E5", tf0, TF["VIGIA_21h_1"] - tf0, 0.02, 0.08, pan=0.3)
o.cresc("vlns_trem", "A5", tf0 + 3, TF["VIGIA_21h_1"] - tf0 - 3, 0.01, 0.05, pan=-0.3)
# Hora da Alegria: metais graves sem ataque e violoncelo em trêmulo
ta, tb = T0["VIGIA_alegria_1"] - 2.0, TF["VIGIA_alegria_2"] + 1.0
o.cresc("tuba", "A1", ta, tb - ta, 0.05, 0.26); o.cresc("trombone", "E2", ta + 4, tb - ta - 4, 0.03, 0.16, pan=0.2)
o.cresc("vc_trem", "A2", ta + 8, tb - ta - 8, 0.03, 0.2, pan=-0.2); o.cresc("vc_trem", "A#2", ta + 20, tb - ta - 20, 0.02, 0.14, pan=0.3)
# Fora do jogo: piano de verdade, notas soltas, e viola
B = "VIGIA_fora_1"; t = T0[B] - 3.5; i = 0; PN = ["A3", "E4", "C4", "B3", "A3", "F3", "E3", "G#3"]
while t < TF[B] + 2:
    o.toque("piano", PN[i % len(PN)], t + rng.normal(0, 0.03), 0.22 if i % 4 else 0.3, pan=-0.1)
    if i % 8 == 0: o.nota("vla", ["A2", "F2", "D3", "E2"][(i // 8) % 4], t, 11, 0.09, ataque=2.0, solta=2.0, pan=0.2)
    t += 2.6 + rng.uniform(-0.3, 0.3); i += 1
o.nota("cb", "A1", M.a(B, "Em maio de 2014"), 24, 0.14, ataque=3, solta=3)
# Fim: a caixinha uma última vez, desacelerando, e para no meio da nota
B = "CUIDADORA_fim_1"; t_para = M.FIM_VOZ + 2.6
caixinha(T0[B] - 0.5, t_para + 0.5, 0.2, desacel=0.012)
o.nota("cb", "A1", M.FIM_VOZ + 4.3, 7, 0.12, ataque=2.5, solta=3.0)   # sob o ÚLTIMO ABRIGO (nada de silêncio digital)
o.salvar(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/vigia23/Vigia23_trilha.wav", rev=0.38, corte=M.TOTAL,
         silencios=[(t_para, 1.8)])
print("trilha ok")
