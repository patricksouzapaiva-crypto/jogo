"""teste: imagem gerada → ilustração a tinta sobre pergaminho (gravura de crônica)"""
import sys, cv2, numpy as np
rng = np.random.default_rng(7)

def ruido(h, w, esc, oit=4):
    acc = np.zeros((h, w), np.float32); amp = 1
    for k in range(oit):
        s = max(2, int(esc / 2 ** k)); n = rng.standard_normal((h // s + 2, w // s + 2)).astype(np.float32)
        acc += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp; amp *= 0.5
    return (acc - acc.min()) / (acc.max() - acc.min())

def papel(h, w):
    base = np.float32([0.64, 0.80, 0.90])                               # BGR: pergaminho
    n = ruido(h, w, 220); f = ruido(h, w, 12, 2)
    fib = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.8); fib = cv2.blur(fib, (25, 1))
    p = base * (0.82 + 0.22 * n[..., None]) * (0.96 + 0.06 * f[..., None]) * (1 + 0.04 * fib[..., None])
    manchas = np.clip((ruido(h, w, 160) - 0.68) * 3, 0, 1)                  # manchas de umidade
    p *= 1 - 0.18 * manchas[..., None] * np.float32([1.4, 1.0, 0.7])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.minimum.reduce([xx, yy, w - xx, h - yy]) / min(h, w)
    borda = np.clip(1 - (d + 0.04 * (ruido(h, w, 60) - 0.5)) / 0.08, 0, 1) ** 1.8   # bordas queimadas
    p *= 1 - 0.75 * borda[..., None] * np.float32([1.1, 1.0, 0.85])
    return p

def gravura(im):
    h, w = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(2.5, (8, 8)).apply(g).astype(np.float32) / 255
    g = cv2.bilateralFilter(g, 9, 0.1, 7)
    # contornos de pena
    lin = cv2.adaptiveThreshold((g * 255).astype(np.uint8), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 6).astype(np.float32) / 255
    lin = cv2.GaussianBlur(lin, (0, 0), 0.7)
    # hachuras: quanto mais escuro, mais camadas de traços (0°, 45°, -45°)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); per = 9.0
    hach = np.ones((h, w), np.float32)
    for lim, (a, b) in ((0.55, (1, 0.15)), (0.33, (1, 1.1)), (0.16, (1, -0.9))):
        onda = (np.sin((xx * a + yy * b) / np.hypot(a, b) * 2 * np.pi / per + ruido(h, w, 40, 3) * 6) + 1) / 2
        hach *= np.where(g < lim, np.clip(0.35 + 1.4 * onda, 0, 1), 1)
    # v2 (mais leve): a imagem continua legível — o tom da foto vira aguada sépia, os contornos de pena reforçam
    # a forma e as hachuras só aparecem de leve nas sombras
    tom = np.clip((g - 0.04) * 1.12, 0, 1) ** 0.9
    hach = 1 - (1 - hach) * 0.35
    tinta = tom * (0.55 + 0.45 * lin) * hach
    return tinta

for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = cv2.imread(src); im = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA)
    t = gravura(im); p = papel(1080, 1920)
    ink = np.float32([0.10, 0.13, 0.20])                                # tinta sépia escura
    out = p * t[..., None] + ink * (1 - t[..., None]) * (0.7 + 0.3 * p / p.max())
    cv2.imwrite(dst, np.clip(out * 255, 0, 255).astype(np.uint8))
