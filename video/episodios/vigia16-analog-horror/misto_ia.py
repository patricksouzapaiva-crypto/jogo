"""O Inquilino com as peças geradas na IA (P01–P08) montadas na foto real do quarto (FSA 1939).
Substitui misto_lib.noite. Importar depois de definir INQ_ARGS; as peças ficam em <HERE>/ia/."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageOps
import misto_lib as M
HERE = os.path.dirname(os.path.abspath(__file__)); IA = HERE + "/ia"
rng = np.random.default_rng(5)

def rgba(p):
    a = np.asarray(Image.open(f"{IA}/rgba/{p}.png").convert("RGBA")).astype(np.float32) / 255
    al = np.clip((a[..., 3:] - .08) / .45, 0, 1)                             # alfa firme: nada de fantasma translúcido
    return np.concatenate([a[..., :3].mean(2, keepdims=True), al], 2)  # cinza + alfa

def sim(s1, s2, d1, d2):
    """matriz 2x3 de semelhança que leva s1->d1 e s2->d2"""
    s1, s2, d1, d2 = map(np.array, (s1, s2, d1, d2)); vs, vd = s2 - s1, d2 - d1
    k = np.linalg.norm(vd) / np.linalg.norm(vs); ang = math.atan2(vd[1], vd[0]) - math.atan2(vs[1], vs[0])
    c, s = k * math.cos(ang), k * math.sin(ang); R = np.array([[c, -s], [s, c]])
    return np.hstack([R, (d1 - R @ s1)[:, None]])
def pt(Mx, p): return tuple(Mx @ np.array([p[0], p[1], 1.0]))

def cola(base, peca, Mx, tom=1.0, gam=1.0, blur=.7, sombra=None):
    """warp da peça para o quarto e composição; sombra=(dx,dy,raio,força)"""
    h, w = base.shape
    wp = cv2.warpAffine(peca, Mx, (w, h), flags=cv2.INTER_AREA if abs(np.linalg.det(Mx[:, :2])) < 1 else cv2.INTER_CUBIC, borderValue=(0, 0))
    g, al = wp[..., 0], np.clip(wp[..., 1], 0, 1)
    if blur: g = cv2.GaussianBlur(g, (0, 0), blur); al = cv2.GaussianBlur(al, (0, 0), blur * .8)
    if sombra:
        dx, dy, r, f = sombra; T = np.float32([[1, 0, dx], [0, 1, dy]])
        sh = cv2.GaussianBlur(cv2.warpAffine(al, T, (w, h)), (0, 0), r); base = base * (1 - f * sh)
    g = np.clip(g, 0, 1) ** gam * tom
    return base * (1 - al) + g * al

# ---------- peças preparadas uma vez ----------
P06 = rgba("P06")                                    # camisa listrada pendurada no prego
P03 = rgba("P03")                                    # mãos compridas com punho listrado
P03E = P03.copy(); P03E[:, 760:, 1] = 0; P03D = P03.copy(); P03D[:, :760, 1] = 0
P05 = rgba("P05"); P05[1290:, :, 1] *= 0             # pescoço: some a gola, sai de dentro da camisa
P05[1230:1290, :, 1] *= np.linspace(1, 0, 60)[:, None]
P01 = rgba("P01")                                    # rosto deitado, órbitas vazias
P02 = np.asarray(ImageOps.grayscale(Image.open(f"{IA}/P02.png"))).astype(np.float32) / 255
# olho único na testa do rosto (o rosto está deitado: o topo da cabeça aponta para a esquerda)
ex0, ey0, ex1, ey1 = 520, 545, 1030, 805; olho = P02[ey0:ey1, ex0:ex1]
om = np.zeros_like(olho); cv2.ellipse(om, ((ex1 - ex0) // 2, (ey1 - ey0) // 2), ((ex1 - ex0) // 2 - 30, (ey1 - ey0) // 2 - 22), 0, 0, 360, 1, -1)
om = cv2.GaussianBlur(om, (0, 0), 16)
OLHO = np.dstack([olho, om]); PUP_OLHO = (775 - ex0, 655 - ey0)
M_olho = sim((0, PUP_OLHO[1]), (ex1 - ex0, PUP_OLHO[1]), (556, 660), (556, 420))  # fica de pé na testa (eixo vertical no P01)
P01g = P01.copy(); P01g[..., 0] = cola(P01[..., 0], OLHO, M_olho, blur=0)
PUP_P01 = pt(M_olho, PUP_OLHO)
# rastro de exposição longa no rosto (borra para o lado do topo da cabeça)
g = P01g[..., 0]; tr = np.maximum.reduce([np.roll(g, -k, axis=1) * (1 - k / 60) for k in range(0, 60, 6)])
P01g[..., 0] = g * .72 + tr * .28
al = P01g[..., 1]; P01g[..., 1] = np.maximum(al, np.maximum.reduce([np.roll(al, -k, axis=1) * (1 - k / 60) * .5 for k in range(0, 60, 6)]))
# sombra alta (P08): só a escuridão da figura, como máscara multiplicativa
s8 = np.asarray(ImageOps.grayscale(Image.open(f"{IA}/P08.png"))).astype(np.float32)
s8 = cv2.GaussianBlur(s8, (0, 0), 5); SOMBRA = np.clip((118 - s8) / 48, 0, 1)
SOMBRA[:70] = 0; SOMBRA[:, :300] = 0; SOMBRA[:, 780:] = 0; SOMBRA[1505:] = 0
SOMBRA = np.dstack([np.zeros_like(SOMBRA), SOMBRA])

def camisa_M(k):
    """camisa: prego em (446,206); escala .36 até os ombros e .36*k daí para baixo (as mangas crescem)"""
    return k
def poe_camisa(base, k):
    s = .36; top, cut = 70, 300
    a = P06[top:cut]; b = P06[cut:]
    Ma = np.float32([[s, 0, 446 - 515 * s], [0, s, 206 - (90 - top) * s]])
    ya = 206 + (cut - 90) * s
    Mb = np.float32([[s, 0, 446 - 515 * s], [0, s * k, ya]])
    base = cola(base, b, Mb, tom=.86, sombra=(7, 6, 6, .35))
    base = cola(base, a, Ma, tom=.86)
    pun = lambda x, y: (446 + (x - 515) * s, ya + (y - cut) * s * k)   # ponto da camisa -> quarto
    return base, pun

def noite(n, k=None, grao=True):
    b = M.A(M.QUARTO)
    k = k or {1: .70, 2: .88, 3: 1.10}[n]
    if n >= 2:   # a sombra na parede da direita, cada noite mais nítida
        Ms = sim((540, 1500), (545, 90), (668, 650), (676, 112))
        b = b * (1 - cola(np.zeros_like(b), SOMBRA, Ms, blur=1.5) * (.32 if n == 2 else .55))
    b, pun = poe_camisa(b, k)
    pass  # PUPILA fica da última 3ª noite
    if n >= 3:
        # mãos saindo dos punhos, deitadas na cama onde alguém dorme
        for (cx, ftx, fty, desv) in ((460, 495, 955, 10), (1055, 1015, 950, -8)):
            pc = pun(245 if cx < 700 else 742, 1418)
            ang = math.radians(90 + desv); L = 132
            Mh = sim((cx, 120), (ftx, fty), pc, (pc[0] + L * math.cos(ang), pc[1] + L * math.sin(ang)))
            Sq = np.array([[1, 0, 0], [0, .72, pc[1] * .28], [0, 0, 1]])        # deitadas na cama (perspectiva)
            Mh = (Sq @ np.vstack([Mh, [0, 0, 1]]))[:2]
            b = cola(b, P03E if cx < 700 else P03D, Mh, tom=.6, gam=1.2, sombra=(5, 7, 6, .55))
        # pescoço sai da gola e sobe até o forro
        Mn = sim((487, 1290), (690, 125), (447, 246), (506, 100))
        b = cola(b, P05, Mn, tom=.78, sombra=(8, 6, 8, .35))
        # rosto deitado no forro, topo da cabeça para a direita, queixo preso no pescoço
        Mf = sim((1180, 560), (340, 560), (502, 96), (668, 146))
        b = cola(b, P01g, Mf, tom=.56, gam=1.15, sombra=(6, 10, 10, .45))
        M.PUPILA = pt(Mf, PUP_P01)
    b = M.I(b).convert("RGB")
    if n >= 3:
        px, py = M.PUPILA; A = M.A
        from PIL import ImageDraw
        gl = Image.new("L", b.size); ImageDraw.Draw(gl).ellipse((px - 4, py - 4, px + 4, py + 4), fill=255)
        ga = A(gl.filter(ImageFilter.GaussianBlur(6)))[..., None] * .55 + A(gl.filter(ImageFilter.GaussianBlur(1.1)))[..., None]
        b = M.I(A(b) * (1 - np.clip(ga, 0, 1)) + np.array([.62, .05, .06]) * np.clip(ga, 0, 1))
    if not grao: return b
    a = M.A(b); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    a = a * (1 - .35 * (((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2))[..., None] + rng.normal(0, .035, (h, w, 1))
    return M.I(a)

M.noite = noite

if __name__ == "__main__":
    import sys
    ims = [noite(1), noite(2), noite(3)]
    c = Image.new("RGB", (787 * 3 + 20, 1024))
    for i, im in enumerate(ims): c.paste(im, (i * 797, 0))
    c.save(sys.argv[1], quality=90); print("pupila", M.PUPILA)
