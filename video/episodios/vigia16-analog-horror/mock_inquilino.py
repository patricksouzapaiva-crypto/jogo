"""SNA-E/03 'O Inquilino' — criatura-símbolo desenhada em código (caneta esferográfica), ficha do bestiário,
relance na fita, guia do SNA e lição infantil. Uso: python3 mock_inquilino.py <dir_fontes: Reenie.ttf, Caveat.ttf, SpecialElite.ttf> <dir com a01.png> <saida>"""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
FD, AD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SYS = "/usr/share/fonts/truetype/"
def fnt(p, s): return ImageFont.truetype(p, s)
MAO = FD + "/Reenie.ttf"; CAV = FD + "/Caveat.ttf"; MAQ = FD + "/SpecialElite.ttf"
SANSB = SYS + "liberation/LiberationSans-Bold.ttf"; SANS = SYS + "liberation/LiberationSans-Regular.ttf"
MONO = SYS + "dejavu/DejaVuSansMono-Bold.ttf"; SERI = SYS + "freefont/FreeSerifItalic.ttf"
rng = np.random.default_rng(3)
K = 2  # supersample

# ---------- traço de caneta ----------
def resample(pts, step=3.0):
    pts = np.array(pts, float); out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        for t in np.linspace(0, 1, n + 1)[1:]: out.append(a + (b - a) * t)
    return np.array(out)
def smooth_noise(n, amp, freq=0.03):
    k = max(2, int(n * freq) + 2); c = rng.normal(0, amp, k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), c)
def pen(d, pts, w=2.2, val=255, passes=2, wob=1.6, step=3.0):
    p = resample(pts, step)
    for _ in range(passes):
        q = p + np.stack([smooth_noise(len(p), wob), smooth_noise(len(p), wob)], 1)
        d.line([(x * K, y * K) for x, y in q], fill=val, width=max(1, int(w * K * rng.uniform(.8, 1.1))), joint="curve")
def bez(p0, p1, p2, n=30):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
def limb(center, widths):
    c = resample(center, 4); wl = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    return c + nrm * wl[:, None] / 2, c - nrm * wl[:, None] / 2
def hatch(maskL, ang, gap, val, w=1.4, jitter=0.9):
    """linhas paralelas cortadas pela máscara"""
    W_, H_ = maskL.size; L = Image.new("L", maskL.size); d = ImageDraw.Draw(L)
    a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); diag = math.hypot(W_, H_)
    for o in np.arange(-diag, diag, gap * K):
        cx, cy = W_ / 2 - dy * o, H_ / 2 + dx * o
        x0, y0, x1, y1 = cx - dx * diag, cy - dy * diag, cx + dx * diag, cy + dy * diag
        j = rng.normal(0, jitter * K, 4)
        d.line((x0 + j[0], y0 + j[1], x1 + j[2], y1 + j[3]), fill=val, width=max(1, int(w * K)))
    return ImageChops.multiply(L, maskL)

# ---------- geometria da criatura (coordenadas 1x numa página 900x1200) ----------
DOOR = (300, 170, 700, 1110); INNER = (322, 192, 678, 1110)
LEGL = [(446, 1098), (454, 905), (463, 728)]; LEGR = [(520, 1098), (511, 905), (500, 728)]
TORSO = [(482, 740), (480, 520), (478, 335)]
NECK = [(498, 338), (528, 286), (566, 246), (598, 232)]
HEAD = (616, 238, 64, 44)  # cx, cy, rx, ry  (deitada contra o canto)
ARML = [(404, 352), (368, 600), (374, 785), (350, 958)]
ARMR = [(556, 346), (592, 598), (584, 790), (606, 962)]
def figure_polys():
    polys = []
    for c, w in ((LEGL, [30, 26, 34]), (LEGR, [30, 26, 34]), (TORSO, [100, 128, 146]),
                 (NECK, [30, 26, 24, 24]), (ARML, [30, 22, 20, 16]), (ARMR, [30, 22, 20, 16])):
        a, b = limb(c, w); polys.append(np.vstack([a, b[::-1]]))
    return polys
