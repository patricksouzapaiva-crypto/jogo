"""Trilha ORIGINAL do Vigia 21 (A Praga da Dança), v3 — 15/12. SÓ INSTRUMENTOS REAIS GRAVADOS.
Regra (QUALIDADE.md › Som): composição nossa, tocada por gravações de instrumentos de verdade; nada sintetizado.

TEMA — "A Dança de Troffea": um saltarello (6/8) em ré dórico, composto pra este episódio. Duas frases:
  A  (a dança)   ré-dó-ré-mi | fá—mi-ré | dó-lá-dó-ré | mi—lá   … e a resposta que sobe até o lá agudo
  B  (o ritual)  lá-lá-sol-lá-dó | lá-lá-sol-fá | … : quatro notas que giram sem sair do lugar

INSTRUMENTOS (todos gravações reais, licença CC0):
  VSCO-2 Community Edition (~/.cache/vsco): rabeca = violino solo; charamela = oboé; viola, violoncelo, contrabaixo
      (bordões), fagote, tímpano.
  VCSL — Versilian Community Sample Library (~/.cache/vcsl): flautas doces barrocas (soprano, contralto, tenor),
      saltério de arco, harpa folk, órgão renascentista 8', adufe/tambor de moldura, tambor de cordão (tabor),
      pandeiro, darbuka, címbalos de dedo. (VCSL nomeia as notas uma oitava abaixo do som real: +12.)
  Freesound, CC0 (baixados em /tmp/claude-0/v21/baixados/fs, cortados em /tmp/claude-0/v21/inst):
      sanfona de roda (hurdy-gurdy) de verdade — corda de bordão (328235, sdeepspeeds) e cantochão (329085, sdeepspeeds);
      gaita de foles medieval, bordão em lá (260864, luis_audp);
      sino de defunto (329324, aoristos); sino grande, badalada das 12 (481969, Astounded);
      sino distante de igreja (824588, TicAshfield).
Arco (acompanha o roteiro v4):
  1 gancho     a rabeca sozinha, lenta, longe; adufe abafado bem baixo; "Essa é a Praga" = sino grande
  2 cidade     sanfona (bordão ré + lá) + flauta doce tenor triste + harpa; sinos distantes
  3 Troffea    adufe no 6/8; a rabeca gira a frase B (obsessiva)
  4 contágio   cada volta da frase B ganha um instrumento (flauta doce, charamela, harpa, pandeiro)
  5 cura       a BANDA DA CIDADE com gaita de foles: saltarello completo, alegre e errado; vai desafinando
  6 mortos     sino de defunto; a flauta longe; a rabeca desafinada
  7 silêncio   SEM TAMBOR (a proibição de 1518): só cordas e harpa; em Saverne, sinos e órgão renascentista
  8 explicação bordões frios + saltério + harpa; na última frase, UMA batida volta
  9 teoria     o ritual: adufe constante que vai ficando denso, frase B grave (viola + fagote + cello),
               sanfona; "e fechou" = sino grande
  10 fecho     a rabeca toca a frase A uma última vez; "não bata o pé" → três batidas
Nada de susto (volumes subindo devagar). Nunca silêncio digital.
Uso: python3 trilha_v21.py saida.wav   (os tempos vêm do montar.py: mesmas âncoras da narração)"""
import glob
import re
import sys
from pathlib import Path
import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas")); sys.path.insert(0, str(AQUI))
from orquestra import Orquestra, midi, SR, carregar, reamostrar  # noqa: E402
import montar as M  # noqa: E402  (só as âncoras: T0, a(), FIM_VOZ, TOTAL)

rng = np.random.default_rng(1518)
VC = Path.home() / ".cache" / "vcsl"
BAIX = Path("/tmp/claude-0/v21/baixados/fs")
INST = Path("/tmp/claude-0/v21/inst")

