"""Capas do Registros 05 (gravações reais), sobre as ferramentas das capas do 04, com o marcador de cantos retos.
  A  Elisa Lam no canto do elevador + "ELA SE ESCONDEU DE QUEM?"
  B  parede de câmeras 2×2 (elevador · quarto de San Bernardino · quarto da Ring · aeroporto de Varna) + "7 GRAVAÇÕES REAIS"
  C  o homem dentro do quarto do casal em San Bernardino + "ENTROU ENQUANTO DORMIAM"
Uso: python3 -I capas05.py PASTA_FONTES PASTA_SAIDA"""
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


def cantos(d, caixa, mapa, k, dx=0, dy=0, larg=10, folga=1.12):
    """o marcador do #5: quatro cantos retos (nada de círculo à mão)"""
    x0, y0, x1, y1 = caixa; cx, cy = mapa((x0 + x1) / 2, (y0 + y1) / 2); cx += dx; cy += dy
    hw, hh = (x1 - x0) / 2 * k * folga, (y1 - y0) / 2 * k * folga; L = min(hw, hh) * 0.45
    for sx in (-1, 1):
        for sy in (-1, 1):
            px_, py_ = cx + sx * hw, cy + sy * hh; pts = [(px_ - sx * L, py_), (px_, py_), (px_, py_ - sy * L)]
            d.line(pts, fill=(0, 0, 0), width=larg + 6, joint="curve"); d.line(pts, fill=VERM, width=larg, joint="curve")
    return cx, cy, hw, hh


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



# fontes e caixas (% do quadro inteiro, medidas com grade em 24/12)
el = quadro("elisa.mp4", 23.0);   E = px((43, 13, 19, 46), 960, 720)        # ela no canto, espiando
sb = quadro("sanb.mp4", 16.0);    S = px((36, 48, 34, 50), 1920, 960)      # o rosto do homem, de perto
sb0 = quadro("sanb.mp4", 0.5);    S0 = px((30, 30, 24, 52), 1920, 960)     # o homem no quarto, claro
rg = quadro("ring.mp4", 1.0);     G = px((37, 41, 10, 32), 1920, 852)      # a menina (legenda fica abaixo)
mt = quadro("mittank.mp4", 14.5); T = px((34, 40, 12, 32), 1080, 1016)      # Lars correndo no pátio

# ---------------- A
a, ma, ka = recorte(grade(el, 0.08, 0.92, 1.2, frio=0.5, sat=0.8), (E[0] + E[2]) / 2 - 170, 300, 560, W, H)
a = vinheta(a, 0.7); d = ImageDraw.Draw(a)
cantos(d, E, ma, ka)
texto(d, (40, 300), "ELA SE", 150, BRANCO)
texto(d, (40, 470), "ESCONDEU", 150, BRANCO)
texto(d, (650, 560), "DE QUEM?", 120, AMAR)
rec(d, 30, 24, "CÂMERA DO ELEVADOR · 2013")
a.save(OUT / "Registros05_capa_A_elevador.jpg", quality=94)

# ---------------- B
pw, ph, g = 636, 356, 8
paineis = [
    (grade(el, 0.08, 0.92, 1.2, frio=0.5, sat=0.8), (E[0] + E[2]) / 2, 270, 470, E, "CAM 1 · HOTEL CECIL"),
    (grade(sb, 0.06, 0.95, 1.25, sat=0.6), (S[0] + S[2]) / 2, 700, 520, S, "CAM 2 · QUARTO DO CASAL"),
    (grade(rg, 0.04, 0.96, 1.1, sat=0.9), (G[0] + G[2]) / 2, 480, 560, G, "CAM 3 · QUARTO DAS MENINAS"),
    (grade(mt, 0.05, 0.98, 1.1, sat=0.9), (T[0] + T[2]) / 2 + 40, (T[1] + T[3]) / 2, 330, T, "CAM 4 · AEROPORTO DE VARNA"),
]
b = Image.new("RGB", (W, H), (12, 12, 12)); d = ImageDraw.Draw(b)
for i, (f, cx, cy, ch, cx_, rot) in enumerate(paineis):
    p, m, k = recorte(f, cx, cy, ch, pw, ph); p = vinheta(p, 0.5)
    x, y = (i % 2) * (pw + g), (i // 2) * (ph + g); b.paste(p, (x, y))
    rec(d, x + 18, y + 12, rot)                     # na parede de câmeras, sem marcador
d.rectangle((0, H - 150, W, H), fill=(0, 0, 0))
f = ImageFont.truetype(ANTON, 118); s = "7 GRAVAÇÕES REAIS"; tw = d.textlength(s, font=f)
d.text(((W - tw) / 2, H - 160), s, font=f, fill=AMAR)
b.save(OUT / "Registros05_capa_B_cameras.jpg", quality=94)

# ---------------- C
c, mc, kc = recorte(grade(sb0, 0.05, 0.92, 1.2, sat=0.5), (S0[0] + S0[2]) / 2 - 330, 560, 760, W, H)
c = vinheta(c, 0.6); d = ImageDraw.Draw(c)
cantos(d, S0, mc, kc, larg=12)
texto(d, (40, 190), "ENTROU", 160, BRANCO)
texto(d, (40, 365), "ENQUANTO", 125, AMAR)
texto(d, (40, 505), "DORMIAM", 125, AMAR)
rec(d, 30, 24, "CÂMERA DO QUARTO · 2022")
c.save(OUT / "Registros05_capa_C_quarto.jpg", quality=94)
print("ok", OUT)
