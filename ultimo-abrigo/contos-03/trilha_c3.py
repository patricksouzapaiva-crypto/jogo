"""Contos do Abrigo #3 — Contos de Inverno — TRILHA e EFEITOS (15/12).

Usuário (15/12): "trilha sonora e efeitos sonoros de altíssima qualidade, esses episódios o maior foco é no som, são
pra dormir e relaxar" + "sempre instrumentos reais e uma composição de verdade, não só sons contínuos e sem sentido".

REGRA: tudo é gravação de instrumento real (nada sintetizado), e é MÚSICA composta: melodias escritas nota a nota,
harmonia que anda (um acorde por compasso), contracanto e resposta entre instrumentos. Nada de bordão parado.
Andamento de ninar: 54 bpm. Sem susto: nada de ataque forte; volume quase constante (amaciador + compressor lento).

INSTRUMENTOS (todos gravados):
  koto        Freesound 565444 (Vanyamba, CC0): koto real, todas as notas de C#2 a C6, uma a cada 4 s
  shakuhachi  Freesound 499709, 499721, 500565 (PhonosUPF, CC0): notas longas reais (Dó4, Fá4, Sol4, Dó5), afinadas
              nota a nota com rubberband e formantes preservados (o sopro continua o da flauta)
  piano       VCSL Steinway B, pedal abaixado, dinâmicas 2 e 3 (CC0)
  harpa, glockenspiel, violoncelos, violas, violinos, contrabaixo: VSCO-2 (CC0)
  taças de cristal e sinos de mão: VCSL (CC0) — o gelo da moça do pingente
  coro (vozes cantando "uh" de boca quase fechada): GameSoundCon 2024 Walla, Shane Vincent (CC0) — o canto dos Jizō
  bonshō (sino de templo japonês) Freesound 397352 (Vurca, CC0) e rin 885478 (JRVisuals, CC0): UM toque cada, baixo

TEMAS (ré menor / ré maior, com as escalas japonesas por cima):
  A  "Canção de Inverno" (ré menor): Dm Bb Gm A | Dm F Gm-A Dm — o tema do episódio (abertura, futon, moça do gelo)
  B  "Cantiga" (ré maior, pentatônica): D Bm G A | D G Em-A D — o calor (os Jizō, a mãe)
  C  "A Cascata" (ré menor com o mi♭ da escala miyako): Dm Eb Dm Gm | Eb A Dm Dm — o conto mais escuro

EFEITOS (Sonniss GDC, royalty-free): vento no telhado por dentro (toneglow), vento nos pinheiros e nevasca
(Ivo Vicic, Winter textures), fogo de lenha pequeno (The Sound Keeper) = o braseiro, água fervendo baixinho = a
chaleira, passos na neve (Bluezone, Fokshtein), cascata (Ivo Vicic), porta de correr (The Sound Keeper), assoalho
de madeira antigo (Matt Script).

Uso: python3 trilha_c3.py demo   → /tmp/claude-0/contos3/trilha_demo.wav (as seis cores, sem voz)"""
import glob, io, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "video" / "painel" / "ferramentas"))
from orquestra import Orquestra, midi, reamostrar, SR  # noqa: E402

C3 = Path("/tmp/claude-0/contos3"); BAIX = C3 / "baixados"; SFX = C3 / "sfx"; INST = C3 / "inst"
VC = Path.home() / ".cache" / "vcsl"; PIANO = Path("/home/user/sgossner/piano_sus")
CORO = Path("/tmp/claude-0/v21/inst")
B = 60 / 54                     # uma batida (s)
BAR = 4 * B
rng = np.random.default_rng(1203)


def ler(arq, sr=SR):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "2", "-ar", str(sr), "-f", "wav", "-"],
                       capture_output=True, check=True).stdout
    return sf.read(io.BytesIO(b), dtype="float32", always_2d=True)[0]


def f0(seg):
    seg = seg - seg.mean(); n = len(seg); X = np.fft.rfft(seg * np.hanning(n), 2 * n); r = np.fft.irfft(np.abs(X) ** 2)[:n]
    r /= r[0] + 1e-12; a, b = int(SR / 1400), int(SR / 55); k = a + np.argmax(r[a:b]); return SR / k


