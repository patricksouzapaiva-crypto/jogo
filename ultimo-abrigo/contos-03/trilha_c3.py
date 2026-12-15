"""Contos do Abrigo #3 — Contos de Inverno — TRILHA e EFEITOS (15/12).

Usuário (15/12): "trilha sonora e efeitos sonoros de altíssima qualidade, esses episódios o maior foco é no som, são
pra dormir e relaxar" + "sempre instrumentos reais e uma composição de verdade, não só sons contínuos e sem sentido"
+ (v2) "esses episódios a trilha deve ser com instrumentos JAPONESES sempre".

REGRA: só instrumentos japoneses, só gravações de instrumento de verdade (nada sintetizado, nada "processado"), e
MÚSICA composta: melodias escritas nota a nota, o baixo e os acordes do koto andando a cada compasso, a shakuhachi
respondendo. É a formação do SANKYOKU (o trio clássico japonês): koto, shakuhachi e shamisen. Andamento de ninar
(54 bpm). Sem susto: nada de ataque forte; volume quase constante (amaciador + compressor lento).

INSTRUMENTOS (todos gravados, todos CC0):
  koto        Freesound 364807, 365215, 365242 (RutgerMuller): um koto de verdade gravado em casa (Zoom H2n); cada
              nota pinçada sozinha é recortada, medida e afinada (o koto está na escala miyako; ~300 notas limpas)
  shakuhachi  Freesound 159550 ("Shakuhachi, 12 samples"): 12 notas longas gravadas (Sol#3 a Dó#6), com o sopro
              e a oscilação natural de uma flauta tocada; as notas do meio são feitas da vizinha mais próxima
              (rubberband, formantes preservados, no máx. 2 semitons)
  shamisen    Freesound 365262 (RutgerMuller): notas graves pinçadas
  bonshō      Freesound 397352 (Vurca) e rin 885478 (JRVisuals): UM toque cada no episódio, baixo
(v1 usava um "koto" do Freesound 565444 que é de SINTETIZADOR, e shakuhachis "transformadas" do PhonosUPF: saíram.)

TEMAS (escalas japonesas em ré):
  A  "Canção de Inverno" (miyako-bushi: ré mi♭ sol lá si♭) — abertura, futon, moça do gelo
  B  "Cantiga" (yo: ré mi sol lá si) — o calor: os Jizō, a mãe
  C  "A Cascata" (miyako grave, o mi♭ insistente) — o conto mais escuro
  O baixo do koto e os acordes (quinta/quarta + oitava, tocados juntos ou arpejados) mudam a cada compasso.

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

C3 = Path("/tmp/claude-0/contos3"); BAIX = C3 / "baixados"; BAIX2 = C3 / "baixados2"; SFX = C3 / "sfx"; INST = C3 / "inst2"
B = 60 / 54                     # uma batida (s)
BAR = 4 * B
rng = np.random.default_rng(1203)


def ler(arq, sr=SR, mono=False):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1" if mono else "2", "-ar", str(sr), "-f", "wav", "-"],
                       capture_output=True, check=True).stdout
    return sf.read(io.BytesIO(b), dtype="float32", always_2d=not mono)[0]


def f0(seg, lo=60, hi=1500):
    seg = seg - seg.mean(); n = len(seg); X = np.fft.rfft(seg * np.hanning(n), 2 * n); r = np.fft.irfft(np.abs(X) ** 2)[:n]
    r /= r[0] + 1e-12; a, b = int(SR / hi), int(SR / lo); k = a + np.argmax(r[a:b])
    for d in (2, 3):                     # prefere a oitava de cima se ela for quase tão forte (erro de oitava)
        kk = k // d
        if kk > a and r[kk - 3:kk + 4].max() > 0.9 * r[k]: k = kk - 3 + np.argmax(r[kk - 3:kk + 4])
    return SR / k, r[k]


def rubber(x, st):
    """muda a altura sem mudar a duração (rubberband, alta qualidade, formantes preservados)"""
    if abs(st) < 0.03: return x
    t1, t2 = C3 / "_rb_in.wav", C3 / "_rb_out.wav"; sf.write(t1, x, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(t1), "-af",
                    f"rubberband=pitch={2 ** (st / 12):.6f}:formant=preserved:pitchq=quality", str(t2)], check=True)
    return sf.read(t2, dtype="float32", always_2d=True)[0]


# ---------------------------------------------------------------- preparo dos instrumentos gravados
def pincadas(arq, gap_min, conf_min):
    """notas pinçadas sozinhas numa gravação: (início, duração livre, midi exato medido, nível)"""
    x = ler(arq); m = x.mean(1); h = int(0.01 * SR)
    e = np.sqrt(np.convolve(m ** 2, np.ones(h) / h, "valid")[::h]) + 1e-9; db = 20 * np.log10(e); on = []
    for i in range(6, len(db)):
        if db[i] - db[i - 6] > 10 and db[i] > db.max() - 35 and (not on or i - on[-1] > 15): on.append(i)
    on.append(len(db)); out = []
    for a, b in zip(on[:-1], on[1:]):
        if (b - a) * 0.01 < gap_min: continue
        p = a + int(np.argmax(db[a:a + 8])); t = p * 0.01
        fr, c = f0(m[int((t + 0.06) * SR):int((t + 0.36) * SR)])
        if c < conf_min: continue
        out.append((a * 0.01, (b - a) * 0.01, 69 + 12 * np.log2(fr / 440), db[p]))
    return x, out


def preparar_koto():
    """o koto real: de cada altura, a nota pinçada mais limpa (mais tempo soando sozinha), afinada no semitom"""
    if len(glob.glob(str(INST / "koto_*.wav"))) >= 15: return
    INST.mkdir(parents=True, exist_ok=True); melhor = {}
    for arq in ("364807", "365215", "365242"):
        x, ps = pincadas(BAIX2 / f"{arq}.mp3", 1.6, 0.93)
        for t, livre, mm, nv in ps:
            alvo = int(round(mm)); nota = (min(livre, 4.2), -abs(mm - alvo), nv)
            if alvo not in melhor or nota > melhor[alvo][0]: melhor[alvo] = (nota, arq, t, livre, mm)
    for alvo, (_, arq, t, livre, mm) in melhor.items():
        x = ler(BAIX2 / f"{arq}.mp3")[int((t - 0.01) * SR):int((t + min(livre, 4.2) - 0.05) * SR)]
        x = rubber(x, alvo - mm); f = int(min(0.6, len(x) / SR / 3) * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
        g = int(0.004 * SR); x[:g] *= np.linspace(0, 1, g)[:, None]
        sf.write(INST / f"koto_{alvo}.wav", x, SR)
    print("koto:", sorted(melhor))


SHAKU = [(0.05, 6.98), (8.94, 15.83), (17.83, 25.18), (27.17, 31.53), (33.5, 37.78), (39.77, 43.98), (45.95, 50.08),
         (52.03, 56.08), (58.05, 63.73), (72.9, 78.88)]          # as notas longas de 159550 (ataque → fim)


def preparar_shaku():
    if len(glob.glob(str(INST / "shaku_*.wav"))) >= 25: return
    x = ler(BAIX2 / "159550.mp3"); m = x.mean(1); fonte = {}
    for a, b in SHAKU:
        fr, _ = f0(m[int((a + 1.0) * SR):int((a + 1.5) * SR)], 150, 1500); mm = 69 + 12 * np.log2(fr / 440)
        s = x[int(max(0, a - 0.03) * SR):int((b + 0.25) * SR)].copy()
        f = int(0.8 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None] ** 2; fonte[mm] = s
    for alvo in range(55, 87):
        mm = min(fonte, key=lambda q: abs(q - alvo))
        if abs(mm - alvo) > 2.6: continue
        sf.write(INST / f"shaku_{alvo}.wav", rubber(fonte[mm], alvo - mm), SR)


def preparar_shamisen():
    if len(glob.glob(str(INST / "shami_*.wav"))) >= 3: return
    x, ps = pincadas(BAIX2 / "365262.mp3", 0.7, 0.9); melhor = {}
    for t, livre, mm, nv in ps:
        alvo = int(round(mm))
        if alvo < 60 and (alvo not in melhor or livre > melhor[alvo][1]): melhor[alvo] = (t, livre, mm)
    for alvo, (t, livre, mm) in melhor.items():
        s = x[int((t - 0.01) * SR):int((t + min(livre, 2.5)) * SR)]; s = rubber(s, alvo - mm)
        f = int(0.4 * SR); s[-f:] *= np.linspace(1, 0, f)[:, None] ** 2; sf.write(INST / f"shami_{alvo}.wav", s, SR)
    print("shamisen:", sorted(melhor))


def preparar_sinos():
    for nome, arq, i, f in (("bonsho", "397352", 0.25, 26.0), ("rin", "885478", 0.0, 17.5)):
        dst = INST / f"{nome}.wav"
        if dst.exists(): continue
        x = ler(BAIX / f"{arq}.mp3")[int(i * SR):int(f * SR)]
        g = int(3 * SR); x[-g:] *= np.linspace(1, 0, g)[:, None] ** 2; sf.write(dst, x, SR)


def montar_orquestra(dur):
    INST.mkdir(parents=True, exist_ok=True)
    preparar_koto(); preparar_shaku(); preparar_shamisen(); preparar_sinos()
    o = Orquestra(dur); o.tab = {}                                 # só os japoneses
    for g in ("koto", "shaku", "shami"):
        for f in glob.glob(str(INST / f"{g}_*.wav")):
            o.tab.setdefault(g, []).append((int(re.search(r"_(\d+)\.wav", f).group(1)), "p", f))
    o.perc = {"bonsho": [str(INST / "bonsho.wav")], "rin": [str(INST / "rin.wav")]}
    return o


# ---------------------------------------------------------------- a música
MIY = [50, 51, 55, 57, 58]           # ré mi♭ sol lá si♭ (miyako-bushi)
YO = [50, 52, 55, 57, 59]            # ré mi sol lá si (yo)


def na_escala(n, esc):
    return any((n - e) % 12 == 0 for e in esc)


def par(raiz, esc):
    """o "acorde" do koto: a raiz com a quinta (ou a quarta, se a quinta não estiver na escala) e a oitava"""
    q = raiz + 7 if na_escala(raiz + 7, esc) else raiz + 5
    return [raiz, q, raiz + 12]


# melodias (nota, batidas) — "-" é pausa
MA = [("A4", 1), ("Bb4", 1), ("A4", 1), ("G4", 1), ("A4", 2), ("D5", 2), ("Eb5", 1), ("D5", 1), ("Bb4", 1), ("A4", 1),
      ("G4", 4), ("A4", 1), ("Bb4", 1), ("D5", 1), ("Eb5", 1), ("D5", 1.5), ("Bb4", .5), ("A4", 2), ("G4", 1), ("A4", 1),
      ("Bb4", 1), ("G4", 1), ("D4", 4)]
BA = ["D2", "G2", "Eb2", "G2", "D2", "Bb1", ("G2", "A2"), "D2"]
MB = [("D5", 1), ("E5", 1), ("G5", 2), ("E5", 1), ("D5", 1), ("B4", 2), ("A4", 1), ("B4", 1), ("D5", 1), ("E5", 1),
      ("D5", 4), ("G5", 1), ("E5", 1), ("D5", 2), ("B4", 1), ("A4", 1), ("B4", 2), ("D5", 1), ("B4", 1), ("A4", 1),
      ("E4", 1), ("D4", 4)]
BB = ["D2", "G2", "A2", "D2", "G2", "E2", ("A2", "A2"), "D2"]
MC = [("D4", 2), ("Eb4", 2), ("D4", 4), ("-", 2), ("A4", 1), ("G4", 1), ("Bb4", 4), ("A4", 2), ("G4", 1), ("Eb4", 1),
      ("D4", 4), ("-", 4), ("-", 4)]
BC = ["D2", "Eb2", "D2", "G2", "Eb2", "A2", "D2", "D2"]
# a resposta da shakuhachi (entra nos buracos da melodia do koto)
RA = [("-", 12), ("D5", 1), ("Bb4", 1), ("A4", 2), ("-", 12), ("G4", 2), ("A4", 1), ("D4", 1)]
RB = [("-", 4), ("A4", 2), ("G4", 2), ("-", 4), ("E4", 2), ("D4", 2), ("-", 12), ("A4", 2), ("B4", 2)]


def tocar(o, g, mel, t0, vel, pan=0.0, oit=0, modo="toque"):
    t = t0
    for n, d in mel:
        if n != "-":
            m = midi(n) + 12 * oit
            if modo == "toque":
                o.toque(g, m, t + rng.uniform(-0.02, 0.03), vel * rng.uniform(0.85, 1.0), pan=pan, dur=min(d * B + 2.0, 4.0))
            else:
                o.nota(g, m, t, d * B + 0.3, vel * rng.uniform(0.9, 1.0), ataque=0.12, solta=1.0, pan=pan)
        t += d * B
    return t


def compassos(baixos):
    out = []
    for c in baixos:
        if isinstance(c, tuple): out += [(x, BAR / len(c)) for x in c]
        else: out.append((c, BAR))
    return out


def koto_acomp(o, baixos, esc, t0, vel=0.32, estilo="ninar", pan=-0.25):
    """o segundo koto: o baixo no tempo 1 e o "acorde" (raiz, quinta, oitava) arpejado no tempo 2½, como no sōkyoku;
    estilo 'ondas': o acorde sobe e desce em colcheias lentas (o gelo, a mãe)"""
    t = t0
    for c, d in compassos(baixos):
        r = midi(c); o.toque("koto", r + 12, t + 0.02, vel, pan=pan, dur=4.0)
        nts = [n + 12 for n in par(r + 12, esc)]
        if estilo == "ninar":
            for k, n in enumerate(nts):
                o.toque("koto", n, t + 1.5 * B + k * 0.09 * B, vel * 0.7, pan=pan + 0.1, dur=3.0)
        else:
            seq = nts + [nts[1] + 12 if na_escala(nts[1] + 12, esc) else nts[2], nts[2], nts[1]]
            for k in range(int(round(d / (B / 2))) - 1):
                o.toque("koto", seq[k % len(seq)], t + (k + 1) * B / 2, vel * 0.55, pan=pan + 0.15, dur=2.5)
        t += d
    return t


def shamisen_baixo(o, baixos, t0, vel=0.35, pan=-0.05, batidas=(0,)):
    t = t0
    for c, d in compassos(baixos):
        for b in batidas:
            if b * B < d: o.toque("shami", midi(c) + 12, t + b * B, vel, pan=pan, dur=2.4)
        t += d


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

    # ABERTURA — o tema A no koto, o segundo koto no baixo e nos acordes, a shakuhachi responde
    a = ini["abertura"]
    o.golpe("rin", a + 0.3, 0.09)
    koto_acomp(o, ["D2"], MIY, a + 0.2, 0.28)
    koto_acomp(o, BA, MIY, a + BAR, 0.30)
    tocar(o, "koto", MA, a + BAR, 0.55, pan=0.15)
    tocar(o, "shaku", RA, a + BAR, 0.30, pan=0.3, modo="nota")

    # 1 O FUTON — a shakuhachi canta o tema A, devagar e triste; o koto só acompanha.
    # Os dois irmãos: duas notas que se perguntam e se respondem, no koto agudo e no koto grave.
    a = ini["futon"]
    koto_acomp(o, BA, MIY, a, 0.24)
    tocar(o, "shaku", MA, a, 0.34, pan=0.1, modo="nota")
    for tt in (a + 3 * BAR + 2 * B, a + 7 * BAR + 2 * B):
        o.toque("koto", "A5", tt, 0.22, pan=0.35); o.toque("koto", "G5", tt + B, 0.2, pan=0.35)          # "irmão…?"
        o.toque("koto", "D4", tt + 2.2 * B, 0.26, pan=-0.35); o.toque("koto", "A3", tt + 3 * B, 0.24, pan=-0.35)

    # 2 A MOÇA DO GELO — o koto em ondas agudas (gotas de gelo), a shakuhachi no agudo, o tema A em harmônicos
    a = ini["gelo"]
    koto_acomp(o, BA, MIY, a, 0.26, estilo="ondas", pan=0.2)
    tocar(o, "shaku", MA, a, 0.28, pan=-0.2, oit=0, modo="nota")
    for k, n in enumerate(["D6", "A5", "Bb5", "G5", "D6", "A5", "G5", "D6"]):
        o.toque("koto", n, a + k * BAR + 3.2 * B, 0.12, pan=0.5, dur=3.0)

    # 3 A CASCATA — o mais escuro: a shakuhachi sozinha no grave, o shamisen e o koto graves batendo o mi♭
    a = ini["cascata"]
    shamisen_baixo(o, BC, a, 0.32)
    for k, n in enumerate(["D3", "-", "Eb3", "-", "D3", "G2", "Eb3", "A2"]):
        if n != "-": o.toque("koto", n, a + k * BAR + 2 * B, 0.3, pan=-0.3, dur=4.0)
    tocar(o, "shaku", MC, a + BAR, 0.36, pan=0.15, modo="nota")
    o.golpe("bonsho", a + 4 * BAR, 0.08)

    # 4 OS SEIS JIZŌ — a "Cantiga" (yo) no koto, o shamisen marcando devagar (o passo dos Jizō na neve),
    # a shakuhachi entra na segunda metade (o canto que chega)
    a = ini["jizo"]
    koto_acomp(o, BB, YO, a, 0.26)
    shamisen_baixo(o, BB, a, 0.22, batidas=(0, 2))
    tocar(o, "koto", MB, a, 0.52, pan=0.15)
    tocar(o, "shaku", [("-", 16)] + RB[8:] + [("D5", 2), ("B4", 2), ("A4", 4)], a, 0.3, pan=0.3, modo="nota")

    # 5 A MÃE QUE COMPRAVA DOCES — a "Cantiga" na shakuhachi (o acalanto), o koto em ondas suaves,
    # fecha num acorde de ré (yo) arpejado no koto e o rin
    a = ini["mae"]
    koto_acomp(o, BB + ["D2"], YO, a, 0.24, estilo="ondas")
    tocar(o, "shaku", MB, a, 0.34, pan=0.1, modo="nota")
    for k, n in enumerate(["D3", "A3", "D4", "E4", "A4", "B4", "D5"]):
        o.toque("koto", n, a + 8 * BAR + k * 0.35, 0.3 - 0.02 * k, pan=-0.2 + 0.07 * k, dur=4.0)
    o.golpe("rin", a + 8 * BAR + 3.0, 0.07)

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
