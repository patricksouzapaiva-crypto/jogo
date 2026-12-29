"""Trilha ORIGINAL do Vigia 22 (A Confissão), 29/12. SÓ INSTRUMENTOS REAIS GRAVADOS (VSCO-2 CE, CC0).
TEMA — "Canção de Ninar da Pizzaria": valsa lenta (3/4) em lá menor, composta pra este episódio, tocada no
glockenspiel como uma caixinha de música que já não está afinada (cada nota com um desvio pequeno e fixo).
  frase  lá-dó-mi | ré—dó-si | lá-mi-lá | sol#—— | fá-mi-ré | mi-dó-lá | si-sol#-mi | lá——
Arco:
  FITAS DO AFTON  a caixinha, longe e lenta, sobre acordes de cordas que mudam a cada compasso (Lm, Fá, Rém, Mi)
  VIGIA           piano de armário grave (uma nota por compasso) + viola baixa; sem a caixinha
  04h  (ligação)  a caixinha volta no fim da ligação, desacelerando — e some com a linha
  05h  (as travas) cordas em trêmulo subindo devagar (nada de susto); depois só o contrabaixo
  06h / fim       a caixinha toca a frase inteira uma última vez, cada vez mais lenta, sobre o ÚLTIMO ABRIGO
Nunca silêncio digital; volumes sobem e descem devagar.
Uso: python3 trilha_v22.py saida.wav"""
import sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas")); sys.path.insert(0, str(AQUI))
from orquestra import Orquestra, midi  # noqa: E402
import montar as M  # noqa: E402

rng = np.random.default_rng(1987)
o = Orquestra(M.TOTAL)
for g in ("glock", "piano", "vc", "vla", "cb", "vla_trem", "vc_trem", "vlns_trem"): assert g in o.tab, f"faltam as amostras de {g}"

TEMA = [("A5", 1), ("C6", 1), ("E6", 1), ("D6", 2), ("C6", 0.5), ("B5", 0.5), ("A5", 1), ("E5", 1), ("A5", 1), ("G#5", 3),
        ("F5", 1), ("E5", 1), ("D5", 1), ("E5", 1), ("C5", 1), ("A4", 1), ("B4", 1), ("G#4", 1), ("E4", 1), ("A4", 3)]
DESV = {n: rng.uniform(-0.18, 0.18) for n in set(x for x, _ in TEMA)}          # a caixinha desafinada (fixo por nota)
HARM = [("A2", "E3", "C4"), ("F2", "C3", "A3"), ("D2", "A2", "F3"), ("E2", "B2", "G#3")]


def caixinha(t0, u, vel=0.5, desacel=0.0, ate=None):
    """frase do tema; u = tempo de uma batida; desacel > 0: cada nota um pouco mais lenta (corda acabando)"""
    t = t0; k = 0
    while ate is None or t < ate:
        for n, d in TEMA:
            if ate is not None and t >= ate: return t
            o.toque("glock", midi(n) + DESV[n], t + rng.normal(0, 0.01), vel * rng.uniform(0.8, 1.0), pan=0.15)
            t += d * u * (1 + desacel * k); k += 1
        if ate is None: return t
    return t


def cordas(t0, t1, comp, vel=0.16):
    """acordes de cordas, um por compasso, mudando sempre (nada de bordão parado)"""
    t = t0; i = 0
    while t < t1:
        b, q, te = HARM[i % 4]; d = min(comp, t1 - t) + 0.6
        o.nota("vc", b, t, d, vel, ataque=0.9, solta=1.2, pan=-0.3)
        o.nota("vla", q, t, d, vel * 0.8, ataque=1.0, solta=1.2, pan=0.2)
        o.nota("vla", te, t + 0.1, d, vel * 0.55, ataque=1.1, solta=1.2, pan=0.35)
        t += comp; i += 1


def piano(t0, t1, comp, vel=0.32):
    t = t0; i = 0
    while t < t1:
        b, q, te = HARM[i % 4]
        o.toque("piano", midi(b) + 12, t + rng.normal(0, 0.02), vel, pan=-0.1)
        if i % 2: o.toque("piano", midi(te) + 12, t + comp * 0.5, vel * 0.55, pan=0.1)
        t += comp; i += 1


T0, D = M.T0, M.DURB
U = 0.78                      # batida da caixinha (valsa bem lenta)
COMP = 3 * U * 2              # dois compassos de valsa por acorde

# abertura: a caixinha sozinha, longe, durante o aviso
caixinha(0.8, U * 1.1, 0.35)
for b, _ in M.ORDEM:
    t0, t1 = T0[b] - 1.5, T0[b] + D[b] + 1.0
    if b.startswith("AFTON"):
        cordas(t0, t1, COMP, 0.13)
        caixinha(t0 + 1.0, U * 1.15, 0.22, ate=t1 - 1.0)
    elif b == "VIGIA_06h_fim":
        caixinha(T0[b] - 2.0, U * 1.2, 0.38, desacel=0.012)
    else:
        piano(t0, t1, COMP, 0.26)
        o.nota("cb", "A1", t0, min(8, t1 - t0), 0.12, ataque=2.0, solta=2.0)

# 04h: a caixinha na ligação, desacelerando até a linha cair
tl = M.a("VIGIA_04h", "uma musiquinha de caixinha", ant=0.0); tc = M.fim("VIGIA_04h", "E a linha cai")
caixinha(tl - 0.2, U * 0.9, 0.42, desacel=0.06, ate=tc)
# 05h: as travas — trêmulo subindo devagar até o "soltam", depois só o contrabaixo
ts = M.a("VIGIA_05h", "Ele veste a fantasia"); tf = M.a("VIGIA_05h", "E as travas soltam", ant=-1.0)
for n, g, p in (("A2", "vc_trem", -0.3), ("E3", "vla_trem", 0.1), ("C4", "vlns_trem", 0.3), ("D#4", "vlns_trem", 0.4)):
    o.cresc(g, n, ts, tf - ts + 1.5, 0.05, 0.32, pan=p)
o.nota("cb", "A1", tf + 0.8, 9, 0.22, ataque=1.5, solta=3.0)
# 06h: o incêndio do Henry — cordas graves sustentadas
th = M.a("VIGIA_06h", "o Enri construiu", ant=0.5)
cordas(th, th + 14, COMP, 0.2)

o.salvar(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/vigia22/Vigia22_trilha.wav", rev=0.38, corte=M.TOTAL)
print("trilha ok")