# ---------------------------------------------------------------- preparo dos instrumentos gravados
def preparar_koto():
    """corta cada nota do koto gravado (uma a cada 4 s), acha o ataque, corrige a afinação medida"""
    if len(glob.glob(str(INST / "koto_*.wav"))) >= 40: return
    INST.mkdir(parents=True, exist_ok=True); x = ler(BAIX / "565444.mp3"); m = x.mean(1)
    for k in range(48):
        t = 3.99 + 4 * k; i0, i1 = int((t - 0.15) * SR), int((t + 0.15) * SR)
        d = np.abs(np.diff(m[i0:i1])); on = i0 + int(np.argmax(d > d.max() * 0.3))
        nota = 37 + k
        med = 69 + 12 * np.log2(f0(m[on + int(0.08 * SR):on + int(0.38 * SR)]) / 440)
        dev = med - round(med)
        if abs(dev) > 0.6 or round(med) % 12 != nota % 12: dev = 0.0     # medida duvidosa: não mexe
        s = x[max(0, on - 40):on + int(3.85 * SR)].copy()
        if abs(dev) > 0.04: s = reamostrar(s, 2 ** (dev / 12))
        f = int(0.7 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
        sf.write(INST / f"koto_{nota}.wav", s, SR)


SHAKU = {   # nota-fonte: (arquivo, início, fim, midi medido)
    60: ("499721", 2.15, 7.8, 59.85), 65: ("500565", 11.5, 17.7, 64.9), 67: ("500565", 6.75, 10.7, 67.23),
    72: ("499709", 0.35, 11.4, 72.06)}
SHAKU_ALVOS = {62: 60, 64: 65, 65: 65, 66: 67, 67: 67, 69: 67, 70: 72, 71: 72, 72: 72, 74: 72, 76: 72}


def preparar_shaku():
    for alvo, fonte in SHAKU_ALVOS.items():
        dst = INST / f"shaku_{alvo}.wav"
        if dst.exists(): continue
        arq, i, f, med = SHAKU[fonte]; r = 2 ** ((alvo - med) / 12)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(i), "-t", str(f - i), "-i", str(BAIX / f"{arq}.mp3"),
                        "-af", f"rubberband=pitch={r:.6f}:formant=preserved:pitchq=quality,"
                               f"afade=t=in:d=0.35,afade=t=out:st={f - i - 0.9:.2f}:d=0.9", "-ac", "2", "-ar", str(SR),
                        str(dst)], check=True)


def preparar_sinos():
    for nome, arq, i, f in (("bonsho", "397352", 0.25, 26.0), ("rin", "885478", 0.0, 17.5)):
        dst = INST / f"{nome}.wav"
        if dst.exists(): continue
        x = ler(BAIX / f"{arq}.mp3")[int(i * SR):int(f * SR)]
        g = int(3 * SR); x[-g:] *= np.linspace(1, 0, g)[:, None] ** 2; sf.write(dst, x, SR)


def montar_orquestra(dur):
    preparar_koto(); preparar_shaku(); preparar_sinos()
    o = Orquestra(dur)
    for f in glob.glob(str(INST / "koto_*.wav")):
        o.tab.setdefault("koto", []).append((int(re.search(r"_(\d+)\.wav", f).group(1)), "p", f))
    for f in glob.glob(str(INST / "shaku_*.wav")):
        o.tab.setdefault("shaku", []).append((int(re.search(r"_(\d+)\.wav", f).group(1)), "p", f))
    for f in glob.glob(str(PIANO / "JHPiano_Sus_Close_*_vl[23]_rr1.wav")):
        m = re.search(r"Close_([A-G]#?\d)_vl(\d)", f)
        o.tab.setdefault("piano_g", []).append((midi(m.group(1)), "p" if m.group(2) == "2" else "m", f))
    for f in glob.glob(str(VC / "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/*.wav")):
        o.tab.setdefault("tacas", []).append((midi(re.search(r"_([A-G]#?\d)_", f).group(1)) + 12, "p", f))
    for f in glob.glob(str(VC / "Idiophones/Struck Idiophones/Hand Chimes/sus_*_r01_main.wav")):
        o.tab.setdefault("sinos_mao", []).append((midi(re.search(r"sus_([A-G]#?\d)_", f).group(1)) + 12, "p", f))
    for f in glob.glob(str(CORO / "coro_uh_*.wav")):
        o.tab.setdefault("coro_uh", []).append((int(re.search(r"_(\d+)\.wav", f).group(1)), "p", f))
    o.perc["bonsho"] = [str(INST / "bonsho.wav")]; o.perc["rin"] = [str(INST / "rin.wav")]
    return o


