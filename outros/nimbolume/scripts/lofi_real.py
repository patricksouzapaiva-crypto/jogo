"""Nimbolume: Lo-Fi original SÓ com instrumentos gravados de verdade (nada sintetizado).

Fontes (CC0 e royalty-free, baixadas fora do repositório):
- piano de cauda Steinway B com pedal (VCSL)          -> acordes e melodia
- contrabaixo acústico em pizzicato (VSCO-2)          -> baixo de jazz
- vibrafone com baquetas macias (VCSL)                -> respostas da melodia
- sax tenor com vibrato (VCSL)                        -> frases longas na parte B
- bumbo, aro da caixa (cross-stick) e chimbal (VCSL)  -> batida "boom-bap" preguiçosa
- chuva na janela e chiado de vinil gravados (Sonniss GDC, archive.org) -> ambiente

Como os grandes canais fazem (Lofi Girl, Chillhop): 70 a 85 BPM, acordes de jazz com 7ª e 9ª,
bateria com 2 ou 3 peças e swing "atrasado" (estilo J Dilla), baixo discreto, melodia esparsa,
textura de vinil/fita e um filtro que tira o brilho. Faixas de 2 a 3 min com começo e fim suaves.

uso: python3 lofi_real.py saida.wav [--semente=1] [--bpm=74] [--tom=0]
"""
import glob, os, random, re, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
VCSL = os.path.expanduser("~/.cache/vcsl")
VSCO = os.path.expanduser("~/.cache/vsco")
AMB = "/tmp/claude-0/outros/nimbolume/sons"
PC = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def arg(nome, padrao):
    return next((type(padrao)(x.split("=", 1)[1]) for x in sys.argv if x.startswith(f"--{nome}=")), padrao)


def ler(p, mono=True):
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    if mono:
        x = x.mean(1)
    if sr != SR:
        n = int(len(x) * SR / sr)
        idx = np.linspace(0, len(x) - 1, n)
        x = (np.interp(idx, np.arange(len(x)), x) if mono else
             np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1)).astype(np.float32)
    return x


def filtro(x, tipo, f, ordem=2):
    return sosfilt(butter(ordem, f, tipo, fs=SR, output="sos"), x, axis=0).astype(np.float32)


# ------------------------------------------------------------------ instrumentos gravados
class Sampler:
    """gravações por nota e camada de força; cada nota usa a gravação mais próxima (transposição curta)."""

    def __init__(self, padrao, regex, oit_extra=1, cauda=6.0, ataque_corte=True):
        self.am = {}
        for p in glob.glob(padrao):
            m = re.search(regex, os.path.basename(p))
            if not m:
                continue
            g = m.groupdict()
            nota = (int(g["oit"]) + 1 + oit_extra) * 12 + PC[g["n"]]
            x = ler(p)
            if ataque_corte:                                   # tira o silêncio antes do ataque
                i = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max()))
                x = x[max(0, i - 40):]
            x = x[: int(cauda * SR)]
            x = x / (np.abs(x).max() + 1e-9)
            self.am.setdefault(int(g.get("v") or 1), {}).setdefault(nota, []).append(x)
        self.camadas = sorted(self.am)
        if not self.camadas:
            raise SystemExit(f"sem amostras: {padrao}")

    def nota(self, m, vel, dur, solta=0.4, rng=random):
        cam = self.camadas[min(len(self.camadas) - 1, int(vel * len(self.camadas)))]
        tab = self.am[cam]
        base = min(tab, key=lambda k: abs(k - m))
        x = rng.choice(tab[base])
        r = 2 ** ((m - base) / 12)
        n = int((dur + solta) * SR)
        idx = np.arange(n) * r
        idx = idx[idx < len(x) - 1]
        y = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
        k = int(dur * SR)
        if k < len(y):                                         # soltar a tecla / abafar a corda
            y[k:] *= np.exp(-np.arange(len(y) - k) / (solta / 5 * SR)).astype(np.float32)
        return y * vel


class Batida:
    def __init__(self, padrao, corta=None):
        self.xs = []
        for p in sorted(glob.glob(padrao)):
            x = ler(p)
            i = int(np.argmax(np.abs(x) > 0.05 * np.abs(x).max()))
            x = x[max(0, i - 20):]
            if corta:                                          # encurta (bumbo de orquestra vira bumbo de bateria)
                n = int(corta * SR)
                x = x[:n] * np.exp(-np.arange(min(n, len(x))) / (corta / 3 * SR)).astype(np.float32)
            self.xs.append(x / (np.abs(x).max() + 1e-9))
        if not self.xs:
            raise SystemExit(f"sem amostras: {padrao}")

    def golpe(self, rng, vel):
        return rng.choice(self.xs) * vel


