"""Trilha do Vigia 19 (Brasil Colônia: O Paraíso dos Cruéis), 11/12. Usuário: "por ser vídeo do Brasil temos algo muito
promissor… sem gastar dinheiro, monta com sons reais de instrumentos… uma trilha boa e bem feita, com variações para criar
um ambiente único".

Só gravações reais, de graça:
  - berimbau: três gravações de toques (Freesound, CC0: "Calango" 1 e 2 de brfindla, "berimbau" de pepezabala), em
    janelas cruzadas, escurecidas; alfaia de maracatu (Freesound CC0, Sassaby, Recife) como coração na Baronesa;
  - atabaques (conga/tumba/quinto), agogô, ganzá (caxixi), cabaça, reco-reco: VCSL (CC0);
  - rabeca (violino solo), violoncelos, violas, contrabaixo, harpa, piano de armário e órgão de tubos: VSCO-2 (CC0).
Um TEMA (lamento em ré, com o 4º grau aumentado e o 7º abaixado do modo nordestino nos trechos do sertão) volta
em cada capítulo, com outra roupa. Nada de susto: sem golpe forte, volume quase constante, só crescendos lentos.

Lugares (capítulo → cor):
  madrugada  São Luís 1876: berimbau ao longe, bordão de violoncelo, ganzá raro, a rabeca diz o tema baixinho
  inquisicao Bahia 1591: órgão de tubos (cadência frígia), contrabaixo, sino de igreja raríssimo
  sertao     bandeirante e Palmares: atabaques e agogô longe (ijexá lento), harpa/pizzicato no modo nordestino, bordão
  arvoredo   Porto Alegre 1864: piano de armário velho (modinha em 3/4, levemente desafinado), violoncelo canta o tema
  donana     São Luís, a carruagem: lundu arrastado (ganzá, cabaça, pizz no baixo), rabeca com o tema, berimbau
  baronesa   o caixão: berimbau grave, atabaque como coração lento, trêmulo pp nos violoncelos, piano esparso
  fecho      o tema inteiro na rabeca e no violoncelo, berimbau, resolve em ré maior (o Jardim Inocêncio)

Uso: python3 trilha_v19.py saida.wav   (usa os tempos do montar.py)
     python3 trilha_v19.py demo saida.wav   (40 s de cada lugar, para aprovar)"""
import glob, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

AQUI = Path(__file__).resolve().parent
FERR = AQUI.parents[1] / "painel" / "ferramentas"
sys.path.insert(0, str(FERR))
from orquestra import Orquestra, SR, carregar, reamostrar, midi  # noqa: E402

VCSL = Path.home() / ".cache" / "vcsl"
BERIMBAU = Path("/tmp/claude-0/v19/baixados/beri")        # Freesound CC0: brfindla (Calango 1 e 2), pepezabala
FS = Path("/tmp/claude-0/v19/baixados/fs")
rng = np.random.default_rng(1876)


def hz(n): return 440.0 * 2 ** ((midi(n) - 69) / 12)


# ---------------------------------------------------------------- percussão real (VCSL)
def _arqs(padrao): return sorted(glob.glob(str(VCSL / padrao)))