# ---------------------------------------------------------------- harmonia
VOZ = {   # baixo, e as três vozes de cima com condução suave
    "Dm": ("D2", ("A3", "D4", "F4")), "Bb": ("Bb1", ("Bb3", "D4", "F4")), "Gm": ("G2", ("Bb3", "D4", "G4")),
    "A": ("A1", ("A3", "C#4", "E4")), "Asus": ("A1", ("A3", "D4", "E4")), "F": ("F2", ("A3", "C4", "F4")),
    "C": ("C2", ("G3", "C4", "E4")), "Eb": ("Eb2", ("G3", "Bb3", "Eb4")), "D": ("D2", ("A3", "D4", "F#4")),
    "Bm": ("B1", ("B3", "D4", "F#4")), "G": ("G2", ("B3", "D4", "G4")), "Em": ("E2", ("B3", "E4", "G4")),
    "Dm9": ("D2", ("A3", "E4", "F4")), "Bbmaj7": ("Bb1", ("A3", "D4", "F4")), "Gm9": ("G2", ("Bb3", "D4", "A4")),
}
HA = ["Dm", "Bb", "Gm", "A", "Dm", "F", ("Gm", "A"), "Dm"]
HB = ["D", "Bm", "G", "A", "D", "G", ("Em", "A"), "D"]
HC = ["Dm", "Eb", "Dm", "Gm", "Eb", "Asus", "Dm", "Dm"]
HG = ["Dm9", "Bbmaj7", "Gm9", "Asus", "Dm9", "Bbmaj7", ("Gm9", "A"), "Dm"]     # o gelo

# melodias (nota, batidas) — "-" é pausa
MA = [("A4", 1), ("D5", 1), ("E5", 1), ("F5", 1), ("F5", 1.5), ("E5", .5), ("D5", 2), ("D5", 1), ("E5", 1), ("F5", 1),
      ("G5", 1), ("E5", 3), ("-", 1), ("A4", 1), ("D5", 1), ("E5", 1), ("F5", 1), ("A5", 1.5), ("G5", .5), ("F5", 1),
      ("E5", 1), ("D5", 1), ("Bb4", 1), ("A4", 1), ("E5", 1), ("D5", 4)]
MB = [("F#5", 1), ("E5", 1), ("D5", 2), ("B4", 1), ("D5", 1), ("E5", 2), ("D5", 1), ("B4", 1), ("A4", 2), ("B4", 1),
      ("D5", 1), ("E5", 2), ("F#5", 1), ("A5", 1), ("F#5", 1), ("E5", 1), ("D5", 1), ("E5", 1), ("B4", 2), ("A4", 1),
      ("B4", 1), ("E5", 1), ("F#5", .5), ("E5", .5), ("D5", 4)]
MC = [("D4", 2), ("Eb4", 2), ("D4", 4), ("-", 2), ("A4", 1), ("G4", 1), ("Bb4", 4), ("A4", 2), ("G4", 1), ("Eb4", 1),
      ("D4", 4), ("-", 4), ("-", 4)]
# a resposta da shakuhachi (entra nos buracos da melodia)
RA = [("-", 12), ("A4", 1), ("G4", 1), ("F4", 2), ("-", 12), ("D4", 2), ("F4", 1), ("E4", 1)]
RB = [("-", 4), ("A4", 2), ("F#4", 2), ("-", 4), ("E4", 2), ("D4", 2), ("-", 12), ("A4", 2), ("B4", 2)]


def tocar(o, g, mel, t0, vel, pan=0.0, oit=0, modo="toque", din="p", molhado=1.0):
    t = t0
    for n, d in mel:
        if n != "-":
            m = midi(n) + 12 * oit
            if modo == "toque":
                o.toque(g, m, t + rng.uniform(-0.02, 0.03), vel * rng.uniform(0.85, 1.0), pan=pan, din=din,
                        dur=min(d * B + 2.2, 3.8) if g == "koto" else None, molhado=molhado)
            else:
                o.nota(g, m, t, d * B + 0.25, vel * rng.uniform(0.9, 1.0), ataque=0.35, solta=1.2, pan=pan, din=din)
        t += d * B
    return t


