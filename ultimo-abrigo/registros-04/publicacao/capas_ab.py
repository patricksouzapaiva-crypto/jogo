"""Capas do Registros 04, versão 2 (a v1 foi recusada em 20/12: cinza, lavada, sem impacto).
  A  quintal escurecido e frio, a figura clara em destaque, círculo + "TINHA ALGO NO QUINTAL"
  B  parede de câmeras 2×2 (quintal · Tennessee · vitrine de Mompox · vigia no chão), faixa embaixo "7 VÍDEOS PESADOS"
  C  Mompox em pleno dia: a vitrine tombando com o homem sentado do outro lado + seta + "CAIU SOZINHA"
Só quadros reais das fontes realçadas (melhorar.py); tempos e caixas medidos com grade em 20/12.
Uso: python3 capas_ab.py PASTA_FONTES_M PASTA_SAIDA"""
import sys, math
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
FONTES = Path(__file__).resolve().parents[3] / "video" / "painel" / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
W, H = 1280, 720
VERM, AMAR, BRANCO = (235, 25, 25), (255, 226, 0), (255, 255, 255)


def quadro(arq, t):
    c = cv2.VideoCapture(str(V / arq)); c.set(1, int(round(t * c.get(5)))); ok, f = c.read()
    return f[..., ::-1].astype(np.float32) / 255


def grade(f, preto=0.10, branco=0.92, gama=1.25, frio=0.0, sat=1.0):
    """pretos esmagados, contraste em S, tom frio opcional — o claro (a figura) continua claro"""
    x = np.clip((f - preto) / (branco - preto), 0, 1) ** gama
    x = x * x * (3 - 2 * x) * 0.55 + x * 0.45
    if frio: x = x * np.array([1 - 0.10 * frio, 1 - 0.02 * frio, 1 + 0.06 * frio])
    if sat != 1.0: m = x.mean(2, keepdims=True); x = m + (x - m) * sat
    return np.clip(x, 0, 1)


def recorte(f, cx, cy, ch, w, h):
    """recorte de altura ch (px da fonte) no aspecto w:h, centrado em (cx, cy) e preso à imagem; devolve PIL e o mapa"""
    fh, fw = f.shape[:2]; cw = ch * w / h
    if cw > fw: cw = fw; ch = cw * h / w
    x0 = min(max(0, cx - cw / 2), fw - cw); y0 = min(max(0, cy - ch / 2), fh - ch); k = h / ch
    im = Image.fromarray((f[int(y0):int(y0 + ch), int(x0):int(x0 + cw)] * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(2.2, 90, 2)), (lambda x, y: ((x - x0) * k, (y - y0) * k)), k


def vinheta(im, forca=0.7):
    w, h = im.size; y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    m = np.clip(1 - forca * np.clip(r - 0.35, 0, None) ** 1.4, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im) * m).astype(np.uint8))


def px(c, w, h):
    x, y, cw, ch = c; return (x * w / 100, y * h / 100, (x + cw) * w / 100, (y + ch) * h / 100)


def circula(d, caixa, mapa, k, dx=0, dy=0, larg=11, fx=1.35, fy=1.2):
    x0, y0, x1, y1 = caixa; cx, cy = mapa((x0 + x1) / 2, (y0 + y1) / 2); cx += dx; cy += dy
    rx, ry = (x1 - x0) / 2 * k * fx, (y1 - y0) / 2 * k * fy; pts = []
    for i in range(0, 380, 4):
        a = math.radians(i - 70); q = 1 + 0.05 * math.sin(i / 21); pts.append((cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)))
    d.line(pts, fill=(0, 0, 0), width=larg + 6, joint="curve"); d.line(pts, fill=VERM, width=larg, joint="curve")
    return cx, cy, rx, ry


def seta(d, x0, y0, x1, y1, larg=24):
    a = math.atan2(y1 - y0, x1 - x0); L = 64
    p = [(x1 + 10 * math.cos(a), y1 + 10 * math.sin(a)), (x1 - L * math.cos(a - 0.55), y1 - L * math.sin(a - 0.55)),
         (x1 - L * math.cos(a + 0.55), y1 - L * math.sin(a + 0.55))]
    d.line((x0, y0, x1 - 30 * math.cos(a), y1 - 30 * math.sin(a)), fill=(0, 0, 0), width=larg + 8)
    d.polygon(p, fill=(0, 0, 0)); d.line((x0, y0, x1 - 30 * math.cos(a), y1 - 30 * math.sin(a)), fill=VERM, width=larg)
    d.polygon([(px_ + 0, py_) for px_, py_ in p], fill=VERM)


