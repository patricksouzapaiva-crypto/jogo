"""Som da abertura e da sala das velas (tudo sintetizado aqui, original). 48 kHz estéreo.
Calmo e imersivo: grilos, rio, koto (Karplus-Strong) na escala miyako-bushi, vela crepitando, papel, sopro, sino rin."""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import soundfile as sf

SR = 48000
R = np.random.default_rng(12)

def n_(d): return R.normal(0, 1, int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)
def nm(x, pk=1.0): m = np.abs(x).max(); return x / m * pk if m > 0 else x
def hz(n): return 440 * 2 ** ((n - 69) / 12)

def env_ar(n, a, r):
    e = np.ones(n); na = min(int(a * SR), n); nr = min(int(r * SR), n - na)
    if na: e[:na] = np.linspace(0, 1, na) ** 2
    if nr: e[n - nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e

def ir(d=2.8, cor=4500, seed=1):
    r = np.random.default_rng(seed); t = tt(d)
    x = r.normal(0, 1, len(t)) * np.exp(-t * 6.9 / d)
    x = lp(x, cor); x[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    return x / np.sqrt((x ** 2).sum())

IRL, IRR = ir(seed=1), ir(seed=2)
def reverb(x, mix=0.3):
    l = fftconvolve(x, IRL)[:len(x)]; r = fftconvolve(x, IRR)[:len(x)]
    return np.c_[x * (1 - mix) + l * mix * 3, x * (1 - mix) + r * mix * 3]


# ---- fontes
def grilos(d, n=6, longe=1.0):
    out = np.zeros(int(d * SR)); t = tt(d)
    for i in range(n):
        f = R.uniform(3900, 5200); taxa = R.uniform(1.1, 2.4); ph = R.uniform(0, 6)
        pulso = (np.sin(2 * np.pi * 28 * t) > 0.2).astype(float)
        grupo = (np.sin(2 * np.pi * taxa * t + ph) > 0.55).astype(float)
        grupo = lp(grupo, 60)
        out += np.sin(2 * np.pi * f * t) * lp(pulso, 400) * grupo * R.uniform(0.3, 1.0)
    out = bp(out, 2500, 7000) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    return nm(out) * longe

def rio(d):
    t = tt(d); x = bp(n_(d), 160, 1600) + 0.3 * bp(n_(d), 1600, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t))
    bolhas = np.zeros(len(t))
    for _ in range(int(d * 5)):
        p = int(R.uniform(0, d - 0.1) * SR); s = tt(0.06); f = R.uniform(500, 1400)
        bolhas[p:p + len(s)] += np.sin(2 * np.pi * f * (1 + 2 * s) * s) * np.exp(-s * 70) * R.uniform(0.2, 0.6)
    return nm(x * (0.8 + 0.2 * np.sin(2 * np.pi * 0.05 * t)) + bolhas * 2)

def vento(d):
    t = tt(d); return nm(lp(n_(d), 380) * (0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * t + 1)) ** 2))

def sala(d):
    return nm(lp(n_(d), 160) + 0.15 * bp(n_(d), 2000, 6000))

def koto(f, d=3.5, brilho_=0.55):
    """Karplus-Strong com leve 'oshi' (curva de afinação) e corpo de madeira."""
    N = int(SR / f); buf = R.uniform(-1, 1, N); buf = lp(buf, f * 8) if f * 8 < SR / 2 else buf
    out = np.zeros(int(d * SR)); idx = 0
    for i in range(len(out)):
        a = buf[idx]; b = buf[(idx + 1) % N]
        buf[idx] = 0.4985 * (a + b) * (0.999 if i > SR * 0.03 else 1.0)
        out[i] = a; idx = (idx + 1) % N
    corpo = bp(out, 180, 3200) * 0.6 + out * brilho_
    return corpo * env_ar(len(out), 0.002, 0.6)

def rin(f=392, d=7.0):
    t = tt(d)
    x = (np.sin(2 * np.pi * f * t) * (1 + 0.25 * np.sin(2 * np.pi * 2.1 * t)) +
         0.55 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 0.9) +
         0.3 * np.sin(2 * np.pi * f * 5.2 * t) * np.exp(-t * 2.2) +
         0.15 * np.sin(2 * np.pi * f * 8.9 * t) * np.exp(-t * 4))
    return x * np.exp(-t * 0.55) * env_ar(len(t), 0.004, 1.0)

def pad(d, notas, sobe=4.0, desce=4.0):
    t = tt(d); x = np.zeros(len(t))
    for n in notas:
        f = hz(n)
        for k, a in [(1, 1), (2, 0.25), (3, 0.08)]:
            x += a * np.sin(2 * np.pi * f * k * t * (1 + 0.0015 * np.sin(2 * np.pi * 0.3 * t + n)))
    x = lp(x, 1400) * env_ar(len(t), sobe, desce)
    return nm(x)

