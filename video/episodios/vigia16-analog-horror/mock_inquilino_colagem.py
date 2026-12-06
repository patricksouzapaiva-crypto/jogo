"""O Inquilino em colagem de fotos reais (FSA/OWI 1935-45, Library of Congress, domínio público).
Uso: python3 colagem.py <dir_fotos v_*.jpg> <dir_fontes> <saida> [debug]"""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageFont, ImageEnhance
SRC, FD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
rng = np.random.default_rng(5)
def foto(n): return ImageOps.grayscale(Image.open(f"{SRC}/v_{n}.jpg")).convert("RGB")
def tesoura(img, jit=4, borda=3, rot=0, sombra=True):
    """recorta com borda de tesoura irregular + filete de papel branco"""
    img = img.convert("RGBA"); w, h = img.size
    pts = []
    for (x0, y0, x1, y1) in ((0, 0, w, 0), (w, 0, w, h), (w, h, 0, h), (0, h, 0, 0)):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 25))
        for t in np.linspace(0, 1, n, endpoint=False):
            pts.append((x0 + (x1 - x0) * t + rng.uniform(-jit, jit), y0 + (y1 - y0) * t + rng.uniform(-jit, jit)))
    pad = int(borda + jit + 2)
    M = Image.new("L", (w + 2 * pad, h + 2 * pad)); ImageDraw.Draw(M).polygon([(x + pad, y + pad) for x, y in pts], fill=255)
    big = Image.new("RGBA", M.size, (0, 0, 0, 0)); big.paste(img, (pad, pad))
    inner = M.filter(ImageFilter.MinFilter(2 * borda + 1)) if borda else M
    papel = Image.new("RGBA", M.size, (236, 232, 222, 255))
    out = Image.composite(big, papel, inner); out.putalpha(M)
    if rot: out = out.rotate(rot, expand=True, resample=Image.BICUBIC)
    return out
def cola(base, peca, xy, sombra=True):
    if sombra:
        a = peca.split()[3].filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * .45))
        base.paste(Image.new("RGBA", peca.size, (0, 0, 0, 255)), (xy[0] + 4, xy[1] + 5), a)
    base.alpha_composite(peca, (int(xy[0]), int(xy[1])))
def riscar(d, cx, cy, r, w=3, n=26, cor=(10, 10, 12, 255)):
    for _ in range(n):
        a = rng.uniform(0, math.pi); dx, dy = math.cos(a) * r, math.sin(a) * r * .8
        ox, oy = rng.normal(0, r * .25, 2)
        d.line((cx - dx + ox, cy - dy + oy, cx + dx + ox, cy + dy + oy), fill=cor, width=w)

# ---------------- peças ----------------
def cabeca():
    f = foto("09").crop((185, 300, 505, 665))           # rosto do mineiro
    f = ImageEnhance.Contrast(f).enhance(1.25)
    d = ImageDraw.Draw(f)
    # olhos originais apagados: remendo de papel + risco
    for ex, ey in ((268 - 185, 433 - 300), (383 - 185, 428 - 300)):
        remendo = Image.new("RGB", (64, 30), (228, 224, 214)); f.paste(remendo, (ex - 32, ey - 15))
        riscar(d, ex, ey, 22, 2, 14)
    # olho único no meio da testa: o próprio olho esquerdo dele, ampliado e subido
    olho = foto("09").crop((236, 414, 302, 452)).resize((112, 64), Image.LANCZOS)
    olho = ImageEnhance.Contrast(olho).enhance(1.5)
    m = Image.new("L", olho.size); ImageDraw.Draw(m).ellipse((2, 4, 110, 60), fill=255)
    cx, cy = (326 - 185), (378 - 300); f.paste(olho, (cx - 56, cy - 32), m.filter(ImageFilter.GaussianBlur(4)))
    d.ellipse((cx - 13 + 4, cy - 9, cx + 7 + 4, cy + 11), fill=(150, 14, 18))
    # máscara oval
    M = Image.new("L", f.size); ImageDraw.Draw(M).ellipse((8, 8, f.size[0] - 8, f.size[1] - 8), fill=255)
    rgba = f.convert("RGBA"); rgba.putalpha(M)
    return rgba
