"""Motor da abertura do Contos do Abrigo: câmera 2.5D, livro 3D em faixas, velas e pós de cinema.
Mundo = 1920x1080 (cada placa ocupa o quadro inteiro em Z=1). Texturas podem estar em qualquer resolução."""
import cv2, numpy as np, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
B = "/tmp/claude-0/contos2"
MIN_B = f"{B}/fontes/ShipporiMincho-Bold.ttf"
MIN_R = f"{B}/fontes/ShipporiMincho-Regular.ttf"
RNG = np.random.default_rng(7)


# ---------- utilidades ----------
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def ease2(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)

def lerp(a, b, t): return a + (b - a) * t

def seg(t, a, b): return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)

def ler(nome_hd, nome_base):
    p = nome_hd if os.path.exists(nome_hd) else nome_base
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)

def ruido1(t, seed, oit=3):
    """ruído suave 1D (soma de senos com fases pseudo-aleatórias)"""
    r = np.random.default_rng(seed); v = 0.0; a = 1.0; tot = 0
    for o in range(oit):
        f = r.uniform(0.6, 1.4) * (2.1 ** o); ph = r.uniform(0, 6.28)
        v += a * math.sin(t * f * 2.3 + ph); tot += a; a *= 0.55
    return v / tot

def chama_brilho(t, seed=0):
    return 1 + 0.05 * ruido1(t * 2.6, seed) + 0.025 * ruido1(t * 9, seed + 1)


class Saida:
    def __init__(s, caminho, crf=15):
        s.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                                "-crf", str(crf), "-pix_fmt", "yuv420p", "-tune", "film", caminho], stdin=subprocess.PIPE)
        s.n = 0
    def put(s, f):
        s.p.stdin.write(np.ascontiguousarray(f).tobytes()); s.n += 1
    def fim(s):
        s.p.stdin.close(); s.p.wait()


# ---------- câmera 2D / 2.5D ----------
def placa(tex, c, Z, ox=W / 2, oy=H / 2):
    """tex cobre o mundo 1920x1080; câmera centrada em c (mundo) com zoom Z."""
    th, tw = tex.shape[:2]; sx = tw / W
    # tela = (mundo - c)*Z + o  -> mundo = (tela-o)/Z + c -> tex = mundo*sx
    M = np.array([[Z / sx, 0, ox - c[0] * Z], [0, Z / sx, oy - c[1] * Z]], np.float32)
    return cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_CUBIC if Z / sx > 1 else cv2.INTER_AREA,
                          borderMode=cv2.BORDER_REFLECT)