def crepitar(d, taxa=1.4):
    out = np.zeros(int(d * SR))
    for _ in range(int(d * taxa)):
        p = int(R.uniform(0, d - 0.05) * SR); s = tt(0.025)
        out[p:p + len(s)] += hp(R.normal(0, 1, len(s)), 1500) * np.exp(-s * 260) * R.uniform(0.2, 1.0)
    return out

def papel(d, forca=1.0):
    t = tt(d); x = bp(n_(d), 1200, 7500)
    graos = lp(np.abs(R.normal(0, 1, len(t))) ** 3, 40)
    return nm(x * graos * env_ar(len(t), d * 0.35, d * 0.4)) * forca

def baque():
    s = tt(0.9)
    return nm(np.sin(2 * np.pi * (70 + 40 * np.exp(-s * 20)) * s) * np.exp(-s * 9) +
              0.5 * bp(R.normal(0, 1, len(s)), 300, 3000) * np.exp(-s * 30))

def sopro():
    s = tt(0.55)
    x = bp(R.normal(0, 1, len(s)), 400, 2600) * env_ar(len(s), 0.04, 0.4)
    return nm(x)

def subida(d):
    t = tt(d); x = bp(n_(d), 300, 6000) * (t / d) ** 2.2
    br = sum(np.sin(2 * np.pi * hz(n) * t) for n in [86, 89, 93]) * (t / d) ** 3 * 0.3
    return nm(x * 0.6 + br) * env_ar(len(t), 0.01, 0.25)


def pos_(dst, x, t, g=1.0):
    p = int(t * SR); n = min(len(x), len(dst) - p)
    if n > 0: dst[p:p + n] += x[:n] * g


MIYAKO = [62, 63, 67, 69, 70, 74, 75, 79]   # ré, mi♭, sol, lá, si♭, ré, mi♭, sol

def melodia(seco, t0, t1, seed, g=0.16, grave=False):
    r = np.random.default_rng(seed); t = t0; i = r.integers(2, 5)
    while t < t1:
        i = int(np.clip(i + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(MIYAKO) - 1))
        n = MIYAKO[i] - (12 if grave else 0)
        pos_(seco, koto(hz(n), 3.2), t, g * r.uniform(0.7, 1.0))
        if r.random() < 0.25:   # nota dupla (oitava), como no koto
            pos_(seco, koto(hz(n - 12), 3.2), t + 0.02, g * 0.5)
        t += r.choice([1.4, 1.8, 2.2, 2.8, 3.4])


def abertura(d=41.4, TI=10.0, TC=19.4):
    N = int(d * SR); seco = np.zeros(N); amb = np.zeros((N, 2))
    # vale (0-11): grilos, rio, vento
    vale = np.zeros(N); v_len = TI + 1.6
    g = grilos(v_len) * 0.10 + rio(v_len) * 0.07 + vento(v_len) * 0.06
    g *= env_ar(len(g), 2.5, 1.0); pos_(vale, g, 0)
    # interior (10.9-20.2): sala, grilos abafados, vela
    i_len = 10.0
    gi = lp(grilos(i_len, 4) * 0.08, 1800) + sala(i_len) * 0.05 + crepitar(i_len) * 0.05
    gi *= env_ar(len(gi), 0.8, 1.2); pos_(vale, gi, TI - 0.3)
    # chão + livro (20.2-42.2)
    c_len = 22.0
    gc = lp(grilos(c_len, 3) * 0.05, 1500) + sala(c_len) * 0.045 + crepitar(c_len, 2.0) * 0.06
    gc *= env_ar(len(gc), 1.0, 2.5); pos_(vale, gc, TC - 0.4)
    amb += np.c_[vale, np.roll(vale, 240)]
    # música: pad muito baixo + koto esparso
    pos_(seco, pad(20, [50, 57, 62]) * 0.10, 0.5)
    pos_(seco, pad(23, [51, 55, 62, 67]) * 0.09, TC - 1.2)
    melodia(seco, 2.0, TI - 1.0, 3)
    melodia(seco, TI + 1.6, TC - 0.7, 8, g=0.12)
    # efeitos
    pos_(seco, rin(392, 6) * 0.10, 1.0)
    pos_(seco, subida(1.4) * 0.12, TI - 1.3)
    pos_(seco, rin(587, 5) * 0.07, TI + 0.05)
    pos_(seco, papel(0.8, 0.10), TC + 5.3)          # dedos na capa
    pos_(seco, papel(2.6, 0.16), TC + 5.8)          # capa abrindo
    pos_(seco, baque() * 0.16, TC + 8.85)           # capa assenta
    pos_(seco, papel(0.6, 0.08), TC + 9.0)
    pos_(seco, koto(hz(62), 4) * 0.2, TC + 9.2)     # título aparece
    pos_(seco, koto(hz(69), 4) * 0.14, TC + 9.6)
    pos_(seco, subida(3.0) * 0.06, TC + 13.8)
    pos_(seco, rin(294, 7) * 0.12, TC + 16.6)      # a ilustração vira o mundo
    pos_(seco, koto(hz(74), 4) * 0.16, TC + 16.7)
    st = reverb(seco, 0.32) + amb
    st *= env_ar(N, 0.01, 1.5)[:, None]
    return st

