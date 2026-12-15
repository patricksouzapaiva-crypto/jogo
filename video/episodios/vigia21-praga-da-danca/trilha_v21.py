"""Trilha ORIGINAL do Vigia 21 (A Praga da Dança), v2 medieval — 15/12.
Pedido: "uma trilha sonora original nossa, marcante, única, no estilo medieval, inspirada no episódio".

TEMA — "A Dança de Troffea": um saltarello (6/8) em ré dórico, composto pra este episódio. Duas frases:
  A  (a dança)   ré-dó-ré-mi | fá—mi-ré | dó-lá-dó-ré | mi—lá   … e a resposta que sobe até o lá agudo
  B  (o ritual)  lá-lá-sol-lá-dó | lá-lá-sol-fá | … : quatro notas que giram sem sair do lugar
Instrumentos (todos de época, ou o mais perto disso):
  sanfona de roda (hurdy-gurdy) — SINTETIZADA aqui: bordão ré+lá de serra com "roda" irregular e o zumbido
      ritmado da trompette (o chiado que marca o compasso);
  rabeca (vielle) = violino solo VSCO-2; flauta doce = flauta sem vibrato; charamela (shawm) = oboé passado por
  saturação e filtro anasalado; harpa; tambor de cordão (tabor) = caixa antiga afinada mais grave; bumbo de mão;
  sinos de igreja (sintetizados, parciais inarmônicos) e órgão portativo só nas orações de Saverne.
Arco (acompanha o roteiro v4):
  1 gancho     a rabeca sozinha, lenta, longe, e uma batida baixa que ninguém mais ouve
  2 cidade     bordão da sanfona + flauta doce triste; sinos ao longe
  3 Troffea    o bumbo de mão entra no 6/8; a rabeca gira a frase B (obsessiva)
  4 contágio   cada volta da frase B ganha um instrumento novo (flauta, charamela, harpa)
  5 cura       a BANDA DA CIDADE: saltarello completo, alegre e errado; vai desafinando
  6 mortos     a banda longe, abafada, sob um sino de defunto
  7 silêncio   SEM TAMBOR (a proibição de 1518): só cordas — rabeca e harpa; em Saverne, sinos e órgão baixo
  8 explicação bordão frio + harpa; na última frase, UMA batida volta
  9 teoria     o ritual: pulso grave constante que vai ficando denso, frase B em uníssono grave, zumbido da
               sanfona em cada batida; "e fechou" = sino e bordão
  10 fecho     a rabeca toca a frase A uma última vez; "não bata o pé" → três batidas, e o bordão some devagar
Nada de susto (volumes subindo devagar). Nunca silêncio digital.
Uso: python3 trilha_v21.py saida.wav   (os tempos vêm do montar.py: mesmas âncoras da narração)"""
import sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas")); sys.path.insert(0, str(AQUI))
from orquestra import Orquestra, midi, SR  # noqa: E402
import montar as M  # noqa: E402  (só as âncoras: T0, a(), FIM_VOZ, TOTAL)

rng = np.random.default_rng(1518)
o = Orquestra(M.TOTAL)            # tudo menos a charamela
oc = Orquestra(M.TOTAL)           # charamela (oboé que depois fica anasalado)