# ------------------------------------------------------------------ os cortes das gravações do Freesound
CORTES = {   # nome → (arquivo, início, fim, semitons) — tempos medidos (golpe de cada sino, trecho estável da corda)
    "bordao_D3": ("328235", 2.0, 10.5, 3.05),     # corda de bordão em si2 (−0,05) → ré3
    "bordao_A2": ("328235", 2.0, 10.5, -1.95),    # → lá2
    "cantino_A3": ("329085", 0.7, 3.7, -2.4),     # cantochão em si3 (+0,4) → lá3
    "gaita_A2": ("260864", 1.0, 59.0, 0.0),       # gaita de foles, bordão lá2 afinado
    "sino_def1": ("329324", 7.62 - 0.02, 14.6, 0.0),
    "sino_def2": ("329324", 14.74 - 0.02, 21.7, 0.0),
    "sino_def3": ("329324", 21.8 - 0.02, 28.8, 0.0),
    "sino_grande": ("481969", 67.2 - 0.02, 95.0, 0.0),
    "sinos_longe": ("824588", 0.0, 29.1, 0.0),
}


def preparar():
    INST.mkdir(parents=True, exist_ok=True)
    for nome, (arq, i, f, st) in CORTES.items():
        dst = INST / f"{nome}.wav"
        if dst.exists(): continue
        x, sr = sf.read(BAIX / f"{arq}.wav", dtype="float32", always_2d=True)
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        x = x[int(i * sr):int(f * sr)]
        if sr != SR: x = reamostrar(x, SR / sr)
        if st: x = reamostrar(x, 2 ** (-st / 12))
        a = int(0.004 * SR); x[:a] *= np.linspace(0, 1, a)[:, None]
        r = int(0.8 * SR); x[-r:] *= np.linspace(1, 0, r)[:, None] ** 2
        sf.write(dst, x, SR)


preparar()
o = Orquestra(M.TOTAL)


def vcsl(g, pad, din=None):
    for f in glob.glob(str(VC / pad)):
        m = re.search(r"_([A-G]#?\d)_", Path(f).name)
        if m: o.tab.setdefault(g, []).append((midi(m.group(1)) + 12, din(f) if din else "p", f))


R = "Aerophones/Edge-blown Aerophones/"
vcsl("fl_sop", R + "Baroque Soprano Recorder/Sustain/*rr1*.wav")
vcsl("fl_alt", R + "Baroque Alto Recorder/Sustain/*rr1*.wav")
vcsl("fl_ten", R + "Baroque Tenor Recorder/Sustain/*rr1*.wav")
vcsl("orgao_r", R + "Renaissance Organ/8'/*rr1*.wav")
vcsl("salterio", "Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow/*.wav")
vcsl("harpa_f", "Chordophones/Composite Chordophones/Folk Harp/*.wav", din=lambda f: "m" if "_v3_" in f else "p")
P = VC / "Membranophones/Struck Membranophones"; I = VC / "Idiophones/Struck Idiophones"
o.perc.update({
    "adufe": sorted(glob.glob(str(P / "Frame Drum/HDrumL_Hit_v*.wav"))),
    "adufe_abaf": sorted(glob.glob(str(P / "Frame Drum/HDrumL_HitMuted_*.wav"))),
    "adufe_p": sorted(glob.glob(str(P / "Frame Drum/HDrumS_Hit_v*.wav"))),
    "tabor": sorted(glob.glob(str(P / "Snare Drum, Rope Tension/Low/RopeSnare_low_sn_*.wav"))),
    "darbuka": sorted(glob.glob(str(P / "Darbuka/Darbuka_*_hit_*.wav"))),
    "pandeiro": sorted(glob.glob(str(I / "Tambourine 1/Tamb1_Hit_*.wav"))),
    "cimbalos": [str(I / "Finger Cymbals/Fing_Cymb.wav")],
})
for k, v in o.perc.items(): assert v, f"faltam as amostras de {k}"
for g in ("fl_sop", "fl_alt", "fl_ten", "orgao_r", "salterio", "harpa_f"): assert g in o.tab, f"faltam as amostras de {g}"