def transicao(d=17.0):
    N = int(d * SR); seco = np.zeros(N)
    base = sala(d) * 0.045 + crepitar(d, 2.0) * 0.06 + lp(grilos(d, 3), 1500) * 0.04
    pos_(seco, pad(d, [50, 57, 62, 65], 2.5, 3.0) * 0.08, 0)
    pos_(seco, rin(392, 6) * 0.08, 1.2)             # sai do conto, volta ao livro
    pos_(seco, papel(0.5, 0.08), 6.6)               # dedos na folha
    pos_(seco, papel(2.4, 0.15), 6.8)               # a página vira
    pos_(seco, baque() * 0.10, 9.0)
    pos_(seco, koto(hz(62), 4) * 0.18, 9.3)          # novo título
    pos_(seco, koto(hz(69), 4) * 0.12, 9.7)
    pos_(seco, subida(3.0) * 0.06, 12.4)
    pos_(seco, rin(294, 7) * 0.11, 15.2)             # a ilustração vira o mundo
    pos_(seco, koto(hz(74), 4) * 0.14, 15.3)
    st = reverb(seco, 0.32) + np.c_[base, np.roll(base, 240)]
    st *= env_ar(N, 0.8, 1.2)[:, None]
    return st

def encerramento(d=17.0):
    """fim do conto 5: volta ao livro, a capa fecha devagar (baque macio), só a vela fica e escurece."""
    N = int(d * SR); seco = np.zeros(N)
    base = sala(d) * 0.045 + crepitar(d, 2.0) * 0.06 + lp(grilos(d, 3), 1500) * 0.04
    base *= 1 - np.clip((tt(d)[:N] - 12.0) / 4.5, 0, 1) ** 1.5      # o ambiente some junto com a imagem
    pos_(seco, pad(d - 1.0, [50, 57, 62, 65], 2.5, 5.0) * 0.08, 0)
    pos_(seco, rin(392, 6) * 0.08, 1.2)             # sai do conto, volta ao livro
    pos_(seco, papel(0.5, 0.06), 7.5)               # dedos na capa
    pos_(seco, papel(2.6, 0.10), 7.7)               # a capa vem fechando
    pos_(seco, baque() * 0.09, 10.5)                # a capa assenta
    pos_(seco, koto(hz(69), 4) * 0.12, 10.8)        # cadência: lá -> ré
    pos_(seco, koto(hz(62), 5) * 0.15, 11.6)
    pos_(seco, rin(294, 8) * 0.10, 12.6)            # só a vela fica
    st = reverb(seco, 0.34) + np.c_[base, np.roll(base, 240)]
    st *= env_ar(N, 0.8, 2.0)[:, None]
    return st

def sala_velas(ep=2, d=27.0):
    N = int(d * SR); seco = np.zeros(N)
    base = sala(d) * 0.05 + crepitar(d, 6.0) * 0.07 + lp(grilos(d, 3), 1200) * 0.03
    pos_(seco, pad(d, [50, 57, 60, 65], 3.0, 3.0) * 0.08, 0)
    for n in range(5):
        ta = 5.0 + 3.2 * n
        pos_(seco, sopro() * 0.16, ta - 0.05)
        pos_(seco, rin(392 * 2 ** (-n / 12 * 2), 6) * 0.07, ta + 0.1)
    pos_(seco, rin(294, 7) * 0.11, 20.0)
    pos_(seco, koto(hz(62), 4) * 0.14, 20.1); pos_(seco, koto(hz(50), 4) * 0.10, 20.12)
    st = reverb(seco, 0.38) + np.c_[base, np.roll(base, 300)]
    st *= (env_ar(N, 2.5, 2.0))[:, None]
    return st

if __name__ == "__main__":
    qual, saida = sys.argv[1], sys.argv[2]
    x = abertura() if qual == "abertura" else transicao() if qual == "transicao" else encerramento() if qual == "encerramento" else sala_velas(int(sys.argv[3]) if len(sys.argv) > 3 else 2)
    x = x / max(1e-6, np.abs(x).max()) * 0.5     # pico -6 dB; a mixagem final ajusta
    sf.write(saida, x.astype(np.float32), SR)