def resample(pts, step=4.0):
    pts = np.array(pts, float); out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        for t in np.linspace(0, 1, n + 1)[1:]: out.append(a + (b - a) * t)
    return np.array(out)
def limb(center, widths):
    c = resample(center); wl = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    return np.vstack([c + nrm * wl[:, None] / 2, (c - nrm * wl[:, None] / 2)[::-1]])
def peca(poly, tex, cont=1.15, jit=0.7, borda=2):
    """recorta a textura na forma do polígono (esticada na caixa), com filete de papel e borda de tesoura"""
    poly = np.array(poly) + rng.uniform(-jit, jit, (len(poly), 2))
    x0, y0 = poly.min(0) - 8; x1, y1 = poly.max(0) + 8
    w, h = int(x1 - x0), int(y1 - y0)
    t = ImageEnhance.Contrast(tex).enhance(cont).resize((w, h), Image.LANCZOS).convert("RGBA")
    M = Image.new("L", (w, h)); ImageDraw.Draw(M).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
    inner = M.filter(ImageFilter.MinFilter(2 * borda + 1))
    out = Image.composite(t, Image.new("RGBA", (w, h), (196, 192, 182, 255)), inner); out.putalpha(M)
    return out, (int(x0), int(y0))
def textura_mao():
    p = foto("mao2").crop((530, 430, 720, 620)).rotate(45, expand=True, resample=Image.BICUBIC)
    return p.crop((78, 20, 205, 262))

# geometria (página 900x1200 do desenho): mais alto, mais estreito, braços até o chão
LEGL = [(446, 1100), (452, 905), (462, 735)]; LEGR = [(518, 1100), (510, 905), (500, 735)]
TORSO = [(482, 745), (480, 530), (478, 330)]
NECK = [(500, 334), (530, 280), (566, 242), (598, 226)]
ARML = [(406, 350), (372, 610), (380, 800), (352, 950)]
ARMR = [(556, 344), (592, 606), (582, 800), (608, 952)]
def criatura(escala=1.0):
    """devolve (RGBA 900x1200*escala, centro da pupila)"""
    S = escala; W, H = int(900 * S), int(1200 * S)
    C = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def put(poly, tex, **k):
        im, xy = peca([(x * S, y * S) for x, y in poly], tex, **k)
        a = im.split()[3].filter(ImageFilter.GaussianBlur(max(1, 4 * S))).point(lambda v: int(v * .5))
        C.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (xy[0] + int(4 * S), xy[1] + int(5 * S)), a)
        C.alpha_composite(im, xy)
    pele = foto("mao").crop((120, 420, 330, 560))           # antebraço (pele)
    macacao = foto("10").crop((470, 660, 790, 1000)); camisa = foto("12").crop((190, 380, 470, 790))
    put(limb(LEGL, [30, 24, 32]), macacao.crop((0, 0, 140, 340))); put(limb(LEGR, [30, 24, 32]), macacao.crop((170, 0, 320, 340)))
    for A in (ARML, ARMR):
        put(limb(A[:2], [30, 22]), pele); put(limb(A[1:3], [20, 22]), pele.rotate(90, expand=True)); put(limb(A[2:], [22, 16]), pele)
    # mãos: palma real esticada 2,5x para baixo
    for A, esp in ((ARML, True), (ARMR, False)):
        wx, wy = A[-1]; tm = textura_mao(); tm = ImageOps.mirror(tm) if esp else tm
        put([(wx - 20, wy - 8), (wx + 20, wy - 8), (wx + 30, wy + 70), (wx + 26, wy + 170), (wx - 4, wy + 186), (wx - 28, wy + 168), (wx - 30, wy + 70)], tm, jit=1.5)
    put(limb(TORSO, [96, 122, 140]), camisa)
    # boca na barriga (o sorriso do 12, de pé)
    boca = foto("12").crop((330, 228, 500, 300)).rotate(90, expand=True)
    put([(458, 470), (500, 470), (502, 620), (456, 620)], boca, cont=1.3, borda=2)
    put(limb(NECK, [30, 26, 24, 22]), foto("09").crop((300, 640, 420, 760)))
    # cabeça deitada no canto
    hd = cabeca().rotate(-72, expand=True, resample=Image.BICUBIC)
    k_ = 270 * S / hd.size[0]; hd = hd.resize((int(hd.size[0] * k_), int(hd.size[1] * k_)), Image.LANCZOS)  # achatada: rosto deitado e espremido
    hx, hy = int(470 * S), int(96 * S)
    a = hd.split()[3].filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * .5))
    C.paste(Image.new("RGBA", hd.size, (0, 0, 0, 255)), (hx + 4, hy + 5), a); C.alpha_composite(hd, (hx, hy))
    return C