# ------------------------------------------------------------------ o tema (colcheias)
A = [("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 3), ("E5", 2), ("D5", 1),
     ("C5", 2), ("A4", 1), ("C5", 2), ("D5", 1), ("E5", 3), ("A4", 3),
     ("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 2), ("G5", 1), ("A5", 2), ("G5", 1),
     ("F5", 2), ("E5", 1), ("D5", 2), ("C5", 1), ("D5", 6)]
B = [("A4", 1), ("A4", 1), ("G4", 1), ("A4", 2), ("C5", 1), ("A4", 1), ("A4", 1), ("G4", 1), ("F4", 3),
     ("G4", 1), ("G4", 1), ("F4", 1), ("G4", 2), ("A4", 1), ("E4", 3), ("D4", 3)]
BAIXO = {"D": "D3", "C": "C3", "F": "F3", "A": "A2", "E": "E3", "G": "G2"}      # harpa: nota grave por compasso


def comp(seq): return sum(k for _, k in seq)


def frase(seq, g, t0, u, vel, tr=0, pan=0.0, toque=False, leg=0.92, des=0.0, hum=0.012):
    """toca a sequência (nota, colcheias) com colcheia de u segundos; devolve o fim"""
    t = t0
    for n, k in seq:
        nn = midi(n) + tr + des; tt = t + rng.normal(0, hum); v = vel * rng.uniform(0.85, 1.0) * (1.08 if k >= 2 else 1)
        if toque: o.toque(g, nn, tt, v, pan=pan)
        else: o.nota(g, nn, tt, max(0.08, k * u * leg), v, ataque=min(0.05, k * u * 0.3), solta=0.25, pan=pan)
        t += k * u
    return t


def harpa_baixo(seq, t0, u, vel, pan=-0.25):
    """harpa folk marcando o 1º tempo de cada compasso (6 colcheias) com a nota grave + quinta"""
    t, acum = t0, 0
    for n, k in seq:
        if acum % 6 == 0:
            b = BAIXO.get(n[0], "D3"); o.toque("harpa_f", b, t, vel, pan=pan); o.toque("harpa_f", midi(b) + 7, t + 0.04, vel * 0.6, pan=pan)
        acum += k; t += k * u


# ------------------------------------------------------------------ gravações do Freesound (sanfona, gaita, sinos)
def _laco(nome, d, xf=1.2):
    """bordão contínuo: emenda o trecho estável da gravação com cruzamentos de potência igual, cada volta
    começando num ponto diferente (a roda nunca gira igual)"""
    x = carregar(str(INST / f"{nome}.wav")); n = int(d * SR); y = np.zeros((n, 2), np.float32); F = int(xf * SR)
    ent = np.sin(np.linspace(0, np.pi / 2, F, dtype=np.float32))[:, None]; sai = ent[::-1]
    pos = 0
    while pos < n:
        off = int(rng.uniform(0, 0.3) * max(1, len(x) - 3 * F)) if pos else 0
        s = x[off:].copy(); k = min(len(s), n - pos); s = s[:k]
        if pos: s[:min(F, k)] *= ent[:min(F, k)]
        if pos + k < n: s[-F:] *= sai
        y[pos:pos + k] += s
        if pos + k >= n: break
        pos += k - F
    return y


def sanfona(t0, d, notas=("D3", "A3"), v=0.3, pan=0.0):
    """sanfona de roda de verdade: corda de bordão (ré3 ou lá2) e cantochão (lá3), em laço"""
    peso = {"D3": ("bordao_D3", 1.0), "A2": ("bordao_A2", 0.9), "A3": ("cantino_A3", 0.55)}
    for nota in notas:
        nome, w = peso[nota]; y = _laco(nome, d)
        a_ = min(int(2.5 * SR), len(y) // 3); y[:a_] *= (np.linspace(0, 1, a_) ** 2)[:, None]; y[-a_:] *= (np.linspace(1, 0, a_) ** 2)[:, None]
        o._por(y, t0, v * w, pan + (0.15 if nota == "A3" else 0), molhado=0.7)


def gaita(t0, d, v=0.2, pan=-0.15):
    y = _laco("gaita_A2", d, xf=2.0)
    a_ = min(int(3 * SR), len(y) // 3); y[:a_] *= (np.linspace(0, 1, a_) ** 2)[:, None]; y[-a_:] *= (np.linspace(1, 0, a_) ** 2)[:, None]
    o._por(y, t0, v, pan, molhado=0.75)


_k_def = [0]


def sino(t, qual="defunto", v=0.3, pan=0.0, st=0):
    """sino de igreja gravado: defunto (3 badaladas diferentes, alternadas), grande (12 badaladas), longe"""
    if qual == "defunto": nome = f"sino_def{_k_def[0] % 3 + 1}"; _k_def[0] += 1
    else: nome = {"grande": "sino_grande", "longe": "sinos_longe"}[qual]
    x = carregar(str(INST / f"{nome}.wav"))
    if st: x = reamostrar(x, 2 ** (-st / 12))
    o._por(x, t, v, pan, molhado=1.0)


def adufe(t, v, pan=-0.05, abaf=False): o.golpe("adufe_abaf" if abaf else "adufe", t + rng.normal(0, 0.006), v, k=int(rng.integers(0, 8)), pan=pan)
def tabor(t, v, pan=0.12): o.golpe("tabor", t + rng.normal(0, 0.006), v, k=int(rng.integers(0, 6)), pan=pan)
def pandeiro(t, v, pan=0.35): o.golpe("pandeiro", t + rng.normal(0, 0.008), v, k=int(rng.integers(0, 2)), pan=pan)


def saltarello(t0, t1, u, v_adufe, v_tabor=0.0, v_pand=0.0, fim_v=None):
    """6/8: DUM . tek DUM . tek — adufe nos tempos fortes, tabor nos 'tek', pandeiro no contratempo"""
    t = t0
    while t < t1:
        p = (t - t0) / max(1e-6, t1 - t0); g = 1 + ((fim_v or 1) - 1) * p
        adufe(t, v_adufe * g); adufe(t + 3 * u, v_adufe * g * 0.75)
        if v_tabor: tabor(t + 2 * u, v_tabor * g * 0.7); tabor(t + 5 * u, v_tabor * g * 0.55)
        if v_pand: pandeiro(t + u, v_pand * g * 0.6); pandeiro(t + 4 * u, v_pand * g * 0.5)
        t += 6 * u


def bordao(g, n, t0, d, v=0.4, pan=0.0):
    while d > 0.5:
        k = min(d, 20.0); o.cresc(g, n, t0, k + 2, v * 0.7, v, pan); t0 += k; d -= k


# ------------------------------------------------------------------ as âncoras
T0, a = M.T0, M.a
B1, B1b, B2, B3, B4, B5, B6, B7 = M.BLOCOS


def ate(b):
    """fim do bloco b (= começo do próximo)"""
    i = M.BLOCOS.index(b); return T0[M.BLOCOS[i + 1]] if i + 1 < len(M.BLOCOS) else M.FIM_VOZ + 1


# 1 · gancho: rabeca sozinha, lenta e longe; adufe abafado bem baixo
t0, t1 = 0.4, ate(B1)
sanfona(t0, t1 - t0 + 2, ("D3",), 0.14)
tt = a(B1, "Ela contratou músicos"); t = t0 + 2.0
while t < tt - 14:
    t = frase(A[:13], "vln", t, 0.42, 0.2, pan=0.3, leg=0.98) + 1.7
tb = t0 + 3
while tb < t1 - 2: adufe(tb, 0.1, abaf=True); tb += 2.4
frase(A[13:], "vln", tt - 0.2, 0.3, 0.22, pan=0.3)
tp = a(B1, "Essa é a Praga da Dança", ant=0.05)
sino(tp, "grande", 0.4); adufe(tp, 0.35); o.golpe("timp", tp, 0.2, transp=-12)

# 2 · cidade: sanfona + flauta doce tenor triste + harpa; sinos distantes
t0, t1 = ate(B1) - 1.5, ate(B1b)
sanfona(t0, t1 - t0 + 1.5, ("D3", "A3"), 0.18)
bordao("cb", "D2", t0, t1 - t0, 0.26)
sino(t0 + 0.5, "longe", 0.16, pan=-0.45)
t = t0 + 4
while t < t1 - comp(A) * 0.5:
    harpa_baixo(A, t, 0.5, 0.14)
    t = frase(A, "fl_ten", t, 0.5, 0.2, tr=-12, pan=-0.2, leg=0.97) + 5

# 3 · Troffea: adufe no 6/8, rabeca gira a frase B
t0, t1 = ate(B1b) - 1.0, a(B2, "No fim da primeira semana")
u = 0.27
saltarello(t0 + 1, t1, u, 0.11, fim_v=1.6)
sanfona(t0, t1 - t0 + 1, ("D3", "A3"), 0.17)
t = t0 + 1 + 12 * u
while t < t1 - comp(B) * u:
    t = frase(B, "vln", t, u, 0.17, pan=0.25) + 6 * u

# 4 · contágio: cada volta ganha um instrumento
t0, t1 = t1, ate(B2)
saltarello(t0, t1 + 1, u, 0.16, 0.12, 0.0, fim_v=1.4)
sanfona(t0, t1 - t0 + 1.5, ("D3", "A3"), 0.2)
k = 0; t = t0
while t < t1 - comp(B) * u * 0.6:
    frase(B, "vln", t, u, 0.18, pan=0.25)
    if k >= 1: frase(B, "fl_ten", t, u, 0.16, pan=-0.3)
    if k >= 2: frase(B, "oboe", t, u, 0.12, pan=0.05)
    if k >= 3: harpa_baixo(B, t, u, 0.15)
    if k >= 4:
        for j in range(0, comp(B), 6): pandeiro(t + j * u + u, 0.08); pandeiro(t + j * u + 4 * u, 0.06)
    t += comp(B) * u; k += 1

# 5 · cura: a banda da cidade (alegre e errada) com gaita de foles; vai desafinando
t0, t1 = ate(B2) - 1.2, a(B3, "E aí vem a pergunta")
u = 0.22
saltarello(t0 + 1, t1 + 2, u, 0.11, 0.1, 0.09, fim_v=1.25)
sanfona(t0, t1 - t0 + 3, ("D3",), 0.12)
gaita(t0, t1 - t0 + 3, 0.14)
t, k = t0 + 1, 0
while t < t1 - 4:
    des = min(0.35, k * 0.07)                       # a banda vai ficando azeda
    frase(A + B, "oboe", t, u, 0.09, des=des)
    frase(A + B, "fl_ten" if k % 2 else "fl_alt", t, u, 0.08, tr=-5 if k % 2 else 0, pan=-0.35)   # às vezes em quarta paralela
    frase(A + B, "vln", t, u, 0.07, tr=-12, pan=0.35)
    harpa_baixo(A + B, t, u, 0.1)
    for j in range(0, comp(A + B), 6): o.golpe("cimbalos", t + j * u, 0.05, pan=0.5)
    t += comp(A + B) * u; k += 1

# 6 · mortos: sino de defunto, a flauta longe, a rabeca desafinada
t0, t1 = a(B3, "E aí vem a pergunta"), ate(B3)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.32); bordao("vc", "A2", t0 + 2, t1 - t0 - 1, 0.16, pan=0.2)
tb = t0 + 1
while tb < t1: sino(tb, "defunto", 0.2, pan=-0.3, st=-5); tb += 6.5
t = t0 + 3
while t < t1 - 6:
    t = frase(B, "fl_ten", t, 0.3, 0.07, pan=-0.5, leg=0.8) + 0.9
tm = a(B3, "a música continuava tocando", ant=0.9)
frase(A[:13], "vln", tm, 0.24, 0.1, pan=0.5, des=0.4)

# 7 · silêncio: SEM TAMBOR. só cordas e harpa; em Saverne, sinos e órgão renascentista
t0, t1 = ate(B3) - 1.0, ate(B4)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.22)
ts = a(B4, "Os padres colocavam"); t = t0 + 2.5
while t < ts - 12:
    t = frase(A, "vln", t, 0.55, 0.15, pan=0.2, leg=1.0) + 3
for j, tt in enumerate(np.arange(t0 + 3, ts, 4.4)):
    o.toque("harpa_f", ["D3", "A3", "F3", "C4"][j % 4], tt, 0.13, pan=-0.3)
sino(ts - 1, "longe", 0.15, pan=0.35); sino(ts + 4, "defunto", 0.12, pan=0.4, st=-3)
for n in ("D3", "A3", "F4"): o.nota("orgao_r", n, ts + 1, max(2, t1 - ts - 2), 0.08, ataque=1.5, solta=2.5)

# 8 · explicação: bordões frios + saltério + harpa; na última frase UMA batida volta
t0, t1 = ate(B4) - 1.0, ate(B5)
bordao("cb", "D2", t0, t1 - t0 + 1, 0.24); bordao("vla", "A3", t0 + 4, t1 - t0 - 6, 0.08, pan=0.3)
for j, tt in enumerate(np.arange(t0 + 2, t1 - 6, 3.3)):
    o.toque("harpa_f", ["D4", "E4", "F4", "A3", "C4", "D4"][j % 6], tt, 0.11, pan=-0.2)
for j, tt in enumerate(np.arange(t0 + 5, t1 - 8, 9.0)):
    o.nota("salterio", ["A5", "F5", "D5"][j % 3], tt, 6.0, 0.06, ataque=1.2, solta=2.0, pan=0.35)
tq = a(B5, "Se uma cidade inteira")
adufe(tq + 4.5, 0.24); o.golpe("timp", tq + 4.5, 0.15, transp=-12)

# 9 · teoria: o ritual
t0, t1 = ate(B5) - 1.0, ate(B6)
ti = a(B6, "E agora vem a nossa teoria", ant=0.4); tr = a(B6, "No começo, era só ela"); tc = a(B6, "E aí a cidade fez o pior")
tsb = a(B6, "Só o que bate", ant=0.5); tu = a(B6, "E tem o último detalhe"); tf = a(B6, "E fechou", ant=0.1)
sino(ti, "grande", 0.3, st=-2); adufe(ti, 0.3)
bordao("cb", "D2", ti, tf - ti + 2, 0.3)
bpm = 72; tb = ti + 1.6
while tb < tf - 0.2:                            # pulso do ritual: vai ficando mais forte e mais denso
    p = (tb - ti) / (tf - ti); v = 0.11 + 0.15 * p
    adufe(tb, v)
    if tb > tr: o.golpe("timp", tb + 0.01, v * 0.45, transp=-12)
    if tb > tc: tabor(tb + 30 / bpm, v * 0.5); o.golpe("darbuka", tb + 45 / bpm, v * 0.3, k=int(rng.integers(0, 20)), pan=-0.3)
    tb += 60 / bpm * (1 if p < 0.55 else 0.86)
sanfona(ti, tf - ti + 1, ("D3", "A3"), 0.18)
u = 60 / bpm / 2; t = tr
while t < tsb - comp(B) * u:                     # frase B em uníssono grave
    frase(B, "vla", t, u, 0.12, tr=-12, pan=0.25); frase(B, "fagote", t, u, 0.11, tr=-12, pan=-0.1)
    if t > tc: frase(B, "vc", t, u, 0.11, tr=-24, pan=-0.2)
    t += comp(B) * u
for j in range(4): sino(tu + 2 + j * 6.0, "defunto", 0.18, pan=-0.3, st=-7)
sino(tf, "grande", 0.45); sino(tf + 0.05, "defunto", 0.2, st=-7)
tO = a(B6, "O que Frau Troffea estava tentando")
o.cresc("vc_trem", "D#3", tO, 6, 0.05, 0.18, pan=-0.2); o.cresc("vla_trem", "A3", tO + 0.3, 6, 0.05, 0.14, pan=0.2)
sanfona(tf, t1 - tf + 2, ("A2",), 0.15)

# 10 · fecho: a rabeca uma última vez; três batidas
t0, tn = ate(B6) - 1.0, a(B7, "Não bata o pé", ant=0.1)
sanfona(t0, M.TOTAL - t0, ("D3", "A3"), 0.15)
bordao("cb", "D2", t0, M.TOTAL - t0 - 1, 0.22)
frase(A, "vln", t0 + 2.5, 0.62, 0.16, pan=0.2, leg=1.0)
for j in range(3): adufe(tn + 1.4 + j * 1.25, 0.22 - j * 0.04)
frase(A[-4:], "fl_ten", M.FIM_VOZ + 2.0, 0.5, 0.14, tr=-12, pan=-0.2)

o.salvar(sys.argv[1], rev=0.36, corte=M.TOTAL)


def nivelar(arq):
    """compressor lento (janela de 4 s): a banda da cura e o clímax do ritual não podem cobrir a voz;
    os trechos quietos sobem um pouco. Mantém ~metade da diferença original."""
    y, sr = sf.read(arq, dtype="float32"); m = y.mean(1); k = sr * 4
    c = np.cumsum(np.pad(m.astype(np.float64) ** 2, (k // 2, k - k // 2))); rms = np.sqrt(np.maximum((c[k:] - c[:-k]) / k, 1e-12))[: len(m)]
    alvo = np.median(rms[rms > 1e-4]); g = np.clip(alvo / rms, 0.3, 2.0) ** 0.6
    c = np.cumsum(np.pad(g.astype(np.float64), (sr, sr))); g = ((c[2 * sr:] - c[:-2 * sr]) / (2 * sr))[: len(m)]
    y = y * g[:, None].astype(np.float32); sf.write(arq, y / np.abs(y).max() * 0.89, sr)


nivelar(sys.argv[1])
print("trilha ok", sys.argv[1])