def fingers(wrist, side):
    out = []; r = np.random.default_rng(11 if side < 0 else 12)
    n = 7 if side < 0 else 6  # dedos demais
    for i in range(n):
        dx = (i - (n - 1) / 2) * 5.5; L = 78 - abs(i - (n - 1) / 2) * 7 + r.uniform(-4, 4)
        k1 = (wrist[0] + dx * .7, wrist[1] + L * .38); k2 = (wrist[0] + dx * 1.05 + side * 2, wrist[1] + L * .72)
        tip = (wrist[0] + dx * 1.1 - side * 4, wrist[1] + L)
        out.append([(wrist[0] + dx * .3, wrist[1]), k1, k2, tip])
    return out
def figure_mask(scale=1.0, off=(0, 0), size=(900, 1200)):
    M = Image.new("L", (size[0] * K, size[1] * K)); d = ImageDraw.Draw(M)
    T = lambda p: ((p[0] * scale + off[0]) * K, (p[1] * scale + off[1]) * K)
    for P in figure_polys(): d.polygon([T(p) for p in P], fill=255)
    for sx in (412, 548): d.ellipse([*T((sx - 20, 336)), *T((sx + 20, 372))], fill=255)
    cx, cy, rx, ry = HEAD; d.ellipse([*T((cx - rx, cy - ry)), *T((cx + rx, cy + ry))], fill=255)
    for wr, s in ((ARML[-1], -1), (ARMR[-1], 1)):
        for f in fingers(wr, s): d.line([T(p) for p in resample(f, 4)], fill=255, width=max(2, int(6 * K * scale)), joint="curve")
    for x0, x1 in ((420, 462), (500, 548)): d.ellipse([*T((x0 - 6, 1092)), *T((x1 + 6, 1112))], fill=255)
    return M