PERC = {
    "tumba": _arqs("Membranophones/Struck Membranophones/Conga/Tumba_HitN_*.wav"),
    "tumba_ab": _arqs("Membranophones/Struck Membranophones/Conga/Tumba_HitFM_*.wav"),
    "conga": _arqs("Membranophones/Struck Membranophones/Conga/Conga_HitN_*.wav"),
    "conga_ab": _arqs("Membranophones/Struck Membranophones/Conga/Conga_HitFM_*.wav"),
    "quinto": _arqs("Membranophones/Struck Membranophones/Conga/Quinto_HitN_*.wav"),
    "agogo_a": _arqs("Idiophones/Struck Idiophones/Agogo Bells/Agogo_High_*.wav"),
    "agogo_b": _arqs("Idiophones/Struck Idiophones/Agogo Bells/Agogo_Low_*.wav"),
    "ganza": _arqs("Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_*.wav") + _arqs("Idiophones/Struck Idiophones/Shaker, Small/Mid_Shaker_Slap_*.wav"),
    "ganza_rolo": _arqs("Idiophones/Struck Idiophones/Shaker, Small/Mid_Shaker_Roll_*.wav"),
    "cabaca": _arqs("Idiophones/Struck Idiophones/Cabasa/Cabasa1_Rub_*.wav"),
    "reco": _arqs("Idiophones/Struck Idiophones/Guiro/Guiro_Slow_*.wav") + _arqs("Idiophones/Struck Idiophones/Guiro/Guiro_Med_*.wav"),
    "alfaia": [str(FS / "509528.mp3")] if (FS / "509528.mp3").exists() else [],
    "sino": _arqs("Idiophones/Struck Idiophones/Tubular Bells 1/chimes_D*_p*_rr1.wav") or _arqs("Idiophones/Struck Idiophones/Tubular Bells 1/*.wav"),
}