# ------------------------------------------------------------------ o tema (colcheias)
A = [("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 3), ("E5", 2), ("D5", 1),
     ("C5", 2), ("A4", 1), ("C5", 2), ("D5", 1), ("E5", 3), ("A4", 3),
     ("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 2), ("G5", 1), ("A5", 2), ("G5", 1),
     ("F5", 2), ("E5", 1), ("D5", 2), ("C5", 1), ("D5", 6)]
B = [("A4", 1), ("A4", 1), ("G4", 1), ("A4", 2), ("C5", 1), ("A4", 1), ("A4", 1), ("G4", 1), ("F4", 3),
     ("G4", 1), ("G4", 1), ("F4", 1), ("G4", 2), ("A4", 1), ("E4", 3), ("D4", 3)]
BAIXO = {"D": "D3", "C": "C3", "F": "F3", "A": "A2", "E": "E3", "G": "G2"}      # harpa: nota grave por compasso


def comp(seq): return sum(k for _, k in seq)


def frase(seq, g, t0, u, vel, tr=0, pan=0.0, toque=False, leg=0.92, orq=None, des=0.0, hum=0.012):
    """toca a sequência (nota, colcheias) com colcheia de u segundos; devolve o fim"""
    orq = orq or o; t = t0
    for n, k in seq:
        nn = midi(n) + tr + des; tt = t + rng.normal(0, hum); v = vel * rng.uniform(0.85, 1.0) * (1.08 if k >= 2 else 1)
        if toque: orq.toque(g, nn, tt, v, pan=pan)
        else: orq.nota(g, nn, tt, max(0.08, k * u * leg), v, ataque=min(0.05, k * u * 0.3), solta=0.25, pan=pan)
        t += k * u
    return t


def harpa_baixo(seq, t0, u, vel, pan=-0.25):
    """harpa marcando o 1º tempo de cada compasso (6 colcheias) com a nota grave + quinta"""
    t, acum = t0, 0
    for n, k in seq:
        if acum % 6 == 0:
            b = BAIXO.get(n[0], "D3"); o.toque("harpa", b, t, vel, pan=pan); o.toque("harpa", midi(b) + 7, t + 0.04, vel * 0.6, pan=pan)
        acum += k; t += k * u


# ------------------------------------------------------------------ instrumentos sintetizados
def _f(n): return 440.0 * 2 ** ((midi(n) - 69) / 12)


def sanfona(t0, d, notas=("D3", "A3"), v=0.3, pan=0.0, zumbido=(), z=0.5):
    """sanfona de roda: serra com a 'roda' irregular, ruído de arco, trompette (zumbido) nos tempos de `zumbido`"""
    n = int(d * SR); t = np.arange(n) / SR
    roda = np.convolve(rng.standard_normal(n), np.ones(2205) / 2205, "same") * 0.8 * 47   # irregularidade lenta (~±1)
    sig = np.zeros(n, np.float32)
    for k, nota in enumerate(notas):
        f = _f(nota) * (1 + 0.0025 * np.sin(2 * np.pi * (0.37 + k * 0.11) * t) + 0.0015 * roda)
        ph = np.cumsum(f) / SR; sig += (2 * (ph % 1) - 1).astype(np.float32) * (0.8 if k else 1.0)
    arco = sosfilt(butter(2, [1500, 5000], "bp", fs=SR, output="sos"), rng.standard_normal(n)).astype(np.float32) * 0.05
    sig = sig + arco
    if len(zumbido):
        ph = np.cumsum(_f("D4") * (1 + 0.0015 * roda)) / SR
        rasp = np.clip(np.sin(2 * np.pi * ph) * 9, -1, 1) * (rng.standard_normal(n) * 0.3 + 1)
        rasp = sosfilt(butter(2, [600, 3200], "bp", fs=SR, output="sos"), rasp).astype(np.float32)
        env = np.zeros(n, np.float32); L = int(0.16 * SR); cur = (np.linspace(1, 0, L) ** 2.2).astype(np.float32)
        for tb in zumbido:
            i = int((tb - t0) * SR)
            if 0 <= i < n: env[i:i + L] = np.maximum(env[i:i + L], cur[: n - i])
        sig = sig + rasp * env * z * 3
    sig = sosfilt(butter(2, 4200, fs=SR, output="sos"), sig).astype(np.float32)
    a_ = min(int(2.5 * SR), n // 3); sig[:a_] *= np.linspace(0, 1, a_) ** 2; sig[-a_:] *= np.linspace(1, 0, a_) ** 2
    sig = sig / (np.sqrt(np.mean(sig ** 2)) + 1e-9) * 0.1
    o._por(np.stack([sig, np.roll(sig, 17)], 1), t0, v, pan, molhado=0.8)


def sino(t, nota="D3", v=0.3, pan=0.0):
    """sino de igreja: parciais inarmônicos (hum, prima, terça menor, quinta, oitava…)"""
    f0 = _f(nota); n = int(7.0 * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for r, am, dec in ((0.5, 0.5, 5.5), (1, 1, 4), (1.19, 0.6, 3.2), (1.5, 0.35, 2.8), (2, 0.45, 2.4),
                       (2.51, 0.25, 1.8), (2.66, 0.2, 1.6), (3.01, 0.15, 1.3), (4.17, 0.1, 0.9)):
        s += am * np.sin(2 * np.pi * f0 * r * tt + rng.uniform(0, 6)) * np.exp(-tt / dec)
    s[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    s = (s / np.abs(s).max() * 0.35).astype(np.float32)
    o._por(np.stack([s, np.roll(s, 31)], 1), t, v, pan, molhado=1.0)


def tabor(t, v, k=0, pan=0.1): o.golpe("caixa", t + rng.normal(0, 0.006), v, k=k, pan=pan, transp=-5)
def bumbo(t, v, pan=-0.05): o.golpe("bumbo", t + rng.normal(0, 0.006), v, k=int(rng.integers(0, 6)), pan=pan)


def saltarello(t0, t1, u, v_bumbo, v_tabor=0.0, fim_v=None):
    """6/8: DUM . tek DUM . tek — o tabor faz as 'tek'; volume pode subir até fim_v"""
    t = t0; zs = []
    while t < t1:
        p = (t - t0) / max(1e-6, t1 - t0); g = 1 + ((fim_v or 1) - 1) * p
        bumbo(t, v_bumbo * g); zs.append(t)
        if v_tabor: tabor(t + 2 * u, v_tabor * g * 0.7, k=1); tabor(t + 5 * u, v_tabor * g * 0.55, k=2)
        bumbo(t + 3 * u, v_bumbo * g * 0.75); zs.append(t + 3 * u)
        t += 6 * u
    return zs


def bordao(g, n, t0, d, v=0.4, pan=0.0):
    while d > 0.5:
        k = min(d, 20.0); o.cresc(g, n, t0, k + 2, v * 0.7, v, pan); t0 += k; d -= k


# ------------------------------------------------------------------ as âncoras
T0, a = M.T0, M.a
B1, B1b, B2, B3, B4, B5, B6, B7 = M.BLOCOS


def ate(b):
    """fim do bloco b (= começo do próximo)"""
    i = M.BLOCOS.index(b); return T0[M.BLOCOS[i + 1]] if i + 1 < len(M.BLOCOS) else M.FIM_VOZ + 1


# 1 · gancho: rabeca sozinha, lenta e longe; batida baixa
t0, t1 = 0.4, ate(B1)
sanfona(t0, t1 - t0 + 2, ("D3",), 0.12)
tt = a(B1, "Ela contratou músicos"); t = t0 + 2.0
while t < tt - 14:
    t = frase(A[:13], "vln", t, 0.42, 0.2, pan=0.3, leg=0.98) + 1.7
tb = t0 + 3
while tb < t1 - 2: bumbo(tb, 0.08); tb += 2.4
frase(A[13:], "vln", tt - 0.2, 0.3, 0.22, pan=0.3)
tp = a(B1, "Essa é a Praga da Dança", ant=0.05)
sino(tp, "D3", 0.35); bumbo(tp, 0.35); o.golpe("timp", tp, 0.2, transp=-12)

# 2 · cidade: bordão + flauta doce triste, sinos
t0, t1 = ate(B1) - 1.5, ate(B1b)
sanfona(t0, t1 - t0 + 1.5, ("D3", "A3"), 0.16)
bordao("cb", "D2", t0, t1 - t0, 0.28)
sino(t0 + 1.5, "A3", 0.16, pan=-0.4); sino(t0 + 9.5, "A3", 0.12, pan=-0.4)
t = t0 + 4
while t < t1 - comp(A) * 0.5:
    harpa_baixo(A, t, 0.5, 0.12)
    t = frase(A, "flauta", t, 0.5, 0.18, tr=-12, pan=-0.2, leg=0.97) + 5

# 3 · Troffea: bumbo no 6/8, rabeca gira a frase B
t0, t1 = ate(B1b) - 1.0, a(B2, "No fim da primeira semana")
u = 0.27
zs = saltarello(t0 + 1, t1, u, 0.10, fim_v=1.6)
sanfona(t0, t1 - t0 + 1, ("D3", "A3"), 0.15, zumbido=zs[::2], z=0.25)
t = t0 + 1 + 12 * u
while t < t1 - comp(B) * u:
    t = frase(B, "vln", t, u, 0.17, pan=0.25) + 6 * u

# 4 · contágio: cada volta ganha um instrumento
t0, t1 = t1, ate(B2)
zs = saltarello(t0, t1 + 1, u, 0.16, 0.12, fim_v=1.4)
sanfona(t0, t1 - t0 + 1.5, ("D3", "A3"), 0.18, zumbido=zs, z=0.45)
k = 0; t = t0
while t < t1 - comp(B) * u * 0.6:
    frase(B, "vln", t, u, 0.18, pan=0.25)
    if k >= 1: frase(B, "flauta", t, u, 0.14, pan=-0.3)
    if k >= 2: frase(B, "oboe", t, u, 0.15, tr=-12, pan=0.05, orq=oc)
    if k >= 3: harpa_baixo(B, t, u, 0.14)
    t += comp(B) * u; k += 1

# 5 · cura: a banda da cidade (alegre e errada), vai desafinando
t0, t1 = ate(B2) - 1.2, a(B3, "E aí vem a pergunta")
u = 0.22
zs = saltarello(t0 + 1, t1 + 2, u, 0.11, 0.1, fim_v=1.25)
sanfona(t0, t1 - t0 + 3, ("D3", "A3"), 0.12, zumbido=zs, z=0.55)
t, k = t0 + 1, 0
while t < t1 - 4:
    des = min(0.35, k * 0.07)                       # a banda vai ficando azeda
    frase(A + B, "oboe", t, u, 0.1, orq=oc, des=des)
    frase(A + B, "flauta", t, u, 0.065, tr=-5 if k % 2 else 0, pan=-0.35)   # às vezes em quarta paralela
    frase(A + B, "vln", t, u, 0.065, tr=-12, pan=0.35)
    harpa_baixo(A + B, t, u, 0.09)
    for j in range(0, comp(A + B), 3): o.toque("glock", "D7" if j % 6 else "A6", t + j * u, 0.05, pan=0.5)
    t += comp(A + B) * u; k += 1

# 6 · mortos: a banda longe e abafada, sino de defunto
t0, t1 = a(B3, "E aí vem a pergunta"), ate(B3)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.34); bordao("vc", "A2", t0 + 2, t1 - t0 - 1, 0.18, pan=0.2)
tb = t0 + 1
while tb < t1: sino(tb, "D3", 0.18, pan=-0.3); tb += 6.5
t = t0 + 3
while t < t1 - 6:
    t = frase(B, "flauta", t, 0.3, 0.06, pan=-0.5, leg=0.8) + 0.9
tm = a(B3, "a música continuava tocando", ant=0.9)
frase(A[:13], "vln", tm, 0.24, 0.1, pan=0.5, des=0.4)

# 7 · silêncio: SEM TAMBOR. só cordas; em Saverne, sinos e órgão baixo
t0, t1 = ate(B3) - 1.0, ate(B4)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.22)
ts = a(B4, "Os padres colocavam"); t = t0 + 2.5
while t < ts - 12:
    t = frase(A, "vln", t, 0.55, 0.15, pan=0.2, leg=1.0) + 3
for j, tt in enumerate(np.arange(t0 + 3, ts, 4.4)):
    o.toque("harpa", ["D3", "A3", "F3", "C4"][j % 4], tt, 0.12, pan=-0.3)
for j in range(4): sino(ts - 1 + j * 5.5, ["D4", "A3", "D4", "A3"][j], 0.14, pan=0.35)
for n in ("D3", "A3", "F4"): o.nota("orgao", n, ts + 1, max(2, t1 - ts - 2), 0.07, ataque=1.5, solta=2.5)

# 8 · explicação: bordão frio + harpa; na última frase UMA batida volta
t0, t1 = ate(B4) - 1.0, ate(B5)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.24); bordao("vla", "A3", t0 + 4, t1 - t0 - 6, 0.08, pan=0.3)
for j, tt in enumerate(np.arange(t0 + 2, t1 - 6, 3.3)):
    o.toque("harpa", ["D4", "E4", "F4", "A3", "C4", "D4"][j % 6], tt, 0.1, pan=-0.2)
tq = a(B5, "Se uma cidade inteira")
bumbo(tq + 4.5, 0.22); o.golpe("timp", tq + 4.5, 0.15, transp=-12)

# 9 · teoria: o ritual
t0, t1 = ate(B5) - 1.0, ate(B6)
ti = a(B6, "E agora vem a nossa teoria", ant=0.4); tr = a(B6, "No começo, era só ela"); tc = a(B6, "E aí a cidade fez o pior")
tsb = a(B6, "Só o que bate", ant=0.5); tu = a(B6, "E tem o último detalhe"); tf = a(B6, "E fechou", ant=0.1)
sino(ti, "D3", 0.3); bumbo(ti, 0.3)
bordao("cb", "D2", ti, tf - ti + 2, 0.3)
bpm = 72; tb, zs = ti + 1.6, []
while tb < tf - 0.2:                            # pulso do ritual: vai ficando mais forte e mais denso
    p = (tb - ti) / (tf - ti); v = 0.1 + 0.14 * p
    bumbo(tb, v); zs.append(tb)
    if tb > tr: o.golpe("timp", tb + 0.01, v * 0.45, transp=-12)
    if tb > tc: tabor(tb + 30 / bpm, v * 0.5, k=1)
    tb += 60 / bpm * (1 if p < 0.55 else 0.86)
sanfona(ti, tf - ti + 1, ("D3", "A3"), 0.16, zumbido=[z for z in zs if z > tr], z=0.6)
u = 60 / bpm / 2; t = tr
while t < tsb - comp(B) * u:                     # frase B em uníssono grave
    frase(B, "vln", t, u, 0.13, tr=-12, pan=0.25); frase(B, "oboe", t, u, 0.12, tr=-12, orq=oc)
    if t > tc: frase(B, "vc", t, u, 0.12, tr=-12, pan=-0.2)
    t += comp(B) * u
for j in range(4): sino(tu + 2 + j * 6.0, ["D3", "A2", "D3", "A2"][j], 0.18, pan=-0.3)
sino(tf, "D3", 0.4); sino(tf + 0.05, "A2", 0.25)
tO = a(B6, "O que Frau Troffea estava tentando")
o.cresc("vc_trem", "D#3", tO, 6, 0.05, 0.18, pan=-0.2); o.cresc("vla_trem", "A3", tO + 0.3, 6, 0.05, 0.14, pan=0.2)
sanfona(tf, t1 - tf + 2, ("D2", "A2"), 0.14)

# 10 · fecho: a rabeca uma última vez; três batidas
t0, tn = ate(B6) - 1.0, a(B7, "Não bata o pé", ant=0.1)
sanfona(t0, M.TOTAL - t0, ("D3", "A3"), 0.13)
bordao("cb", "D2", t0, M.TOTAL - t0 - 1, 0.22)
frase(A, "vln", t0 + 2.5, 0.62, 0.16, pan=0.2, leg=1.0)
for j in range(3): bumbo(tn + 1.4 + j * 1.25, 0.2 - j * 0.04)
frase(A[-4:], "flauta", M.FIM_VOZ + 2.0, 0.5, 0.12, pan=-0.2)


# ------------------------------------------------------------------ charamela: oboé → anasalado (saturação + formante)
def anasalar(x):
    y = np.tanh(x * 6) / 2.2
    y = sosfilt(butter(2, [700, 2600], "bp", fs=SR, output="sos"), y, axis=0) * 2.0 + y * 0.35
    return sosfilt(butter(2, 6000, fs=SR, output="sos"), y, axis=0).astype(np.float32)


o.buf += anasalar(oc.buf); o.seco += anasalar(oc.seco); del oc
o.salvar(sys.argv[1], rev=0.38, corte=M.TOTAL)


def nivelar(arq):
    """compressor lento (janela de 4 s): a banda da cura e o clímax do ritual não podem cobrir a voz;
    os trechos quietos sobem um pouco. Mantém ~metade da diferença original."""
    import soundfile as sf
    y, sr = sf.read(arq, dtype="float32"); m = y.mean(1); k = sr * 4
    c = np.cumsum(np.pad(m.astype(np.float64) ** 2, (k // 2, k - k // 2))); rms = np.sqrt(np.maximum((c[k:] - c[:-k]) / k, 1e-12))[: len(m)]
    alvo = np.median(rms[rms > 1e-4]); g = np.clip(alvo / rms, 0.3, 2.0) ** 0.6
    c = np.cumsum(np.pad(g.astype(np.float64), (sr, sr))); g = ((c[2 * sr:] - c[:-2 * sr]) / (2 * sr))[: len(m)]
    y = y * g[:, None].astype(np.float32); sf.write(arq, y / np.abs(y).max() * 0.89, sr)


nivelar(sys.argv[1])
print("trilha ok", sys.argv[1])