# ---------- 1. a página do caderno com o desenho ----------
def caderno():
    W_, H_ = 900, 1200
    pap = np.ones((H_, W_, 3), np.float32) * np.array([0.93, 0.89, 0.76])
    yy, xx = np.mgrid[0:H_, 0:W_]
    pap *= (1 - 0.10 * ((xx / W_ - .5) ** 2 + (yy / H_ - .5) ** 2))[..., None]
    pap += rng.normal(0, 0.012, (H_, W_, 1))
    st = np.exp(-(((xx - 720) ** 2 + (yy - 1020) ** 2) ** .5 - 95) ** 2 / 60)  # mancha de café (anel)
    pap -= st[..., None] * np.array([0.05, 0.09, 0.14]) * 0.9
    im = Image.fromarray(np.uint8(np.clip(pap, 0, 1) * 255)); d = ImageDraw.Draw(im)
    for y in range(120, H_, 34): d.line((0, y, W_, y), fill=(150, 170, 200), width=1)
    d.line((92, 0, 92, H_), fill=(215, 120, 120), width=2)
    for y in (180, 600, 1020): d.ellipse((26, y - 14, 54, y + 14), fill=(60, 56, 50))
    ink = Image.new("L", (W_ * K, H_ * K)); di = ImageDraw.Draw(ink)
    lapis = Image.new("L", (W_ * K, H_ * K)); dl = ImageDraw.Draw(lapis)
    # batente
    x0, y0, x1, y1 = DOOR; ix0, iy0, ix1, _ = INNER
    pen(di, [(x0, y1), (x0, y0), (x1, y0), (x1, y1)], 2.4, 230)
    pen(di, [(ix0, y1), (ix0, iy0), (ix1, iy0), (ix1, y1)], 1.8, 210)
    pen(di, [(200, 1112), (820, 1108)], 1.8, 200)
    # escuro atrás (vão da porta) menos a figura
    fm = figure_mask()
    vao = Image.new("L", ink.size); ImageDraw.Draw(vao).rectangle((ix0 * K, iy0 * K, ix1 * K, 1110 * K), fill=255)
    vao = ImageChops.subtract(vao, fm.filter(ImageFilter.MaxFilter(9)))
    di_add = [hatch(vao, 62, 5, 200), hatch(vao, -28, 5.5, 190), hatch(vao, 15, 7, 170), hatch(vao, 100, 9, 140)]
    for h in di_add: ink = ImageChops.lighter(ink, h)
    di = ImageDraw.Draw(ink)
    # contorno da figura
    for P in figure_polys():
        n = len(P) // 2; pen(di, P[:n], 2.0, 235); pen(di, P[n:], 2.0, 235)
    cx, cy, rx, ry = HEAD
    th = np.linspace(0, 2 * math.pi, 90); pen(di, np.stack([cx + rx * np.cos(th), cy + ry * np.sin(th)], 1), 2.2, 240)
    pen(di, [(cx - 40, cy + 30), (cx - 8, cy + 40), (cx + 28, cy + 34)], 1.0, 110, 1)  # dobra do queixo
    # olho
    pen(di, list(bez((cx - 22, cy), (cx, cy - 16), (cx + 22, cy))) + list(bez((cx + 22, cy), (cx, cy + 14), (cx - 22, cy)))[1:], 1.8, 240, 1, .5, 2)
    # camisa: listras + botões + gola
    tm = Image.new("L", ink.size); a, b = limb(TORSO, [100, 128, 146])
    ImageDraw.Draw(tm).polygon([(p[0] * K, p[1] * K) for p in np.vstack([a, b[::-1]])], fill=255)
    for A, w in ((ARML, [30, 22]), (ARMR, [30, 22])):
        a2, b2 = limb(A[:2], w); ImageDraw.Draw(tm).polygon([(p[0] * K, p[1] * K) for p in np.vstack([a2, b2[::-1]])], fill=255)
    tm = tm.filter(ImageFilter.MinFilter(7))
    ink = ImageChops.lighter(ink, hatch(tm, 92, 15, 200, 1.6, 0.4)); di = ImageDraw.Draw(ink)
    sh = Image.new("L", ink.size); ImageDraw.Draw(sh).polygon([(p[0] * K, p[1] * K) for p in np.vstack([a[:], b[::-1]])], fill=255)
    sh = ImageChops.multiply(sh, Image.linear_gradient("L").rotate(90).resize(ink.size))  # sombra do lado direito
    ink = ImageChops.lighter(ink, hatch(sh.point(lambda v: 255 if v > 150 else 0), 40, 6, 150)); di = ImageDraw.Draw(ink)
    pen(di, [(440, 340), (480, 395), (520, 336)], 1.8, 230)
    pen(di, list(bez((388, 372), (392, 326), (436, 330))), 2, 235); pen(di, list(bez((522, 328), (566, 322), (574, 368))), 2, 235)
    for y in range(420, 720, 62): pen(di, [(x, y) for x in np.linspace(476, 484, 3)], 1, 0, 1); di.ellipse(((476) * K, (y - 5) * K, (486) * K, (y + 5) * K), outline=230, width=3)
    pen(di, [(416, 742), (548, 742)], 1.6, 220)
    for L_ in (LEGL, LEGR):
        a3, b3 = limb(L_, [30, 26, 34]); m3 = Image.new("L", ink.size)
        ImageDraw.Draw(m3).polygon([(p[0] * K, p[1] * K) for p in np.vstack([a3, b3[::-1]])], fill=255)
        ink = ImageChops.lighter(ink, hatch(m3.filter(ImageFilter.MinFilter(5)), 75, 9, 110, 1.2))
    di = ImageDraw.Draw(ink)
    for wr, s in ((ARML[-1], -1), (ARMR[-1], 1)):
        for f in fingers(wr, s): pen(di, f, 1.5, 230, 1, .6, 2)
    for x0_, x1_ in ((418, 464), (498, 550)): pen(di, list(bez((x0_, 1104), ((x0_ + x1_) / 2, 1090), (x1_, 1106))), 1.8, 230)
    # homem de referência (lápis)
    m = 150; top = 1110 - 768
    dl.ellipse(((m - 34) * K, top * K, (m + 34) * K, (top + 86) * K), outline=150, width=3)
    for seg in ([(m, top + 86), (m, top + 420)], [(m, top + 420), (m - 30, 1108)], [(m, top + 420), (m + 30, 1108)],
                [(m, top + 140), (m - 70, top + 400)], [(m, top + 140), (m + 70, top + 400)]):
        pen(dl, seg, 1.6, 150, 1, .8)
    pen(dl, [(m + 90, top), (m + 90, 1108)], 1.2, 140, 1, .3); pen(dl, [(m + 80, top), (m + 100, top)], 1.2, 140, 1, .3)
    # aplica tinta azul e lápis
    ink = ink.resize((W_, H_), Image.LANCZOS); lapis = lapis.resize((W_, H_), Image.LANCZOS)
    base = np.asarray(im).astype(np.float32)
    a_ = np.asarray(ink).astype(np.float32)[..., None] / 255; l_ = np.asarray(lapis).astype(np.float32)[..., None] / 255
    base = base * (1 - l_ * .55) + np.array([90, 88, 92]) * l_ * .55
    base = base * (1 - a_ * .92) + np.array([28, 42, 120]) * a_ * .92
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255))); d = ImageDraw.Draw(im)
    # caneta vermelha: pupila + círculo
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(178, 24, 28))
    th = np.linspace(0.3, 2 * math.pi + 0.9, 60); rr = 38 + 4 * np.sin(th * 3)
    d.line([(cx + rr[i] * math.cos(t) * 1.25, cy + 2 + rr[i] * math.sin(t)) for i, t in enumerate(th)], fill=(178, 24, 28), width=3, joint="curve")
    # anotações à mão
    azul = (30, 44, 128); vm = (178, 24, 28)
    d.text((110, 40), "14/08/85  —  3ª vez. Porta do quarto das crianças", font=fnt(MAO, 40), fill=azul)
    d.text((712, 96), "a cabeça fica", font=fnt(MAO, 31), fill=azul); d.text((712, 126), "SEMPRE no canto", font=fnt(MAO, 31), fill=azul)
    pen(d, [], 1) if False else None
    d.line((740, 172, 690, 200), fill=azul, width=2)
    d.text((712, 300), "1 olho só.", font=fnt(MAO, 40), fill=vm); d.text((712, 338), "não pisca", font=fnt(MAO, 40), fill=vm)
    d.line((708, 318, 676, 270), fill=vm, width=2)
    d.text((612, 520), "a camisa é", font=fnt(MAO, 40), fill=azul); d.text((612, 556), "do pai", font=fnt(MAO, 40), fill=azul)
    d.line((640, 600, 540, 620), fill=azul, width=2)
    d.text((660, 1040), "7 dedos?", font=fnt(MAO, 36), fill=azul); d.line((656, 1060, 624, 1046), fill=azul, width=2)
    d.text((120, 290), "eu (1,75)", font=fnt(MAO, 34), fill=(110, 108, 112))
    d.text((110, 1132), "ele não entra. fica no vão. conta junto.", font=fnt(MAO, 40), fill=azul)
    d.line((110, 1172, 330, 1170), fill=azul, width=2)
    return im

