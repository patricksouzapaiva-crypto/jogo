"""Nimbolume: Lo-Fi original com instrumentos GRAVADOS (bibliotecas CC0 VCSL, em ~/.cache/vcsl).

Usa piano elétrico FM (TX81Z), piano de armário (Knight), bumbo, caixa e chimbal reais. Por cima vão
baixo sintetizado, chiado de vinil, chuva (video/painel/sons, só leitura), "wow" de fita e filtro abafado.

uso: python3 lofi_real.py saida.wav [--semente=1] [--bpm=72] [--tom=0] [--chuva=0.18]
"""
import glob, math, os, random, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
V = os.path.expanduser("~/.cache/vcsl")
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SONS = f"{RAIZ}/video/painel/sons"
PC = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def arg(nome, padrao):
    return next((type(padrao)(x.split("=", 1)[1]) for x in sys.argv if x.startswith(f"--{nome}=")), padrao)


def ler(p):
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)
    return x


def filtro(x, tipo, f, ordem=2):
    return sosfilt(butter(ordem, f, tipo, fs=SR, output="sos"), x).astype(np.float32)


# ------------------------------------------------------------------ sampler
class Sampler:
    """amostras por nota (midi) e camada de força; transpõe da mais próxima."""

    def __init__(self, arquivos, regex, oitava_extra, cauda=6.0):
        self.am = {}
        for p in arquivos:
            m = re.search(regex, os.path.basename(p))
            if not m:
                continue
            g = m.groupdict()
            nota = (int(g["oit"]) + 1 + oitava_extra) * 12 + PC[g["n"]]
            x = ler(p)[: int(cauda * SR)]
            x = x / (np.abs(x).max() + 1e-9)
            self.am.setdefault(int(g["v"]), {})[nota] = x
        self.camadas = sorted(self.am)

    def nota(self, m, vel, dur, solta=0.35):
        cam = self.camadas[min(len(self.camadas) - 1, int(vel * len(self.camadas)))]
        tab = self.am[cam]
        base = min(tab, key=lambda k: abs(k - m))
        x = tab[base]
        r = 2 ** ((m - base) / 12)
        n = int((dur + solta) * SR)
        idx = np.arange(n) * r
        idx = idx[idx < len(x) - 1]
        y = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
        # soltar a tecla: abafa depois da duração
        k = int(dur * SR)
        if k < len(y):
            y[k:] *= np.exp(-np.arange(len(y) - k) / (solta / 4 * SR)).astype(np.float32)
        return y * vel


class Batida:
    def __init__(self, padrao):
        self.xs = [ler(p) for p in sorted(glob.glob(padrao))]

    def golpe(self, rng, vel):
        x = self.xs[rng.randrange(len(self.xs))]
        return x / (np.abs(x).max() + 1e-9) * vel


