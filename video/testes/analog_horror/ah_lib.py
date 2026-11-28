"""Funções comuns dos testes de analog horror (fotomontagem sem IA): película de 8 mm, VHS, neblina, câmera,
figura recortada por contraste, cartões. Extraído de montagem.py (28/11)."""
import math, os, subprocess
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

PD = Path(os.environ.get("AH_PD", "/tmp/claude-0/ah/pd"))
FPS, W, H = 30, 720, 540
rng = np.random.default_rng(7)
TMP = Path(os.environ.get("AH_TMP", "/tmp/claude-0/ah/_lib")); TMP.mkdir(parents=True, exist_ok=True)
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def quadro(arquivo, t):
    o = TMP / f"src_{Path(arquivo).stem}_{t}.png"
    if not o.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(PD / arquivo), "-frames:v", "1", str(o)], check=True)
    return cv2.imread(str(o)).astype(np.float32) / 255


def limpar_bordas(im, l, r, t=0, b=0):
    """tira a borda da película/perfurações e volta a 4:3"""
    h, w = im.shape[:2]
    return cv2.resize(im[t:h - b, l:w - r], (W, H), interpolation=cv2.INTER_CUBIC)


def noite(im, exp=0.42, frio=(1.18, 1.0, 0.78), sat=0.45, ceu=0.5):
    """noite americana: escurece, esfria, tira cor; o céu (alto do quadro) desce mais"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    im = g + (im - g) * sat
    im = np.power(np.clip(im * exp, 0, 1), 1.25) * np.array(frio, np.float32)
    grad = np.linspace(ceu, 1.0, H, dtype=np.float32)[:, None, None]
    return np.clip(im * grad, 0, 1)


def pb(im, exp=1.0):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    return np.clip(np.repeat(g[..., None], 3, 2) * exp * np.array([1.02, 1.0, 0.96], np.float32), 0, 1)


# ---------- a figura: homem de chapéu, recortado do filme de 1938 ----------
def figura():
    im = quadro("HMMaine97378.mp4", 317.5)
    g = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    x0, y0, x1, y1 = 395, 140, 520, 425
    c = g[y0:y1, x0:x1]
    m = (c < np.percentile(c, 30) + 8).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    tex = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
    h, w = m.shape   # alto demais e magro demais: 1,45× de altura, 0,8× de largura; pernas ainda mais longas
    alto = cv2.resize(m, (int(w * 0.8), int(h * 1.45)), interpolation=cv2.INTER_CUBIC)
    tex = cv2.resize(tex, (alto.shape[1], alto.shape[0]), interpolation=cv2.INTER_CUBIC)
    corte = int(alto.shape[0] * 0.62)
    pernas = cv2.resize(alto[corte:], (alto.shape[1], int((alto.shape[0] - corte) * 1.35)))
    tpern = cv2.resize(tex[corte:], (alto.shape[1], pernas.shape[0]))
    alfa = np.vstack([alto[:corte], pernas]).astype(np.float32) / 255
    tex = np.vstack([tex[:corte], tpern])
    alfa = cv2.GaussianBlur(alfa, (3, 3), 0.8)
    return alfa, tex


FIG_A, FIG_T = figura()


def por_figura(fundo, cx, base, altura, tom=0.04, borrar=0.0, luz_borda=0.0, opac=1.0):
    """põe a figura com os pés em (cx, base), com 'altura' px; o tom da silhueta é o escuro da cena"""
    a, t = FIG_A, FIG_T
    esc = altura / a.shape[0]
    a = cv2.resize(a, (max(2, int(a.shape[1] * esc)), int(altura)), interpolation=cv2.INTER_AREA)
    t = cv2.resize(t, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    if borrar:
        k = int(borrar) * 2 + 1; a = cv2.GaussianBlur(a, (k, k), borrar); t = cv2.GaussianBlur(t, (k, k), borrar)
    h, w = a.shape; x0, y0 = int(cx - w / 2), int(base - h)
    out = fundo.copy()
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return out
    aa = a[ya - y0:yb - y0, xa - x0:xb - x0, None] * opac
    cor_fundo = out[ya:yb, xa:xb]
    escuro = np.min(cv2.blur(fundo, (31, 31)).reshape(-1, 3), 0)          # o preto da própria cena
    sil = escuro * 0.35 + tom * 0.3 + t[ya - y0:yb - y0, xa - x0:xb - x0, None] * 0.05
    if luz_borda:   # contraluz fraca no contorno (lua/lâmpada atrás)
        ed = cv2.morphologyEx(a, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))[ya - y0:yb - y0, xa - x0:xb - x0, None]
        sil = sil + ed * luz_borda
    out[ya:yb, xa:xb] = cor_fundo * (1 - aa) + sil * aa
    sombra = np.zeros((H, W), np.float32)   # sombra no chão, deitada
    cv2.ellipse(sombra, (int(cx + w * 0.4), int(base)), (int(w * 0.9), max(2, int(w * 0.12))), 0, 0, 360, 0.35 * opac, -1)
    sombra = cv2.GaussianBlur(sombra, (0, 0), 3)[..., None]
    return out * (1 - sombra) + out * sombra * 0.4


# ---------- neblina em camadas ----------
def ruido_suave(w, h, escala, sem):
    r = np.random.default_rng(sem).random((max(2, h // escala), max(2, w // escala))).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), escala * 0.6)


NEB = [ruido_suave(W * 2, H, 60, 1), ruido_suave(W * 2, H, 25, 2)]


def neblina(im, t, chao=0.55, forca=0.35, cor=(0.55, 0.58, 0.62), vel=(6, 14)):
    out = im
    for k, (n, v) in enumerate(zip(NEB, vel)):
        dx = int(t * v) % W
        camada = n[:, dx:dx + W]
        mask = np.clip((np.linspace(0, 1, H)[:, None] - chao) / (1 - chao) * 1.6, 0, 1).astype(np.float32)
        mask = np.maximum(mask, 0.25 * (k == 0))
        a = np.clip((camada - 0.35) * 2.2, 0, 1) * mask * forca * (0.7 if k else 1.0)
        out = out * (1 - a[..., None]) + np.array(cor, np.float32) * a[..., None]
    return out


# ---------- câmera ----------
def camera(im, p, z0=1.0, z1=1.08, cx=(0.5, 0.5), cx1=None):
    cx1 = cx1 or cx
    z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * p))
    px = cx[0] + (cx1[0] - cx[0]) * p; py = cx[1] + (cx1[1] - cx[1]) * p
    M = np.float32([[z, 0, W / 2 - z * px * W], [0, z, H / 2 - z * py * H]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ---------- película de 8 mm ----------
POEIRA = [(rng.integers(0, W), rng.integers(0, H), rng.integers(1, 3)) for _ in range(400)]


def pelicula(im, f):
    dx, dy = rng.normal(0, 0.6), rng.normal(0, 0.8)              # tremor do projetor
    im = cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    im = im * (1 + rng.normal(0, 0.025))                          # cintilação
    for _ in range(rng.poisson(1.5)):                             # poeira e fio de cabelo
        x, y, r = POEIRA[rng.integers(len(POEIRA))]
        cv2.circle(im, (int(x), int(y)), int(r), (0.02, 0.02, 0.02) if rng.random() < 0.7 else (0.8, 0.8, 0.78), -1)
    if rng.random() < 0.04:
        x = int(rng.integers(0, W)); cv2.line(im, (x, 0), (x + int(rng.integers(-20, 20)), H), (0.75, 0.75, 0.7), 1)
    vin = cv2.getGaussianKernel(H, H * 0.55) @ cv2.getGaussianKernel(W, W * 0.55).T
    return im * (0.55 + 0.45 * (vin / vin.max()))[..., None]


# ---------- VHS ----------
def vhs(im, f, rastro=0.0, osd=None):
    im = np.clip(im, 0, 1).astype(np.float32)
    y = cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb)
    y[..., 1] = np.roll(cv2.blur(y[..., 1], (11, 1)), 3, 1)      # a cor vaza para o lado
    y[..., 2] = np.roll(cv2.blur(y[..., 2], (11, 1)), 3, 1)
    lum = y[..., 0]; y[..., 0] = np.clip(lum + (lum - cv2.blur(lum, (5, 1))) * 0.6, 0, 1)   # halo de nitidez
    im = cv2.cvtColor(y, cv2.COLOR_YCrCb2BGR)
    im = im + rng.normal(0, 0.028, (H, W, 1)).astype(np.float32)
    im[::2] *= 0.93                                                 # linhas
    if rastro > 0 or rng.random() < 0.03:                           # faixas de tracking
        n = int(3 + rastro * 10)
        for _ in range(n):
            yy = int(rng.integers(0, H)); hh = int(rng.integers(2, 6 + int(rastro * 20)))
            im[yy:yy + hh] = np.roll(im[yy:yy + hh], int(rng.integers(-40, 40) * (0.3 + rastro)), 1) + rng.normal(0.1, 0.15)
    base = im[H - 14:]
    im[H - 14:] = np.roll(base, int(rng.integers(-8, 8)), 1) + rng.normal(0, 0.12, base.shape)   # o pé da fita
    im = np.clip(im, 0, 1)
    if osd:
        img = (im * 255).astype(np.uint8)
        for txt, pos, tam in osd:
            cv2.putText(img, txt, pos, cv2.FONT_HERSHEY_SIMPLEX, tam, (20, 20, 20), 4, cv2.LINE_AA)
            cv2.putText(img, txt, pos, cv2.FONT_HERSHEY_SIMPLEX, tam, (235, 235, 235), 2, cv2.LINE_AA)
        im = img.astype(np.float32) / 255
    return im


def estatica(f):
    n = rng.random((H // 2, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
    return np.repeat(n[..., None], 3, 2) * 0.85


# ---------- cartões de texto (PIL para acento) ----------


def cartao(linhas, p, cor_fundo=(12, 14, 40), cor=(230, 230, 230), vermelho=None):
    img = Image.new("RGB", (W, H), cor_fundo); d = ImageDraw.Draw(img)
    fn = ImageFont.truetype(FONTE, 25); fb = ImageFont.truetype(FONTE_B, 29)
    total = sum(len(l) for l in linhas); mostrar = int(total * min(1, p * 1.6))   # digita
    y = H // 2 - len(linhas) * 21
    for l in linhas:
        txt = l[:max(0, mostrar)]; mostrar -= len(l)
        f = fb if l.isupper() else fn
        w = d.textlength(l, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=vermelho if (vermelho and l == linhas[-1]) else cor)
        y += 42
    return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