# ---------- utilidades de vídeo ----------
def vhs(im, W_=720, H_=540, forte=1.0, rec=False, borra=True):
    im = im.convert("RGB").resize((W_, H_), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]; C = a - Y[..., None]
    Ci = Image.fromarray(np.uint8(np.clip(C * .5 + .5, 0, 1) * 255)).resize((W_ // 5, H_), Image.BILINEAR).resize((W_, H_), Image.BILINEAR)
    C = np.roll((np.asarray(Ci).astype(np.float32) / 255 - .5) * 2 * .85, 3 * W_ // 720, axis=1)
    if borra:
        Ys = Image.fromarray(np.uint8(np.clip(Y, 0, 1) * 255)).resize((W_ * 2 // 3, H_), Image.LANCZOS).resize((W_, H_), Image.BICUBIC)
        Y = np.asarray(Ys).astype(np.float32) / 255
    Y = Y + (Y - np.asarray(Image.fromarray(np.uint8(np.clip(Y, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255) * .6
    Y = Y * .92 + .04 + rng.normal(0, .016 * forte, (H_, 1)) + rng.normal(0, .018 * forte, (H_, W_))
    out = np.clip(Y[..., None] + C, 0, 1)
    if rec: out[-10:] = np.roll(out[-10:], 18, axis=1); out[-10:] *= .8
    return Image.fromarray(np.uint8(out * 255))
def tela(im, nome):
    up = im.resize((1440, 1080), Image.BILINEAR); c = Image.new("RGB", (1920, 1080)); c.paste(up, (240, 0)); c.save(f"{OUT}/{nome}.jpg", quality=92)
def centro(d, y, t, fn, cor, W_=720):
    d.text(((W_ - d.textlength(t, font=fn)) / 2, y), t, font=fn, fill=cor)
def selo(img, cx, cy, r, cor):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=cor, width=3); d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), outline=cor, width=1)
    txt = "SERVIÇO NACIONAL DE ABRIGOS · 1971 · "; fn = fnt(SANSB, max(8, r // 7))
    for i, ch in enumerate(txt):
        a = -math.pi / 2 + 2 * math.pi * i / len(txt); x = cx + (r - 8) * math.cos(a); y = cy + (r - 8) * math.sin(a)
        g = Image.new("L", (16, 16)); ImageDraw.Draw(g).text((3, 1), ch, font=fn, fill=255); g = g.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        img.paste(Image.new("RGB", (16, 16), cor), (int(x - 8), int(y - 8)), g)
    e = r * .35; d.ellipse((cx - e, cy - e / 2, cx + e, cy + e / 2), outline=cor, width=2); d.ellipse((cx - e / 3.7, cy - e / 3.7, cx + e / 3.7, cy + e / 3.7), fill=(200, 30, 30))
def carimbo(img, xy, txt, ang, size=40, cor=(170, 30, 30)):
    fn = fnt(SANSB, size); w = int(ImageDraw.Draw(img).textlength(txt, font=fn)) + 40
    st = Image.new("L", (w, size + 34)); sd = ImageDraw.Draw(st); sd.rectangle((2, 2, w - 3, size + 31), outline=255, width=5); sd.text((20, 12), txt, font=fn, fill=255)
    noise = Image.fromarray(np.uint8((rng.random((st.size[1], st.size[0])) > .18) * 255)); st = ImageChops.multiply(st, noise)
    st = st.rotate(ang, expand=True, resample=Image.BICUBIC); img.paste(Image.new("RGB", st.size, cor), xy, st.point(lambda v: int(v * .85)))

# ---------- 2. ficha do bestiário ----------
def ficha(cad):
    W_, H_ = 1440, 1080
    pap = np.ones((H_, W_, 3), np.float32) * np.array([0.88, 0.86, 0.79]); pap += rng.normal(0, .015, (H_, W_, 1))
    im = Image.fromarray(np.uint8(np.clip(pap, 0, 1) * 255)); d = ImageDraw.Draw(im); tinta = (38, 36, 40)
    selo(im, 120, 112, 74, (40, 48, 88))
    d.text((220, 52), "SERVIÇO NACIONAL DE ABRIGOS", font=fnt(SANSB, 34), fill=(40, 48, 88))
    d.text((220, 94), "Divisão de Ocorrências Domésticas  ·  Uso interno", font=fnt(SANS, 22), fill=(40, 48, 88))
    d.line((40, 196, W_ - 40, 196), fill=(40, 48, 88), width=3)
    d.text((40, 214), "FICHA DE ENTIDADE", font=fnt(MAQ, 30), fill=tinta); d.text((40, 252), "SNA-E/03", font=fnt(MAQ, 64), fill=tinta)
    linhas = [("NOME POPULAR", "O INQUILINO"), ("DESIGNAÇÃO", "Inquilinus tacitus"), ("CLASSE", "III — residente não declarado"),
              ("1º REGISTRO", "Censo de 1980: lares que"), ("", "contaram um morador a mais"), ("OCORRÊNCIA", "1 em cada 340 domicílios (est.)"),
              ("ALTURA", "não aferida")]
    y = 350
    for k, v in linhas:
        d.text((40, y), k, font=fnt(MAQ, 22), fill=(90, 86, 84)); d.text((250, y - 2), v, font=fnt(MAQ, 27), fill=tinta); y += 40
    y += 14; d.text((40, y), "DESCRIÇÃO", font=fnt(MAQ, 22), fill=(90, 86, 84)); y += 34
    for t in ["Ocupa o vão de portas internas. Não atravessa.", "Mantém a cabeça junto ao canto superior do", "batente. Veste roupas dos moradores da casa.",
              "Responde à chamada. É incluído na contagem."]:
        d.text((40, y), t, font=fnt(MAQ, 25), fill=tinta); y += 33
    y += 14; d.text((40, y), "PROCEDIMENTO", font=fnt(MAQ, 22), fill=(90, 86, 84)); y += 34
    for t in ["1. Não recontar os moradores.", "2. Não perguntar quem é.", "3. Manter as portas internas abertas.",
              "4. Não usar a roupa que ele estiver usando."]:
        d.text((40, y), t, font=fnt(MAQ, 25), fill=tinta); y += 33
    d.text((40, H_ - 64), "DESTRUIR APÓS A LEITURA  ·  NÃO ARQUIVAR EM CASA", font=fnt(MAQ, 22), fill=(90, 86, 84))
    # anexo: página do caderno grampeada, inclinada
    c = cad.resize((600, 800), Image.LANCZOS).convert("RGBA")
    sh = Image.new("RGBA", (640, 840), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((20, 24, 620, 824), fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(c, (12, 12)); sh = sh.rotate(2.2, expand=True, resample=Image.BICUBIC)
    im.paste(sh, (790, 170), sh)
    d = ImageDraw.Draw(im)
    for x in (1010, 1050): d.line((x, 186, x, 210), fill=(150, 150, 155), width=5)
    d.line((1010, 186, 1050, 186), fill=(150, 150, 155), width=5)
    d.text((800, 128), "anexo 2 — desenho da testemunha", font=fnt(MAQ, 22), fill=(90, 86, 84))
    carimbo(im, (420, 214), "CONFIRMADO", -9, 52)
    return im

# ---------- 3. relance na fita (a01 + silhueta, 1 quadro) ----------
def relance():
    b = Image.open(f"{AD}/a01.png").convert("RGB"); w, h = b.size; cw = int(h * 4 / 3); b = b.crop((0, 0, cw, h))
    limpo = b.copy()
    # porta: x 40..360, y 45..705 na a01 → a figura cabe no batente
    s = (705 - 45) / (1110 - 192); off = (40 - 322 * s + 10, 45 - 192 * s)
    M = figure_mask(s, off, (b.size[0], b.size[1])).resize(b.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
    a = np.asarray(M).astype(np.float32)[..., None] / 255 * .86
    arr = np.asarray(b).astype(np.float32); arr = arr * (1 - a) + np.array([6, 9, 9]) * a
    b = Image.fromarray(np.uint8(arr)); d = ImageDraw.Draw(b)
    cx, cy = HEAD[0] * s + off[0], HEAD[1] * s + off[1]; d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(190, 26, 26))
    def rot(x, nome, carim):
        v = vhs(x, rec=True); dd = ImageDraw.Draw(v)
        dd.text((34, 26), "SNA", font=fnt(SANSB, 26), fill=(236, 232, 214)); dd.text((34, 486), "PLAY ▶", font=fnt(MONO, 20), fill=(236, 232, 214))
        dd.text((520, 486), carim, font=fnt(MONO, 20), fill=(236, 232, 214)); tela(v, nome)
    rot(limpo, "I3a_fita_quadro_antes", "03:12:07")
    rot(b, "I3b_fita_quadro_relance", "03:12:08")

# ---------- 4. guia do SNA (formato A) ----------
def guia():
    W_, H_ = 720, 540; g = np.zeros((H_, W_, 3), np.float32); yy = np.linspace(0, 1, H_)[:, None]
    g[:] = (np.array([18, 32, 92]) / 255) * (1 - .75 * yy)[..., None]; im = Image.fromarray(np.uint8(g * 255)); d = ImageDraw.Draw(im)
    selo(im, 92, 92, 58, (214, 206, 170))
    d.text((172, 54), "ORIENTAÇÃO SNA-E/03", font=fnt(SANSB, 30), fill=(236, 232, 214))
    d.text((172, 96), "CONTAGEM DE MORADORES", font=fnt(MONO, 18), fill=(170, 176, 200))
    for i, t in enumerate(["1. Conte os moradores uma única vez por noite.", "2. Se a contagem der um a mais,", "    não recomece.",
                           "3. Não pergunte quem é.", "4. Deixe a porta do quarto aberta.", "    Ele não atravessa."]):
        d.text((60, 188 + i * 38), t, font=fnt(SANS, 25), fill=(236, 232, 214))
    centro(d, 440, "O SERVIÇO AGRADECE A SUA COLABORAÇÃO", fnt(SANSB, 16), (214, 206, 170))
    tela(vhs(im, rec=True), "I4_guia_contagem")

# ---------- 5. lição infantil (formato B) com desenho de giz de cera ----------
def licao():
    W_, H_ = 720, 540; im = Image.new("RGB", (W_, H_), (24, 64, 62)); d = ImageDraw.Draw(im)
    fol = Image.new("RGB", (400, 300), (246, 244, 236)); L = Image.new("L", (400 * K, 300 * K)); dl = ImageDraw.Draw(L)
    cores = {}
    def giz(pts, cor, w=3.2):
        lay = Image.new("L", (400 * K, 300 * K)); pen(ImageDraw.Draw(lay), pts, w, 255, 3, 2.2, 4)
        cores.setdefault(cor, []).append(lay)
    giz([(20, 280), (380, 280)], (60, 140, 60), 4)
    giz([(40, 128), (200, 72), (360, 128)], (190, 50, 40), 4); giz([(60, 128), (60, 280)], (190, 120, 40)); giz([(340, 128), (340, 280)], (190, 120, 40))
    for i, (x, hgt, cor) in enumerate([(100, 120, (40, 70, 170)), (150, 110, (200, 60, 140)), (200, 70, (230, 150, 30)), (240, 60, (60, 150, 200))]):
        top = 280 - hgt; giz([(x - 10, top), (x + 10, top), (x + 10, top + 20), (x - 10, top + 20), (x - 10, top)], cor, 2.5)
        giz([(x, top + 20), (x, 280 - hgt * .4)], cor); giz([(x, 280 - hgt * .4), (x - 10, 278)], cor); giz([(x, 280 - hgt * .4), (x + 10, 278)], cor)
        giz([(x - 18, top + 40), (x + 18, top + 40)], cor)
    # porta + o alto curvado no vão
    giz([(285, 280), (285, 140), (330, 140), (330, 280)], (110, 70, 40), 3)
    giz([(300, 278), (304, 175), (316, 152)], (20, 20, 20), 3.6); giz([(296, 200), (288, 268)], (20, 20, 20), 2.6); giz([(312, 200), (322, 268)], (20, 20, 20), 2.6)
    giz([(316, 148), (328, 148), (328, 158), (316, 158), (316, 148)], (20, 20, 20), 2.6)
    arr = np.asarray(fol).astype(np.float32)
    for cor, lays in cores.items():
        for lay in lays:
            a = np.asarray(lay.resize((400, 300), Image.LANCZOS)).astype(np.float32)[..., None] / 255
            a *= (rng.random(a.shape) > .25)  # textura de giz
            arr = arr * (1 - a * .9) + np.array(cor) * a * .9
    fol = Image.fromarray(np.uint8(arr)); fd = ImageDraw.Draw(fol)
    fd.ellipse((319, 150, 325, 156), fill=(200, 20, 20))
    fd.text((24, 8), "MINHA FAMÍLIA", font=fnt(CAV, 34), fill=(40, 70, 170)); fd.text((118, 40), "e o moço", font=fnt(CAV, 28), fill=(20, 20, 20))
    im.paste(fol.rotate(-1.5, expand=True, fillcolor=(24, 64, 62)), (160, 26))
    centro(d, 352, "Lição 4: Quem mora na sua casa?", fnt(SERI, 32), (232, 206, 120))
    centro(d, 400, "Desenhe todo mundo que dorme aqui.", fnt(SERI, 25), (232, 206, 120))
    centro(d, 436, "Não esqueça ninguém. Ele percebe.", fnt(SERI, 25), (232, 206, 120))
    tela(vhs(im, forte=.8), "I5_licao_minha_familia")

cad = caderno(); cad.save(f"{OUT}/I1_caderno_inquilino.jpg", quality=93)
f = ficha(cad); tela(vhs(f, 1440, 1080, .45, borra=False), "I2_ficha_SNA-E03")
relance(); guia(); licao()
print("ok")