_grade = {}
def paralaxe(tex, dep, c, Z, a, foco=None):
    """câmera avançando: pixels próximos (dep alto) crescem mais. dep no tamanho de tex (0..1)."""
    th, tw = tex.shape[:2]; sx = tw / W
    if "g" not in _grade:
        gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); _grade["g"] = (gx, gy)
    gx, gy = _grade["g"]
    fx, fy = foco if foco is not None else c
    wx = (gx - W / 2) / Z + c[0]; wy = (gy - H / 2) / Z + c[1]
    px, py = wx, wy
    for _ in range(2):
        d = cv2.remap(dep, px * sx, py * sx, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        k = 1.0 / (1.0 + a * d)
        px = fx + (wx - fx) * k; py = fy + (wy - fy) * k
    return cv2.remap(tex, px * sx, py * sx, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), (px, py)


def onde(mapa, p, chute, r=80):
    """06/12: posição EXATA na tela de um ponto p da imagem, lida do próprio mapa da paralaxe (px, py): o pixel da
    tela cujo ponto de origem é o mais perto de p. Assim a chama fica colada no pavio pintado, qualquer que seja a
    profundidade."""
    px, py = mapa; x0, y0 = int(chute[0]), int(chute[1])
    xa, xb = max(0, x0 - r), min(W, x0 + r); ya, yb = max(0, y0 - r), min(H, y0 + r)
    if xa >= xb or ya >= yb: return chute
    dx = px[ya:yb, xa:xb] - p[0]; dy = py[ya:yb, xa:xb] - p[1]; d2 = dx * dx + dy * dy
    i = int(np.argmin(d2)); yy, xx = divmod(i, xb - xa)
    # refina com o gradiente local (subpixel)
    J = np.array([[px[ya + yy, min(xa + xx + 1, W - 1)] - px[ya + yy, xa + xx], px[min(ya + yy + 1, H - 1), xa + xx] - px[ya + yy, xa + xx]],
                  [py[ya + yy, min(xa + xx + 1, W - 1)] - py[ya + yy, xa + xx], py[min(ya + yy + 1, H - 1), xa + xx] - py[ya + yy, xa + xx]]])
    try: dl = np.linalg.solve(J, -np.array([dx.flat[i], dy.flat[i]]))
    except np.linalg.LinAlgError: dl = np.zeros(2)
    return (xa + xx + float(np.clip(dl[0], -1, 1)), ya + yy + float(np.clip(dl[1], -1, 1)))


# ---------- atmosfera ----------
def textura_nevoa(w=1440, h=540, seed=3):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for oc, amp in [(6, 1.0), (14, 0.5), (30, 0.25), (60, 0.12)]:
        n = r.random((oc * h // w + 2, oc + 2)).astype(np.float32)
        n = cv2.resize(n, (w + w // oc * 2, h + h // (oc * h // w + 1) * 2), interpolation=cv2.INTER_CUBIC)[:h, :w]
        acc += amp * n
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    # tileável na horizontal
    m = np.linspace(0, 1, w // 6, dtype=np.float32)
    acc[:, -w // 6:] = acc[:, -w // 6:] * (1 - m) + acc[:, :w // 6] * m
    return acc

class Poeira:
    def __init__(s, n, area, seed=11, tam=(1.2, 3.2)):
        r = np.random.default_rng(seed); x0, y0, x1, y1 = area
        s.p = np.c_[r.uniform(x0, x1, n), r.uniform(y0, y1, n)].astype(np.float32)
        s.v = r.normal(0, 1, (n, 2)).astype(np.float32); s.ph = r.uniform(0, 6.28, n); s.r = r.uniform(*tam, n)
        s.area = area; s.b = r.uniform(0.3, 1.0, n)
    def desenha(s, fr, t, mundo_tela, luz=None, cor=(150, 210, 255), forca=1.0):
        x0, y0, x1, y1 = s.area
        pos = s.p + np.c_[np.sin(t * 0.21 + s.ph) * 30 + s.v[:, 0] * t * 3, -t * 6 + np.cos(t * 0.17 + s.ph) * 22 + s.v[:, 1] * t * 2]
        pos[:, 0] = x0 + (pos[:, 0] - x0) % (x1 - x0); pos[:, 1] = y0 + (pos[:, 1] - y0) % (y1 - y0)
        cam = np.zeros((H // 2, W // 2), np.float32)
        for (x, y), rr, b, ph in zip(pos, s.r, s.b, s.ph):
            sx, sy, esc = mundo_tela(x, y)
            if 0 <= sx < W and 0 <= sy < H:
                l = 1.0 if luz is None else luz[int(min(H - 1, sy)), int(min(W - 1, sx))]
                tw = 0.6 + 0.4 * math.sin(t * 1.7 + ph)
                cv2.circle(cam, (int(sx / 2), int(sy / 2)), max(1, int(rr * esc / 2)), float(b * l * tw), -1, cv2.LINE_AA)
        cam = cv2.GaussianBlur(cam, (0, 0), 1.3)
        cam = cv2.resize(cam, (W, H), interpolation=cv2.INTER_LINEAR)
        return np.clip(fr + cam[:, :, None] * np.array(cor, np.float32) * forca, 0, 255)


def brilho(fr, cx, cy, raio, cor, forca):
    """halo aditivo radial"""
    x0, x1 = int(max(0, cx - raio * 3)), int(min(W, cx + raio * 3)); y0, y1 = int(max(0, cy - raio * 3)), int(min(H, cy + raio * 3))
    if x1 <= x0 or y1 <= y0: return fr
    gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    d2 = ((gx - cx) ** 2 + (gy - cy) ** 2) / (raio * raio)
    g = (np.exp(-d2 * 1.6) * 0.7 + 0.3 / (1 + d2 * 3))[:, :, None] * forca
    fr[y0:y1, x0:x1] += g * np.array(cor, np.float32)
    return fr


# ---------- pós de cinema ----------
_vin = {}
def pos(fr, t, grao=5.0, vinheta=0.42, bloom=0.22, quente=0.0):
    f = fr.astype(np.float32)
    if bloom > 0:
        sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        hi = np.clip(sm - 150, 0, None)
        hi = cv2.GaussianBlur(hi, (0, 0), 9) + cv2.GaussianBlur(hi, (0, 0), 28)
        f += cv2.resize(hi, (W, H), interpolation=cv2.INTER_LINEAR) * bloom
    if quente:
        f = f * np.array([1 - 0.06 * quente, 1 + 0.01 * quente, 1 + 0.07 * quente], np.float32)
    if "v" not in _vin:
        gx, gy = np.meshgrid(np.linspace(-1, 1, W, dtype=np.float32), np.linspace(-1, 1, H, dtype=np.float32))
        _vin["v"] = (gx * gx * 0.8 + gy * gy)[:, :, None]
        _vin["g"] = [RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
    f *= 1 - vinheta * np.clip(_vin["v"] * 0.75, 0, 1) ** 1.5
    g = _vin["g"][int(t * FPS) % 8]
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    lum = f.mean(2, keepdims=True) / 255
    f += g[:, :, None] * grao * (0.5 + 0.8 * lum * (1 - lum) * 2)
    return np.clip(f, 0, 255).astype(np.uint8)


# ---------- livro 3D ----------
class Camera3D:
    def __init__(s, c, Z, F=3600.0):
        s.c = c; s.Z = Z; s.F = F; s.Hc = F / Z
    def proj(s, x, y, z):
        k = s.F / (s.Hc - z)
        return (x - s.c[0]) * k + W / 2, (y - s.c[1]) * k + H / 2

def quad_para(canvas, alpha_acc, tex, src, dst, sombra=1.0, alfa_tex=None, aa=True):
    """desenha a região src (4 pts em tex) no quadrilátero dst (tela) por cima do canvas."""
    dst = np.float32(dst); x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    sx0, sy0 = np.floor(np.float32(src).min(0)).astype(int) - 2; sx1, sy1 = np.ceil(np.float32(src).max(0)).astype(int) + 2
    th, tw = tex.shape[:2]; sx0, sy0 = max(0, sx0), max(0, sy0); sx1, sy1 = min(tw, sx1), min(th, sy1)
    sub = tex[sy0:sy1, sx0:sx1]
    Hm = cv2.getPerspectiveTransform(np.float32(np.float32(src) - [sx0, sy0]), np.float32(dst - [x0, y0]))
    out = cv2.warpPerspective(sub, Hm, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if out.ndim == 2: out = out[:, :, None]
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    cv2.fillConvexPoly(m, np.int32((dst - [x0, y0]) * 16), 1.0, cv2.LINE_AA, 4)
    if out.shape[2] == 4:
        m *= out[:, :, 3].astype(np.float32) / 255; out = out[:, :, :3]
    m = m[:, :, None]
    reg = canvas[y0:y1, x0:x1]
    reg[:] = reg * (1 - m) + out.astype(np.float32) * sombra * m
    if alpha_acc is not None:
        alpha_acc[y0:y1, x0:x1] = np.maximum(alpha_acc[y0:y1, x0:x1], m[:, :, 0])


def folha(canvas, cam, frente, verso, gx, ya, yb, larg, theta0, curva, zb, luz_fn, n=36, sombra_luz=None):
    """Folha presa na dobra gx, aberta de 0 (sobre a direita) a pi (sobre a esquerda).
    frente/verso: (tex, x0, y0, x1, y1) região da textura. curva: quanto a ponta atrasa."""
    us = np.linspace(0, 1, n + 1)
    th = theta0 - curva * np.sin(np.pi * min(1, max(0, theta0 / np.pi))) * us ** 1.6
    th = np.clip(th, 0, np.pi)
    ds = larg / n
    X = np.concatenate([[0], np.cumsum(np.cos((th[:-1] + th[1:]) / 2) * ds)])
    Zs = np.concatenate([[0], np.cumsum(np.sin((th[:-1] + th[1:]) / 2) * ds)])
    # sombra projetada (luz direcional vinda de cima-esquerda)
    if sombra_luz is not None:
        dx, dy = sombra_luz
        poly = []
        for i in range(n + 1): poly.append(cam.proj(gx + X[i] + Zs[i] * dx, ya + Zs[i] * dy, zb))
        for i in range(n, -1, -1): poly.append(cam.proj(gx + X[i] + Zs[i] * dx, yb + Zs[i] * dy, zb))
        sm = np.zeros((H // 4, W // 4), np.float32)
        cv2.fillPoly(sm, [np.int32(np.array(poly) / 4 * 16)], 1.0, cv2.LINE_AA, 4)
        alt = float(Zs.max()) / larg
        sm = cv2.GaussianBlur(sm, (0, 0), 2 + 10 * alt)
        sm = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
        canvas *= (1 - 0.5 * min(1, alt * 2.2) * sm)[:, :, None]
    ordem = np.argsort([(Zs[i] + Zs[i + 1]) for i in range(n)])
    for i in ordem:
        thm = (th[i] + th[i + 1]) / 2
        p0 = (gx + X[i], zb + Zs[i]); p1 = (gx + X[i + 1], zb + Zs[i + 1])
        d = [cam.proj(p0[0], ya, p0[1]), cam.proj(p1[0], ya, p1[1]), cam.proj(p1[0], yb, p1[1]), cam.proj(p0[0], yb, p0[1])]
        # orientação na tela decide frente/verso
        v1 = np.subtract(d[1], d[0]); v2 = np.subtract(d[3], d[0]); cr = v1[0] * v2[1] - v1[1] * v2[0]
        if abs(cr) < 1e-3: continue
        if cr > 0:
            tex, a0, b0, a1, b1 = frente; u0, u1 = us[i], us[i + 1]
            sx0 = a0 + (a1 - a0) * u0; sx1 = a0 + (a1 - a0) * u1
        else:
            tex, a0, b0, a1, b1 = verso; u0, u1 = us[i], us[i + 1]
            sx0 = a1 - (a1 - a0) * u0; sx1 = a1 - (a1 - a0) * u1
        src = [(sx0, b0), (sx1, b0), (sx1, b1), (sx0, b1)]
        l = 0.6 + 0.4 * abs(math.cos(thm))
        mx = (p0[0] + p1[0]) / 2; l *= luz_fn(mx, (ya + yb) / 2)
        quad_para(canvas, None, tex, src, d, sombra=l)


# ---------- texto ----------
def texto_img(linhas, w, h, fundo=None):
    """linhas: [(texto, fonte, tam, cor, y)] centrado. Retorna RGBA (BGR+A)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for txt, fonte, tam, cor, y in linhas:
        f = ImageFont.truetype(fonte, tam); bb = d.textbbox((0, 0), txt, font=f)
        d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), txt, font=f, fill=cor)
    a = np.array(im); return np.dstack([a[:, :, 2::-1], a[:, :, 3]])
