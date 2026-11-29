"""Lo-fi relaxante gerado por código, em LOOP PERFEITO (o fim emenda no começo, inclusive as caudas das notas).
Piano elétrico + melodia suave + baixo + bateria leve com swing + chiado de vinil + ambiente opcional (água, pássaros).
Uso: python3 lofi.py saida.wav --segundos=12 [--semente=3] [--tom=0] [--ambiente=agua|riacho|passaros|nada]"""
import math, random, subprocess, sys
import numpy as np

SR = 44100


def arg(nome, padrao):
    return next((type(padrao)(x.split("=", 1)[1]) for x in sys.argv if x.startswith(f"--{nome}=")), padrao)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, ataque, tau):
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    a = int(ataque * SR)
    if a:
        e[:a] *= np.linspace(0, 1, a)
    return e


def epiano(m, dur, vel, rng):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m) * (1 + rng.uniform(-0.0015, 0.0015))
    s = (np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.4)
         + 0.08 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.15))
    s *= 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)  # tremolo de Rhodes
    return s * env(n, 0.008, 1.4) * vel


def lowpass_circ(x, fc):
    """Filtro aplicado como se o sinal fosse infinito e periódico (não cria emenda no ponto do loop)."""
    n = len(x)
    return lowpass(np.concatenate([x, x, x]), fc)[n:2 * n]