class Mesa:
    """os canais da trilha: cada camada vai para um barramento (perto/longe) e o 'longe' ganha filtro e mais sala"""
    def __init__(self, dur):
        self.n = int(dur * SR); self.perto = np.zeros((self.n, 2), np.float32); self.longe = np.zeros_like(self.perto)

    def por(self, x, t, vel=1.0, pan=0.0, longe=False):
        i = int(t * SR)
        if i < 0 or i >= self.n: return
        x = x[: self.n - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        (self.longe if longe else self.perto)[i:i + len(x)] += x * vel * np.array([l, r], np.float32) * 1.414

    def bater(self, inst, t, vel=0.5, pan=0.0, longe=False):
        fs = PERC[inst]
        if not fs: return
        x = carregar(fs[int(rng.integers(0, len(fs)))])
        t += rng.normal(0, 0.008)                                     # mão humana
        self.por(x, t, vel * rng.uniform(0.85, 1.0), pan, longe)


# ---------------------------------------------------------------- berimbau (gravações reais)
def _berimbau_fontes():
    fs = []
    for f in sorted(BERIMBAU.glob("*")):
        if f.stat().st_size < 10000: continue
        try:
            x, sr = sf.read(str(f), dtype="float32", always_2d=True)
        except Exception:
            continue
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        if sr != SR: x = reamostrar(x, SR / sr)
        x = sosfilt(butter(2, 60, "hp", fs=SR, output="sos"), x, axis=0)
        fs.append(x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1)
    return fs


BERI = _berimbau_fontes()


def berimbau(dur, escuro=0.5):
    """berimbau contínuo, nunca em loop: janelas de 6–14 s de gravações diferentes, cruzadas em 2.5 s; escuro = quanto
    do brilho do arame e do caxixi é tirado (0 = como gravado, 1 = só o 'dong' grave da cabaça, bem de longe)"""
    n = int(dur * SR); out = np.zeros((n, 2), np.float32)
    if not BERI: return out
    t = 0; cf = int(2.5 * SR)
    while t < n:
        src = BERI[int(rng.integers(0, len(BERI)))]
        L = min(int(rng.uniform(6, 14) * SR), len(src) - 1); a = int(rng.integers(0, max(1, len(src) - L)))
        p = src[a:a + L].copy()
        if rng.random() < 0.5: p = p[:, ::-1]
        env = np.ones(len(p)); r = min(cf, len(p) // 2)
        env[:r] = np.sin(np.linspace(0, np.pi / 2, r)) ** 2; env[-r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        fim = min(n, t + len(p)); out[t:fim] += (p * env[:, None])[:fim - t]; t += len(p) - r
    corte = 9000 - 7500 * escuro
    return sosfilt(butter(2, corte, fs=SR, output="sos"), out, axis=0).astype(np.float32)


# ---------------------------------------------------------------- o tema
# (nota, duração em tempos). Lamento em ré menor; a "versão sertão" troca si♭ por si e sol por sol♯ (modo nordestino)
TEMA = [("A4", 2), ("D5", 1), ("C5", 1), ("A4", 1.5), ("G4", .5), ("F4", 1), ("E4", 1), ("D4", 3),
        ("F4", 1), ("G4", 1), ("A4", 2), ("Bb4", 1), ("A4", 1), ("G4", 1), ("E4", 1), ("D4", 4)]
TEMA_SERTAO = [("A4", 2), ("B4", 1), ("C5", 1), ("B4", 1.5), ("A4", .5), ("G#4", 1), ("A4", 1), ("D4", 3),
               ("F#4", 1), ("G#4", 1), ("A4", 2), ("B4", 1), ("A4", 1), ("G4", 1), ("E4", 1), ("D4", 4)]


def tema(o, inst, t, bpm=54, vel=0.5, transp=0, metade=None, pan=0.0, din="p", fim_maior=False):
    """toca o tema (ou só a 1ª/2ª metade) com rubato; devolve o fim"""
    notas = TEMA if inst != "sertao" else TEMA_SERTAO
    g = "vln" if inst in ("sertao",) else inst
    if metade == 1: notas = notas[:8]
    elif metade == 2: notas = notas[8:]
    seg = 60 / bpm
    for k, (n, d) in enumerate(notas):
        if fim_maior and k == len(notas) - 2: n = "F#4"
        m = midi(n) + transp; dd = d * seg * rng.uniform(0.95, 1.1)
        o.nota(g, m, t, dd * 0.98, vel * rng.uniform(0.85, 1.0), ataque=0.12 if d >= 1 else 0.05, solta=0.9, pan=pan, din=din)
        t += dd
    return t


# ---------------------------------------------------------------- os lugares
def madrugada(o, M, a, b):
    M.por(berimbau(b - a, 0.55), a, 0.5, longe=True)
    t = a + 2
    while t < b - 4:
        o.cresc("vc", "D2", t, 22, 0.02, 0.09, pan=-0.2); o.cresc("cb", "D2", t + 4, 18, 0.0, 0.06, pan=0.1)
        t += rng.uniform(17, 21)
    t = a + rng.uniform(3, 6)
    while t < b - 3:                                       # ganzá raro, como quem passa na rua
        for q in range(int(rng.integers(4, 9))): M.bater("ganza", t + q * 0.42, 0.12, pan=0.4, longe=True)
        t += rng.uniform(14, 24)
    if b - a > 30: tema(o, "vln", a + 14, vel=0.32, metade=1, pan=0.15)
    if b - a > 60: tema(o, "vc", a + 48, vel=0.35, metade=2, transp=-12, pan=-0.15)


def inquisicao(o, M, a, b):
    acordes = [("D3", "F3", "A3"), ("Eb3", "G3", "Bb3"), ("D3", "F3", "A3"), ("C3", "Eb3", "G3"),
               ("Bb2", "D3", "F3"), ("Eb3", "G3", "Bb3"), ("D3", "F#3", "A3")]                    # cadência frígia
    t = a + 1; k = 0
    while t < b - 6:
        ac = acordes[k % len(acordes)]; d = rng.uniform(9, 12)
        for n in ac: o.nota("orgao", n, t, d, 0.22, ataque=1.8, solta=3.0, pan=rng.uniform(-0.3, 0.3))
        o.nota("orgao_ped", "D2" if k % 2 == 0 else ac[0].replace("3", "2"), t, d, 0.18, ataque=2.0, solta=3.0)
        t += d - 0.5; k += 1
    t = a + rng.uniform(25, 40)
    while t < b - 10:                                       # o sino da Sé, muito longe
        M.bater("sino", t, 0.10, pan=-0.5, longe=True); t += rng.uniform(45, 70)
    o.cresc("cb", "D2", a, b - a, 0.03, 0.05)


def sertao(o, M, a, b):
    bpm = 70; s = 60 / bpm / 2                                       # colcheias
    # ijexá lento e distante: tumba / conga / quinto e o agogô (alto-baixo)
    pad_tumba = [0, 6, 8, 14]; pad_conga = [3, 4, 11, 12]; pad_quinto = [7, 15]
    pad_agogo = [(0, "a"), (2, "a"), (4, "b"), (6, "b"), (8, "a"), (10, "a"), (11, "a"), (12, "b"), (14, "b")]
    t = a + 6; comp = 0
    while t < b - 8:
        cres = min(1, (t - a) / 40) * min(1, (b - 6 - t) / 12)            # entra devagar, sai devagar
        for p in pad_tumba: M.bater("tumba", t + p * s, 0.42 * cres, pan=-0.3, longe=True)
        for p in pad_conga: M.bater("conga", t + p * s, 0.28 * cres, pan=0.1, longe=True)
        if comp % 2: [M.bater("quinto", t + p * s, 0.22 * cres, pan=0.35, longe=True) for p in pad_quinto]
        if comp % 4 in (2, 3):
            for p, h in pad_agogo: M.bater("agogo_" + h, t + p * s, 0.10 * cres, pan=0.5, longe=True)
        t += 16 * s; comp += 1
    # harpa e pizzicato no modo nordestino (ré lídio-mixolídio), arpejos lentos sobre bordão
    esc = ["D3", "A3", "D4", "E4", "F#4", "G#4", "A4", "C5", "D5"]
    t = a + 3
    while t < b - 6:
        o.cresc("vc", "D2", t, 20, 0.02, 0.07, pan=-0.2); o.cresc("vla", "A3", t + 6, 14, 0.0, 0.03, pan=0.25)
        t += 18
    t = a + 10
    while t < b - 10:
        frase = [esc[int(i)] for i in rng.choice([0, 1, 2, 4, 5, 6, 7, 8], int(rng.integers(3, 6)), replace=False)]
        for k, n in enumerate(sorted(frase, key=midi)):
            o.toque("harpa", n, t + k * rng.uniform(0.35, 0.6), 0.32, pan=rng.uniform(-0.3, 0.3))
        o.toque("vc_pizz", "D2", t, 0.35, pan=-0.1)
        t += rng.uniform(7, 12)
    if b - a > 60: tema(o, "sertao", a + 30, bpm=58, vel=0.30, pan=0.2, transp=-12 if rng.random() < 0.5 else 0)
    t = a + 50
    while t < b - 20:                                                # reco-reco, raspa lenta, de vez em quando
        M.bater("reco", t, 0.08, pan=-0.5, longe=True); t += rng.uniform(25, 40)


def arvoredo(o, M, a, b):
    """modinha imperial num piano de armário velho: valsa em 3/4, ré menor, um pouco desafinado"""
    bpm = 66; s = 60 / bpm
    harm = [("D2", ("F3", "A3", "D4")), ("A1", ("E3", "G3", "C#4")), ("D2", ("F3", "A3", "D4")), ("G1", ("G3", "Bb3", "D4")),
            ("Bb1", ("F3", "Bb3", "D4")), ("A1", ("E3", "G3", "C#4")), ("D2", ("F3", "A3", "D4")), ("D2", ("F3", "A3", "D4"))]
    t = a + 2; k = 0
    while t < b - 6:
        baixo, ac = harm[k % len(harm)]; des = rng.uniform(0.08, 0.22)
        cres = min(1, (t - a) / 12) * min(1, (b - 4 - t) / 10)
        o.toque("piano", baixo, t, 0.30 * cres, pan=-0.15, din="p", desafina=des)
        for q in (1, 2):
            for j, n in enumerate(ac):
                o.toque("piano", n, t + q * s + j * 0.012, 0.13 * cres, pan=0.1, din="p", desafina=des * (1 if j % 2 else -1))
        t += 3 * s * rng.uniform(0.98, 1.06); k += 1
    if b - a > 40: tema(o, "vc", a + 16, bpm=50, vel=0.42, transp=-12, pan=-0.1)
    if b - a > 90: tema(o, "vln", a + 70, bpm=50, vel=0.28, metade=2, pan=0.2)


def donana(o, M, a, b):
    """lundu arrastado: ganzá e cabaça na síncope, pizzicato no baixo, berimbau, a rabeca canta o tema"""
    M.por(berimbau(b - a, 0.35), a, 0.38, pan=-0.2, longe=True)
    bpm = 76; s = 60 / bpm / 2
    t = a + 4; comp = 0
    while t < b - 6:
        cres = min(1, (t - a) / 20) * min(1, (b - 4 - t) / 10)
        for p in range(8): M.bater("ganza", t + p * s, (0.16 if p in (0, 3, 6) else 0.07) * cres, pan=0.35)
        if comp % 2 == 0: M.bater("cabaca", t + 3 * s, 0.10 * cres, pan=-0.35)
        o.toque("vc_pizz", "D2" if comp % 4 < 2 else "A1", t, 0.35 * cres, pan=-0.1)
        o.toque("vc_pizz", "A2" if comp % 4 < 2 else "E2", t + 3 * s, 0.25 * cres, pan=-0.1)
        M.bater("tumba", t, 0.18 * cres, pan=-0.2, longe=True)
        t += 8 * s; comp += 1
    if b - a > 30: tema(o, "vln", a + 12, bpm=56, vel=0.34, pan=0.2)
    if b - a > 80: tema(o, "vla", a + 60, bpm=56, vel=0.28, metade=2, pan=-0.2)


def baronesa(o, M, a, b):
    M.por(berimbau(b - a, 0.8), a, 0.5, longe=True)
    t = a + 3
    while t < b - 6:                                                 # coração lento: atabaque grave abafado
        cres = min(1, (t - a) / 30) * min(1, (b - 4 - t) / 10)
        M.bater("alfaia" if PERC["alfaia"] else "tumba_ab", t, 0.16 * cres, pan=-0.1, longe=True); M.bater("tumba_ab", t + 0.32, 0.11 * cres, pan=-0.1, longe=True)
        t += rng.uniform(1.45, 1.6)
    t = a + 5
    while t < b - 10:
        o.cresc("vc_trem", rng.choice(["D3", "F3", "A2"]), t, 16, 0.0, 0.045, pan=-0.25)
        o.cresc("vla_trem", rng.choice(["A3", "Bb3", "D4"]), t + 7, 12, 0.0, 0.03, pan=0.25)
        o.cresc("cb", "D2", t, 18, 0.02, 0.06)
        t += rng.uniform(15, 19)
    t = a + 20
    while t < b - 12:                                                # piano esparso, notas soltas
        o.toque("piano", rng.choice(["D5", "A4", "F5", "E5", "Bb4"]), t, 0.12, pan=0.3, desafina=0.12); t += rng.uniform(8, 15)
    if b - a > 60: tema(o, "vc", a + 40, bpm=48, vel=0.34, transp=-12, metade=1, pan=-0.1)
    if b - a > 150: tema(o, "vln", b - 75, bpm=48, vel=0.26, metade=2, pan=0.15)


def fecho(o, M, a, b):
    M.por(berimbau(b - a, 0.45), a, 0.42, longe=True)
    t = a + 2
    while t < b - 4:
        o.cresc("vc", "D2", t, 20, 0.03, 0.08, pan=-0.2); o.cresc("vla", "A3", t + 5, 15, 0.0, 0.035, pan=0.2); t += 18
    t = tema(o, "vln", a + 6, bpm=52, vel=0.36, pan=0.15, metade=1)
    tema(o, "vc", t + 1, bpm=50, vel=0.38, transp=-12, pan=-0.1, metade=2, fim_maior=True)
    o.nota("vlns", "F#4", b - 16, 12, 0.10, ataque=3, solta=4); o.nota("vla", "A3", b - 16, 12, 0.10, ataque=3, solta=4)
    o.nota("vc", "D3", b - 16, 12, 0.12, ataque=3, solta=4)


LUGARES = {"madrugada": madrugada, "inquisicao": inquisicao, "sertao": sertao, "arvoredo": arvoredo,
           "donana": donana, "baronesa": baronesa, "fecho": fecho}


def compor(plano, dur, saida):
    o = Orquestra(dur + 6); M = Mesa(dur + 6)
    for nome, a, b in plano:
        print("  ", nome, f"{a:.0f}–{b:.0f}s", flush=True); LUGARES[nome](o, M, a, b + 3)
    orq_arq = str(Path(saida).with_suffix(".orq.wav")); o.salvar(orq_arq, rev=0.38, corte=dur + 6)
    orq, _ = sf.read(orq_arq, always_2d=True, dtype="float32"); Path(orq_arq).unlink()
    # sala: o barramento 'longe' é abafado e ganha mais cauda (atabaque do outro lado do rio)
    ir_n = int(3.2 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 0.9)[:, None]
    ir = sosfilt(butter(2, 2500, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    lg = sosfilt(butter(2, 3200, fs=SR, output="sos"), M.longe, axis=0)
    lg = lg * 0.55 + np.stack([fftconvolve(lg[:, c], ir[:, c])[:M.n] for c in range(2)], 1) * 0.6
    ir2 = ir[: int(1.4 * SR)] * np.linspace(1, 0, int(1.4 * SR))[:, None]
    pt = M.perto * 0.85 + np.stack([fftconvolve(M.perto[:, c], ir2[:, c])[:M.n] for c in range(2)], 1) * 0.3
    n = min(len(orq), M.n); y = orq[:n] * 1.0 + (lg[:n] + pt[:n]) * 1.6
    # lugares cruzam em 4 s (os cartões de capítulo ficam no meio do cruzamento)
    y = sosfilt(butter(2, 40, "hp", fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 11000, fs=SR, output="sos"), y, axis=0)
    # sem picos: limitador lento (nada salta da trilha)
    a_ = np.abs(y).max(1); rms = np.sqrt(sosfilt(butter(1, 0.3, fs=SR, output="sos"), a_ ** 2).clip(1e-12))
    pico = sosfilt(butter(1, 30, fs=SR, output="sos"), a_); g = np.minimum(1, rms * 10 ** (12 / 20) / np.maximum(pico, 1e-9))
    y = y * np.clip(sosfilt(butter(1, 4, fs=SR, output="sos"), g), 0.05, 1)[:, None]
    y = y[: int(dur * SR)]; y /= np.abs(y).max() + 1e-9
    for nome, a, b in plano:
        i, j = int(a * SR), int(min(dur, b) * SR)
        print(f"  {nome:11s} {20 * np.log10(np.sqrt(np.mean(y[i:j] ** 2)) + 1e-12):6.1f} dBFS", flush=True)
    sf.write(saida, (y * 0.89).astype(np.float32), SR); print("ok", saida, flush=True)


def plano_montagem():
    sys.path.insert(0, str(AQUI)); import montar as Mt  # noqa
    Mt.montar()
    T0, D = Mt.T0, Mt.DURB
    inq = Mt.a("b1_gancho", "Pra entender esse paraíso") - 0.5
    fim = lambda b: T0[b] + D[b] + 1.6                                             # o meio do cartão
    return [("madrugada", 0, inq), ("inquisicao", inq, fim("b1_gancho")), ("sertao", fim("b1_gancho"), fim("b2_bandeirante")),
            ("arvoredo", fim("b2_bandeirante"), fim("b3_arvoredo")), ("donana", fim("b3_arvoredo"), fim("b4_donana")),
            ("baronesa", fim("b4_donana"), fim("b5_baronesa")), ("fecho", fim("b5_baronesa"), Mt.TOTAL)], Mt.TOTAL


if __name__ == "__main__":
    if sys.argv[1] == "demo":
        L = 40.0; ps = list(LUGARES); compor([(p, k * L, (k + 1) * L) for k, p in enumerate(ps)], L * len(ps), sys.argv[2])
    else:
        pl, tot = plano_montagem(); compor(pl, tot, sys.argv[1])
