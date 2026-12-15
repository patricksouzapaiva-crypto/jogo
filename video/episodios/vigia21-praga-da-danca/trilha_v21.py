"""Trilha ORIGINAL do Vigia 21 (A Praga da Dança), v4 — 15/12. SÓ INSTRUMENTOS REAIS GRAVADOS.
v4 (pedido: "fica só um som grave sem parar e não tem composição"): sem bordões contínuos; melodia na frente,
harmonia que muda a cada compasso (harpa em arpejo, baixo que anda, acordes das cordas), contracanto em terças
e um 3º tema, o Lamento (baixo descendo ré-dó-sib-lá) para as mortes e o silêncio.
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
CORO (v5, pedido "um coro atrás dando grandeza, mas sinistro; bardo medieval mais pesado, orquestra profana"):
  gravação real de uma multidão cantando vogais longas (GameSoundCon 2024, CC0), afinada nota a nota com os
  formantes preservados; segue a harmonia. Tuba e trombone (VSCO) dão o peso por baixo no clímax.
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


CORO = {   # coro de verdade: multidão média cantando vogais longas (GameSoundCon 2024, Shane Vincent / ShangusBurger, CC0)
    "ah": ("763910", 1.6, 6.8, 53.15, range(41, 63)),     # "ä" em fá3
    "uh": ("763914", 1.6, 6.6, 53.15, range(41, 63)),     # "uh" em fá3
    "oo": ("763894", 1.9, 7.8, 65.25, range(55, 74)),     # "uu" em fá4 (vozes agudas)
}
COROD = Path("/tmp/claude-0/v21/baixados/coro")


def preparar_coro():
    """afina o coro gravado em cada nota (rubberband, com os formantes preservados: a voz continua humana)"""
    import subprocess
    for vg, (arq, i, f, base, notas) in CORO.items():
        for n in notas:
            dst = INST / f"coro_{vg}_{n}.wav"
            if dst.exists(): continue
            r = 2 ** ((n - base) / 12)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(i), "-t", str(f - i), "-i", str(COROD / f"{arq}.wav"),
                            "-af", f"rubberband=pitch={r:.6f}:formant=preserved:pitchq=quality,"
                                   "afade=t=in:d=0.25,afade=t=out:st=%.2f:d=0.6" % (f - i - 0.6), "-ar", str(SR), str(dst)], check=True)


preparar()
preparar_coro()
o = Orquestra(M.TOTAL)
for vg in CORO:
    for f in glob.glob(str(INST / f"coro_{vg}_*.wav")):
        o.tab.setdefault("coro_" + vg, []).append((int(re.search(r"_(\d+)\.wav$", f).group(1)), "p", f))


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

# ------------------------------------------------------------------ a composição (colcheias; compasso 6/8 = 6 colcheias)
A = [("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 3), ("E5", 2), ("D5", 1),
     ("C5", 2), ("A4", 1), ("C5", 2), ("D5", 1), ("E5", 3), ("A4", 3),
     ("D5", 2), ("C5", 1), ("D5", 2), ("E5", 1), ("F5", 2), ("G5", 1), ("A5", 2), ("G5", 1),
     ("F5", 2), ("E5", 1), ("D5", 2), ("C5", 1), ("D5", 6)]
HA = ["Dm", "Dm", "Am", "A", "Dm", "F", "C", "Dm"]                 # harmonia do tema A, um acorde por compasso
B = [("A4", 1), ("A4", 1), ("G4", 1), ("A4", 2), ("C5", 1), ("A4", 1), ("A4", 1), ("G4", 1), ("F4", 3),
     ("G4", 1), ("G4", 1), ("F4", 1), ("G4", 2), ("A4", 1), ("E4", 3), ("D4", 3)]
HB = ["Dm", "Dm", "C", "A"]
# C — "Lamento de Estrasburgo": o baixo desce ré-dó-sib-lá (o lamento), a melodia cai junto
C = [("A4", 3), ("G4", 2), ("F4", 1), ("E4", 3), ("D4", 3), ("F4", 2), ("E4", 1), ("D4", 2), ("C#4", 1), ("D4", 6),
     ("D5", 3), ("C5", 2), ("Bb4", 1), ("A4", 3), ("G4", 3), ("F4", 2), ("E4", 1), ("D4", 2), ("C#4", 1), ("D4", 6)]
HC = ["Dm", "C", "A", "Dm", "Bb", "Gm", "A", "Dm"]
AC = {"Dm": ("D", "F", "A"), "C": ("C", "E", "G"), "Am": ("A", "C", "E"), "A": ("A", "C#", "E"),
      "F": ("F", "A", "C"), "Bb": ("Bb", "D", "F"), "Gm": ("G", "Bb", "D")}
ESC = [2, 4, 5, 7, 9, 10, 0]                                         # ré menor (com sib)


def comp(seq): return sum(k for _, k in seq)


def terca(seq, abaixo=True):
    """contracanto: a mesma melodia uma terça diatônica abaixo (ou acima) em ré menor"""
    out = []
    for n, k in seq:
        m = midi(n); pc = m % 12
        if pc not in ESC: pc, m = (pc - 1) % 12, m - 1                 # dó# conta como dó
        i = ESC.index(pc); j = i + (-2 if abaixo else 2); oit = (j // 7); j %= 7
        alvo = ESC[j] + 12 * (m // 12 + oit)
        if abaixo and alvo >= m: alvo -= 12
        if not abaixo and alvo <= m: alvo += 12
        out.append((alvo, k))
    return out


def frase(seq, g, t0, u, vel, tr=0, pan=0.0, toque=False, leg=0.92, des=0.0, hum=0.012):
    """toca a sequência (nota, colcheias) com colcheia de u segundos; devolve o fim"""
    t = t0
    for n, k in seq:
        nn = midi(n) + tr + des; tt = t + rng.normal(0, hum); v = vel * rng.uniform(0.85, 1.0) * (1.08 if k >= 2 else 1)
        if toque: o.toque(g, nn, tt, v, pan=pan)
        else: o.nota(g, nn, tt, max(0.08, k * u * leg), v, ataque=min(0.05, k * u * 0.3), solta=0.25, pan=pan)
        t += k * u
    return t


def nota_ac(nome, oit): return midi(nome + str(oit))


def harpa(prog, t0, u, vel, pan=-0.25, padrao="arpejo"):
    """harpa folk segue a harmonia: baixo no 1º tempo e arpejo do acorde subindo pelo compasso"""
    for b, ac in enumerate(prog):
        t = t0 + b * 6 * u; r, te, q = AC[ac]
        o.toque("harpa_f", nota_ac(r, 2) + (12 if r in ("C", "D", "Bb") else 12), t, vel, pan=pan)
        if padrao == "arpejo":
            for j, (n, oi) in enumerate(((q, 3), (r, 4), (te, 4), (q, 4))):
                o.toque("harpa_f", nota_ac(n, oi), t + (j + 2) * u, vel * 0.55, pan=pan + 0.1)
        else:   # acorde no 1 e no 4 (dança)
            for n, oi in ((te, 3), (q, 3)): o.toque("harpa_f", nota_ac(n, oi), t + 0.02, vel * 0.5, pan=pan + 0.1)
            for n, oi in ((r, 3), (te, 3), (q, 3)): o.toque("harpa_f", nota_ac(n, oi), t + 3 * u, vel * 0.42, pan=pan + 0.1)


def baixo(prog, t0, u, vel, g="vc_pizz", pan=-0.1):
    """baixo que anda: fundamental no 1, quinta no 4"""
    for b, ac in enumerate(prog):
        t = t0 + b * 6 * u; r, _, q = AC[ac]
        o.toque(g, nota_ac(r, 2), t, vel, pan=pan); o.toque(g, nota_ac(q, 2) if q not in ("A", "Bb") else nota_ac(q, 1) + 12, t + 3 * u, vel * 0.75, pan=pan)


def cordas(prog, t0, u, vel, oit=3, pan=0.0):
    """acordes sustentados das cordas, um por compasso (mudando junto com a harmonia; nunca um pedal parado)"""
    for b, ac in enumerate(prog):
        t = t0 + b * 6 * u; r, te, q = AC[ac]; d = 6 * u
        o.nota("vc", nota_ac(r, oit - 1), t, d * 1.02, vel, ataque=0.35, solta=0.5, pan=pan - 0.25)
        o.nota("vla", nota_ac(q, oit), t, d * 1.02, vel * 0.8, ataque=0.35, solta=0.5, pan=pan + 0.05)
        o.nota("vlns", nota_ac(te, oit + 1), t, d * 1.02, vel * 0.7, ataque=0.35, solta=0.5, pan=pan + 0.3)


def coro(prog, t0, d_comp, vel, vg="uh", pan=0.0, ataque=0.8):
    """CORO (gravação real afinada): um acorde por compasso, ligado. uh/ah = vozes graves (fundamental + quinta
    + terça), oo = vozes agudas (terça + quinta no alto). É o que dá grandeza e o ar de igreja sinistra."""
    for b, ac in enumerate(prog):
        r, te, q = AC[ac]; t = t0 + b * d_comp; d = d_comp * 1.06
        if vg == "oo":
            vozes = [nota_ac(te, 4), nota_ac(q, 4)]
            vozes = [n - 12 if n > 72 else n for n in vozes]
        else:
            rr = nota_ac(r, 3); rr = rr - 12 if rr > 55 else rr
            vozes = [rr, rr + 7, nota_ac(te, 3) if nota_ac(te, 3) > rr + 7 else nota_ac(te, 4)]
            vozes = [n - 12 if n > 62 else n for n in vozes]
        for j, n in enumerate(vozes):
            o.nota("coro_" + vg, n, t + 0.03 * j, d, vel * (1.0 if j == 0 else 0.8), ataque=ataque, solta=1.0,
                   pan=pan + (-0.35, 0.35, 0.0)[j % 3])


def metais(prog, t0, d_comp, vel):
    """a orquestra profana: tuba na fundamental, trombone na quinta — peso por baixo do coro"""
    for b, ac in enumerate(prog):
        r, _, q = AC[ac]; t = t0 + b * d_comp; d = d_comp * 1.04
        o.nota("tuba", nota_ac(r, 2) if r not in ("A", "Bb") else nota_ac(r, 1), t, d, vel, ataque=0.5, solta=0.8, pan=-0.15)
        o.nota("trombone", nota_ac(q, 3) if q not in ("A", "Bb") else nota_ac(q, 2), t, d, vel * 0.7, ataque=0.5, solta=0.8, pan=0.15)


def orgao(prog, t0, d_comp, vel):
    for b, ac in enumerate(prog):
        r, te, q = AC[ac]; t = t0 + b * d_comp
        for n in (nota_ac(r, 3), nota_ac(q, 3), nota_ac(te, 4)): o.nota("orgao_r", n, t, d_comp * 1.02, vel, ataque=0.4, solta=1.2)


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


def sino(t, qual="defunto", v=0.3, pan=0.0, st=0, dur=None):
    """sino de igreja gravado: defunto (3 badaladas diferentes, alternadas), grande (12 badaladas), longe.
    15/12: o sino não pode ficar ressoando nem bater sem parar (incomoda) — corta em dur s com fade de 1,5 s"""
    if qual == "defunto": nome = f"sino_def{_k_def[0] % 3 + 1}"; _k_def[0] += 1
    else: nome = {"grande": "sino_grande", "longe": "sinos_longe"}[qual]
    x = carregar(str(INST / f"{nome}.wav"))
    if st: x = reamostrar(x, 2 ** (-st / 12))
    dur = dur or {"grande": 4.5, "longe": 4.0}.get(qual, 5.0)
    x = x[: int(dur * SR)].copy(); f = min(len(x), int(1.5 * SR)); x[-f:] *= (np.linspace(1, 0, f) ** 2)[:, None]
    o._por(x, t, v, pan, molhado=1.0)


def adufe(t, v, pan=-0.05, abaf=False): o.golpe("adufe_abaf" if abaf else "adufe", t + rng.normal(0, 0.006), v, k=int(rng.integers(0, 8)), pan=pan)
def tabor(t, v, pan=0.12): o.golpe("tabor", t + rng.normal(0, 0.006), v, k=int(rng.integers(0, 6)), pan=pan)
def pandeiro(t, v, pan=0.35): o.golpe("pandeiro", t + rng.normal(0, 0.008), v, k=int(rng.integers(0, 2)), pan=pan)


def saltarello(t0, t1, u, v_adufe, v_tabor=0.0, v_pand=0.0, fim_v=None):
    """6/8: DUM . tek DUM . tek — adufe nos tempos fortes, tabor nos 'tek', pandeiro no contratempo"""
    t = t0
    while t < t1:
        p = (t - t0) / max(1e-6, t1 - t0); g = 1 + ((fim_v or 1) - 1) * p
        adufe(t, v_adufe * g); o.golpe("adufe_p", t + 3 * u + rng.normal(0, 0.006), v_adufe * g * 0.8, k=int(rng.integers(0, 8)), pan=0.1)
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


def corta(seq, nb):
    """só os nb primeiros compassos da frase (None = inteira)"""
    if nb is None: return seq
    out, acc = [], 0
    for n, k in seq:
        if acc >= nb * 6: break
        out.append((n, k)); acc += k
    return out


def H(prog, nb): return prog if nb is None else prog[:nb]


def enquanto(t0, t1, u, compassos, f):
    """repete f(t, volta, nb) enquanto couber a frase inteira (nb=None); o que sobra no fim recebe a frase
    cortada no último compasso que cabe (nunca fica um buraco mudo); devolve o fim"""
    t, k, dur = t0, 0, compassos * 6 * u
    while t + dur <= t1 + 0.5: f(t, k, None); t += dur; k += 1
    nb = int((t1 + 0.5 - t) / (6 * u))
    if nb >= 1: f(t, k, nb); t += nb * 6 * u
    return t


# 1 · gancho: a rabeca canta o tema sozinha, a harpa responde com os acordes
t0, t1 = 0.6, ate(B1)
tp = a(B1, "Essa é a Praga da Dança", ant=0.05)
u = 0.4
def g1(t, k, nb):
    frase(corta(A, nb), "vln", t, u, 0.3, pan=0.15, leg=0.98)
    harpa(H(HA, nb), t, u, 0.16)
    if k >= 1: coro(H(HA, nb), t, 6 * u, 0.07, "oo")
    if k >= 1: baixo(H(HA, nb), t, u, 0.12, g="cb_pizz")
fim = enquanto(t0 + 0.2, tp - 1, u, 8, g1)
sino(tp, "grande", 0.11); adufe(tp, 0.2); o.golpe("timp", tp, 0.14, transp=-12)
coro(["Dm", "Bb", "A", "Dm"], tp - 0.3, 2.7, 0.13, "ah", ataque=0.4); metais(["Dm", "Bb", "A", "Dm"], tp - 0.3, 2.7, 0.07)
nb = max(1, int((ate(B1) + 0.5 - tp - 1.2) / (6 * 0.45)))               # a harpa continua até a cidade (sem buraco)
harpa((["Dm", "Bb", "A", "Dm"] * 4)[:nb], tp + 1.2, 0.45, 0.12)

# 2 · cidade: flauta doce tenor no tema A, harpa e cordas com a harmonia; sinos ao longe
t0, t1 = ate(B1) - 0.5, ate(B1b)
u = 0.45
def g2(t, k, nb):
    frase(corta(A, nb), "fl_ten", t, u, 0.26, tr=-12, pan=-0.15, leg=0.97)
    frase(terca(corta(A, nb)), "vln", t, u, 0.1, tr=-12, pan=0.35) if k else None
    harpa(H(HA, nb), t, u, 0.15); cordas(H(HA, nb), t, u, 0.07)
fim = enquanto(t0 + 0.8, t1, u, 8, g2)

# 3 · Troffea: o adufe começa a dança (6/8); a rabeca gira a frase B; harpa e baixo marcam
t0, t1 = ate(B1b) - 1.0, a(B2, "No fim da primeira semana")
u = 0.27
saltarello(t0 + 1, t1, u, 0.11, fim_v=1.4)
def g3(t, k, nb):
    frase(corta(B, nb), "vln", t, u, 0.24, pan=0.2)
    harpa(H(HB, nb), t, u, 0.15, padrao="danca"); baixo(H(HB, nb), t, u, 0.12)
enquanto(t0 + 1 + 12 * u, t1, u, 4, g3)

# 4 · contágio: cada volta ganha um instrumento (contracanto da flauta, charamela, pandeiro, cordas)
t0, t1 = t1, ate(B2)
saltarello(t0, t1 + 1, u, 0.12, 0.1, 0.0, fim_v=1.25)
def g4(t, k, nb):
    frase(corta(B, nb), "vln", t, u, 0.22, pan=0.2)
    harpa(H(HB, nb), t, u, 0.14, padrao="danca"); baixo(H(HB, nb), t, u, 0.12)
    if k >= 1: frase(terca(corta(B, nb), abaixo=False), "fl_ten", t, u, 0.16, pan=-0.3)
    if k >= 2: frase(corta(B, nb), "oboe", t, u, 0.14, tr=12, pan=0.05)
    if k >= 3:
        for j in range(0, comp(corta(B, nb)), 6): pandeiro(t + j * u + u, 0.09); pandeiro(t + j * u + 4 * u, 0.07)
    if k >= 4: cordas(H(HB, nb), t, u, 0.06)
enquanto(t0, t1, u, 4, g4)

# 5 · cura: a BANDA DA CIDADE — tema A e B inteiros, alegre e errada; a gaita entra; vai desafinando
t0, t1 = ate(B2) - 1.2, a(B3, "E aí vem a pergunta")
u = 0.22
saltarello(t0 + 1, t1 + 1.5, u, 0.12, 0.1, 0.09, fim_v=1.2)
gaita(t0 + 1, t1 - t0 + 1, 0.06)
def g5(t, k, nb):
    des = min(0.35, k * 0.08)                      # a banda vai ficando azeda
    frase(corta(A + B, nb), "oboe", t, u, 0.16, des=des)
    frase(corta(A + B, nb), "vln", t, u, 0.12, pan=0.35, des=-des * 0.5)
    frase(terca(corta(A + B, nb)), "fl_alt", t, u, 0.12, pan=-0.35)
    harpa(H(HA + HB, nb), t, u, 0.13, padrao="danca"); baixo(H(HA + HB, nb), t, u, 0.13)
    for j in range(0, comp(corta(A + B, nb)), 6): o.golpe("cimbalos", t + j * u, 0.05, pan=0.5)
enquanto(t0 + 1, t1, u, 12, g5)

# 6 · mortos: o LAMENTO — rabeca sobre o baixo que desce; sino de defunto a cada dois compassos
t0, t1 = a(B3, "E aí vem a pergunta"), ate(B3)
tm = a(B3, "a música continuava tocando", ant=0.9)
u = 0.42
def g6(t, k, nb):
    frase(corta(C, nb), "vln", t, u, 0.24, pan=0.15, leg=1.0)
    cordas(H(HC, nb), t, u, 0.08); coro(H(HC, nb), t, 6 * u, 0.1, "uh")
    if k >= 1 or nb: coro(H(HC, nb), t, 6 * u, 0.06, "oo")
    if k == 0: sino(t, "defunto", 0.09, pan=-0.35, st=-5)   # um sino só, no começo das mortes
fim = enquanto(t0 + 1, tm - 2, u, 8, g6)
frase(A[:13], "fl_alt", tm, 0.24, 0.12, pan=0.5, des=0.4)          # a banda ao longe, desafinada
harpa(HA[:4], tm, 0.24, 0.08, padrao="danca")

# 7 · silêncio: SEM TAMBOR. o lamento na flauta doce, harpa; em Saverne, órgão renascentista e sinos
t0, t1 = ate(B3) - 1.0, ate(B4)
ts = a(B4, "Os padres colocavam")
u = 0.45
def g7(t, k, nb):
    frase(corta(C, nb), "fl_ten", t, u, 0.22, pan=-0.1, leg=1.0)
    harpa(H(HC, nb), t, u, 0.14)
enquanto(t0 + 0.3, ts - 1, u, 8, g7)
sino(ts + 1, "defunto", 0.08, pan=0.4, st=-3)
nc = max(1, int((t1 - ts) / 3.6)); orgao((["Dm", "Gm", "A", "Dm"] * 8)[:nc], ts + 0.5, 3.6, 0.08); coro((["Dm", "Gm", "A", "Dm"] * 8)[:nc], ts + 0.5, 3.6, 0.1, "ah")
frase(C[:10], "vln", ts + 3, 0.5, 0.13, pan=0.3, leg=1.0) if t1 - ts > 20 else None

# 8 · explicação: o tema A lento no saltério de arco, harpa e cordas; na última frase UMA batida volta
t0, t1 = ate(B4) - 1.0, ate(B5)
u = 0.5
def g8(t, k, nb):
    frase(corta(A, nb), "salterio" if k % 2 == 0 else "fl_ten", t, u, 0.16, tr=0 if k % 2 == 0 else -12, pan=0.3, leg=1.0)
    harpa(H(HA, nb), t, u, 0.13); cordas(H(HA, nb), t, u, 0.06)
    if k % 2: coro(H(HA, nb), t, 6 * u, 0.05, "oo")
enquanto(t0 + 1.0, t1 - 0.3, u, 8, g8)
tq = a(B5, "Se uma cidade inteira")
adufe(tq + 4.5, 0.26); o.golpe("timp", tq + 4.5, 0.16, transp=-12)

# 9 · teoria: o RITUAL — a frase B vira ostinato grave, a harmonia gira, o tambor fica cada vez mais denso
t0, t1 = ate(B5) - 1.0, ate(B6)
ti = a(B6, "E agora vem a nossa teoria", ant=0.4); tr = a(B6, "No começo, era só ela"); tc = a(B6, "E aí a cidade fez o pior")
tsb = a(B6, "Só o que bate", ant=0.5); tu = a(B6, "E tem o último detalhe"); tf = a(B6, "E fechou", ant=0.1)
sino(ti, "grande", 0.13, st=-2); adufe(ti, 0.3)
bpm = 72; u = 60 / bpm / 2; tb = ti + 1.6
while tb < tf - 0.2:                            # pulso do ritual (semínima pontuada = 3 colcheias)
    p = (tb - ti) / (tf - ti); v = 0.12 + 0.15 * p
    adufe(tb, v)
    if tb > tr: o.golpe("timp", tb + 0.01, v * 0.45, transp=-12)
    if tb > tc: tabor(tb + 2 * u, v * 0.5); o.golpe("darbuka", tb + u, v * 0.3, k=int(rng.integers(0, 20)), pan=-0.3)
    tb += 3 * u
def g9(t, k, nb):
    frase(corta(B, nb), "vla", t, u, 0.14, tr=-12, pan=0.25)
    baixo(H(HB, nb), t, u, 0.13, g="cb_pizz")
    if t > tr: coro(H(HB, nb), t, 6 * u, 0.07 + 0.05 * min(1, (t - tr) / max(1, tsb - tr)), "uh")
    if t > tc: coro(H(HB, nb), t, 6 * u, 0.06, "oo"); metais(H(HB, nb), t, 6 * u, 0.06)
    if t > tr: frase(corta(B, nb), "fagote", t, u, 0.12, tr=-12, pan=-0.1); cordas(H(HB, nb), t, u, 0.07, oit=3)
    if t > tc: frase(corta(B, nb), "vln", t, u, 0.12, pan=0.35); frase(terca(corta(B, nb)), "oboe", t, u, 0.09)
enquanto(ti + 1.6, tsb, u, 4, g9)
sino(tu + 2, "defunto", 0.1, pan=-0.3, st=-7)                     # um só
cordas(["Dm", "Bb", "Gm", "A"] * 2, tu + 1, (tf - tu - 1) / 48, 0.09)
sino(tf, "grande", 0.2, dur=6); sino(tf + 0.05, "defunto", 0.12, st=-7)
coro(["Dm"], tf, 6.0, 0.15, "ah", ataque=0.2); coro(["Dm"], tf, 6.0, 0.09, "oo", ataque=0.2); metais(["Dm"], tf, 5.0, 0.09)
tO = a(B6, "O que Frau Troffea estava tentando")
o.cresc("vc_trem", "D#3", tO, 6, 0.05, 0.18, pan=-0.2); o.cresc("vla_trem", "A3", tO + 0.3, 6, 0.05, 0.14, pan=0.2)
harpa(["Dm", "Bb", "A"], tf + 2, 0.5, 0.1)

# 10 · fecho: a rabeca toca o tema A uma última vez, com a harpa; três batidas
t0, tn = ate(B6) - 1.0, a(B7, "Não bata o pé", ant=0.1)
u = 0.55
frase(A, "vln", t0 + 1.5, u, 0.24, pan=0.15, leg=1.0); harpa(HA, t0 + 1.5, u, 0.14); cordas(HA, t0 + 1.5, u, 0.06)
coro(HA, t0 + 1.5, 6 * u, 0.06, "oo")
for j in range(3): adufe(tn + 1.4 + j * 1.25, 0.24 - j * 0.04)
frase(A[-4:], "fl_ten", M.FIM_VOZ + 2.0, 0.5, 0.18, tr=-12, pan=-0.2); harpa(["Dm"], M.FIM_VOZ + 2.0, 0.5, 0.12)

o.salvar(sys.argv[1], rev=0.3, corte=M.TOTAL)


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