def por(buf, x, t):
    i = int(t * SR)
    if 0 <= i < len(buf):
        x = x[: len(buf) - i]
        buf[i:i + len(x)] += x


def sala(x, seg, mix, sem):
    """reverberação de sala pequena (resposta por convolução)."""
    rng = np.random.default_rng(sem)
    n = int(seg * SR)
    ir = rng.normal(0, 1, n).astype(np.float32) * np.exp(-np.arange(n) / (seg / 6.5 * SR)).astype(np.float32)
    ir[: int(0.012 * SR)] = 0                                   # pré-atraso
    ir = filtro(ir, "lowpass", 3500)
    ir /= np.sqrt((ir ** 2).sum())
    return x * (1 - mix) + fftconvolve(x, ir)[: len(x)].astype(np.float32) * mix * 1.8


def ambiente(nome, N):
    x = ler(f"{AMB}/{nome}", mono=False)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    reps = N // (len(x) - int(SR)) + 2
    # emenda as repetições com cruzamento de 1 s para não "pular"
    cf = int(SR)
    out = np.zeros((reps * (len(x) - cf) + cf, 2), np.float32)
    rampa = np.linspace(0, 1, cf, dtype=np.float32)[:, None]
    for k in range(reps):
        y = x.copy()
        if k:
            y[:cf] *= rampa
        y[-cf:] *= rampa[::-1]
        out[k * (len(x) - cf):k * (len(x) - cf) + len(x)] += y
    return out[:N]


# ------------------------------------------------------------------ harmonia e forma
# (nome, baixo, vozes da mão direita) — acordes de jazz com 7ª/9ª, vozes próximas no meio do teclado
PROGS = {
    "desce": [("Fmaj9", 41, [57, 60, 64, 67]), ("Em9", 40, [55, 59, 62, 66]),
              ("Dm9", 38, [53, 57, 60, 64]), ("Cmaj9", 36, [52, 55, 59, 62])],
    "ii_v": [("Dm9", 38, [53, 57, 60, 64]), ("G13", 43, [53, 59, 64, 69]),
             ("Cmaj9", 36, [52, 55, 59, 62]), ("A7b13", 45, [55, 61, 65, 67])],
    "sonho": [("Am9", 45, [55, 59, 60, 64]), ("Fmaj7#11", 41, [57, 59, 64, 65]),
              ("Cmaj9", 36, [52, 55, 59, 62]), ("G6", 43, [52, 55, 59, 62])],
}
ESCALA = [60, 62, 64, 67, 69, 72, 74, 76, 79]                 # pentatônica de Dó (soa bem em todos)


def frase(rng, nota_alvo, compassos=2):
    """melodia curta e cantável: poucas notas, respiros longos, termina numa nota do acorde."""
    out, p = [], 0
    pos = min(range(len(ESCALA)), key=lambda i: abs(ESCALA[i] - nota_alvo))
    total = compassos * 16
    while p < total - 4:
        d = rng.choice([2, 2, 3, 4, 4, 6])
        out.append((p, ESCALA[pos], d))
        pos = max(0, min(len(ESCALA) - 1, pos + rng.choice([-2, -1, -1, 1, 1, 2, 0])))
        p += d + rng.choice([0, 0, 1, 2, 4])
    return out


