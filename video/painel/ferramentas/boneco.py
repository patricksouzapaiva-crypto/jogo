"""Bonecos articulados de teatro de sombras (12/12). Usuário: "vamos de bonecos articulados".

Cada boneco vem como UMA imagem: silhueta preta de cartão de perfil sobre branco (com os discos das juntas já
desenhados). Aqui ele é cortado em partes (tronco, cabeça, braço, antebraço, coxa, canela…) e cada parte gira no
seu pino, presa à parte‑mãe, como um boneco de verdade preso com colchete. Ninguém segura vareta: quem anima é o código.

Corte: cada pixel da silhueta vai para a parte cujo "osso" (segmento pivô→ponta) está mais perto; uma parte pode ter
um polígono que limita onde ela pega pixels ('lim') e polígonos que forçam pixels para ela ('forca'). Cada filha leva
um disco em volta do pino (como o disco da junta no papel), assim nunca abre fresta quando gira.

Ângulos: α = atan2(dx, dy) do osso (0 = apontando para baixo; positivo = a ponta vai para a direita/frente).
pose = {parte: δ} soma δ ao ângulo da parte em relação à mãe."""
import math
import numpy as np, cv2

# ───────────────────────────── definição dos bonecos (coordenadas na imagem original) ─────────────────────────────
H = dict  # atalho
BONECOS = {
    "P1_carregador": H(ancora=(430, 1480), partes=[
        H(n="tronco", seg=((460, 300), (320, 790))),
        H(n="cabeca", pai="tronco", piv=(460, 300), fim=(430, 150)),
        H(n="braco_t", pai="tronco", piv=(500, 370), fim=(630, 340)),
        H(n="antebraco_t", pai="braco_t", piv=(630, 340), fim=(830, 110)),
        H(n="braco_f", pai="tronco", piv=(400, 460), fim=(600, 530)),
        H(n="antebraco_f", pai="braco_f", piv=(600, 530), fim=(920, 290)),
        H(n="coxa_t", pai="tronco", piv=(300, 790), fim=(195, 1065)),
        H(n="canela_t", pai="coxa_t", piv=(195, 1065), fim=(100, 1470)),
        H(n="coxa_f", pai="tronco", piv=(330, 800), fim=(575, 1080)),
        H(n="canela_f", pai="coxa_f", piv=(575, 1080), fim=(760, 1450)),
    ]),
    "P2_mulher": H(ancora=(500, 1490), partes=[
        H(n="tronco", seg=((500, 350), (500, 1250))),
        H(n="cabeca", pai="tronco", piv=(510, 345), fim=(480, 80), lim=[(300, 0), (760, 0), (760, 380), (300, 380)]),
        H(n="braco_t", pai="tronco", piv=(390, 480), fim=(355, 605), lim=[(250, 440), (420, 440), (420, 980), (150, 980), (150, 600)]),
        H(n="antebraco_t", pai="braco_t", piv=(355, 605), fim=(200, 870), lim=[(140, 590), (385, 590), (330, 700), (265, 920), (140, 920)]),
        H(n="braco_f", pai="tronco", piv=(660, 490), fim=(770, 460), lim=[(640, 330), (830, 330), (830, 520), (690, 520), (650, 470)]),
        H(n="antebraco_f", pai="braco_f", piv=(770, 460), fim=(694, 380)),
        H(n="perna_t", pai="tronco", piv=(390, 1300), fim=(400, 1480), lim=[(250, 1290), (470, 1290), (470, 1536), (250, 1536)]),
        H(n="perna_f", pai="tronco", piv=(570, 1300), fim=(610, 1480), lim=[(480, 1290), (720, 1290), (720, 1536), (480, 1536)]),
    ]),
    "P3_visitador": H(ancora=(750, 1440), partes=[
        H(n="tronco", seg=((480, 420), (450, 950))),
        H(n="cabeca", pai="tronco", piv=(484, 440), fim=(470, 250), forca=[(190, 110), (610, 110), (610, 430), (430, 470), (250, 455)]),
        H(n="braco_t", pai="tronco", piv=(220, 680), fim=(100, 1000), lim=[(0, 640), (245, 640), (240, 1100), (0, 1100)]),
        H(n="braco_f", pai="tronco", piv=(580, 610), fim=(669, 629), lim=[(560, 560), (720, 560), (720, 760), (560, 760)]),
        H(n="antebraco_f", pai="braco_f", piv=(669, 629), fim=(900, 480), lim=[(640, 250), (1024, 250), (1024, 780), (640, 780)]),
    ]),
    "P3_denunciante": H(ancora=(510, 1450), partes=[
        H(n="tronco", seg=((597, 350), (484, 1000))),
        H(n="cabeca", pai="tronco", piv=(600, 350), fim=(640, 220), lim=[(330, 40), (800, 40), (800, 360), (330, 360)]),
        H(n="braco_t", pai="tronco", piv=(411, 403), fim=(218, 556)),
        H(n="antebraco_t", pai="braco_t", piv=(218, 556), fim=(81, 839)),
        H(n="braco_f", pai="tronco", piv=(590, 430), fim=(718, 589), lim=[(620, 380), (1024, 380), (1024, 900), (640, 900)]),
        H(n="antebraco_f", pai="braco_f", piv=(718, 589), fim=(895, 830)),
        H(n="coxa_t", pai="tronco", piv=(420, 1000), fim=(290, 1161)),
        H(n="canela_t", pai="coxa_t", piv=(290, 1161), fim=(177, 1452)),
        H(n="coxa_f", pai="tronco", piv=(540, 1000), fim=(613, 1137)),
        H(n="canela_f", pai="coxa_f", piv=(613, 1137), fim=(839, 1419)),
    ]),
    "P4_soldado": H(ancora=(490, 1450), partes=[
        H(n="tronco", seg=((516, 390), (430, 980))),
        H(n="cabeca", pai="tronco", piv=(516, 390), fim=(540, 250), forca=[(300, 60), (700, 60), (700, 330), (330, 330)]),
        H(n="braco_t", pai="tronco", piv=(298, 516), fim=(194, 661)),
        H(n="antebraco_t", pai="braco_t", piv=(194, 661), fim=(153, 935)),
        H(n="braco_f", pai="tronco", piv=(452, 516), fim=(629, 629), lim=[(560, 540), (760, 540), (760, 720), (560, 720)]),
        H(n="antebraco_f", pai="braco_f", piv=(629, 629), fim=(831, 613), forca=[(780, 0), (870, 0), (870, 1410), (780, 1410)]),
        H(n="coxa_t", pai="tronco", piv=(390, 1000), fim=(306, 1137)),
        H(n="canela_t", pai="coxa_t", piv=(306, 1137), fim=(226, 1435)),
        H(n="coxa_f", pai="tronco", piv=(480, 1000), fim=(589, 1129)),
        H(n="canela_f", pai="coxa_f", piv=(589, 1129), fim=(758, 1435)),
    ]),
    "P4_bandeirante": H(ancora=(520, 1470), partes=[
        H(n="tronco", seg=((565, 390), (500, 1000)), forca=[(600, 0), (1024, 0), (1024, 700), (600, 700)]),
        H(n="saia", pai="tronco", piv=(520, 640), fim=(520, 1060), forca=[(335, 560), (780, 560), (780, 1062), (335, 1062)]),
        H(n="braco_t", pai="tronco", piv=(315, 605), fim=(242, 734), lim=[(60, 560), (330, 560), (330, 1000), (60, 1000)]),
        H(n="antebraco_t", pai="braco_t", piv=(242, 734), fim=(177, 871)),
        H(n="coxa_t", pai="tronco", piv=(430, 1050), fim=(339, 1113)),
        H(n="canela_t", pai="coxa_t", piv=(339, 1113), fim=(161, 1468)),
        H(n="coxa_f", pai="tronco", piv=(590, 1050), fim=(677, 1097)),
        H(n="canela_f", pai="coxa_f", piv=(677, 1097), fim=(903, 1452)),
    ]),
    "P5_homem": H(ancora=(460, 1460), partes=[
        H(n="tronco", seg=((468, 282), (371, 774))),
        H(n="cabeca", pai="tronco", piv=(468, 282), fim=(480, 120), lim=[(330, 40), (700, 40), (700, 300), (330, 300)]),
        H(n="braco_t", pai="tronco", piv=(323, 403), fim=(226, 565)),
        H(n="antebraco_t", pai="braco_t", piv=(226, 565), fim=(65, 806)),
        H(n="braco_f", pai="tronco", piv=(484, 419), fim=(661, 573), lim=[(560, 460), (760, 460), (760, 680), (560, 680)]),
        H(n="antebraco_f", pai="braco_f", piv=(661, 573), fim=(935, 573)),
        H(n="coxa_t", pai="tronco", piv=(371, 774), fim=(258, 1032)),
        H(n="canela_t", pai="coxa_t", piv=(258, 1032), fim=(177, 1371)),
        H(n="coxa_f", pai="tronco", piv=(420, 780), fim=(621, 1048)),
        H(n="canela_f", pai="coxa_f", piv=(621, 1048), fim=(742, 1452)),
    ]),
    "P6_cocheiro": H(ancora=(500, 1490), partes=[
        H(n="tronco", seg=((371, 371), (300, 1000))),
        H(n="cabeca", pai="tronco", piv=(371, 380), fim=(330, 180), lim=[(150, 0), (650, 0), (650, 390), (150, 390)]),
        H(n="bracos", pai="tronco", piv=(300, 640), fim=(1000, 800), lim=[(440, 600), (1024, 600), (1024, 900), (440, 900)]),
    ]),
    "P7_mulher_cesto": H(ancora=(500, 1490), partes=[
        H(n="tronco", seg=((516, 350), (516, 1250))),
        H(n="cabeca", pai="tronco", piv=(516, 350), fim=(500, 100), lim=[(250, 0), (700, 0), (700, 360), (250, 360)]),
        H(n="braco_f", pai="tronco", piv=(650, 400), fim=(742, 387), lim=[(620, 330), (800, 330), (800, 470), (620, 470)]),
        H(n="antebraco_f", pai="braco_f", piv=(742, 387), fim=(968, 194), lim=[(700, 60), (1024, 60), (1024, 470), (700, 470)]),
        H(n="perna_t", pai="tronco", piv=(323, 1250), fim=(339, 1500), lim=[(200, 1240), (440, 1240), (440, 1536), (200, 1536)]),
        H(n="perna_f", pai="tronco", piv=(516, 1250), fim=(710, 1484), lim=[(450, 1240), (800, 1240), (800, 1536), (450, 1536)]),
    ]),
    "P5_cachorro": H(ancora=(750, 960), partes=[
        H(n="corpo", seg=((300, 450), (1100, 420))),
        H(n="tras_p", pai="corpo", piv=(455, 473), fim=(345, 645)),
        H(n="tras_p2", pai="tras_p", piv=(345, 645), fim=(190, 900)),
        H(n="tras_l", pai="corpo", piv=(560, 600), fim=(600, 900)),
        H(n="frente_p", pai="corpo", piv=(1055, 473), fim=(1118, 640)),
        H(n="frente_p2", pai="frente_p", piv=(1118, 640), fim=(1300, 900)),
        H(n="frente_l", pai="corpo", piv=(990, 620), fim=(909, 900)),
    ]),
    "P6_cavalo": H(ancora=(800, 950), partes=[
        H(n="corpo", seg=((450, 520), (1150, 480))),
        H(n="tras_a", pai="corpo", piv=(480, 640), fim=(180, 880), lim=[(220, 610), (560, 610), (560, 960), (120, 960), (120, 820)]),
        H(n="tras_b", pai="corpo", piv=(600, 660), fim=(790, 930)),
        H(n="frente_a", pai="corpo", piv=(1080, 640), fim=(1240, 970)),
        H(n="frente_b", pai="corpo", piv=(1120, 620), fim=(1430, 800)),
    ]),
}


