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

# ---------------- dossiê secreto (F, G, H)
def papel(w, h, cor=(232, 226, 210), sujo=1.0):
    a = np.ones((h, w, 3), np.float32) * np.array(cor, np.float32)
    a += rng.normal(0, 6, (h, w, 1)) * sujo
    m = cv2.GaussianBlur(rng.random((h // 8 + 1, w // 8 + 1)).astype(np.float32), (0, 0), 3)
    a *= (0.93 + 0.1 * cv2.resize(m, (w, h)))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def foto(nome, w, h, ganho=1.0, cinza=True):
    im = base(nome, ganho=ganho, cinza=cinza)
    p = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((w, h))
    q = Image.new("RGB", (w + 24, h + 24), (240, 238, 232)); q.paste(p, (12, 12)); return q

def tarjado(d, x, y, linhas, f, larg):
    """texto datilografado com tarjas pretas por cima"""
    for i, l in enumerate(linhas):
        yy = y + i * int(f.size * 1.45); d.text((x, yy), l, font=f, fill=(34, 30, 30))
        for _ in range(int(rng.integers(0, 3))):
            a = int(rng.integers(x, x + larg - 160)); b = a + int(rng.integers(60, 220))
            d.rectangle((a, yy - 2, min(b, x + larg), yy + f.size + 4), fill=(8, 8, 8))

def sombra_cola(c, el, xy, ang):
    el = el.convert("RGBA").rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", el.size, (0, 0, 0, 0)); sh.putalpha(el.split()[3].point(lambda v: v * 0.55))
    sh = Image.merge("RGBA", (*Image.new("RGB", el.size, (0, 0, 0)).split(), sh.split()[3])).filter(ImageFilter.GaussianBlur(8))
    c.alpha_composite(sh, (xy[0] + 12, xy[1] + 14)); c.alpha_composite(el, xy)

def clipe(d, x, y):
    d.rounded_rectangle((x, y, x + 34, y + 90), 14, outline=(150, 150, 156), width=5)
    d.rounded_rectangle((x + 8, y + 12, x + 26, y + 70), 9, outline=(185, 185, 190), width=4)

def capa_f():
    """F · a pasta: pasta parda aberta, ficha tarjada, 2 fotos de evidência presas, carimbos"""
    c = papel(1280, 720, (176, 146, 96), 1.6).convert("RGBA")
    doc = papel(620, 760); d = ImageDraw.Draw(doc)
    d.text((40, 36), "SERVIÇO DE CUSTÓDIA · DIVISÃO 12", font=F("Bold", 24), fill=(34, 30, 30))
    d.text((40, 70), "RELATÓRIO DE ESPÉCIE Nº 34", font=F("ExtraBold", 34), fill=(34, 30, 30))
    d.line((40, 118, 580, 118), fill=(34, 30, 30), width=3)
    tarjado(d, 40, 140, ["DESIGNAÇÃO: OS QUE SEGURAM", "ALTURA REAL: 2,40 m (dobrada)", "MEMBROS: 6 · DEDOS: 6 FALANGES",
                         "LOCAL: HOSPITAL ███████ · 11º/12º", "DISFARCE: PESSOAL DE ENFERMAGEM", "OBSERVADOS DESDE: 1974",
                         "CONTATO: NÃO RECOMENDADO", "TESTEMUNHAS: 1 (N.)", "SITUAÇÃO DA TESTEMUNHA: ████████"], F("Medium", 23), 540)
    sombra_cola(c, doc, (60, 40), 3)
    f1 = foto("E01_O_corredor_as_3h12_16x9.jpg", 440, 248, 1.1); dd = ImageDraw.Draw(f1); dd.text((20, 222), "EV-034-A · 03:12", font=F("Bold", 18), fill=(250, 250, 250))
    sombra_cola(c, f1, (620, 70), -5)
    f2 = foto("E14_O_raio_x_16x9.jpg", 380, 214, 1.0); dd = ImageDraw.Draw(f2); dd.text((20, 190), "EV-034-F", font=F("Bold", 18), fill=(250, 250, 250))
    sombra_cola(c, f2, (720, 360), 6)
    d = ImageDraw.Draw(c); clipe(d, 820, 46); clipe(d, 880, 338)
    c = c.convert("RGB")
    carimbo(c, "ULTRASSECRETO", (420, 600), 70, 8, sub="ACESSO NÍVEL 5")
    carimbo(c, "NÃO ABRA", (1060, 620), 60, -14, sub="CÓPIA VAZADA")
    return vhs(np.array(c, np.float32), 0.5)

def capa_g():
    """G · a evidência: prancha da anatomia como foto de evidência, régua, etiqueta, tarjas no rosto"""
    c = Image.new("RGBA", (1280, 720), (16, 16, 18, 255))
    p = foto("E11_A_prancha_de_lado_16x9.jpg", 760, 428, 1.0, cinza=False)
    sombra_cola(c, p, (60, 110), -2)
    d = ImageDraw.Draw(c)
    for i in range(0, 21):                                                 # régua
        x = 90 + i * 34; d.line((x, 580, x, 600 if i % 5 else 612), fill=(230, 230, 220), width=3)
    d.text((90, 618), "0        5        10       15       20 cm", font=F("Bold", 18), fill=(230, 230, 220))
    et = papel(380, 230, (240, 236, 220)); de = ImageDraw.Draw(et)
    de.rectangle((0, 0, 379, 52), fill=(150, 18, 18)); de.text((16, 10), "EVIDÊNCIA", font=F("ExtraBold", 30), fill=(255, 240, 240))
    tarjado(de, 16, 70, ["CASO: PRA-034", "ITEM: PRANCHA 2 (LATERAL)", "ORIGEM: 12º ANDAR", "NÃO DIVULGAR"], F("Bold", 22), 340)
    sombra_cola(c, et, (850, 120), 4)
    c = c.convert("RGB"); d = ImageDraw.Draw(c)
    txt(d, (850, 370), "ISSO NÃO", F("ExtraBold", 66), (240, 238, 230), 6)
    txt(d, (850, 445), "ERA PRA", F("ExtraBold", 66), (240, 238, 230), 6)
    txt(d, (850, 520), "VAZAR.", F("ExtraBold", 66), VERM, 6)
    carimbo(c, "CLASSIFICADO", (470, 150), 56, -8)
    return vhs(np.array(c, np.float32), 0.7)

def capa_h():
    """H · o terminal: arquivo do sistema interno, ACESSO NEGADO por cima do raio-x"""
    im = base("E14_O_raio_x_16x9.jpg", ganho=0.8, cinza=True); im[..., 1] *= 1.08
    c = vhs(im, 1.0); d = ImageDraw.Draw(c, "RGBA")
    d.rectangle((0, 0, 1280, 720), fill=(0, 30, 10, 70))
    for y in range(0, 720, 4): d.line((0, y, 1280, y), fill=(0, 0, 0, 50))
    G = (120, 255, 150)
    d.text((40, 90), "> ARQUIVO_CUSTODIA/ESPECIES/034/", font=F("Bold", 30), fill=G)
    d.text((40, 132), "> abrir protocolo_34_integracao.mp4", font=F("Bold", 30), fill=G)
    x0, y0, x1, y1 = 300, 250, 980, 470
    d.rectangle((x0, y0, x1, y1), fill=(10, 0, 0, 225), outline=VERM, width=6)
    d.text((640, 330), "ACESSO NEGADO", font=F("ExtraBold", 84), fill=VERM, anchor="mm")
    d.text((640, 410), "NÍVEL 5 · ESTE ACESSO FOI REGISTRADO", font=F("Bold", 28), fill=(240, 220, 220), anchor="mm")
    d.text((40, 560), "> copiando mesmo assim... 87%", font=F("Bold", 30), fill=G)
    d.rectangle((40, 606, 700, 636), outline=G, width=3); d.rectangle((44, 610, 44 + int(652 * .87), 632), fill=G)
    carimbo(c, "NÃO ABRA", (1080, 600), 58, 12, sub="PRA-034")
    d = ImageDraw.Draw(c); txt(d, (44, 34), "TERMINAL 12 · SEM AUTORIZAÇÃO", F("Bold", 30), (236, 236, 232), 4)
    return c

for nome, fn in (("A_prancha", capa_a), ("B_treinamento", capa_b), ("C_olho_verde", capa_c), ("D_espelho", capa_d), ("E_sombra", capa_e), ("F_dossie", capa_f), ("G_evidencia", capa_g), ("H_terminal", capa_h)):
    fn().save(OUT + f"capa_ep02_{nome}.jpg", quality=92); print(nome)
