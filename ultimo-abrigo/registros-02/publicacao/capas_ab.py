"""Três capas do Registros 02 para o "Testar e comparar" do YouTube, cada uma numa fórmula dos compilados que mais
rendem (pesquisa de 08/12):
  A  quadro único, cheio e claro, de câmera real + aviso curto (2–3 palavras, uma em vermelho)   — estilo Doc Tops
  B  tríptico com divisórias vermelhas, círculos pequenos e texto amarelo contornado            — estilo FabriML
  C  quadro único + círculo e seta vermelhos apontando a coisa + pergunta curta                  — estilo Nuke's Top 5
Só quadros reais dos vídeos do episódio (sem logos de terceiros, sem montagem), apenas clareados/nítidos.
Uso: python3 capas_ab.py PASTA_FONTES PASTA_SAIDA"""
import sys, math
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
FONTES = Path(__file__).resolve().parents[3] / "video" / "painel" / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
W, H = 1280, 720
VERM, AMAR = (230, 20, 20), (255, 226, 0)


def quadro(arq, t):
    c = cv2.VideoCapture(str(V / arq)); c.set(1, int(round(t * c.get(5)))); ok, f = c.read(); return f


def trata(f, clahe=2.0, gama=0.85):
    f = cv2.fastNlMeansDenoisingColored(f, None, 4, 4, 5, 15)
    lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=clahe, tileGridSize=(6, 6)).apply(lab[..., 0])
    f = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255
    return Image.fromarray((np.clip(f ** gama, 0, 1) * 255).astype(np.uint8)[..., ::-1])


def encaixa(im, caixa, w, h):
    """recorta caixa=(x0,y0,x1,y1) em px no aspecto w:h (ajusta a altura) e redimensiona"""
    x0, y0, x1, y1 = caixa; cw = x1 - x0; ch = cw * h / w; cy = (y0 + y1) / 2
    r = im.crop((int(x0), int(cy - ch / 2), int(x1), int(cy + ch / 2))).resize((w, h), Image.LANCZOS)
    return r.filter(ImageFilter.UnsharpMask(2.5, 110, 2))


def recorte(im, cx, cy, ch, w, h):
    """recorte de altura ch (px do quadro) centrado em (cx,cy), no aspecto w:h; devolve a imagem e o mapa px->painel"""
    cw = ch * w / h; x0 = min(max(0, cx - cw / 2), im.size[0] - cw); y0 = min(max(0, cy - ch / 2), im.size[1] - ch)
    r = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    k = h / ch
    return r.filter(ImageFilter.UnsharpMask(2.5, 110, 2)), (lambda x, y: ((x - x0) * k, (y - y0) * k)), k


def circulo(d, cx, cy, rx, ry, cor=VERM, larg=10):
    pts = []
    for i in range(0, 375, 4):
        a = math.radians(i - 70); k = 1 + 0.05 * math.sin(i / 21)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    d.line(pts, fill=cor, width=larg, joint="curve")


# contornos medidos nos quadros originais (px): x0, y0, x1, y1
IC_BOX = (54, 254, 154, 474)          # moça de branco, icoaraci.mp4 @ 7,0 s
NEV_BOX = (335, 45, 505, 340)         # vulto do berço, nevada.mp4 @ 16,0 s (cabeça em y≈45)
FRE_BOX = (600, 140, 795, 700)        # "Dobby", fresno.mp4 @ 39,0 s (cabeça em y≈140, pés em y≈700)


def circula(d, caixa, mapa, k, dx=0, cor=VERM, larg=10, fx=1.32, fy=1.16):
    """elipse que contém a figura inteira: folga de 32 % nos lados e 16 % em cima/embaixo"""
    x0, y0, x1, y1 = caixa; cx, cy = mapa((x0 + x1) / 2, (y0 + y1) / 2)
    rx, ry = (x1 - x0) / 2 * k * fx, (y1 - y0) / 2 * k * fy
    circulo(d, dx + cx, cy, rx, ry, cor, larg)
    return dx + cx, cy, rx, ry


