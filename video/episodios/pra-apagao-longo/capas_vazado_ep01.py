"""3 capas do EP01 (1280×720) no estilo "vazado / NÃO ABRA". Mídia fora do git.
A = a fita (fitas na mesa, etiqueta de fita crepe escrita NÃO ABRA, carimbo)
B = o arquivo (quadro do céu com o buraco + janela de aviso "NÃO ABRA" com o cursor em ABRIR)
C = o quadro (câmera do quarto às 3h12, carimbo vermelho NÃO ABRA, tarjas)"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = "/tmp/claude-0/pra-longo/imgs/16x9_LONGO/"; OUT = "/home/user/jogo/previas/custodia_ep01/"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
def F(peso, tam): return ImageFont.truetype(MONO + peso + ".ttf", tam)
rng = np.random.default_rng(7)
VERM = (214, 28, 28)

def base(nome, ganho=1.0, gama=1.0, cinza=False):
    im = cv2.cvtColor(cv2.imread(P + nome), cv2.COLOR_BGR2RGB).astype(np.float32)
    im = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
    im = np.clip((im / 255) ** gama * ganho, 0, 1) * 255
    if cinza: im = im.mean(2, keepdims=True).repeat(3, 2)
    return im

def vhs(im, forte=1.0):
    """chroma borrado, linhas, grão, vinheta, faixa de tracking embaixo"""
    ycc = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    for k in (1, 2): ycc[..., k] = np.roll(cv2.blur(ycc[..., k], (21, 3)), 5, 1)
    im = cv2.cvtColor(np.clip(ycc, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2RGB).astype(np.float32)
    for y in range(0, 720, 1):                                       # tremor de linha leve
        if rng.random() < 0.04 * forte: im[y] = np.roll(im[y], int(rng.integers(-6, 7)), 0)
    y0 = 640; im[y0:y0 + 26] = np.roll(im[y0:y0 + 26], 14, 1) * 0.7 + rng.normal(60, 40, (26, 1280, 1))   # head switching
    im += rng.normal(0, 9 * forte, (720, 1280, 1))
    im *= (1 - 0.10 * ((np.arange(720) % 3) == 0))[:, None, None]
    yy, xx = np.mgrid[0:720, 0:1280]
    im *= (1 - 0.6 * np.clip(((xx - 640) / 1280) ** 2 * 2 + ((yy - 360) / 720) ** 2 * 1.8, 0, 1))[..., None]
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))

def txt(d, xy, s, f, cor, borda=5): d.text(xy, s, font=f, fill=cor, stroke_width=borda, stroke_fill=(0, 0, 0))

def carimbo(c, s, centro, tam, ang, cor=VERM, sub=None):
    """carimbo de borracha: moldura dupla, tinta falhada, girado"""
    f = F("ExtraBold", tam); w = int(f.getlength(s)) + 60; h = int(tam * 1.25) + 40 + (int(tam * 0.42) if sub else 0)
    L = Image.new("L", (w, h), 0); d = ImageDraw.Draw(L)
    d.rectangle((4, 4, w - 5, h - 5), outline=255, width=8); d.rectangle((16, 16, w - 17, h - 17), outline=255, width=3)
    d.text((30, 18), s, font=f, fill=255)
    if sub: d.text((w // 2, h - 30), sub, font=F("Bold", int(tam * 0.3)), fill=255, anchor="ms")
    a = np.array(L, np.float32) / 255
    falha = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 2.2)
    a *= np.clip((falha - 0.38) * 5, 0, 1) * 0.92
    L = Image.fromarray((a * 255).astype(np.uint8)).rotate(ang, expand=True, resample=Image.BICUBIC)
    tinta = Image.new("RGB", L.size, cor)
    c.paste(tinta, (centro[0] - L.size[0] // 2, centro[1] - L.size[1] // 2), L)

def osd(d, hora, contador="0:04:12"):
    txt(d, (44, 34), "▶ PLAY", F("Bold", 34), (236, 236, 232), 4)
    txt(d, (1000, 34), "SP " + contador, F("Bold", 34), (236, 236, 232), 4)
    txt(d, (44, 676), hora, F("Bold", 26), (236, 236, 232), 4)

# ---------------- A · a fita
def capa_a():
    im = base("P26_As_fitas_16x9.jpg", ganho=0.95)
    c = vhs(im, 0.7).convert("RGBA")
    # etiqueta de fita crepe atravessada, escrita à mão (mono torto, letra por letra)
    W, H = 900, 190; et = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(et)
    pts = [(0, 14), (W, 0), (W - 6, H - 8), (8, H)]
    d.polygon(pts, fill=(222, 206, 160, 246))
    ar = np.array(et).astype(np.float32); ar[..., :3] += rng.normal(0, 8, (H, W, 1)); et = Image.fromarray(np.clip(ar, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(et); x = 40
    for ch in "NÃO ABRA":
        f = F("ExtraBold", int(rng.integers(104, 122)))
        d.text((x, 28 + int(rng.integers(-8, 9))), ch, font=f, fill=(24, 20, 22)); x += int(f.getlength(ch)) + int(rng.integers(-4, 6))
    d.text((44, 148), "PRA-013 · 4'12\" · NÃO COPIAR", font=F("Bold", 26), fill=(40, 34, 34))
    et = et.rotate(-6, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(et, (180, 200))
    c = c.convert("RGB")
    carimbo(c, "NÃO DIVULGAR", (1000, 520), 58, 12, sub="ARQUIVO · CÓPIA 3")
    d = ImageDraw.Draw(c); osd(d, "FITA ENCONTRADA · 2ª GAVETA")
    return c

# ---------------- B · o arquivo
def capa_b():
    im = base("P05_O_ceu_faltando_16x9.jpg", ganho=7.5, gama=0.85)
    c = vhs(im, 1.0)
    d = ImageDraw.Draw(c, "RGBA")
    x0, y0, x1, y1 = 170, 150, 1110, 600
    d.rectangle((x0 + 10, y0 + 12, x1 + 10, y1 + 12), fill=(0, 0, 0, 150))        # sombra
    d.rectangle((x0, y0, x1, y1), fill=(22, 22, 24, 245), outline=(150, 150, 150), width=2)
    d.rectangle((x0, y0, x1, y0 + 50), fill=(150, 18, 18, 255))
    d.text((x0 + 20, y0 + 10), "⚠  AVISO", font=F("Bold", 28), fill=(255, 240, 240))
    d.text((x1 - 40, y0 + 8), "✕", font=F("Bold", 30), fill=(255, 240, 240))
    d.text((x0 + 36, y0 + 80), "fita_PRA-013_digitalizada.mp4", font=F("Bold", 38), fill=(236, 236, 230))
    d.text((x0 + 36, y0 + 132), "4 min 12 s  ·  origem: desconhecida", font=F("Medium", 26), fill=(150, 150, 146))
    d.text((x0 + 36, y0 + 186), "NÃO ABRA.", font=F("ExtraBold", 92), fill=VERM)
    d.text((x0 + 36, y0 + 296), "Este arquivo não deveria estar aqui.", font=F("Medium", 28), fill=(220, 220, 214))
    bA = (x1 - 420, y1 - 74, x1 - 230, y1 - 22); bC = (x1 - 210, y1 - 74, x1 - 24, y1 - 22)
    d.rectangle(bA, fill=(60, 60, 64), outline=(230, 230, 230), width=3); d.rectangle(bC, fill=(40, 40, 44), outline=(110, 110, 110), width=2)
    d.text(((bA[0] + bA[2]) // 2, bA[1] + 38), "ABRIR", font=F("Bold", 28), fill=(255, 255, 255), anchor="ms")
    d.text(((bC[0] + bC[2]) // 2, bC[1] + 38), "CANCELAR", font=F("Bold", 26), fill=(170, 170, 170), anchor="ms")
    cx, cy = bA[0] + 120, bA[1] + 34                                              # cursor em ABRIR
    seta = [(0, 0), (0, 46), (11, 35), (20, 56), (28, 52), (19, 32), (34, 32)]
    d.polygon([(cx + a, cy + b) for a, b in seta], fill=(255, 255, 255), outline=(0, 0, 0))
    osd(d, "CÓPIA NÃO AUTORIZADA")
    return c

# ---------------- C · o quadro
def capa_c():
    im = base("P20_O_quarto_as_3h12_16x9.jpg", ganho=0.9, cinza=True)
    im[..., 0] *= 0.92; im[..., 2] *= 1.04
    c = vhs(im, 1.2)
    d = ImageDraw.Draw(c)
    d.rectangle((60, 120, 640, 178), fill=(0, 0, 0)); d.text((76, 128), "CÂMERA 2 · QUARTO", font=F("Bold", 34), fill=(70, 70, 70))
    d.rectangle((60, 186, 470, 232), fill=(0, 0, 0))
    txt(d, (60, 520), "NÃO ERA PRA", F("ExtraBold", 66), (240, 238, 230), 6)
    txt(d, (60, 592), "VOCÊ VER ISSO.", F("ExtraBold", 66), (240, 238, 230), 6)
    carimbo(c, "NÃO ABRA", (900, 330), 118, 14, sub="PRA-013 · USO INTERNO")
    d = ImageDraw.Draw(c); osd(d, "REC ● 03:12:00", "0:03:12")
    return c

for nome, fn in (("A_fita", capa_a), ("B_arquivo", capa_b), ("C_quadro", capa_c)):
    fn().save(OUT + f"capa_ep01_{nome}.jpg", quality=92); print(nome)