def acordes(prog):
    out = []
    for c in prog:
        if isinstance(c, tuple): out += [(x, BAR / len(c)) for x in c]
        else: out.append((c, BAR))
    return out


def cordas(o, prog, t0, vel=0.18, oit_baixo=1, cb=True):
    """um acorde por compasso: violoncelos no baixo, viola e violinos nas três vozes; entram e saem respirando"""
    t = t0
    for c, d in acordes(prog):
        bx, vz = VOZ[c]
        o.nota("vc", midi(bx) + 12 * oit_baixo, t, d + 0.4, vel, ataque=0.9, solta=1.6, pan=-0.3)
        if cb: o.nota("cb", midi(bx) + 12, t, d + 0.4, vel * 0.55, ataque=1.0, solta=1.6, pan=-0.1)
        o.nota("vla", vz[0], t, d + 0.4, vel * 0.85, ataque=0.9, solta=1.6, pan=0.1)
        for k, n in enumerate(vz[1:]):
            o.nota("vlns", n, t, d + 0.4, vel * 0.7, ataque=1.0, solta=1.6, pan=0.25 + 0.2 * k)
        t += d
    return t


def arpejo(o, g, prog, t0, vel=0.35, padrao=(0, 2, 3, 4, 3, 2), passo=1.0, pan=0.15):
    """harpa/piano: as notas do acorde subindo e descendo devagar (0 = baixo uma oitava acima)"""
    t = t0
    for c, d in acordes(prog):
        bx, vz = VOZ[c]; nts = [midi(bx) + 12] + [midi(n) for n in vz] + [midi(vz[0]) + 12, midi(vz[1]) + 12, midi(vz[2]) + 12]
        k = 0; tt = t
        while tt < t + d - 0.05:
            n = nts[padrao[k % len(padrao)]]
            o.toque(g, n, tt + rng.uniform(0, 0.03), vel * (1.0 if k == 0 else 0.75) * rng.uniform(0.85, 1), pan=pan + rng.uniform(-.1, .1))
            tt += passo * B; k += 1
        t += d
    return t


# ---------------------------------------------------------------- efeitos
def softener(x, thr_db=-6.0):
    """amaciador: nenhum estalo passa muito acima da média (sem susto)"""
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9; thr = rms * 10 ** (-thr_db / 20) / 4
    env = maximum_filter1d(np.abs(x).max(1), int(0.01 * SR)); env = sosfilt(butter(1, 30, fs=SR, output="sos"), env)
    g = np.minimum(1.0, thr / (np.abs(env) + 1e-9)); return x * g[:, None]


_sfx = {}


def leito(nome, dur, seed, lp=None, hp=60, macio=True):
    """cama de ambiente gravada: janelas de 8–20 s do arquivo, cruzadas devagar, para nunca repetir igual"""
    if nome not in _sfx:
        x = ler(SFX / f"{nome}.flac"); x = sosfilt(butter(2, hp, "hp", fs=SR, output="sos"), x, axis=0)
        if lp: x = sosfilt(butter(2, lp, fs=SR, output="sos"), x, axis=0)
        if macio: x = softener(x)
        _sfx[nome] = x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    src = _sfx[nome]; r = np.random.default_rng(seed); n = int(dur * SR); out = np.zeros((n, 2), np.float32)
    cf = int(4 * SR); t = 0
    while t < n:
        L = min(int(r.uniform(8, 20) * SR), len(src) - 1); a = int(r.integers(0, max(1, len(src) - L))); p = src[a:a + L].copy()
        q = min(cf, len(p) // 2); e = np.ones(len(p)); e[:q] = np.sin(np.linspace(0, np.pi / 2, q)) ** 2; e[-q:] = e[:q][::-1]
        k = min(len(p), n - t); out[t:t + k] += (p * e[:, None])[:k]; t += len(p) - q
    return out


def evento(buf, nome, t, ganho, seg=None, transp=0.0):
    x = ler(SFX / f"{nome}.flac")
    if seg: x = x[int(seg[0] * SR):int(seg[1] * SR)]
    if transp: x = reamostrar(x, 2 ** (-transp / 12))
    x = softener(x, -9) / (np.abs(x).max() + 1e-9); f = int(0.05 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]
    i = int(t * SR); k = min(len(x), len(buf) - i); buf[i:i + k] += x[:k] * ganho


def env_seg(n, a, b, fi=3.0, fo=3.0):
    """envelope 0→1→0 entre a e b (s) com rampas"""
    t = np.arange(n) / SR; e = np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1); return np.sin(e * np.pi / 2)[:, None] ** 2