def texto(d, xy, s, tam, cor, sw=9):
    f = ImageFont.truetype(ANTON, tam); x, y = xy
    d.text((x + 7, y + 8), s, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=cor, stroke_width=sw, stroke_fill=(0, 0, 0)); return f


def rec(d, x, y, rotulo):
    f = ImageFont.truetype(ANTON, 30); d.ellipse((x, y + 8, x + 20, y + 28), fill=VERM)
    d.text((x + 30, y), rotulo, font=f, fill=BRANCO, stroke_width=3, stroke_fill=(0, 0, 0))


# fontes e caixas (% do quadro inteiro)
qui = quadro("quintal.mp4", 8.0);   Q = px((57, 13, 16, 15), 720, 1280)          # a figura clara agachada
ten = quadro("tennessee.mp4", 11.0); T = px((36, 47, 7, 9), 720, 1280)          # a mulher antes da placa
mom = quadro("mompox2.mp4", 13.3);  M_ = px((43.5, 16.5, 12.5, 20), 1280, 672)  # a vitrine no meio da queda
ar = quadro("armenia.mp4", 62.0);   A_ = px((40, 22, 16, 15), 1242, 696)        # o vigia caído

# ---------------- A
a, ma, ka = recorte(grade(qui, 0.12, 0.90, 1.35, frio=1.0, sat=0.6), 380, 250, 400, W, H)
a = vinheta(a, 0.8); d = ImageDraw.Draw(a)
circula(d, Q, ma, ka)
texto(d, (48, 360), "TINHA ALGO", 150, BRANCO)
texto(d, (48, 530), "NO QUINTAL", 150, AMAR)
a.save(OUT / "Registros04_capa_A_quintal.jpg", quality=94)

# ---------------- B
pw, ph, g = 636, 356, 8
paineis = [
    (grade(qui, 0.12, 0.90, 1.35, frio=1.0, sat=0.6), (Q[0] + Q[2]) / 2 - 40, 255, 300, Q, "CAM 1 · QUINTAL"),
    (grade(ten, 0.06, 0.85, 1.2, frio=0.4, sat=0.7), (T[0] + T[2]) / 2 + 30, 640, 230, T, "CAM 2 · TENNESSEE"),
    (grade(mom, 0.05, 0.97, 1.1, sat=0.9), (M_[0] + M_[2]) / 2 + 40, 250, 330, M_, "CAM 3 · MOMPOX"),
    (grade(ar, 0.15, 0.97, 1.4, sat=0.5), (A_[0] + A_[2]) / 2 - 140, 270, 380, A_, "CAM 4 · ARMÊNIA"),
]
b = Image.new("RGB", (W, H), (12, 12, 12)); d = ImageDraw.Draw(b)
for i, (f, cx, cy, ch, cx_, rot) in enumerate(paineis):
    p, m, k = recorte(f, cx, cy, ch, pw, ph); p = vinheta(p, 0.5)
    x, y = (i % 2) * (pw + g), (i // 2) * (ph + g); b.paste(p, (x, y))
    circula(d, cx_, m, k, x, y, larg=8); rec(d, x + 18, y + 12, rot)
d.rectangle((0, H - 150, W, H), fill=(0, 0, 0))
f = ImageFont.truetype(ANTON, 118); s = "7 VÍDEOS PESADOS"; tw = d.textlength(s, font=f)
d.text(((W - tw) / 2, H - 160), s, font=f, fill=AMAR)
b.save(OUT / "Registros04_capa_B_cameras.jpg", quality=94)

# ---------------- C
c, mc, kc = recorte(grade(mom, 0.04, 0.97, 1.1, sat=0.95), 700, 220, 420, W, H)
c = vinheta(c, 0.6); d = ImageDraw.Draw(c)
cx, cy, rx, ry = circula(d, M_, mc, kc, larg=12)
seta(d, cx - rx - 300, cy + 260, cx - rx - 20, cy + 40)
texto(d, (40, 470), "CAIU SOZINHA", 165, AMAR)
rec(d, 30, 24, "CÂMERA DE SEGURANÇA")
c.save(OUT / "Registros04_capa_C_vitrine.jpg", quality=94)
print("ok", OUT)