def alfa_de(img_bgr, lim=0.55):
    """silhueta preta sobre branco → alfa (os furos do recorte ficam transparentes)"""
    lum = img_bgr.astype(np.float32).mean(2) / 255
    a = np.clip((lim + 0.12 - lum) / 0.24, 0, 1)
    return a


def _dist_seg(xx, yy, a, b):
    ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy + 1e-6
    t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / L2, 0, 1)
    return np.hypot(xx - ax - t * vx, yy - ay - t * vy)


def _poly(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)


def _ang(a, b): return math.atan2(b[0] - a[0], b[1] - a[1])


def _R(d, p):
    """rotação δ (convenção α) em volta do ponto p, matriz 3x3"""
    c, s = math.cos(d), math.sin(d)
    return np.array([[c, s, p[0] - c * p[0] - s * p[1]], [-s, c, p[1] + s * p[0] - c * p[1]], [0, 0, 1]], np.float64)


class Boneco:
    def __init__(self, nome, img_bgr, disco=34):
        d = BONECOS[nome]; self.nome = nome; self.ancora = d["ancora"]
        al = alfa_de(img_bgr); h, w = al.shape; self.shape = (h, w)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        partes = d["partes"]; dist = []
        for p in partes:
            a, b = p["seg"] if "seg" in p else (p["piv"], p["fim"])
            dd = _dist_seg(xx, yy, a, b)
            if "lim" in p: dd[~_poly(al.shape, p["lim"])] = 1e9
            dist.append(dd)
        dist = np.stack(dist); lab = dist.argmin(0)
        for i, p in enumerate(partes):
            if "forca" in p: lab[_poly(al.shape, p["forca"])] = i
        self.partes = []
        for i, p in enumerate(partes):
            m = (lab == i).astype(np.float32)
            if "piv" in p:                                            # disco da junta: a filha cobre o pino
                disc = np.zeros_like(m); cv2.circle(disc, tuple(int(v) for v in p["piv"]), disco, 1, -1)
                m = np.maximum(m, disc)
            m = cv2.GaussianBlur(m, (0, 0), 0.8)
            a = al * m
            ys, xs = np.where(a > 0.02)
            if len(xs) == 0: continue
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            self.partes.append(H(n=p["n"], pai=p.get("pai"), piv=p.get("piv"), alfa=a[y0:y1, x0:x1].copy(), off=(x0, y0),
                                 ang=_ang(*(p["seg"] if "seg" in p else (p["piv"], p["fim"])))))
        self.idx = {p["n"]: p for p in self.partes}
        self.lab = lab; self.al = al

    def matrizes(self, pose):
        """matriz de cada parte em coordenadas da imagem original (a raiz fica parada; a cena coloca o boneco)"""
        M = {}
        for p in self.partes:                                          # as mães vêm antes na lista
            base = M[p["pai"]] if p["pai"] else np.eye(3)
            loc = _R(pose.get(p["n"], 0.0), p["piv"]) if p["piv"] else np.eye(3)
            M[p["n"]] = base @ loc
        return M

    def ponto(self, pose, parte, xy, colocar):
        """onde um ponto da imagem (preso a uma parte) cai na tela"""
        M = colocar @ self.matrizes(pose)[parte]; v = M @ np.array([xy[0], xy[1], 1.0]); return v[:2]

    def desenhar(self, alfa_tela, pose, x, y, escala, rot=0.0, espelho=False):
        """soma (máximo) a silhueta do boneco no alfa da tela. (x, y) = onde a âncora (chão entre os pés) fica."""
        Ht, Wt = alfa_tela.shape
        colocar = self.colocacao(x, y, escala, rot, espelho)
        Ms = self.matrizes(pose)
        for p in self.partes:
            M = colocar @ Ms[p["n"]] @ np.array([[1, 0, p["off"][0]], [0, 1, p["off"][1]], [0, 0, 1]], np.float64)
            h, w = p["alfa"].shape
            cs = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float64)
            bx0, by0 = int(max(0, math.floor(cs[0].min()) - 2)), int(max(0, math.floor(cs[1].min()) - 2))
            bx1, by1 = int(min(Wt, math.ceil(cs[0].max()) + 2)), int(min(Ht, math.ceil(cs[1].max()) + 2))
            if bx1 <= bx0 or by1 <= by0: continue
            Mb = np.array([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1]], np.float64) @ M
            sub = cv2.warpAffine(p["alfa"], Mb[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=0)
            np.maximum(alfa_tela[by0:by1, bx0:bx1], sub, out=alfa_tela[by0:by1, bx0:bx1])
        return colocar

    def colocacao(self, x, y, escala, rot=0.0, espelho=False):
        ax, ay = self.ancora; sx = -escala if espelho else escala
        T0 = np.array([[1, 0, -ax], [0, 1, -ay], [0, 0, 1]], np.float64)
        S = np.array([[sx, 0, 0], [0, escala, 0], [0, 0, 1]], np.float64)
        c, s = math.cos(rot), math.sin(rot)
        Rr = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64)
        T1 = np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)
        return T1 @ Rr @ S @ T0