def compor(saida, semente=1, bpm=74, tom=0):
    rng = random.Random(semente)
    beat = 60 / bpm
    passo = beat / 4
    swing = passo * 0.30                                     # 16 avos atrasados (~58%)
    nomes = list(PROGS)
    prog_a = PROGS[nomes[semente % 3]]
    prog_b = PROGS[nomes[(semente + 1) % 3]]
    forma = [("intro", 4, prog_a, {"piano"}),
             ("A", 8, prog_a, {"piano", "baixo", "bateria", "mel_piano"}),
             ("B", 8, prog_b, {"piano", "baixo", "bateria", "mel_vibra"}),
             ("C", 8, prog_a, {"piano", "baixo", "bateria", "mel_sax"}),
             ("pausa", 4, prog_b, {"piano", "mel_vibra", "chimbal"}),
             ("A2", 8, prog_a, {"piano", "baixo", "bateria", "mel_piano"}),
             ("fim", 4, prog_a, {"piano"})]
    total_c = sum(c for _, c, _, _ in forma)
    dur = 1.5 + total_c * 4 * beat + 6
    N = int(dur * SR)
    pista = {k: np.zeros(N, np.float32) for k in ("piano", "mel", "vibra", "sax", "baixo", "bat")}
    kicks = []

    print("carregando gravações…", flush=True)
    piano = Sampler(f"{VCSL}/Chordophones/Zithers/Grand Piano, Steinway B/Sus/*_rr1.wav",
                    r"Close_(?P<n>[A-G]#?)(?P<oit>-?\d)_vl(?P<v>\d)", cauda=7)
    baixo = Sampler(f"{VSCO}/Strings/Solo Contrabass/Pizz/*.wav", r"Pizz_(?P<n>[A-G]#?)(?P<oit>-?\d)_v(?P<v>\d)", cauda=3)
    vibra = Sampler(f"{VCSL}/Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/*.wav",
                    r"soft_(?P<n>[A-G]#?)(?P<oit>-?\d)_v(?P<v>\d)", cauda=5)
    sax = Sampler(f"{VCSL}/Aerophones/Reed Aerophones/Tenor Saxophone/Vibrato/*.wav",
                  r"Main_(?P<n>[A-G]#?)(?P<oit>-?\d)_var(?P<v>\d)", cauda=6)
    sax.am = {1: {k: v for cam in sax.am.values() for k, v in cam.items()}}; sax.camadas = [1]
    bumbo = Batida(f"{VCSL}/Membranophones/Struck Membranophones/Bass Drum 1/*v[23]*.wav", corta=0.45)
    aro = Batida(f"{VCSL}/Membranophones/Struck Membranophones/Snare Drum, Modern 3/Snare4_Xstick_*.wav")
    caixa = Batida(f"{VCSL}/Membranophones/Struck Membranophones/Snare Drum, Modern 3/Snare4_taps_*.wav")
    chimbal = Batida(f"{VCSL}/Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_HitC_v[12]_*.wav")
    chimbal_ped = Batida(f"{VCSL}/Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_Close_*.wav")

    def quando(c, p16, atraso=0.0):
        t = 1.5 + c * 4 * beat + p16 * passo + atraso
        if p16 % 2 == 1:
            t += swing
        return t + rng.gauss(0, 0.006)                          # mão humana

    c0 = 0
    for nome, ncomp, prog, partes in forma:
        for c in range(ncomp):
            cc = c0 + c
            _, raiz, voz = prog[c % 4]
            voz = [m + tom for m in voz]; raiz += tom
            prox_raiz = prog[(c + 1) % 4][1] + tom
            ultimo = nome == "fim" and c == ncomp - 1
            # --- piano: acorde "rolado" no 1; no compasso par, repique leve antecipando
            if "piano" in partes:
                v = rng.uniform(.30, .38) if nome in ("intro", "fim", "pausa") else rng.uniform(.36, .44)
                d = 4 * beat * (2.5 if ultimo else 1) - 0.05
                for k, m in enumerate(voz):
                    por(pista["piano"], piano.nota(m, v * rng.uniform(.9, 1.05), d, .8, rng), quando(cc, 0) + k * 0.022)
                por(pista["piano"], piano.nota(raiz + 12, v * .8, d, .8, rng), quando(cc, 0) - 0.01)
                if nome not in ("intro", "fim") and c % 2 == 1:
                    for k, m in enumerate(voz[1:]):
                        por(pista["piano"], piano.nota(m, v * .55, beat * 1.4, .5, rng), quando(cc, 10) + k * 0.015)
            # --- contrabaixo: fundamental no 1, quinta/oitava, nota de aproximação no 4
            if "baixo" in partes:
                quinta = raiz + 7 if raiz + 7 <= 52 else raiz - 5
                aprox = prox_raiz + rng.choice([-1, 1, 2])
                for p16, m, d, v in ((0, raiz, 6 * passo, .85), (6, raiz, 2 * passo, .5),
                                     (8, quinta, 4 * passo, .65), (14, aprox, 2 * passo, .55)):
                    por(pista["baixo"], baixo.nota(m - 12, v, d, .15, rng), quando(cc, p16))
            # --- bateria: bumbo, aro da caixa atrasado e chimbal com swing
            if "bateria" in partes:
                padrao = [0, 7, 10] if c % 4 == 3 else [0, 10]
                for p16 in padrao:
                    t = quando(cc, p16); kicks.append(t)
                    por(pista["bat"], bumbo.golpe(rng, .9 if p16 == 0 else .6), t)
                for p16 in (4, 12):
                    por(pista["bat"], aro.golpe(rng, rng.uniform(.55, .65)), quando(cc, p16, 0.018))
                if c % 2 == 1:
                    por(pista["bat"], caixa.golpe(rng, .18), quando(cc, 15, 0.01))
            if "bateria" in partes or "chimbal" in partes:
                for p16 in range(0, 16, 2):
                    v = .26 if p16 % 4 == 0 else .17
                    por(pista["bat"], chimbal.golpe(rng, v * rng.uniform(.8, 1.15)), quando(cc, p16, 0.004))
                if rng.random() < .5:
                    por(pista["bat"], chimbal_ped.golpe(rng, .10), quando(cc, 7))
        # --- melodias, em frases de 2 compassos com respiro de 2
        for bloco in range(0, ncomp, 4):
            alvo = prog[0][2][-1] + 12
            if "mel_piano" in partes:
                for p, m, d in frase(rng, alvo):
                    por(pista["mel"], piano.nota(m + tom, rng.uniform(.42, .52), d * passo * 1.3, .6, rng),
                        quando(c0 + bloco, p))
            if "mel_vibra" in partes:
                for p, m, d in frase(rng, alvo - 5):
                    por(pista["vibra"], vibra.nota(m + tom, rng.uniform(.45, .6), d * passo * 2, 1.2, rng),
                        quando(c0 + bloco, p))
            if "mel_sax" in partes and bloco % 8 == 0:
                for p, m, d in frase(rng, alvo - 12, 3):
                    por(pista["sax"], sax.nota(m + tom - 12, .55, max(d, 3) * passo * 1.6, .35, rng),
                        quando(c0 + bloco, p))
        c0 += ncomp

    # ------------------------------------------------------------------ mixagem
    print("mixando…", flush=True)
    p = pista
    # piano "de feltro": sem brilho, com corpo; sala pequena
    pn = sala(filtro(filtro(p["piano"] + p["mel"] * 1.1, "lowpass", 4200), "highpass", 90), 1.6, .22, 1)
    vb = sala(filtro(p["vibra"], "lowpass", 5000), 2.2, .30, 2)
    sx = sala(filtro(filtro(p["sax"], "lowpass", 3800), "highpass", 140), 1.8, .28, 3)
    bx = filtro(filtro(p["baixo"], "lowpass", 900), "highpass", 35)
    bt = filtro(filtro(p["bat"], "lowpass", 6500), "highpass", 40)
    bt = np.tanh(bt * 1.8) / 1.8                               # "cola" a bateria (saturação leve)
    # o bumbo abre espaço: piano e baixo baixam de leve a cada batida
    duck = np.ones(N, np.float32)
    for t in kicks:
        i = int(t * SR); n = int(0.3 * SR)
        if i + n < N:
            duck[i:i + n] = np.minimum(duck[i:i + n], 1 - 0.22 * np.exp(-np.arange(n) / (0.09 * SR)))
    mix = pn * .80 * duck + vb * .55 + sx * .42 + bx * .95 * duck + bt * .62
    # estéreo: piano levemente aberto, vibrafone à direita, sax à esquerda
    est = np.stack([mix + sx * .10, mix + vb * .10], 1)
    est[:, 0] += np.roll(pn, int(0.0006 * SR)) * .05
    est[:, 1] += np.roll(pn, -int(0.0006 * SR)) * .05
    # ambiente gravado: chuva na janela e vinil
    est += ambiente("chuva_janela.flac", N) * 0.10
    vin = ambiente("vinil.flac", N) + ambiente("crackle.flac", N) * .5
    est += filtro(vin, "highpass", 300) * 0.16
    # fita: variação de afinação bem leve + tirar o "digital" do topo
    tt = np.arange(N) / SR
    desvio = 0.0011 * np.sin(2 * np.pi * 0.35 * tt) + 0.0002 * np.sin(2 * np.pi * 4.5 * tt)
    est = np.stack([np.interp(tt + desvio, tt, est[:, c]) for c in range(2)], 1).astype(np.float32)
    est = filtro(est, "lowpass", 11000)
    est = np.tanh(est * 1.2) / 1.2
    fi, fo = int(2.5 * SR), int(6 * SR)
    est[:fi] *= np.linspace(0, 1, fi)[:, None]
    est[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    est = est / (np.abs(est).max() + 1e-9) * 0.89
    sf.write(saida, est, SR, subtype="PCM_16")
    print(f"ok {saida} {dur:.1f}s")


if __name__ == "__main__":
    compor(sys.argv[1], arg("semente", 1), arg("bpm", 74), arg("tom", 0))