def lowpass(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def gerar(seg, semente, tom, ambiente):
    rng = random.Random(semente)
    nprng = np.random.default_rng(semente)
    bpm = 80
    beat = 60 / bpm
    compassos = max(1, round(seg / (4 * beat)))
    L = int(seg * SR)
    cauda = int(3 * SR)
    mix = np.zeros(L + cauda)

    def soma(sinal, t0, ganho=1.0):
        i = int(t0 * SR) % L
        j = min(len(mix), i + len(sinal))
        mix[i:j] += sinal[: j - i] * ganho
        if i + len(sinal) > len(mix):  # passa do fim: dá a volta (loop)
            r = sinal[j - i:]
            mix[: len(r)] += r * ganho

    progs = [
        [(53, 57, 60, 64), (52, 55, 59, 62), (50, 53, 57, 60), (48, 52, 55, 59)],      # Fmaj7 Em7 Dm7 Cmaj7
        [(50, 53, 57, 60), (55, 59, 62, 65), (48, 52, 55, 59), (57, 60, 64, 67)],      # Dm7 G7 Cmaj7 Am7
        [(57, 60, 64, 67), (53, 57, 60, 64), (48, 52, 55, 59), (55, 59, 62, 66)],      # Am7 Fmaj7 Cmaj7 Gmaj7
    ]
    prog = progs[semente % len(progs)]
    penta = [72, 74, 76, 79, 81, 84]
    swing = 0.12 * beat
    for c in range(compassos):
        acorde = [m + tom for m in prog[c % len(prog)]]
        t0 = c * 4 * beat
        # acordes: tempo 1 e contratempo do 2
        for (dt, vel, dur) in [(0, 0.22, 3.0), (1.5 * beat + swing, 0.12, 1.8)]:
            for k, m in enumerate(acorde):
                soma(epiano(m, dur, vel * rng.uniform(0.85, 1.05), rng), t0 + dt + k * 0.018)
        # baixo
        raiz = acorde[0] - 24
        for (dt, d) in [(0, 1.6), (2 * beat, 1.2), (3.5 * beat + swing, 0.4)]:
            n = int(d * SR); t = np.arange(n) / SR
            b = np.tanh(1.4 * np.sin(2 * np.pi * hz(raiz) * t)) * env(n, 0.01, 0.9)
            soma(b, t0 + dt, 0.20)
        # melodia (só em compassos alternados, notas esparsas)
        if c % 2 == 1:
            pos = 0.5 * beat
            while pos < 4 * beat - 0.3:
                if rng.random() < 0.6:
                    m = rng.choice(penta) + tom
                    n = int(1.2 * SR); t = np.arange(n) / SR
                    s = (np.sin(2 * np.pi * hz(m) * t) + 0.15 * np.sin(2 * np.pi * 2 * hz(m) * t)) * env(n, 0.02, 0.6)
                    soma(s, t0 + pos + (swing if (pos / (0.5 * beat)) % 2 else 0), 0.07)
                pos += rng.choice([0.5, 0.5, 1.0]) * beat
        # bateria
        for b in range(4):
            tb = t0 + b * beat
            if b in (0, 2):  # bumbo
                n = int(0.35 * SR); t = np.arange(n) / SR
                f = 45 + 75 * np.exp(-t / 0.04)
                soma(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12), tb, 0.55)
            if b in (1, 3):  # caixa abafada
                n = int(0.25 * SR)
                ruido = nprng.standard_normal(n) * env(n, 0.001, 0.07)
                tom_c = np.sin(2 * np.pi * 185 * np.arange(n) / SR) * env(n, 0.001, 0.05)
                soma(lowpass(ruido, 3500) * 0.8 + tom_c * 0.4, tb, 0.18)
            for h in (0, 1):  # chimbal com swing
                n = int(0.05 * SR)
                x = nprng.standard_normal(n) * env(n, 0.001, 0.012)
                x = x - lowpass(x, 6000)
                soma(x, tb + h * (0.5 * beat + swing), 0.05 if h else 0.07)
        if c % 4 == 3:  # bumbo extra no fim do ciclo
            n = int(0.3 * SR); t = np.arange(n) / SR
            soma(np.sin(2 * np.pi * np.cumsum(45 + 60 * np.exp(-t / 0.04)) / SR) * env(n, 0.002, 0.1), t0 + 3.5 * beat + swing, 0.35)

    # dobra a cauda de volta no começo (loop perfeito) e deixa o som "lo-fi": abafado e levemente saturado
    musica = mix[:L].copy()
    musica[:cauda] += mix[L:L + cauda]
    musica = lowpass_circ(lowpass_circ(musica, 5200), 7000)
    musica = np.tanh(musica * 1.3) / 1.3

    # chiado de vinil (estalos + ruído leve) e ambiente
    vinil = nprng.standard_normal(L) * 0.004
    for _ in range(int(seg * 6)):
        i = nprng.integers(0, L - 200)
        vinil[i:i + 40] += nprng.standard_normal(40) * nprng.uniform(0.02, 0.06) * np.exp(-np.arange(40) / 8)
    vinil = lowpass_circ(vinil, 4000)
    amb = np.zeros(L)
    t = np.arange(L) / SR
    if ambiente in ("agua", "riacho"):
        r = lowpass_circ(lowpass_circ(nprng.standard_normal(L), 700 if ambiente == "agua" else 1800), 900 if ambiente == "agua" else 2500)
        r = np.roll(r, 0)
        ondas = 0.6 + 0.4 * np.sin(2 * np.pi * (3 if ambiente == "agua" else 7) * t / seg) ** 2
        amb += r / (np.abs(r).max() + 1e-9) * ondas * (0.05 if ambiente == "agua" else 0.07)
    if ambiente in ("passaros", "riacho", "agua"):
        for _ in range(int(seg / (3 if ambiente == "passaros" else 5))):
            t0 = nprng.uniform(0.5, seg - 1.5)
            for k in range(nprng.integers(2, 5)):
                n = int(0.09 * SR); tt = np.arange(n) / SR
                f0 = nprng.uniform(2800, 4200)
                f = f0 + nprng.uniform(600, 1500) * np.sin(np.pi * tt / tt[-1])
                ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) ** 2
                i = int((t0 + k * 0.13) * SR)
                amb[i:i + n] += ch * 0.012
    total = musica + vinil + amb
    return np.stack([total, np.roll(total, int(0.012 * SR))], 1)  # roll é circular: continua emendando  # leve abertura estéreo


if __name__ == "__main__":
    saida = [x for x in sys.argv[1:] if not x.startswith("--")][0]
    seg, sem, tom, amb = arg("segundos", 12.0), arg("semente", 3), arg("tom", 0), arg("ambiente", "agua")
    a = gerar(seg, sem, tom, amb)
    a = (np.tanh(a / 0.9) * 0.9).astype(np.float32)  # teto suave sem atraso (limitador atrasaria e quebraria a emenda)
    bruto = saida + ".bruto.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", bruto],
                   input=a.tobytes(), check=True)
    # volume para redes (-14 LUFS) com ganho fixo (não mexe na emenda do loop)
    m = subprocess.run(["ffmpeg", "-i", bruto, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float([l for l in m.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af", f"volume={-14 - lufs:.2f}dB",
                    saida], check=True)
    import os; os.remove(bruto)
    print(f"pronto: {saida} ({lufs:.1f} LUFS -> -14)")
