"""O Inquilino, técnica mista: as roupas penduradas no quarto (foto FSA real) crescem a cada noite.
Uso: python3 misto.py <loc> <loc2> <fontes> <saida> <dir a01>"""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageFont, ImageEnhance
import os
L1, L2, FD, OUT, AD = (sys.argv[1:6] if __name__ == '__main__' else os.environ['INQ_ARGS'].split('|'))
rng = np.random.default_rng(9)
def g(p): return ImageOps.grayscale(Image.open(p))
def fnt(p, s): return ImageFont.truetype(p, s)
MAO = FD + "/Reenie.ttf"; MAQ = FD + "/SpecialElite.ttf"; SYS = "/usr/share/fonts/truetype/"
def A(im): return np.asarray(im).astype(np.float32) / 255
def I(a): return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))
def feather_mask(size, poly, r):
    m = Image.new("L", size); ImageDraw.Draw(m).polygon(poly, fill=255); return m.filter(ImageFilter.GaussianBlur(r))

QUARTO = g(f"{L2}/v_25.jpg")
def noite(n, k=None, grao=True):
    b = QUARTO.copy()
    if n >= 2:  # o volume das roupas desce (esticado), passa da cabeceira
        k = k or (1.35 if n == 2 else 1.75)
        R = (330, 195, 560, 525); c = b.crop(R); c = c.resize((c.size[0], int(c.size[1] * k)), Image.BICUBIC)
        m = Image.new("L", c.size, 255); md = ImageDraw.Draw(m)
        for y in range(c.size[1] - 80, c.size[1]): md.line((0, y, c.size[0], y), fill=int(255 * (c.size[1] - y) / 80))
        m = ImageChops.multiply(m, Image.new("L", c.size, 255).filter(ImageFilter.GaussianBlur(0)))
        side = Image.new("L", c.size, 0); ImageDraw.Draw(side).rectangle((14, 0, c.size[0] - 14, c.size[1]), fill=255)
        m = ImageChops.multiply(m, side.filter(ImageFilter.GaussianBlur(8)))
        b.paste(c, (R[0], R[1]), m)
    if n >= 3:
        a = A(b)
        coat = b.crop((360, 400, 470, 520)).resize((60, 420), Image.BICUBIC)
        # braços: descem até o travesseiro (mãos em cima de onde alguém dorme)
        def limb(center, widths):
            c = np.array(center, float); out = [c[0]]
            for p, q in zip(c[:-1], c[1:]):
                for t in np.linspace(0, 1, 12)[1:]: out.append(p + (q - p) * t)
            c = np.array(out); wl = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
            tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
            nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
            return [tuple(p) for p in np.vstack([c + nr * wl[:, None] / 2, (c - nr * wl[:, None] / 2)[::-1]])]
        for pts in (((356, 540), (330, 610), (338, 650), (318, 694)), ((546, 540), (574, 612), (566, 652), (578, 704))):
            poly = limb(pts, [24, 15, 17, 12])
            x0 = int(min(p[0] for p in poly)) - 4; y0 = int(min(p[1] for p in poly)) - 4
            x1 = int(max(p[0] for p in poly)) + 4; y1 = int(max(p[1] for p in poly)) + 4
            t = Image.new("L", b.size, 0); t.paste(coat.resize((x1 - x0, y1 - y0)), (x0, y0))
            t = ImageEnhance.Contrast(t).enhance(1.6)
            m = feather_mask(b.size, poly, 1.6)
            a = a * (1 - A(m)) + (A(t) * .32 + .015) * A(m)
            sh = feather_mask(b.size, [(p[0] + 10, p[1] + 8) for p in poly], 9)   # sombra na parede/colchão
            a = a * (1 - .35 * A(sh)[..., None] * (1 - A(m)[..., None])) if a.ndim == 3 else a * (1 - .35 * A(sh) * (1 - A(m)))
        b = I(a)
        # mãos reais (FSA), compridas, escuras, deitadas no travesseiro
        hand = g(f"{L1}/v_mao2.jpg").crop((530, 430, 720, 620)).rotate(45, expand=True, resample=Image.BICUBIC).crop((78, 20, 205, 262))
        for (cx, cy, ang, esp) in ((318, 690, -18, True), (574, 700, 14, False)):
            h = hand.resize((70, 210), Image.LANCZOS); h = ImageOps.mirror(h) if esp else h
            h = ImageEnhance.Brightness(ImageEnhance.Contrast(h).enhance(1.2)).enhance(.5)
            hm = Image.new("L", h.size); ImageDraw.Draw(hm).ellipse((8, 4, 62, 206), fill=255); hm = hm.filter(ImageFilter.GaussianBlur(6))
            h = h.rotate(ang, expand=True, resample=Image.BICUBIC); hm = hm.rotate(ang, expand=True, resample=Image.BICUBIC)
            b.paste(h, (int(cx - h.size[0] / 2), cy - 14), hm)
        # pescoço comprido saindo da gola para o canto do teto
        a = A(b); neck = [(436, 230), (462, 230), (512, 150), (528, 120), (504, 112), (486, 142)]
        m = feather_mask(b.size, neck, 3); a = a * (1 - A(m) * .78) + .06 * A(m) * .78; b = I(a)
        # rosto deitado no canto: borrado para cima, sem olhos, um olho só nítido
        f = g(f"{L1}/v_09.jpg").crop((185, 300, 505, 665))
        fa = A(f)
        for ex, ey in ((268 - 185, 433 - 300), (383 - 185, 428 - 300)):  # olhos viram buracos
            yy, xx = np.mgrid[0:f.size[1], 0:f.size[0]]; d = ((xx - ex) / 30) ** 2 + ((yy - ey) / 18) ** 2
            fa = fa * np.clip(d * .9, 0.02, 1) ** .5
        f = I(fa).filter(ImageFilter.BoxBlur(1))
        sm = I(np.maximum.reduce([np.roll(A(f), -k, axis=0) * (1 - k / 40) for k in range(0, 40, 4)]))  # rastro (meio segundo de exposição)
        f = Image.blend(f, sm, .5)
        olho = g(f"{L1}/v_09.jpg").crop((236, 414, 302, 452)).resize((96, 56), Image.LANCZOS)
        om = Image.new("L", olho.size); ImageDraw.Draw(om).ellipse((6, 8, 90, 48), fill=255)
        f.paste(ImageEnhance.Contrast(olho).enhance(1.6), (326 - 185 - 48, 378 - 300 - 28), om.filter(ImageFilter.GaussianBlur(3)))
        f = f.rotate(-74, expand=True, resample=Image.BICUBIC, fillcolor=0)
        fm = Image.new("L", (320, 365)); ImageDraw.Draw(fm).ellipse((20, 20, 300, 345), fill=255)
        fm = fm.filter(ImageFilter.GaussianBlur(22)).rotate(-74, expand=True, resample=Image.BICUBIC)
        sc = .5; f = f.resize((int(f.size[0] * sc), int(f.size[1] * sc)), Image.LANCZOS); fm = fm.resize(f.size, Image.LANCZOS)
        f = ImageEnhance.Brightness(f).enhance(.62)
        pos = (452, 58); b.paste(f, pos, fm)
        global PUPILA; PUPILA = None
        # posição do olho depois da rotação: calcula
        cx0, cy0 = 320 / 2, 365 / 2; ex, ey = 326 - 185 - cx0, 378 - 300 - cy0; t = math.radians(74)
        rx, ry = ex * math.cos(t) - ey * math.sin(t), ex * math.sin(t) + ey * math.cos(t)
        W2 = f.size[0] / sc; H2 = f.size[1] / sc
        PUPILA = (pos[0] + (W2 / 2 + rx) * sc, pos[1] + (H2 / 2 + ry) * sc)
    b = b.convert("RGB")
    if n >= 3:
        px, py = PUPILA; gl = Image.new("L", b.size); ImageDraw.Draw(gl).ellipse((px - 5, py - 5, px + 5, py + 5), fill=255)
        gl2 = gl.filter(ImageFilter.GaussianBlur(7)); ga = A(gl2)[..., None] * .6 + A(gl.filter(ImageFilter.GaussianBlur(1.2)))[..., None]
        b = I(A(b) * (1 - np.clip(ga, 0, 1)) + np.array([.62, .05, .06]) * np.clip(ga, 0, 1))
    # grão e vinheta de cópia de laboratório
    if not grao: return b
    a = A(b); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    a = a * (1 - .35 * (((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2))[..., None] + rng.normal(0, .035, (h, w, 1))
    return I(a)

def folha_contato(ns, prog=1.0):
    """folha de contato: 6 fotogramas, marcação de lápis dermatográfico"""
    W_, H_ = 1440, 1080; im = Image.new("RGB", (W_, H_), (236, 233, 226)); d = ImageDraw.Draw(im)
    fw, fh = 300, 392; x0, y0 = 70, 130
    for i, n in enumerate(ns):
        x = x0 + (i % 4) * 330; y = y0 + (i // 4) * 470
        d.rectangle((x - 14, y - 30, x + fw + 14, y + fh + 30), fill=(16, 14, 14))
        for k in range(8): d.rectangle((x - 9, y - 22 + k * 56, x - 3, y - 12 + k * 56), fill=(60, 58, 54)); d.rectangle((x + fw + 3, y - 22 + k * 56, x + fw + 9, y - 12 + k * 56), fill=(60, 58, 54))
        if n is None: fr = Image.new("RGB", (fw, fh), (8, 8, 8))
        elif n == "branco": fr = Image.new("RGB", (fw, fh), (228, 226, 220))
        else: fr = n.resize((fw, fh), Image.LANCZOS)
        im.paste(fr, (x, y)); d.text((x + 4, y + fh + 8), f"{i + 1:>2}    KODAK SAFETY FILM", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 12), fill=(200, 170, 60))
    vm = (176, 20, 24)
    # círculo de lápis vermelho no fotograma 5 e X no 6
    cx, cy = x0 + 0 * 330 + fw / 2, y0 + 470 + fh / 2
    th = np.linspace(0, (2 * math.pi + .5) * max(prog, .01), 80); d.line([(cx + (fw * .62 + 6 * math.sin(3 * t)) * math.cos(t), cy + (fh * .6) * math.sin(t)) for t in th], fill=vm, width=6, joint="curve")
    x6 = x0 + 330 + 10; y6 = y0 + 470 + 10
    if prog >= 1: d.line((x6, y6, x6 + fw - 20, y6 + fh - 20), fill=vm, width=7)
    if prog >= 1: d.line((x6 + fw - 20, y6, x6, y6 + fh - 20), fill=vm, width=7)
    d.text((70, 40), "ROLO 7  ·  quarto dos fundos  ·  3 noites seguidas, mesmo lugar, mesma hora", font=fnt(MAQ, 30), fill=(40, 38, 40))
    d.text((760, 640), "1–2: 1ª noite", font=fnt(MAO, 46), fill=(30, 44, 128)); d.text((760, 690), "3–4: 2ª noite (a roupa desceu?)", font=fnt(MAO, 46), fill=(30, 44, 128))
    d.text((760, 740), "5: 3ª noite", font=fnt(MAO, 46), fill=(30, 44, 128))
    d.text((760, 800), "6: não revelou. ninguém", font=fnt(MAO, 46), fill=vm); d.text((760, 846), "apertou o botão.", font=fnt(MAO, 46), fill=vm)
    return im

def vhs(im, W_=720, H_=540, forte=1.0, rec=False):
    im = im.convert("RGB").resize((W_, H_), Image.LANCZOS); a = A(im)
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]; C = a - Y[..., None]
    Ci = I(C * .5 + .5).resize((W_ // 5, H_), Image.BILINEAR).resize((W_, H_), Image.BILINEAR)
    C = np.roll((A(Ci) - .5) * 2 * .85, 3, axis=1)
    Y = A(I(Y).resize((W_ * 2 // 3, H_), Image.LANCZOS).resize((W_, H_), Image.BICUBIC))
    Y = Y + (Y - A(I(Y).filter(ImageFilter.GaussianBlur(2)))) * .6
    Y = Y * .92 + .04 + rng.normal(0, .016 * forte, (H_, 1)) + rng.normal(0, .018 * forte, (H_, W_))
    out = np.clip(Y[..., None] + C, 0, 1)
    if rec: out[-10:] = np.roll(out[-10:], 18, axis=1); out[-10:] *= .8
    return I(out)
def tela(im, nome):
    w, h = im.size; nw = int(1080 * w / h); up = im.convert("RGB").resize((nw, 1080), Image.LANCZOS)
    c = Image.new("RGB", (1920, 1080)); c.paste(up, ((1920 - nw) // 2, 0)); c.save(f"{OUT}/{nome}.jpg", quality=92)

def fita_banda(n1, n3):
    """a fita mostra o quarto vazio; só dentro da faixa de tracking ele aparece"""
    def prep(x):
        x = x.convert("RGB").resize((540, 700)); c = Image.new("RGB", (720, 540)); c.paste(x.crop((0, 0, 540, 540)), (90, 0))
        a = A(c) * np.array([.78, .98, 1.0]) * .9; return I(a)
    a, b = A(prep(n1)), A(prep(n3)); out = a.copy()
    y0, y1 = 30, 250
    for y in range(y0, y1):
        sh = int(5 * math.sin(y * .03) + rng.normal(0, 1.5)); out[y] = np.roll(b[y], sh, axis=0) * 1.04 + .03
    for y in (y0, y1): out[y - 2:y + 3] = np.clip(out[y - 2:y + 3] + .5, 0, 1)
    out[y0:y1] += rng.normal(0, .06, (y1 - y0, 720, 1))
    v = vhs(I(out), rec=True); d = ImageDraw.Draw(v)
    d.text((34, 486), "PLAY ▶", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 20), fill=(236, 232, 214))
    d.text((520, 486), "03:12:08", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 20), fill=(236, 232, 214))
    d.text((520, 24), "SNA · FITA 7", font=fnt(SYS + "dejavu/DejaVuSansMono-Bold.ttf", 20), fill=(236, 232, 214))
    return v

def ampliacao(n3, nl=99, mais=True, circ=True):
    """a ampliação do fotograma 5 colada na ficha, com anotação a caneta POR CIMA da foto"""
    W_, H_ = 1440, 1080; base = Image.new("RGB", (W_, H_), (24, 22, 21)); base = I(A(base) + rng.normal(0, .02, (H_, W_, 1)))
    p = n3.resize((600, 786), Image.LANCZOS); P = Image.new("RGB", (640, 900), (236, 232, 222)); P.paste(p, (20, 20))
    d = ImageDraw.Draw(P); az = (34, 52, 150); vm = (176, 20, 24)
        # caneta direto na foto: contagem dos moradores e a seta
    d.text((34, 816), "mãe, pai, eu, Lia", font=fnt(MAO, 60), fill=az); None
    if mais: d.text((410, 804), "+ 1", font=fnt(MAO, 76), fill=vm)
    th = np.linspace(0, 2 * math.pi + .6, 70); cx, cy = 20 + 600 * 560 / 787, 20 + 786 * 132 / 1024
    if circ: d.line([(cx + 70 * math.cos(t) + 4 * math.sin(5 * t), cy + 52 * math.sin(t)) for t in th], fill=vm, width=4, joint="curve")
    P = P.rotate(-2, expand=True, resample=Image.BICUBIC, fillcolor=(24, 22, 21))
    base.paste(P, (130, 70))
    d = ImageDraw.Draw(base); cl = (220, 216, 204)
    d.text((880, 150), "SNA-E/03", font=fnt(MAQ, 60), fill=cl); d.text((880, 226), "O INQUILINO", font=fnt(MAQ, 34), fill=cl)
    for i, t in enumerate(["Não tem corpo próprio.", "Começa pelas roupas", "penduradas no quarto.", "", "Cresce uma noite por vez.", "Na terceira, alcança", "quem dorme.", "", "Se a contagem der", "um a mais,", "não recomece."][:nl]):
        d.text((880, 320 + i * 40), t, font=fnt(MAQ, 28), fill=cl)
    return base

if __name__ == '__main__':
    n1, n2, n3 = noite(1), noite(2), noite(3)
    n3.save(f"{OUT}/_n3.jpg", quality=92)
    tela(vhs(folha_contato([n1, n1.crop((14, 10, n1.size[0], n1.size[1])).rotate(.8, resample=Image.BICUBIC), n2, n2, n3, None]), 1440, 1080, .4), "K1_folha_de_contato")
    tela(vhs(ampliacao(n3), 1440, 1080, .45), "K2_ampliacao_ficha")
    tela(fita_banda(n1, n3), "K3_fita_faixa")
    tela(n3, "K4_fotograma5"); print("ok")