# ---------------- cenas ----------------
MAQ = FD + "/SpecialElite.ttf"; MAO = FD + "/Reenie.ttf"; SYS = "/usr/share/fonts/truetype/"
def fnt(p, s): return ImageFont.truetype(p, s)
def grao(im, k=0.05):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    a = a + rng.normal(0, k, a.shape[:2])[..., None]; return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))
def em(base, s, ox, oy, sombra_cor=None):
    c = criatura(s); base = base.convert("RGBA"); base.alpha_composite(c, (int(ox), int(oy))); return base
def vhs(im, W_=720, H_=540, forte=1.0, rec=False):
    im = im.convert("RGB").resize((W_, H_), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]; C = a - Y[..., None]
    Ci = Image.fromarray(np.uint8(np.clip(C * .5 + .5, 0, 1) * 255)).resize((W_ // 5, H_), Image.BILINEAR).resize((W_, H_), Image.BILINEAR)
    C = np.roll((np.asarray(Ci).astype(np.float32) / 255 - .5) * 2 * .85, 3, axis=1)
    Ys = Image.fromarray(np.uint8(np.clip(Y, 0, 1) * 255)).resize((W_ * 2 // 3, H_), Image.LANCZOS).resize((W_, H_), Image.BICUBIC)
    Y = np.asarray(Ys).astype(np.float32) / 255
    Y = Y + (Y - np.asarray(Image.fromarray(np.uint8(np.clip(Y, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255) * .6
    Y = Y * .92 + .04 + rng.normal(0, .016 * forte, (H_, 1)) + rng.normal(0, .018 * forte, (H_, W_))
    out = np.clip(Y[..., None] + C, 0, 1)
    if rec: out[-10:] = np.roll(out[-10:], 18, axis=1); out[-10:] *= .8
    return Image.fromarray(np.uint8(out * 255))
def tela(im, nome):
    w, h = im.size; nw = int(1080 * w / h); up = im.convert("RGB").resize((nw, 1080), Image.LANCZOS)
    c = Image.new("RGB", (1920, 1080)); c.paste(up, ((1920 - nw) // 2, 0)); c.save(f"{OUT}/{nome}.jpg", quality=92)
def mesa(foto_rgb, ang, nome, legenda=None, w=1100):
    """a foto impressa (borda branca) jogada numa mesa escura, com anotação na borda"""
    p = foto_rgb.convert("RGB"); r = w / p.size[0]; p = p.resize((w, int(p.size[1] * r)), Image.LANCZOS)
    b = 34; P = Image.new("RGB", (p.size[0] + 2 * b, p.size[1] + 2 * b + (70 if legenda else 0)), (232, 228, 216)); P.paste(p, (b, b))
    if legenda:
        d = ImageDraw.Draw(P)
        for txt, x, cor, sz in legenda: d.text((x, p.size[1] + b + 6), txt, font=fnt(MAO, sz), fill=cor)
    P = P.convert("RGBA").rotate(ang, expand=True, resample=Image.BICUBIC)
    M = Image.new("RGB", (1440, 1080), (22, 20, 19)); M = grao(M, .03).convert("RGBA")
    sh = P.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))
    x, y = (1440 - P.size[0]) // 2, (1080 - P.size[1]) // 2
    M.paste(Image.new("RGBA", P.size, (0, 0, 0, 255)), (x + 14, y + 18), sh); M.alpha_composite(P, (x, y))
    tela(vhs(M, forte=.7), nome)

def cena_quarto():
    X0, Y0 = 250, 20
    b = foto("05").crop((X0, Y0, 790, 700))          # quarto vazio, porta para o corredor
    b = em(b, .56, 430 - X0 - 482 * .56, 612 - Y0 - 1110 * .56)
    b = grao(b.convert("RGB"), .035)
    d = ImageDraw.Draw(b)
    mesa(b, -3, "J1_foto_quarto", [("ele não estava aqui quando eu bati a foto", 40, (150, 20, 24), 40)], 720)

def cena_familia():
    b = foto("01").crop((90, 120, 800, 650)).convert("RGBA")
    s_ = .47; b.alpha_composite(criatura(s_), (int(680 - 90 - 482 * s_), int(612 - 120 - 1110 * s_)))
    d = ImageDraw.Draw(b)
    for cx, cy in ((333, 328), (420, 300), (470, 322), (535, 302), (440, 425), (517, 420), (567, 385), (380, 330)):
        riscar(d, cx - 90, cy - 120, 17, 2, 30)
    b = grao(b.convert("RGB"), .03)
    mesa(b, 2.5, "J2_foto_familia", [("nós 8", 60, (30, 44, 128), 52), ("9", 190, (150, 20, 24), 60), ("— a vó riscou todo mundo. menos ele.", 300, (30, 44, 128), 42)], 1000)

def retrato():
    W_, H_ = 1440, 1080; im = Image.new("RGB", (W_, H_), (226, 222, 210)); im = grao(im, .02).convert("RGBA"); d = ImageDraw.Draw(im)
    t = (36, 34, 38)
    d.text((80, 50), "SERVIÇO NACIONAL DE ABRIGOS · RETRATO COMPOSTO", font=fnt(MAQ, 34), fill=t)
    d.text((80, 96), "SNA-E/03  ·  montado a partir de fotografias dos moradores", font=fnt(MAQ, 24), fill=(90, 86, 84))
    tiras = [("CABELO", "14-B", foto("14").crop((360, 262, 530, 312))),
             ("OLHOS", "— um só —", None),
             ("NARIZ", "09-C", foto("09").crop((268, 445, 388, 530))),
             ("BOCA", "12-A (invertida)", foto("12").crop((330, 222, 500, 300)).rotate(180)),
             ("QUEIXO", "14-F", foto("14").crop((370, 372, 520, 440)))]
    y = 160; hs = [130, 120, 150, 120, 140]; offs = [0, -28, 22, -12, 34]
    for (k, cod, src), h, o in zip(tiras, hs, offs):
        if src is None:
            base = foto("09").crop((226, 400, 426, 470)); bd = ImageDraw.Draw(base)
            for ex, ey in ((268 - 226, 433 - 400), (383 - 226, 428 - 400)):
                bd.rectangle((ex - 30, ey - 16, ex + 30, ey + 16), fill=(18, 18, 18))
            src = base.resize((640, h), Image.LANCZOS)
            olho = foto("09").crop((236, 414, 302, 452)).resize((230, 118), Image.LANCZOS)
            m = Image.new("L", olho.size); ImageDraw.Draw(m).ellipse((4, 6, 226, 112), fill=255)
            src.paste(ImageEnhance.Contrast(olho).enhance(1.5), (205, 1), m.filter(ImageFilter.GaussianBlur(5)))
            ImageDraw.Draw(src).ellipse((306, 44, 334, 74), fill=(150, 14, 18))
        else:
            src = src.resize((640, h), Image.LANCZOS)
        p = tesoura(ImageEnhance.Contrast(src).enhance(1.2), 1.2, 4)
        cola(im, p, (400 + o, y))
        d.text((80, y + h // 2 - 26), k, font=fnt(MAQ, 30), fill=t); d.text((80, y + h // 2 + 8), cod, font=fnt(MAQ, 22), fill=(90, 86, 84))
        y += h + 14
    d.text((1090, 300), "A entidade", font=fnt(MAQ, 26), fill=t); d.text((1090, 334), "não possui", font=fnt(MAQ, 26), fill=t)
    d.text((1090, 368), "rosto próprio.", font=fnt(MAQ, 26), fill=t)
    d.text((1090, 440), "Usa o de quem", font=fnt(MAQ, 26), fill=t); d.text((1090, 474), "mora na casa.", font=fnt(MAQ, 26), fill=t)
    d.text((1100, 640), "é o meu pai", font=fnt(MAO, 46), fill=(30, 44, 128)); d.text((1100, 690), "o nariz é do meu pai", font=fnt(MAO, 34), fill=(30, 44, 128))
    d.line((1094, 664, 1060, 520), fill=(30, 44, 128), width=3)
    st = Image.new("L", (560, 90)); sd = ImageDraw.Draw(st); sd.rectangle((3, 3, 556, 86), outline=255, width=6); sd.text((22, 14), "NÃO RECONHECER", font=fnt(SYS + "liberation/LiberationSans-Bold.ttf", 50), fill=255)
    st = ImageChops.multiply(st, Image.fromarray(np.uint8((rng.random((90, 560)) > .2) * 255))).rotate(-8, expand=True)
    im.paste(Image.new("RGBA", st.size, (165, 26, 28, 255)), (800, 900), st.point(lambda v: int(v * .85)))
    tela(vhs(im, 1440, 1080, .45), "J3_retrato_composto")

def fita():
    a = Image.open(sys.argv[4] + "/a01.png").convert("RGB"); w, h = a.size; cw = int(h * 4 / 3); a = a.crop((0, 0, cw, h))
    s = .64; b = a.convert("RGBA"); c = criatura(s)
    # tinge a colagem com a luz da tela (azulada e escura) — mas ela continua parecendo recortada
    r, g, bl, al = c.split(); cc = Image.merge("RGB", (r, g, bl)); cc = ImageEnhance.Brightness(cc).enhance(.26)
    cc = Image.blend(cc, Image.new("RGB", cc.size, (30, 60, 66)), .25).convert("RGBA"); cc.putalpha(al.point(lambda v: int(v * .9)))
    b.alpha_composite(cc, (int(205 - 482 * s), int(735 - 1110 * s)))
    v = vhs(b, rec=True); d = ImageDraw.Draw(v)
    d.text((34, 26), "SNA", font=fnt(SYS + "liberation/LiberationSans-Bold.ttf", 26), fill=(236, 232, 214))
    d.text((34, 486), "PLAY ▶", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 20), fill=(236, 232, 214))
    d.text((520, 486), "03:12:08", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 20), fill=(236, 232, 214))
    tela(v, "J4_fita_relance_colagem")

def close_canto():
    b = foto("07").crop((420, 40, 824, 420)).resize((808, 760), Image.LANCZOS).convert("RGBA")   # canto do teto, porta aberta
    hd = cabeca().rotate(-72, expand=True, resample=Image.BICUBIC); k_ = 560 / hd.size[0]
    hd = hd.resize((int(hd.size[0] * k_), int(hd.size[1] * k_)), Image.LANCZOS)
    a = hd.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .6))
    b.paste(Image.new("RGBA", hd.size, (0, 0, 0, 255)), (300, -60), a); b.alpha_composite(hd, (290, -80))
    pesc = peca(limb([(330, 760), (360, 600), (420, 420), (470, 330)], [60, 56, 52, 50]), foto("09").crop((300, 640, 420, 760)))
    b.alpha_composite(pesc[0], pesc[1])
    b = grao(b.convert("RGB"), .04)
    mesa(b, 1.5, "J5_close_canto", [("o canto do teto. 03:12", 40, (150, 20, 24), 42)], 760)

if __name__ == "__main__":
    c = criatura(); bg = Image.new("RGBA", c.size, (120, 118, 112, 255)); bg.alpha_composite(c); bg.convert("RGB").save(f"{OUT}/_teste_criatura.jpg", quality=90)
    cena_quarto(); cena_familia(); retrato(); fita(); close_canto(); print("ok")
