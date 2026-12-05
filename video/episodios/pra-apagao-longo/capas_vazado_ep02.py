"""3 capas do EP02 (1280×720) no estilo "vazado / NÃO ABRA". Mídia fora do git.
A = a prancha (anatomia + carimbo NÃO ABRA · USO INTERNO)
B = o vídeo de treinamento (cartela pastel + janela de aviso com o cursor em ABRIR)
C = o olho verde (foto de flash, círculo nos olhos, "ELA PISCA DEPOIS DE VOCÊ")"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = "/tmp/claude-0/pra-longo/ep02/imgs/16x9_LONGO/"; OUT = "/home/user/jogo/previas/custodia_ep02/"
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


# ---------------- A · a prancha
def capa_a():
    im = base("E10_A_prancha_de_anatomia_16x9.jpg", ganho=0.95)
    c = vhs(im, 0.6); d = ImageDraw.Draw(c)
    txt(d, (60, 120), "PROTOCOLO Nº 34", F("ExtraBold", 64), (236, 232, 220), 6)
    txt(d, (60, 196), "COMO RECONHECER UM DELES", F("Bold", 40), (236, 232, 220), 5)
    carimbo(c, "NÃO ABRA", (960, 470), 104, -10, sub="USO INTERNO · CASTA 2")
    d = ImageDraw.Draw(c); osd(d, "CÓPIA VAZADA · 12º ANDAR", "0:05:39")
    return c

# ---------------- B · o vídeo de treinamento
def capa_b():
    a = np.linspace(0, 1, 720)[:, None, None]
    im = (np.array([255, 214, 226], np.float32) * (1 - a) + np.array([196, 236, 232], np.float32) * a) * np.ones((720, 1280, 3), np.float32)
    c0 = Image.fromarray(im.astype(np.uint8)); d0 = ImageDraw.Draw(c0)
    f = F("ExtraBold", 76)
    for i, l in enumerate(("SEJA BEM-VINDO", "À SUA NOVA CASCA!")):
        w = d0.textlength(l, font=f); d0.text(((1280 - w) / 2, 70 + i * 95), l, font=f, fill=(40, 90, 120))
    c = vhs(np.asarray(c0).astype(np.float32), 0.9)
    d = ImageDraw.Draw(c, "RGBA")
    x0, y0, x1, y1 = 190, 290, 1090, 640
    d.rectangle((x0 + 10, y0 + 12, x1 + 10, y1 + 12), fill=(0, 0, 0, 150))
    d.rectangle((x0, y0, x1, y1), fill=(22, 22, 24, 245), outline=(150, 150, 150), width=2)
    d.rectangle((x0, y0, x1, y0 + 46), fill=(150, 18, 18, 255)); d.text((x0 + 20, y0 + 8), "⚠  AVISO", font=F("Bold", 26), fill=(255, 240, 240))
    d.text((x0 + 32, y0 + 70), "protocolo_34_integracao.mp4", font=F("Bold", 36), fill=(236, 236, 230))
    d.text((x0 + 32, y0 + 118), "uso interno · casta 2", font=F("Medium", 24), fill=(150, 150, 146))
    d.text((x0 + 32, y0 + 160), "NÃO ABRA.", font=F("ExtraBold", 84), fill=VERM)
    bA = (x1 - 400, y1 - 66, x1 - 220, y1 - 18); bC = (x1 - 200, y1 - 66, x1 - 22, y1 - 18)
    d.rectangle(bA, fill=(60, 60, 64), outline=(230, 230, 230), width=3); d.rectangle(bC, fill=(40, 40, 44), outline=(110, 110, 110), width=2)
    d.text(((bA[0] + bA[2]) // 2, bA[1] + 35), "ABRIR", font=F("Bold", 26), fill=(255, 255, 255), anchor="ms")
    d.text(((bC[0] + bC[2]) // 2, bC[1] + 35), "CANCELAR", font=F("Bold", 24), fill=(170, 170, 170), anchor="ms")
    cx, cy = bA[0] + 110, bA[1] + 30
    seta = [(0, 0), (0, 46), (11, 35), (20, 56), (28, 52), (19, 32), (34, 32)]
    d.polygon([(cx + a_, cy + b_) for a_, b_ in seta], fill=(255, 255, 255), outline=(0, 0, 0))
    osd(d, "VÍDEO DE INTEGRAÇÃO · 1987", "0:04:50")
    return c

# ---------------- C · o olho verde
def capa_c():
    im = base("E16_O_olho_verde_16x9.jpg", ganho=0.95)
    c = vhs(im, 1.1); d = ImageDraw.Draw(c)
    d.ellipse((548, 212, 712, 306), outline=VERM, width=7)
    txt(d, (40, 520), "ELA PISCA", F("ExtraBold", 72), (240, 238, 230), 6)
    txt(d, (40, 600), "DEPOIS DE VOCÊ.", F("ExtraBold", 72), (240, 238, 230), 6)
    carimbo(c, "NÃO ABRA", (1060, 560), 72, 12, sub="PRA-034")
    d = ImageDraw.Draw(c); osd(d, "FLASH · FOTO DE CONFRATERNIZAÇÃO", "0:06:48")
    return c

# ---------------- D · o espelho
def capa_d():
    im = base("E17_O_espelho_as_3h12_16x9.jpg", ganho=0.9)
    c = vhs(im, 1.1); d = ImageDraw.Draw(c)
    d.ellipse((690, 210, 850, 490), outline=VERM, width=7)
    txt(d, (40, 470), "O REFLEXO", F("ExtraBold", 80), (240, 238, 230), 6)
    txt(d, (40, 560), "NÃO É DELA.", F("ExtraBold", 80), (240, 238, 230), 6)
    carimbo(c, "NÃO ABRA", (1010, 590), 64, -10, sub="PRA-034 · USO INTERNO")
    d = ImageDraw.Draw(c); osd(d, "BANHEIRO DOS FUNCIONÁRIOS · 03:12", "0:07:27")
    return c

# ---------------- E · a sombra
def capa_e():
    im = base("E01_O_corredor_as_3h12_16x9.jpg", ganho=1.0)
    c = vhs(im, 1.2); d = ImageDraw.Draw(c)
    d.ellipse((360, 230, 700, 540), outline=VERM, width=7)
    d.rectangle((40, 96, 520, 146), fill=(0, 0, 0)); d.text((56, 102), "CAM 04 · CORREDOR B", font=F("Bold", 32), fill=(200, 200, 196))
    txt(d, (760, 400), "CONTE", F("ExtraBold", 84), (240, 238, 230), 7)
    txt(d, (760, 490), "OS", F("ExtraBold", 84), (240, 238, 230), 7); txt(d, (760, 580), "BRAÇOS.", F("ExtraBold", 84), (240, 238, 230), 7)
    carimbo(c, "NÃO ABRA", (230, 590), 58, -12, sub="PRA-034")
    d = ImageDraw.Draw(c); osd(d, "REC ● 03:12:00", "0:00:52")
    return c

for nome, fn in (("A_prancha", capa_a), ("B_treinamento", capa_b), ("C_olho_verde", capa_c), ("D_espelho", capa_d), ("E_sombra", capa_e)):
    fn().save(OUT + f"capa_ep02_{nome}.jpg", quality=92); print(nome)