def por(buf, x, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x


def reverb(x, seg=1.8, mix=0.22, sem=1):
    rng = np.random.default_rng(sem)
    n = int(seg * SR)
    ir = rng.normal(0, 1, n).astype(np.float32) * np.exp(-np.arange(n) / (seg / 6 * SR)).astype(np.float32)
    ir = filtro(ir, "lowpass", 4500)
    ir /= np.sqrt((ir ** 2).sum())
    w = fftconvolve(x, ir)[: len(x)].astype(np.float32)
    return x * (1 - mix) + w * mix * 2.2


# ------------------------------------------------------------------ música
# acordes sem fundamental (voicings de jazz) + baixo; tom de Dó, transposto por --tom
PROG_A = [("Dm9", 38, [53, 57, 60, 64]), ("G13", 43, [53, 59, 64, 69]),
          ("Cmaj9", 36, [52, 55, 59, 62]), ("Am9", 33, [55, 60, 64, 71])]
PROG_B = [("Fmaj9", 41, [52, 57, 60, 67]), ("Em7", 40, [50, 55, 59, 62]),
          ("Dm9", 38, [53, 57, 60, 64]), ("G7sus", 43, [53, 57, 60, 65])]
# melodia: (passo de 16 avos dentro de 4 compassos, nota, duração em passos)
MEL_A = [(0, 76, 3), (3, 74, 1), (4, 72, 4), (10, 69, 4),
         (18, 71, 2), (20, 74, 3), (24, 76, 6),
         (32, 79, 3), (35, 76, 1), (36, 74, 4), (42, 72, 3),
         (48, 69, 4), (54, 72, 2), (56, 71, 6)]
MEL_B = [(0, 72, 2), (2, 76, 2), (4, 79, 6), (12, 77, 4),
         (16, 76, 3), (19, 74, 1), (20, 71, 6),
         (32, 69, 2), (34, 72, 2), (36, 76, 4), (42, 74, 2), (44, 72, 4),
         (50, 74, 2), (52, 71, 2), (54, 67, 8)]

# forma: (nome, compassos, progressão, partes ligadas)
FORMA = [("intro", 4, PROG_A, {"acordes"}),
         ("A", 8, PROG_A, {"acordes", "bateria", "baixo"}),
         ("B", 8, PROG_B, {"acordes", "bateria", "baixo", "melodia_b"}),
         ("A2", 8, PROG_A, {"acordes", "bateria", "baixo", "melodia_a"}),
         ("pausa", 4, PROG_B, {"acordes", "melodia_b", "chimbal"}),
         ("A3", 8, PROG_A, {"acordes", "bateria", "baixo", "melodia_a"}),
         ("fim", 4, PROG_A, {"acordes"})]


def compor(saida, semente=1, bpm=72, tom=0, chuva=0.18):
    rng = random.Random(semente)
    beat = 60 / bpm
    passo = beat / 4
    swing = passo * 0.22                     # 16 avos "arrastados"
    total_c = sum(c for _, c, _, _ in FORMA)
    dur = total_c * 4 * beat + 4
    N = int(dur * SR)
    teclas, piano, bat, baixo = (np.zeros(N, np.float32) for _ in range(4))
    kicks = []

    fm = Sampler(glob.glob(f"{V}/Electrophones/TX81Z/FM Piano/*.wav"), r"FMPiano_(?P<n>[A-G]#?)(?P<oit>-?\d)_vl(?P<v>\d)", 0)
    kn = Sampler(glob.glob(f"{V}/Chordophones/Zithers/Upright Piano, Knight/Sustains/*.wav"),
                 r"Player_vl(?P<v>\d)_rr1_(?P<n>[A-G]#?)(?P<oit>-?\d)", 1, cauda=5)
    bumbo = Batida(f"{V}/Membranophones/Struck Membranophones/Bass Drum 1/*v2*.wav")
    caixa = Batida(f"{V}/Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_v[24]_*.wav")
    chimbal = Batida(f"{V}/Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_HitC_v[12]_*.wav")
    chimbal_ab = Batida(f"{V}/Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_HitLoose_*.wav")

    def quando(compasso, p16):
        t = 2 + compasso * 4 * beat + p16 * passo
        if p16 % 2 == 1:
            t += swing
        return t + rng.uniform(-0.008, 0.008)          # mão humana

    c0 = 0
    for nome, ncomp, prog, partes in FORMA:
        for c in range(ncomp):
            cc = c0 + c
            acorde, raiz, voz = prog[c % 4]
            voz = [m + tom for m in voz]; raiz += tom
            ultimo = (nome == "fim" and c == ncomp - 1)
            # --- acordes: piano FM com "rolado"; ataque no 1 e repique no "e" do 3
            if "acordes" in partes:
                vel = 0.55 if nome in ("intro", "fim", "pausa") else 0.62
                for k, m in enumerate(voz):
                    d = 4 * beat * (2 if ultimo else 1)
                    por(teclas, fm.nota(m, vel * rng.uniform(.85, 1), d * .96, .6), quando(cc, 0) + k * 0.018)
                if nome not in ("intro", "fim") and c % 2 == 1:
                    for k, m in enumerate(voz[1:]):
                        por(teclas, fm.nota(m + 12 * (k == 2), 0.35, beat * 1.2, .4), quando(cc, 11) + k * 0.012)
            # --- baixo: senoide redonda, no 1 e antecipando o próximo
            if "baixo" in partes:
                for p16, durp, v in ((0, 9, .9), (10, 5, .6), (15, 1, .4)):
                    nt = raiz if p16 < 15 else prog[(c + 1) % 4][1] + tom
                    por(baixo, sino(nt, durp * passo, v), quando(cc, p16))
            # --- bateria boom-bap preguiçosa
            if "bateria" in partes:
                for p16 in (0, 10) + ((7,) if c % 4 == 3 else ()):
                    t = quando(cc, p16); kicks.append(t)
                    por(bat, bumbo.golpe(rng, .95 if p16 == 0 else .75), t)
                for p16 in (4, 12):
                    por(bat, caixa.golpe(rng, .55), quando(cc, p16) + 0.012)
            if "bateria" in partes or "chimbal" in partes:
                for p16 in range(0, 16, 2):
                    v = .30 if p16 % 4 == 0 else .20
                    por(bat, chimbal.golpe(rng, v * rng.uniform(.8, 1.1)), quando(cc, p16 + (1 if p16 % 4 == 2 else 0)))
                if c % 2 == 1:
                    por(bat, chimbal_ab.golpe(rng, .12), quando(cc, 14))
        # --- melodia no piano de armário, em frases de 4 compassos
        for chave, mel in (("melodia_a", MEL_A), ("melodia_b", MEL_B)):
            if chave in partes:
                for bloco in range(0, ncomp, 4):
                    for p, m, d in mel:
                        if rng.random() < 0.08 and bloco:    # pequenas variações nas repetições
                            continue
                        oit = 0 if bloco % 8 == 0 else (12 if rng.random() < .15 else 0)
                        por(piano, kn.nota(m + tom + oit, rng.uniform(.45, .6), d * passo * 1.1, .5),
                            quando(c0 + bloco, p))
        c0 += ncomp

    # ------------------------------------------------------------------ mixagem lo-fi
    teclas = reverb(filtro(teclas, "lowpass", 3800), 2.2, .25, 2)
    piano = reverb(filtro(filtro(piano, "lowpass", 3200), "highpass", 180), 2.6, .32, 3)
    bat = filtro(filtro(bat, "lowpass", 5200), "highpass", 45)
    baixo = filtro(baixo, "lowpass", 300)
    # "sidechain": teclas e baixo abaixam um pouco a cada bumbo
    duck = np.ones(N, np.float32)
    for t in kicks:
        i = int(t * SR); n = int(0.25 * SR)
        if i + n < N:
            duck[i:i + n] = np.minimum(duck[i:i + n], 1 - 0.28 * np.exp(-np.arange(n) / (0.07 * SR)))
    mix = 0.55 * teclas * duck + 0.42 * piano + 0.55 * bat + 0.65 * baixo * duck

    # vinil: chiado + estalos
    r = np.random.default_rng(semente)
    chiado = filtro(r.normal(0, 1, N).astype(np.float32), "bandpass", [900, 6000]) * 0.006
    estalos = np.zeros(N, np.float32)
    for i in r.integers(0, N, int(dur * 7)):
        estalos[i] = r.uniform(-1, 1) * r.uniform(.1, .5)
    estalos = filtro(estalos, "highpass", 1500) * 0.35
    mix += chiado + estalos
    # chuva de fundo (gravação do acervo, em loop)
    if chuva > 0:
        ch = decodificar(f"{SONS}/chuva_interior.mp3")
        ch = np.tile(ch, N // len(ch) + 1)[:N]
        mix += filtro(ch, "lowpass", 6000) * chuva

    # fita: wow & flutter (variação lenta de afinação) + saturação + filtro abafado
    tt = np.arange(N) / SR
    desvio = 0.0025 * np.sin(2 * np.pi * 0.45 * tt) + 0.0006 * np.sin(2 * np.pi * 5.7 * tt)
    mix = np.interp(tt + desvio, tt, mix).astype(np.float32)
    mix = filtro(mix, "lowpass", 9000)
    mix = np.tanh(mix * 1.6) / 1.6
    # entrada e saída suaves
    f_in, f_out = int(2 * SR), int(5 * SR)
    mix[:f_in] *= np.linspace(0, 1, f_in)
    mix[-f_out:] *= np.linspace(1, 0, f_out)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.89
    est = np.stack([mix, np.interp(tt - 0.00035, tt, mix)], 1)        # leve abertura estéreo
    sf.write(saida, est, SR, subtype="PCM_16")
    print(f"ok {saida} {dur:.1f}s")


def sino(m, dur, vel):
    n = int((dur + .15) * SR)
    t = np.arange(n) / SR
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    a = np.minimum(1, t / 0.012) * np.where(t < dur, 1, np.exp(-(t - dur) / 0.05))
    return (np.tanh(x * 1.3) * a * vel * 0.5).astype(np.float32)


def decodificar(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


if __name__ == "__main__":
    compor(sys.argv[1], arg("semente", 1), arg("bpm", 72), arg("tom", 0), arg("chuva", 0.18))