# ---------------------------------------------------------------- demo: as seis cores, sem voz
def demo(saida):
    secs = [("abertura", 9 * BAR), ("futon", 8 * BAR), ("gelo", 8 * BAR), ("cascata", 8 * BAR), ("jizo", 8 * BAR), ("mae", 9 * BAR)]
    ini = {}; t = 2.0
    for nome, d in secs: ini[nome] = t; t += d + 2 * B
    dur = t + 8; o = montar_orquestra(dur)

    # ABERTURA — tema A no koto, resposta da shakuhachi, cordas e harpa
    a = ini["abertura"]
    arpejo(o, "harpa", ["Dm"], a, 0.3)
    cordas(o, HA, a + BAR, 0.16); arpejo(o, "harpa", HA, a + BAR, 0.28)
    tocar(o, "koto", MA, a + BAR, 0.55, pan=-0.15)
    tocar(o, "shaku", RA, a + BAR, 0.32, pan=0.2, modo="nota")
    o.golpe("rin", a + 0.5, 0.10)

    # 1 FUTON — o tema A no piano, triste; os dois irmãos = duas vozes que se respondem (glockenspiel alto, koto baixo)
    a = ini["futon"]
    cordas(o, HA, a, 0.13, cb=False)
    tocar(o, "piano_g", MA, a, 0.45, pan=0.05)
    arpejo(o, "piano_g", HA, a, 0.16, padrao=(0, 2, 3, 2), passo=1.0, pan=-0.2)
    for k, tt in enumerate((a + 3 * BAR + 2 * B, a + 7 * BAR + 2 * B)):
        o.toque("glock", "A5", tt, 0.16, pan=0.3); o.toque("glock", "F5", tt + B, 0.14, pan=0.3)       # "irmão…?"
        o.toque("koto", "D5", tt + 2.2 * B, 0.35, pan=-0.3, dur=3.5); o.toque("koto", "A4", tt + 3 * B, 0.32, pan=-0.3, dur=3.5)

    # 2 A MOÇA DO GELO — taças de cristal, harpa, glockenspiel; a shakuhachi canta o tema
    a = ini["gelo"]
    t2 = a
    for c, d in acordes(HG):
        bx, vz = VOZ[c]
        for k, n in enumerate(vz[1:]): o.nota("tacas", midi(n) + 12, t2, d + 0.6, 0.10, ataque=1.2, solta=2.0, pan=-0.4 + 0.8 * k)
        o.nota("vc", midi(bx) + 12, t2, d + 0.4, 0.10, ataque=1.0, solta=1.6, pan=-0.3)
        t2 += d
    arpejo(o, "harpa", HG, a, 0.26, padrao=(1, 2, 3, 5, 6, 5, 3, 2), passo=0.5, pan=0.2)
    tocar(o, "shaku", [(n, d) for n, d in MA], a, 0.34, oit=-1, modo="nota", pan=-0.1)
    for k in range(8):
        o.toque("glock", ["D6", "A5", "E6", "F5", "D6", "A5", "G5", "D6"][k], a + k * BAR + 3 * B, 0.08, pan=0.45)

    # 3 A CASCATA — o mais escuro: cordas graves com o mi♭ da escala miyako, shakuhachi sozinha, koto grave
    a = ini["cascata"]
    cordas(o, HC, a, 0.15, oit_baixo=1)
    tocar(o, "shaku", MC, a + BAR, 0.36, pan=0.1, modo="nota")
    for k, n in enumerate(["D3", "-", "Eb3", "-", "D3", "G2", "Eb3", "A2"]):
        if n != "-": o.toque("koto", n, a + k * BAR + 0.1, 0.35, pan=-0.25, dur=3.8)
    o.golpe("bonsho", a + 4 * BAR, 0.09)
    o.nota("vlns", "Eb6", a + 3 * BAR, 3 * BAR, 0.025, ataque=3.0, solta=3.0, pan=0.5)             # o fio de frio

    # 4 OS SEIS JIZŌ — o tema B, quente: koto e harpa, e o coro de boca fechada (o canto que chega na neve)
    a = ini["jizo"]
    cordas(o, HB, a, 0.13)
    arpejo(o, "harpa", HB, a, 0.26, padrao=(0, 2, 3, 4), passo=1.0)
    tocar(o, "koto", MB, a, 0.5, pan=-0.2)
    tocar(o, "coro_uh", MB[len(MB) // 2:], a + 4 * BAR, 0.10, oit=-1, modo="nota", pan=0.15)
    for k, n in enumerate(["D2", "A1", "G1", "A1", "D2", "G1", "E2", "D2"]):
        o.toque("piano_g", midi(n) + 12, a + k * BAR, 0.18, pan=-0.1)

    # 5 A MÃE QUE COMPRAVA DOCES — a cantiga no piano, a shakuhachi responde, termina em ré maior com o rin
    a = ini["mae"]
    cordas(o, HB + ["D"], a, 0.14)
    tocar(o, "piano_g", MB, a, 0.42)
    arpejo(o, "piano_g", HB, a, 0.15, padrao=(0, 2, 3, 2), passo=1.0, pan=-0.25)
    tocar(o, "shaku", RB, a, 0.3, pan=0.25, modo="nota")
    o.toque("harpa", "D3", a + 8 * BAR, 0.3); o.toque("harpa", "A3", a + 8 * BAR + 0.4, 0.25)
    o.toque("harpa", "F#4", a + 8 * BAR + 0.8, 0.22); o.toque("harpa", "D5", a + 8 * BAR + 1.2, 0.2)
    o.golpe("rin", a + 8 * BAR + 1.6, 0.07)

    mus = C3 / "demo_musica.wav"; o.salvar(str(mus), rev=0.38, corte=dur)
    y, _ = sf.read(str(mus), dtype="float32", always_2d=True); n = len(y)

    # EFEITOS por cena (camas gravadas que entram e saem com a cena)
    fx = np.zeros_like(y)
    def cama(nome, a, b, nivel, seed, **kw):
        fx[:] += leito(nome, n / SR, seed, **kw)[:n] * env_seg(n, a, b) * nivel
    sec = lambda s: (ini[s], ini[s] + dict(secs)[s] + 2 * B)
    cama("c3_vento_interior", 0, sec("futon")[1], 0.05, 1, lp=6000)        # o abrigo: vento no telhado
    cama("c3_fogo_lenha", 0, sec("abertura")[1], 0.035, 2, lp=7000)        # o braseiro
    cama("c3_fervura", 0, sec("abertura")[1], 0.012, 3, lp=3000)           # a chaleira, longe
    cama("c3_vento_pinheiros", *sec("futon"), 0.03, 4, lp=5000)
    cama("c3_nevasca", *sec("gelo"), 0.05, 5, lp=5000)
    cama("c3_cascata", sec("cascata")[0] + 2 * BAR, sec("cascata")[1], 0.045, 6, lp=6000)
    cama("c3_vento_pinheiros", *sec("cascata"), 0.03, 7, lp=4000)
    cama("c3_vento_pinheiros", *sec("jizo"), 0.025, 8, lp=4000)
    cama("c3_vento_interior", *sec("mae"), 0.035, 9, lp=5000)
    cama("c3_fogo_lenha", sec("mae")[0], dur, 0.03, 10, lp=7000)
    evento(fx, "c3_assoalho", ini["futon"] + 2 * BAR, 0.05)
    evento(fx, "c3_porta_correr", ini["gelo"] + 0.5, 0.06)
    for k in range(10):                                                     # passos na neve (O-Katsu no caminho)
        evento(fx, "c3_passos_neve_leve", ini["cascata"] + 0.5 + k * 0.95, 0.05)
    for k in range(8):                                                      # os passos pesados dos Jizō (pedra)
        evento(fx, "c3_passos_neve_lento", ini["jizo"] + 4 * BAR + k * 1.6, 0.06, seg=(0.0, 1.4), transp=-5)

    z = y * 1.0 + fx
    tmp = C3 / "demo_tmp.wav"; sf.write(tmp, z, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    "acompressor=threshold=-24dB:ratio=2.5:attack=80:release=1200:makeup=2,loudnorm=I=-20:TP=-2:LRA=9",
                    "-ar", "48000", str(saida)], check=True)
    print("ok", saida, round(dur, 1), "s")


if __name__ == "__main__":
    if sys.argv[1:2] == ["demo"]: demo(C3 / "trilha_demo.wav")