def objeto(img_bgr, lim=0.55, cor=False):
    """objeto inteiro (mesa, roda, portão, lampião…) → (alfa, rgb). cor=True guarda as cores (o caixão)"""
    if cor:
        from rembg import remove, new_session
        from PIL import Image
        rgba = np.array(remove(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)), session=new_session("bria-rmbg")))
        return rgba[..., 3].astype(np.float32) / 255, rgba[..., :3].astype(np.float32) / 255
    return alfa_de(img_bgr, lim), None


def colar(alfa_tela, a, x, y, escala, rot=0.0, centro=None, espelho=False):
    """cola um alfa (objeto) com o ponto 'centro' (da imagem) em (x, y), escala e rotação (radianos, horário)"""
    h, w = a.shape; cx, cy = centro if centro else (w / 2, h / 2)
    sx = -escala if espelho else escala
    c, s = math.cos(rot), math.sin(rot)
    M = np.array([[sx * c, -escala * s, 0], [sx * s, escala * c, 0]], np.float64)
    M[:, 2] = np.array([x, y]) - M[:, :2] @ np.array([cx, cy])
    sub = cv2.warpAffine(a, M, (alfa_tela.shape[1], alfa_tela.shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)
    np.maximum(alfa_tela, sub, out=alfa_tela)
    return M


# ───────────────────────────── movimentos ─────────────────────────────
def passo(b, fase, amp=0.38, joelho=0.62, braco=0.35, cotovelo=0.25, bracos=True):
    """ciclo de caminhada de perfil: as pernas TROCAM de lugar (não ficam cada uma do seu lado). fase em voltas."""
    ph = 2 * math.pi * fase; pose = {}
    for lado, off in (("t", math.pi), ("f", 0.0)):
        cx, cn = b.idx.get("coxa_" + lado), b.idx.get("canela_" + lado)
        if not cx: continue
        th = amp * math.sin(ph + off)                                 # coxa: para frente (+) e para trás
        dobra = joelho * max(0.0, math.cos(ph + off)) ** 1.4           # o joelho dobra quando a perna vem para frente
        pose["coxa_" + lado] = th - cx["ang"]
        if cn: pose["canela_" + lado] = (th - dobra) - cn["ang"] - pose["coxa_" + lado]
        if bracos and b.idx.get("braco_" + lado):
            bb, ab = b.idx["braco_" + lado], b.idx.get("antebraco_" + lado)
            ba = -braco * math.sin(ph + off)                           # braço contrário à perna do mesmo lado
            pose["braco_" + lado] = ba
            if ab: pose["antebraco_" + lado] = cotovelo * (0.5 + 0.5 * math.sin(ph + off))
    sobe = abs(math.cos(ph)) ** 0.8                                    # o corpo sobe quando as pernas se cruzam
    return pose, sobe


def galope(fase, amp=0.45):
    ph = 2 * math.pi * fase
    return {"tras_a": amp * math.sin(ph), "tras_b": amp * math.sin(ph + 0.6),
            "frente_a": amp * math.sin(ph + 2.6), "frente_b": amp * math.sin(ph + 3.2)}, math.sin(ph * 1.0 + 1.0)


def trote(fase, amp=0.30):
    ph = 2 * math.pi * fase
    return {"tras_p": amp * math.sin(ph), "tras_p2": 0.25 * max(0, math.cos(ph)), "tras_l": amp * math.sin(ph + math.pi),
            "frente_p": amp * math.sin(ph + math.pi), "frente_p2": -0.3 * max(0, math.cos(ph + math.pi)),
            "frente_l": amp * math.sin(ph)}, abs(math.cos(ph))
