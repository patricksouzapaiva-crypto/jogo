def ler(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def filtro(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v): return 10 ** (v / 20)


def radio(v):
    """gravação de arquivo, leve: tira o grave e o agudo extremos e satura de leve (sem mexer no tom)"""
    v = filtro(v, 180, 5500); v = np.tanh(v / np.abs(v).max() * 1.4) / np.tanh(1.4)
    return v / np.abs(v).max()



N = int(DUR * SR); mix = np.zeros(N, np.float32)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if j > i: mix[i:j] += x[:j - i] * g
def ruido(d, lo, hi): return filtro(rng.standard_normal(int(d * SR)).astype(np.float32), lo, hi)
def boom(t, g=-4):
    n = int(2.2 * SR); tt = np.arange(n) / SR; fr = 34 + 46 * np.exp(-tt * 3)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 1.6) + ruido(2.2, 30, 400) / 3 * np.exp(-tt * 9)
    put(s / np.abs(s).max(), t, db(g))
def estatica(t, d=0.3, g=-10):
    s = ruido(d, 500, 9000); s *= np.exp(-np.arange(len(s)) / (d * SR / 2.5)); put(s / np.abs(s).max(), t, db(g))
def clique(t, g=-6, d=0.012):
    n = int(d * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (0.002 * SR))
    c = filtro(np.pad(c, (0, 2000)), 900, 9000); put(c / np.abs(c).max(), t, db(g))
def tecla(t): clique(t, g=-24 + rng.uniform(-3, 2), d=0.006)
GRAO = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
LINHAS = (1 - 0.10 * ((np.arange(H) % 4) < 2)).astype(np.float32)[:, None, None]
yy, xx = np.mgrid[0:H, 0:W]
VIN = (1 - 0.55 * np.clip(((xx - W / 2) / W) ** 2 * 2.2 + ((yy - H / 2) / H) ** 2 * 1.6, 0, 1)).astype(np.float32)[..., None]


def efeitos(img, k, falha=0.0, grao=9.0):
    g = cv2.resize(GRAO[k % 6], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    img = img * LINHAS * VIN + g * grao
    if falha > 0:
        for _ in range(int(3 + 6 * falha)):
            y = rng.integers(0, H - 60); h = rng.integers(8, 60); dx = int(rng.integers(-60, 60) * falha)
            img[y:y + h] = np.roll(img[y:y + h], dx, axis=1)
        img[..., 0] = np.roll(img[..., 0], int(10 * falha), axis=1); img[..., 2] = np.roll(img[..., 2], -int(10 * falha), axis=1)
    return img


def centro(d, txt, f, y, cor, sombra=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    if sombra: d.text((x, y), txt, font=f, fill=(0, 0, 0, 255), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    d.text((x, y), txt, font=f, fill=cor + (255,))


