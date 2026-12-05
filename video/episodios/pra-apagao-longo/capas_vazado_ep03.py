"""Capas do EP03 (1280×720) no estilo "vazado / NÃO ABRA" (o EP02 escolhido foi o terminal). Mídia fora do git.
A = terminal sobre a câmera térmica · B = dossiê (ficha do cidadão, escama, muda) · C = CCTV, senha 047 · D = a prancha como evidência"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = "/tmp/claude-0/pra-longo/ep03/imgs/16x9_LONGO/"; OUT = "/home/user/jogo/previas/custodia_ep03/"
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


def termica():
    im = base("F16_O_salao_para_a_camera_termica_16x9.jpg"); g = im.mean(2) / 255
    r, gg, b = im[..., 0], im[..., 1], im[..., 2]
    verde = np.clip((gg - np.maximum(r, b)) / 40, 0, 1); pessoa = (1 - verde) * np.clip((0.75 - g) * 2.2, 0, 1)
    yy = np.arange(720)[:, None] / 720
    cal = 0.28 + 0.12 * g + 0.6 * cv2.GaussianBlur((pessoa * (yy > 0.36)).astype(np.float32), (0, 0), 4)
    cal[:int(0.36 * 720)] = 0.26 + 0.1 * g[:int(0.36 * 720)]
    fig = np.zeros((720, 1280), np.float32); cv2.ellipse(fig, (727, 167), (17, 23), 0, 0, 360, 1, -1); cv2.ellipse(fig, (727, 220), (32, 40), 0, 0, 360, 1, -1)
    cal = cv2.GaussianBlur(np.clip(cal - 0.22 * cv2.GaussianBlur(fig, (0, 0), 3), 0, 1).astype(np.float32), (0, 0), 2)
    return cv2.applyColorMap((cal * 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1].astype(np.float32)

def capa_a():
    """A · o terminal: ACESSO NEGADO por cima da câmera térmica (a figura fria atrás do balcão)"""
    c = vhs(termica(), 0.9); d = ImageDraw.Draw(c, "RGBA")
    for y in range(0, 720, 4): d.line((0, y, 1280, y), fill=(0, 0, 0, 45))
    G = (120, 255, 150)
    d.rectangle((30, 84, 760, 176), fill=(0, 0, 0, 170))
    d.text((40, 90), "> ARQUIVO_CUSTODIA/ESPECIES/047/", font=F("Bold", 30), fill=G)
    d.text((40, 132), "> abrir padrao_47_formacao_balcao.mp4", font=F("Bold", 30), fill=G)
    d.ellipse((672, 112, 782, 290), outline=(255, 255, 255, 255), width=6)
    x0, y0, x1, y1 = 260, 330, 1020, 530
    d.rectangle((x0, y0, x1, y1), fill=(10, 0, 0, 225), outline=VERM, width=6)
    d.text((640, 405), "ACESSO NEGADO", font=F("ExtraBold", 84), fill=VERM, anchor="mm")
    d.text((640, 480), "CASTA 4 · ESTE ACESSO FOI REGISTRADO", font=F("Bold", 28), fill=(240, 220, 220), anchor="mm")
    d.rectangle((30, 560, 720, 650), fill=(0, 0, 0, 170))
    d.text((40, 566), "> copiando mesmo assim... 91%", font=F("Bold", 30), fill=G)
    d.rectangle((40, 610, 700, 638), outline=G, width=3); d.rectangle((44, 614, 44 + int(652 * .91), 634), fill=G)
    carimbo(c, "NÃO ABRA", (1080, 620), 56, 12, sub="PRA-047")
    d = ImageDraw.Draw(c); txt(d, (44, 34), "TERM · 17.0 °C · SEM AUTORIZAÇÃO", F("Bold", 30), (236, 236, 232), 4)
    return c

def capa_b():
    """B · o dossiê: ficha do cidadão (MADURO), a escama na luz roxa e a muda, carimbos"""
    c = papel(1280, 720, (176, 146, 96), 1.6).convert("RGBA")
    doc = papel(620, 700); d = ImageDraw.Draw(doc)
    d.text((40, 36), "ARQUIVO -3 · FICHA DO CIDADÃO", font=F("Bold", 24), fill=(34, 30, 30))
    d.text((40, 70), "ESPÉCIE Nº 47 · CASTA 4", font=F("ExtraBold", 34), fill=(34, 30, 30))
    d.line((40, 118, 580, 118), fill=(34, 30, 30), width=3)
    tarjado(d, 40, 140, ["DESIGNAÇÃO: OS DE SANGUE FRIO", "LOCAL: POSTO CENTRAL · BALCÃO 12", "ALIMENTO: CALOR (RAIVA)",
                         "DISFARCE: ████████████", "MUDA: A CADA 7 ANOS", "TEMPO DE ESPERA: 4.212 H",
                         "TEMPERATURA: ALTA · MADURO", "TESTEMUNHAS: 1 (J.)"], F("Medium", 23), 540)
    sombra_cola(c, doc, (60, 40), 3)
    f1 = foto("F05_A_escama_na_luz_roxa_16x9.jpg", 440, 248, 1.15, cinza=False); dd = ImageDraw.Draw(f1); dd.text((20, 222), "EV-047-A · LUZ NEGRA", font=F("Bold", 18), fill=(250, 250, 250))
    sombra_cola(c, f1, (620, 70), -5)
    f2 = foto("F08_A_muda_no_arquivo_morto_16x9.jpg", 380, 214, 1.1); dd = ImageDraw.Draw(f2); dd.text((20, 190), "EV-047-F · A MUDA", font=F("Bold", 18), fill=(250, 250, 250))
    sombra_cola(c, f2, (720, 360), 6)
    d = ImageDraw.Draw(c); clipe(d, 820, 46); clipe(d, 880, 338)
    c = c.convert("RGB")
    carimbo(c, "ULTRASSECRETO", (420, 610), 70, 8, sub="ACESSO CASTA 4")
    carimbo(c, "NÃO ABRA", (1060, 630), 60, -14, sub="CÓPIA VAZADA")
    return vhs(np.array(c, np.float32), 0.5)

def capa_c():
    """C · a câmera do salão às 3h12, o painel chamando a senha 047"""
    im = base("F01_Os_doze_guiches_as_3h12_16x9.jpg", ganho=0.9)
    c = vhs(im, 0.8); d = ImageDraw.Draw(c)
    d.rectangle((830, 100, 1240, 230), fill=(8, 6, 6), outline=(70, 70, 70), width=4)
    d.text((850, 108), "SENHA", font=F("Bold", 22), fill=(150, 150, 145)); d.text((1080, 108), "GUICHÊ", font=F("Bold", 22), fill=(150, 150, 145))
    d.text((846, 132), "047", font=F("ExtraBold", 84), fill=(255, 45, 32)); d.text((1080, 132), "12", font=F("ExtraBold", 84), fill=(255, 45, 32))
    txt(d, (60, 440), "ELES VIRARAM", F("ExtraBold", 84), (240, 238, 230), 7)
    txt(d, (60, 540), "PRA CÂMERA.", F("ExtraBold", 84), VERM, 7)
    txt(d, (44, 34), "CAM 01 · SALÃO DE ATENDIMENTO", F("Bold", 30), (236, 236, 232), 4)
    txt(d, (980, 676), "03:12:00", F("Bold", 30), (236, 236, 232), 4)
    carimbo(c, "NÃO ABRA", (1080, 520), 54, -10, sub="PRA-047")
    return c

def capa_d():
    """D · a evidência: a prancha de anatomia, etiqueta, "ISSO NÃO ERA PRA VAZAR." """
    c = Image.new("RGBA", (1280, 720), (16, 16, 18, 255))
    p = foto("F11_A_prancha_de_anatomia_16x9.jpg", 760, 428, 1.0, cinza=False)
    sombra_cola(c, p, (60, 110), -2)
    d = ImageDraw.Draw(c)
    for i in range(0, 21):
        x = 90 + i * 34; d.line((x, 580, x, 600 if i % 5 else 612), fill=(230, 230, 220), width=3)
    d.text((90, 618), "0        5        10       15       20 cm", font=F("Bold", 18), fill=(230, 230, 220))
    et = papel(380, 230, (240, 236, 220)); de = ImageDraw.Draw(et)
    de.rectangle((0, 0, 379, 52), fill=(150, 18, 18)); de.text((16, 10), "EVIDÊNCIA", font=F("ExtraBold", 30), fill=(255, 240, 240))
    tarjado(de, 16, 70, ["CASO: PRA-047", "ITEM: PRANCHA 1 (FRENTE)", "ORIGEM: ARQUIVO -3", "NÃO DIVULGAR"], F("Bold", 22), 340)
    sombra_cola(c, et, (850, 120), 4)
    c = c.convert("RGB"); d = ImageDraw.Draw(c)
    txt(d, (850, 370), "ELE ESTÁ", F("ExtraBold", 66), (240, 238, 230), 6)
    txt(d, (850, 445), "ATRÁS DO", F("ExtraBold", 66), (240, 238, 230), 6)
    txt(d, (850, 520), "BALCÃO.", F("ExtraBold", 66), VERM, 6)
    carimbo(c, "CLASSIFICADO", (470, 150), 56, -8)
    return vhs(np.array(c, np.float32), 0.7)

if __name__ == "__main__" and not any(x in __import__("sys").argv for x in ("--novas", "--vazadas", "--fotos", "--area")):
    for nome, fn in (("A_terminal", capa_a), ("B_dossie", capa_b), ("C_senha047", capa_c), ("D_evidencia", capa_d)):
        fn().save(OUT + f"capa_ep03_{nome}.jpg", quality=92); print(nome)

if "--novas" in __import__("sys").argv:

    V = "/tmp/claude-0/pra-longo/ep03/imgs/9x16_SHORTS/F11_A_prancha_de_anatomia_9x16.jpg"

    def rosto(y0=40, y1=420, x0=320, x1=760):
        """o rosto da prancha (9:16, mais resolução), papel escurecido, pupilas em risco"""
        im = cv2.cvtColor(cv2.imread(V), cv2.COLOR_BGR2RGB).astype(np.float32)
        for (cx, cy) in ((472, 146), (608, 146)):                        # a pupila vira um risco vertical
            cv2.ellipse(im, (cx, cy), (6, 20), 0, 0, 360, (12, 10, 8), -1)
        return im[y0:y1, x0:x1]

    def tinta_escura(a, frio=True):
        """traço da gravura em claro sobre fundo quase preto (negativo frio)"""
        g = a.mean(2); papel_ = cv2.GaussianBlur(g, (0, 0), 25)
        linha = np.clip((papel_ - g) / 60, 0, 1)                        # o traço
        base = 8 + 235 * linha ** 0.8
        cor = np.array([0.80, 0.92, 1.0] if frio else [1.0, 0.92, 0.8], np.float32)
        return base[..., None] * cor

    def capa_e():
        """E · o rosto: close da criatura, negativo frio, pupila em risco brilhando"""
        r = rosto(); r = cv2.resize(r, (int(r.shape[1] * 720 / r.shape[0]), 720), interpolation=cv2.INTER_CUBIC)
        t = tinta_escura(r); out = np.full((720, 1280, 3), 6, np.float32)
        x = 1280 - t.shape[1] + 20; out[:, max(0, x):] = t[:, max(0, -x):][:, :1280 - max(0, x)]
        sc = 720 / 380
        for (cx, cy) in ((472, 146), (608, 146)):                        # brilho nos olhos
            px, py = int(x + (cx - 320) * sc), int((cy - 40) * sc)
            gl = np.zeros((720, 1280), np.float32); cv2.ellipse(gl, (px, py), (int(7 * sc), int(22 * sc)), 0, 0, 360, 1, -1)
            out += cv2.GaussianBlur(gl, (0, 0), 14)[..., None] * np.array([220, 190, 60], np.float32) * 1.4
            cv2.ellipse(out, (px, py), (int(4 * sc), int(19 * sc)), 0, 0, 360, (10, 8, 4), -1)
        c = vhs(out, 0.8); d = ImageDraw.Draw(c)
        txt(d, (60, 250), "SANGUE FRIO", F("ExtraBold", 96), (236, 240, 244), 7)
        txt(d, (60, 360), "COME SANGUE", F("ExtraBold", 96), (236, 240, 244), 7)
        txt(d, (60, 470), "QUENTE.", F("ExtraBold", 96), VERM, 7)
        txt(d, (44, 34), "▶ PLAY", F("Bold", 34), (236, 236, 232), 4); txt(d, (60, 640), "PRA-047 · USO INTERNO", F("Bold", 30), (200, 205, 210), 4)
        return c

    def capa_f():
        """F · o olho: o estudo do olho em tela cheia, frio, a membrana fechando"""
        im = base("F13_O_olho_estudo_16x9.jpg", ganho=1.0); t = tinta_escura(im) * 0.9
        m = np.zeros((720, 1280), np.float32); cv2.ellipse(m, (640, 360), (40, 300), 0, 0, 360, 1, -1)
        t += cv2.GaussianBlur(m, (0, 0), 40)[..., None] * np.array([200, 170, 40], np.float32) * 0.9
        c = vhs(t, 0.9); d = ImageDraw.Draw(c)
        txt(d, (60, 520), "ELE SENTE", F("ExtraBold", 84), (236, 240, 244), 7)
        txt(d, (60, 610), "A SUA RAIVA.", F("ExtraBold", 84), VERM, 7)
        carimbo(c, "NÃO ABRA", (1080, 110), 50, 10, sub="PRA-047")
        return c

    def capa_g():
        """G · a criatura inteira na câmera térmica: azul-fria sobre o fundo quente"""
        im = cv2.cvtColor(cv2.imread(V), cv2.COLOR_BGR2RGB).astype(np.float32)
        g = im.mean(2); fundo = cv2.GaussianBlur(g, (0, 0), 30)
        corpo = cv2.GaussianBlur(np.clip((fundo - g) / 25, 0, 1), (0, 0), 9)
        corpo = np.clip(corpo * 2.4, 0, 1); corpo[:, :170] = 0; corpo[:, -170:] = 0; corpo[:30] = 0; corpo = cv2.GaussianBlur(np.clip((corpo - 0.3) / 0.7, 0, 1), (0, 0), 3)
        corpo = corpo[40:1460]; corpo = cv2.resize(corpo, (int(corpo.shape[1] * 720 / corpo.shape[0]), 720))
        m = np.zeros((720, 1280), np.float32); x = 1280 - corpo.shape[1] - 120; m[:, x:x + corpo.shape[1]] = corpo
        ruido = cv2.GaussianBlur(np.random.default_rng(3).random((720, 1280)).astype(np.float32), (0, 0), 25)
        cal = np.clip(0.70 + 0.35 * (ruido - ruido.mean()) - 0.7 * m, 0, 1)
        out = cv2.applyColorMap((cal * 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1].astype(np.float32)
        c = vhs(out, 0.8); d = ImageDraw.Draw(c, "RGBA")
        for y in range(0, 720, 4): d.line((0, y, 1280, y), fill=(0, 0, 0, 40))
        txt(d, (44, 34), "TERM · 17.0 °C · BALCÃO 12", F("Bold", 30), (236, 236, 232), 4)
        txt(d, (60, 330), "FRIO COMO", F("ExtraBold", 92), (240, 240, 240), 8)
        txt(d, (60, 440), "A PAREDE.", F("ExtraBold", 92), (20, 30, 120), 8)
        carimbo(c, "NÃO ABRA", (300, 620), 52, -8, sub="PRA-047")
        return c

    for nome, fn in (("E_rosto", capa_e), ("F_olho", capa_f), ("G_termica", capa_g)):
        fn().save(OUT + f"capa_ep03_{nome}.jpg", quality=92); print(nome)

# ======================================================================= capas "vazadas de verdade" (H, I, J)
# nada de título de thumb: é a foto/scan do arquivo. Órgão inventado (nenhuma agência real escrita).
import sys as _sys
if "--vazadas" in _sys.argv:
    V = "/tmp/claude-0/pra-longo/ep03/imgs/9x16_SHORTS/F11_A_prancha_de_anatomia_9x16.jpg"
    FMAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)
    FMAO = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", t)

    def jpeg(a, q=38, vezes=2):
        im = np.clip(a, 0, 255).astype(np.uint8)
        for _ in range(vezes): im = cv2.imdecode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1], 1)
        return im.astype(np.float32)

    def foto_criatura(w, h, y0=60, y1=700, x0=230, x1=850, pb=True):
        """a prancha vira uma "foto" brilhante: contraste alto, grão, pupila em risco"""
        im = cv2.cvtColor(cv2.imread(V), cv2.COLOR_BGR2RGB).astype(np.float32)
        for (cx, cy) in ((472, 146), (608, 146)): cv2.ellipse(im, (cx, cy), (6, 20), 0, 0, 360, (12, 10, 8), -1)
        im = im[y0:y1, x0:x1]; g = im.mean(2, keepdims=True)
        im = np.clip((g - 150) * 2.0 + 140, 0, 255).repeat(3, 2) if pb else im
        im = cv2.resize(im, (w, h)) + rng.normal(0, 10, (h, w, 1))
        return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))

    def pagina(w=1100, h=1400):
        pg = papel(w, h, (236, 233, 222), 1.2); d = ImageDraw.Draw(pg)
        d.text((60, 50), "SERVIÇO DE CUSTÓDIA · DIVISÃO DE ESPÉCIES", font=FMAQ(34), fill=(30, 30, 34))
        d.text((60, 96), "RELATÓRIO Nº 047 · CÓPIA 3 DE 3", font=FMAQ(34), fill=(30, 30, 34))
        d.line((60, 150, w - 60, 150), fill=(30, 30, 34), width=3)
        return pg, d

    def carimbo_doc(c, s, centro, tam, ang, sub=None): carimbo(c, s, centro, tam, ang, sub=sub)

    def perspectiva(img, dst, W_=1280, H_=720, fundo=None):
        h, w = img.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(dst))
        out = cv2.warpPerspective(img, M, (W_, H_), borderValue=(0, 0, 0))
        m = cv2.warpPerspective(np.ones((h, w), np.float32), M, (W_, H_))[..., None]
        return out * m + (fundo if fundo is not None else 0) * (1 - m)

    def celular(a, quente=True):
        """foto de celular às escondidas: luz desigual, flash estourado num canto, tremida, ruído, jpeg"""
        yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
        luz = 0.55 + 0.6 * np.exp(-(((xx - 820) / 520) ** 2 + ((yy - 300) / 380) ** 2))
        a = a * luz[..., None] + 140 * np.exp(-(((xx - 900) / 90) ** 2 + ((yy - 230) / 60) ** 2))[..., None]
        a = cv2.filter2D(a, -1, np.ones((1, 5), np.float32) / 5)
        a = a * (np.array([1.06, 1.0, 0.86], np.float32) if quente else 1) + rng.normal(0, 7, (720, 1280, 1))
        return jpeg(a, 42)

    def capa_h():
        """H · foto de celular da pasta aberta na mesa: relatório tarjado, foto da criatura presa com clipe"""
        pg, d = pagina()
        tarjado(d, 60, 190, ["DESIGNAÇÃO: OS DE SANGUE FRIO (CASTA 4)", "LOCAL DE COLETA: ARQUIVO -3 · ███████", "ALTURA: 2,10 m (POSTURA BAIXA)",
                             "TEMPERATURA CORPORAL: AMBIENTE", "ALIMENTO: CALOR HUMANO (RAIVA)", "OBSERVADOS DESDE: ████",
                             "CONTENÇÃO: NÃO SE APLICA", "DIVULGAÇÃO: PROIBIDA"], FMAQ(30), 980)
        fo = foto_criatura(560, 620, y0=40, y1=640); fq = Image.new("RGB", (588, 690), (244, 242, 236)); fq.paste(fo, (14, 14))
        ImageDraw.Draw(fq).text((18, 646), "EV-047-01 · ARQ. -3", font=FMAQ(26), fill=(30, 30, 30))
        pg.paste(fq.rotate(-4, expand=True, fillcolor=(236, 233, 222)), (470, 600))
        d = ImageDraw.Draw(pg); clipe(d, 720, 575)
        d.text((60, 1180), "não era pra sair daqui.", font=FMAO(52), fill=(190, 30, 30))
        pg = pg.convert("RGB"); carimbo_doc(pg, "SIGILO MÁXIMO", (260, 820), 64, 9, sub="NÃO REPRODUZIR")
        mesa_ = np.zeros((720, 1280, 3), np.float32) + np.array([58, 44, 32], np.float32) + rng.normal(0, 6, (720, 1280, 1))
        pasta = np.array(papel(1300, 1500, (178, 146, 94), 1.6)).astype(np.float32)
        a = perspectiva(pasta, [[150, -90], [1240, -40], [1290, 790], [40, 760]], fundo=mesa_)
        a = perspectiva(np.array(pg).astype(np.float32), [[330, -60], [1130, -20], [1180, 770], [230, 745]], fundo=a)
        return Image.fromarray(np.clip(celular(a), 0, 255).astype(np.uint8))

    def capa_i():
        """I · fax/xerox escaneado torto: página 4 de 12, foto da criatura estourada no toner"""
        pg, d = pagina(1600, 900)
        d.rectangle((0, 0, 1600, 34), fill=(20, 20, 20)); d.text((20, 2), "RECEBIDO 03:12  ·  DE: ██████████  ·  PÁG 04/12  ·  ESPÉCIE 047", font=FMAQ(26), fill=(230, 230, 230))
        fo = foto_criatura(560, 640, y0=40, y1=520, x0=290, x1=790)
        pg.paste(fo, (60, 200))
        tarjado(d, 680, 200, ["ITEM: PRANCHA 1 (FRENTE)", "ORIGEM: ARQUIVO -3", "PUPILA: VERTICAL", "FOSSETAS: 2 (CALOR)",
                              "MUDA: A CADA 7 ANOS", "VISTO EM: ATRÁS DO BALCÃO", "STATUS: ████████"], FMAQ(36), 860)
        d.text((680, 740), "eles estão em todo lugar", font=FMAO(48), fill=(20, 20, 20))
        g = np.array(pg.convert("L")).astype(np.float32)
        g = np.clip((g - 110) * 2.4 + 128, 0, 255)                                     # xerox: contraste de toner
        g = g + (rng.random(g.shape) < 0.004) * -200 + rng.normal(0, 8, g.shape)
        for _ in range(6):
            y = int(rng.integers(0, 900)); g[y:y + 2] *= 0.6                               # riscos do cilindro
        rgb = np.repeat(g[..., None], 3, 2)
        a = perspectiva(rgb, [[60, 40], [1250, 10], [1270, 700], [40, 735]], fundo=np.zeros((720, 1280, 3), np.float32) + 18)
        c = Image.fromarray(np.clip(jpeg(a, 35), 0, 255).astype(np.uint8))
        carimbo(c, "NÃO ABRA", (1060, 600), 58, -11, sub="CÓPIA VAZADA")
        return c

    def capa_j():
        """J · celular filmando um monitor de tubo: a câmera térmica com a criatura fria, moiré e reflexo"""
        V2 = V; im = cv2.cvtColor(cv2.imread(V2), cv2.COLOR_BGR2RGB).astype(np.float32)
        g = im.mean(2); fundo = cv2.GaussianBlur(g, (0, 0), 30)
        corpo = np.clip(cv2.GaussianBlur(np.clip((fundo - g) / 25, 0, 1), (0, 0), 9) * 2.4, 0, 1); corpo[:, :170] = 0; corpo[:, -170:] = 0
        corpo = cv2.GaussianBlur(np.clip((corpo - 0.3) / 0.7, 0, 1), (0, 0), 3)[40:1460]
        corpo = cv2.resize(corpo, (int(corpo.shape[1] * 600 / corpo.shape[0]), 600))
        m = np.zeros((600, 800), np.float32); x = 400 - corpo.shape[1] // 2; m[:, x:x + corpo.shape[1]] = corpo
        ru = cv2.GaussianBlur(rng.random((600, 800)).astype(np.float32), (0, 0), 20)
        cal = np.clip(0.7 + 0.35 * (ru - ru.mean()) - 0.7 * m, 0, 1)
        tela = cv2.applyColorMap((cal * 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1].astype(np.float32)
        t = Image.fromarray(tela.astype(np.uint8)); d = ImageDraw.Draw(t)
        d.text((20, 14), "TERM 17.0°C  CAM-12  03:12:00", font=FMAQ(28), fill=(240, 240, 240)); d.text((20, 560), "REC ●  ARQ-047.VHS", font=FMAQ(28), fill=(240, 240, 240))
        tela = np.array(t).astype(np.float32)
        yy, xx = np.mgrid[0:600, 0:800].astype(np.float32)
        tela *= (0.75 + 0.25 * np.sin(yy * np.pi / 2.2))[..., None]                       # linhas do tubo
        tela *= (1 - 0.55 * np.clip(((xx - 400) / 400) ** 4 + ((yy - 300) / 300) ** 4, 0, 1))[..., None]
        sala = np.zeros((720, 1280, 3), np.float32) + np.array([14, 14, 18], np.float32)
        a = perspectiva(tela, [[250, 70], [1080, 110], [1060, 650], [270, 680]], fundo=sala)
        moi = 0.12 * np.sin((np.mgrid[0:720, 0:1280][1] * 0.9 + np.mgrid[0:720, 0:1280][0] * 0.31))
        a = a * (1 + moi[..., None])
        yy2, xx2 = np.mgrid[0:720, 0:1280].astype(np.float32)
        a += 55 * np.exp(-(((xx2 - 420) / 160) ** 2 + ((yy2 - 200) / 90) ** 2))[..., None]   # reflexo da lâmpada no vidro
        a = cv2.GaussianBlur(a, (0, 0), 1.1) + rng.normal(0, 9, (720, 1280, 1))
        c = Image.fromarray(np.clip(jpeg(a, 40), 0, 255).astype(np.uint8))
        carimbo(c, "NÃO ABRA", (1120, 640), 46, 8, sub="PRA-047")
        return c

    for nome, fn in (("H_pasta", capa_h),) if "--so-h" in _sys.argv else (("H_pasta", capa_h), ("I_fax", capa_i), ("J_monitor", capa_j)):
        fn().save(OUT + f"capa_ep03_{nome}.jpg", quality=92); print(nome)

# ======================================================================= capas com FOTO da criatura (K–O)
# fotos geradas no vidIQ (05/12) em /tmp/claude-0/pra-longo/ep03/capa_fotos/. Tratamento de vazamento, pouco texto.
if "--fotos" in _sys.argv:
    FP = "/tmp/claude-0/pra-longo/ep03/capa_fotos/"
    FMAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)
    FMAO = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", t)

    def ler(n, ganho=1.0):
        im = cv2.cvtColor(cv2.imread(FP + n), cv2.COLOR_BGR2RGB).astype(np.float32)
        return cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA) * ganho

    def jpeg(a, q=45, vezes=2):
        im = np.clip(a, 0, 255).astype(np.uint8)
        for _ in range(vezes): im = cv2.imdecode(cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])[1], 1)
        return im.astype(np.float32)

    def filme(a):
        """foto de filme dos anos 90 escaneada: grão, cor puxada, vinheta"""
        a = a * np.array([1.04, 1.0, 0.9], np.float32) + rng.normal(0, 9, (720, 1280, 1))
        yy, xx = np.mgrid[0:720, 0:1280]
        a *= (1 - 0.45 * np.clip(((xx - 640) / 1280) ** 2 * 2 + ((yy - 360) / 720) ** 2 * 1.8, 0, 1))[..., None]
        return jpeg(a, 50)

    def data_laranja(d, s, x=850, y=645):
        """a data da câmera de filme, em laranja"""
        f = F("Bold", 40)
        for k in (6, 3): d.text((x, y), s, font=f, fill=(255, 120, 20, 60), stroke_width=k, stroke_fill=(255, 100, 0, 40))
        d.text((x, y), s, font=f, fill=(255, 150, 40))

    def capa_k():
        c = Image.fromarray(np.clip(filme(ler("K_autopsia.jpg")), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c, "RGBA")
        d.text((205, 735 * 720 // 1152), "047", font=FMAO(46), fill=(30, 30, 30))
        data_laranja(d, "'97 12 05  03:12")
        return c

    def capa_l():
        a = ler("L_arquivo_ir.jpg"); a = cv2.resize(cv2.resize(a, (640, 360)), (1280, 720))
        c = Image.fromarray(np.clip(jpeg(a + rng.normal(0, 10, (720, 1280, 1)), 35), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c)
        txt(d, (40, 30), "CAM 07 · ARQUIVO -3", F("Bold", 36), (236, 236, 232), 4)
        txt(d, (900, 30), "● REC", F("Bold", 36), (230, 50, 50), 4)
        txt(d, (780, 660), "05-12-20██  03:12:44", F("Bold", 34), (236, 236, 232), 4)
        d.ellipse((515, 320, 690, 450), outline=(230, 40, 40), width=6)
        return c

    def capa_m():
        c = Image.fromarray(np.clip(filme(ler("M_guiche.jpg", 0.95)), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c, "RGBA")
        data_laranja(d, "'98 03 12  03:12")
        return c

    def capa_n():
        c = Image.fromarray(np.clip(filme(ler("N_olho.jpg")), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c, "RGBA")
        d.rectangle((0, 0, 1280, 46), fill=(10, 10, 10, 230)); d.text((20, 8), "EV-047-04  ·  ARQ. -3  ·  NÃO DIVULGAR", font=FMAQ(28), fill=(235, 235, 230))
        data_laranja(d, "'97 12 05  03:14")
        return c

    def capa_o():
        """O · a pasta fotografada com o celular, com a foto do guichê presa no relatório"""
        pg = papel(1100, 1400, (236, 233, 222), 1.2); d = ImageDraw.Draw(pg)
        d.text((60, 50), "SERVIÇO DE CUSTÓDIA · DIVISÃO DE ESPÉCIES", font=FMAQ(34), fill=(30, 30, 34))
        d.text((60, 96), "RELATÓRIO Nº 047 · CÓPIA 3 DE 3", font=FMAQ(34), fill=(30, 30, 34)); d.line((60, 150, 1040, 150), fill=(30, 30, 34), width=3)
        tarjado(d, 60, 190, ["DESIGNAÇÃO: OS DE SANGUE FRIO (CASTA 4)", "LOCAL: POSTO CENTRAL · BALCÃO 12", "TEMPERATURA CORPORAL: AMBIENTE",
                             "ALIMENTO: CALOR HUMANO (RAIVA)", "DIVULGAÇÃO: PROIBIDA"], FMAQ(30), 980)
        ft = Image.fromarray(np.clip(filme(ler("M_guiche.jpg")), 0, 255).astype(np.uint8)).resize((900, 506))
        fq = Image.new("RGB", (928, 560), (244, 242, 236)); fq.paste(ft, (14, 14)); ImageDraw.Draw(fq).text((18, 524), "EV-047-03 · GUICHÊ 12 · 03:12", font=FMAQ(24), fill=(30, 30, 30))
        pg.paste(fq.rotate(-3, expand=True, fillcolor=(236, 233, 222)), (80, 430))
        d = ImageDraw.Draw(pg); clipe(d, 520, 405)
        d.text((80, 1080), "não era pra sair daqui.", font=FMAO(56), fill=(190, 30, 30))
        pg = pg.convert("RGB"); carimbo(pg, "SIGILO MÁXIMO", (800, 1250), 60, -7, sub="NÃO REPRODUZIR")
        mesa_ = np.zeros((720, 1280, 3), np.float32) + np.array([58, 44, 32], np.float32) + rng.normal(0, 6, (720, 1280, 1))
        pasta = np.array(papel(1300, 1500, (178, 146, 94), 1.6)).astype(np.float32)
        def persp(img, dst, fundo):
            h, w = img.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(dst))
            out = cv2.warpPerspective(img, M, (1280, 720)); m = cv2.warpPerspective(np.ones((h, w), np.float32), M, (1280, 720))[..., None]
            return out * m + fundo * (1 - m)
        a = persp(pasta, [[150, -90], [1240, -40], [1290, 790], [40, 760]], mesa_)
        a = persp(np.array(pg).astype(np.float32), [[300, -150], [1110, -110], [1160, 820], [210, 790]], a)
        yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
        a = a * (0.6 + 0.55 * np.exp(-(((xx - 760) / 560) ** 2 + ((yy - 330) / 400) ** 2)))[..., None]
        a = cv2.filter2D(a, -1, np.ones((1, 4), np.float32) / 4) * np.array([1.06, 1.0, 0.86], np.float32) + rng.normal(0, 7, (720, 1280, 1))
        return Image.fromarray(np.clip(jpeg(a, 42), 0, 255).astype(np.uint8))

    for nome, fn in (("K_autopsia", capa_k), ("L_arquivo_ir", capa_l), ("M_guiche", capa_m), ("N_olho", capa_n), ("O_pasta_foto", capa_o)):
        fn().save(OUT + f"capa_ep03_{nome}.jpg", quality=92); print(nome)

# ======================================================================= capas "arquivo sigiloso vazado" com as fotos (P–S)
# lugar inventado: ÁREA -3 (o arquivo morto). Nenhuma agência real escrita.
if "--area" in _sys.argv:
    FP = "/tmp/claude-0/pra-longo/ep03/capa_fotos/"
    FMAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)
    FMAO = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", t)

    def ft(n, w, h, borda=14, legenda=None, pb=False, ganho=1.0):
        im = cv2.cvtColor(cv2.imread(FP + n), cv2.COLOR_BGR2RGB).astype(np.float32) * ganho
        H0, W0 = im.shape[:2]; r = w / h
        if W0 / H0 > r: cw = int(H0 * r); x0 = (W0 - cw) // 2; im = im[:, x0:x0 + cw]
        else: ch = int(W0 / r); y0 = (H0 - ch) // 2; im = im[y0:y0 + ch]
        im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        if pb: im = im.mean(2, keepdims=True).repeat(3, 2)
        im = im * np.array([1.03, 1.0, 0.92], np.float32) + rng.normal(0, 7, (h, w, 1))
        p = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
        q = Image.new("RGB", (w + 2 * borda, h + 2 * borda + (40 if legenda else 0)), (242, 240, 234)); q.paste(p, (borda, borda))
        if legenda: ImageDraw.Draw(q).text((borda + 4, h + borda + 8), legenda, font=FMAQ(24), fill=(30, 30, 30))
        return q

    def mesa_escura():
        a = np.zeros((720, 1280, 3), np.float32) + np.array([30, 26, 24], np.float32) + rng.normal(0, 6, (720, 1280, 1))
        yy, xx = np.mgrid[0:720, 0:1280]; a *= (1 - 0.5 * np.clip(((xx - 640) / 1280) ** 2 * 2 + ((yy - 360) / 720) ** 2 * 1.8, 0, 1))[..., None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

    def capa_p():
        """P · o dossiê: pasta 'ÁREA -3', a foto do guichê grande, carimbos"""
        c = papel(1280, 720, (176, 146, 96), 1.6).convert("RGBA")
        doc = papel(470, 640); d = ImageDraw.Draw(doc)
        d.rectangle((0, 0, 470, 60), fill=(150, 18, 18)); d.text((20, 14), "ULTRASSECRETO", font=F("ExtraBold", 32), fill=(255, 240, 240))
        d.text((24, 80), "ÁREA -3 · ARQUIVO MORTO", font=F("Bold", 22), fill=(34, 30, 30))
        d.text((24, 112), "PROJETO SANGUE FRIO", font=F("ExtraBold", 28), fill=(34, 30, 30)); d.line((24, 156, 446, 156), fill=(34, 30, 30), width=3)
        tarjado(d, 24, 176, ["ESPÉCIE: 047 · CASTA 4", "ALTURA: 2,10 m", "SANGUE: FRIO", "ALIMENTO: CALOR HUMANO",
                             "VISTO EM: ATRÁS DO BALCÃO", "QUANTOS: 1 POR BALCÃO", "CONTENÇÃO: NÃO SE APLICA",
                             "TESTEMUNHAS: 1 (J.)", "SITUAÇÃO: ████████"], F("Medium", 21), 420)
        sombra_cola(c, doc, (40, 40), 2)
        f1 = ft("M_guiche.jpg", 680, 383, legenda="EV-047-03 · GUICHÊ 12 · 03:12"); sombra_cola(c, f1, (520, 60), -3)
        f2 = ft("N_olho.jpg", 300, 170, legenda="EV-047-04"); sombra_cola(c, f2, (900, 470), 7)
        d = ImageDraw.Draw(c); clipe(d, 760, 40); clipe(d, 1010, 452)
        c = c.convert("RGB")
        carimbo(c, "CLASSIFICADO", (330, 640), 58, 6, sub="ACESSO NÍVEL 5")
        carimbo(c, "NÃO ABRA", (720, 560), 62, -12, sub="CÓPIA VAZADA")
        return vhs(np.array(c, np.float32), 0.45)

    def capa_q():
        """Q · o terminal: a câmera do arquivo -3 aberta num sistema interno, ACESSO NEGADO, copiando mesmo assim"""
        im = cv2.cvtColor(cv2.imread(FP + "L_arquivo_ir.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
        im = cv2.resize(cv2.resize(im, (640, 360)), (1280, 720))
        c = vhs(im, 0.9); d = ImageDraw.Draw(c, "RGBA")
        for y in range(0, 720, 4): d.line((0, y, 1280, y), fill=(0, 0, 0, 45))
        G = (120, 255, 150)
        d.rectangle((24, 22, 820, 118), fill=(0, 0, 0, 190))
        d.text((36, 30), "> ÁREA_-3/ARQUIVO/ESPECIE_047/CAM07/", font=F("Bold", 28), fill=G)
        d.text((36, 70), "> abrir registro_0312.vhs", font=F("Bold", 28), fill=G)
        d.ellipse((520, 300, 700, 460), outline=(240, 40, 40, 255), width=7)
        x0, y0 = 700, 470
        d.rectangle((x0, y0, 1250, y0 + 150), fill=(10, 0, 0, 230), outline=VERM, width=6)
        d.text((975, y0 + 50), "ACESSO NEGADO", font=F("ExtraBold", 58), fill=VERM, anchor="mm")
        d.text((975, y0 + 110), "ESTE ACESSO FOI REGISTRADO", font=F("Bold", 24), fill=(240, 220, 220), anchor="mm")
        d.rectangle((24, 610, 640, 690), fill=(0, 0, 0, 190))
        d.text((36, 616), "> copiando mesmo assim... 91%", font=F("Bold", 26), fill=G)
        d.rectangle((36, 654, 620, 678), outline=G, width=3); d.rectangle((40, 658, 40 + int(576 * .91), 674), fill=G)
        carimbo(c, "ULTRASSECRETO", (1070, 140), 46, 10)
        return c

    def capa_r():
        """R · a evidência: a autópsia como foto de evidência, etiqueta, régua, carimbos"""
        c = mesa_escura()
        f1 = ft("K_autopsia.jpg", 800, 450, legenda="EV-047-01 · ÁREA -3 · NÃO DIVULGAR"); sombra_cola(c, f1, (40, 80), -2)
        et = papel(360, 250, (240, 236, 220)); de = ImageDraw.Draw(et)
        de.rectangle((0, 0, 359, 52), fill=(150, 18, 18)); de.text((16, 10), "EVIDÊNCIA", font=F("ExtraBold", 30), fill=(255, 240, 240))
        tarjado(de, 16, 70, ["CASO: PRA-047", "ITEM: ESPÉCIME 1", "ORIGEM: ÁREA -3", "TEMP.: AMBIENTE", "NÃO DIVULGAR"], F("Bold", 22), 320)
        sombra_cola(c, et, (880, 90), 4)
        c = c.convert("RGB"); d = ImageDraw.Draw(c)
        d.ellipse((240, 330, 470, 470), outline=(230, 30, 30), width=7)
        d.text((880, 380), "achado atrás", font=FMAO(52), fill=(230, 40, 36)); d.text((880, 440), "do balcão 12.", font=FMAO(52), fill=(230, 40, 36))
        carimbo(c, "CLASSIFICADO", (1040, 610), 54, -8, sub="NÍVEL 5")
        return vhs(np.array(c, np.float32), 0.6)

    def capa_s():
        """S · o mural: o olho em tela cheia e as fotos presas por cima, carimbos"""
        im = cv2.cvtColor(cv2.imread(FP + "N_olho.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
        im = cv2.resize(im, (1280, 720)) * 0.85
        c = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert("RGBA")
        f1 = ft("M_guiche.jpg", 360, 203, legenda="GUICHÊ 12 · 03:12", ganho=1.1); sombra_cola(c, f1, (850, 40), 6)
        f2 = ft("L_arquivo_ir.jpg", 330, 186, legenda="CAM 07 · ÁREA -3"); sombra_cola(c, f2, (880, 330), -5)
        d = ImageDraw.Draw(c); clipe(d, 1010, 22); clipe(d, 1030, 316)
        c = c.convert("RGB"); d = ImageDraw.Draw(c)
        d.rectangle((0, 0, 820, 54), fill=(10, 10, 10)); d.text((20, 10), "ESPÉCIE 047 · ÁREA -3 · ARQUIVO VAZADO", font=F("Bold", 30), fill=(240, 240, 235))
        carimbo(c, "ULTRASSECRETO", (330, 620), 64, 5, sub="NÃO ABRA")
        return vhs(np.array(c, np.float32), 0.5)

    for nome, fn in (("P_dossie", capa_p), ("Q_terminal", capa_q), ("R_evidencia", capa_r), ("S_mural", capa_s)):
        fn().save(OUT + f"capa_ep03_{nome}.jpg", quality=92); print(nome)