def seta(d, x0, y0, x1, y1, cor=VERM, larg=26):
    d.line((x0, y0, x1, y1), fill=cor, width=larg)
    a = math.atan2(y1 - y0, x1 - x0); L = 62
    p = [(x1 + 12 * math.cos(a), y1 + 12 * math.sin(a)), (x1 - L * math.cos(a - 0.55), y1 - L * math.sin(a - 0.55)),
         (x1 - L * math.cos(a + 0.55), y1 - L * math.sin(a + 0.55))]
    d.polygon(p, fill=cor, outline=(0, 0, 0)); 


def contorno(d, xy, s, f, cor, sw=7, sombra=True):
    if sombra: d.text((xy[0] + 6, xy[1] + 7), s, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text(xy, s, font=f, fill=cor, stroke_width=sw, stroke_fill=(0, 0, 0))


# ------------------------------------------------ A: Nevada cheio + aviso (fórmula Doc Tops)
nev = trata(quadro("nevada.mp4", 16.0), 2.2, 0.8)               # 854x480; legenda da Sky abaixo de y≈270, logo no canto
a, _, _ = recorte(nev, 470, 200, 360, W, H)                       # sem a legenda (y>385) e sem o logo
a = ImageEnhance.Contrast(a).enhance(1.12)
d = ImageDraw.Draw(a)
f = ImageFont.truetype(SERIF, 92)
s1, s2 = "Não Olhe ", "Sozinho"
x = 50; y = 560
contorno(d, (x, y), s1, f, (255, 255, 255), 4, False)
contorno(d, (x + d.textlength(s1, font=f), y), s2, f, VERM, 4, False)
a.save(OUT / "Registros02_capa_A_aviso.jpg", quality=93)

# ------------------------------------------------ B: tríptico (fórmula FabriML)
ic = trata(quadro("icoaraci.mp4", 7.0), 2.2, 0.85)               # 320x564
fre = trata(quadro("fresno.mp4", 39.0), 1.8, 0.95)              # 1920x1080, logo Inside Edition embaixo à esquerda
pw = [400, 472, 392]; gap = 8
p1, m1, k1 = recorte(ic, 104, 380, 360, pw[0], H)
p2, m2, k2 = recorte(nev, 420, 195, 360, pw[1], H)                 # y 15–375: fora da legenda da Sky (y≥385)
p3, m3, k3 = recorte(fre, 697, 420, 760, pw[2], H)
b = Image.new("RGB", (W, H), VERM); xs = [0, pw[0] + gap, pw[0] + pw[1] + 2 * gap]
for p, x in zip((p1, p2, p3), xs): b.paste(p, (x, 0))
d = ImageDraw.Draw(b)
circula(d, IC_BOX, m1, k1, xs[0], larg=9)
circula(d, NEV_BOX, m2, k2, xs[1], larg=9, fx=1.25)
circula(d, FRE_BOX, m3, k3, xs[2], larg=9)
f = ImageFont.truetype(ANTON, 112)
s = "NINGUÉM VIU"; tw = d.textlength(s, font=f)
contorno(d, ((W - tw) / 2, H - 175), s, f, AMAR, 8)
b.save(OUT / "Registros02_capa_B_triptico.jpg", quality=93)

# ------------------------------------------------ C: Fresno cheio + círculo + seta (fórmula Nuke's)
c, mc, kc = recorte(fre, 1050, 422, 844, W, H)                     # x 300–1800, sem o logo (y>860)
c = ImageEnhance.Brightness(c).enhance(1.08)
d = ImageDraw.Draw(c)
cx, cy, rx, ry = circula(d, FRE_BOX, mc, kc, larg=12)
seta(d, cx + rx + 330, cy + 170, cx + rx + 30, cy + 30)
f = ImageFont.truetype(ANTON, 128)
contorno(d, (760, 70), "O QUE", f, (255, 255, 255), 8)
contorno(d, (760, 215), "É ISSO?", f, AMAR, 8)
c.save(OUT / "Registros02_capa_C_seta.jpg", quality=93)
print("ok", OUT)
