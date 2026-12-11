"""Cenas de teatro de sombras do Vigia 19 (12/12): bonecos articulados de cartão (pedido PEDIDO_PAPEL.md) sobre os
cenários de papel velho, de noite. Cada cena é uma função do tempo local (tl) → quadro BGR float 1920x1080, então o
montar.py usa como qualquer plano e ela dura o que a narração pedir.

Linguagem (a mesma em todas): bonecos quase pretos com uma linha de luz quente do lado da chama; a sombra deles cai no
cenário e treme com a chama; neblina cor de chumbo; borda de palco (papel rasgado escuro) embaixo; 12 quadros por
segundo com um quadro "engasgado" de vez em quando; poeira e risco de película.
Uso de teste: python3 cenas_papel.py P1 [P2 …]  → previas/vigia19/papel_P1.mp4 (12 s, sem som) + folha de quadros."""
import math, subprocess, sys
from pathlib import Path
import numpy as np, cv2

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import papel as P  # noqa
import boneco as BN  # noqa

V = Path("/tmp/claude-0/v19"); ENT = V / "papel_in"; OUT = Path("/home/user/jogo/previas/vigia19")
W, H = 1920, 1080
CHAO = 1012                                   # linha onde pisam os pés (a borda do palco cobre logo abaixo)
_CACHE = {}


def _img(nome):
    if nome not in _CACHE:
        p = ENT / f"{nome}.png"
        if not p.exists(): p = V / "imgs" / f"{nome}.png"
        _CACHE[nome] = cv2.imread(str(p))
    return _CACHE[nome]


def boneco(nome):
    k = "B:" + nome
    if k not in _CACHE: _CACHE[k] = BN.Boneco(nome, _img(nome))
    return _CACHE[k]


def obj(nome, cor=False):
    k = "O:" + nome
    if k not in _CACHE: _CACHE[k] = BN.objeto(_img(nome), cor=cor)
    return _CACHE[k]


# ───────────────────────────── palco comum ─────────────────────────────
def noite(nome, sat=0.45, escuro=0.62, frio=(0.62, 0.72, 0.95), seed=3):
    k = f"F:{nome}:{sat}:{escuro}"
    if k not in _CACHE:
        bg = cv2.cvtColor(_img(nome), cv2.COLOR_BGR2RGB)
        bg = cv2.resize(bg, (int(W * 1.06), int(H * 1.06)), interpolation=cv2.INTER_AREA)
        _CACHE[k] = P.fundo_velho(bg, seed=seed, frio=frio, sat=sat, escuro=escuro, vinheta=0.75)
    return _CACHE[k]


def borda_palco(seed=8):
    k = "palco"
    if k not in _CACHE:
        xs = np.arange(W)
        topo = CHAO + 6 + P._ruido(1, W, 120, seed)[0] * 10 + P._ruido(1, W, 9, seed + 1)[0] * 3
        yy = np.arange(H)[:, None]; a = (yy > topo[None, :]).astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), 0.8)
        cor = np.ones((H, W, 3), np.float32) * np.array([0.035, 0.03, 0.03], np.float32) * P.textura(H, W, seed)[..., None]
        _CACHE[k] = np.dstack([cor, a])
    return _CACHE[k]


def chama(t, seed=4, apaga=None):
    v = P.lampiao(t, seed)
    return v


def tempo12(tl):
    """quadro de 12 qps; ~12% dos quadros seguram o anterior (o stop-motion engasga)"""
    n = int(tl * P.FPS_ANIM)
    if np.random.default_rng(n * 7 + 1).random() < 0.12 and n > 0: n -= 1
    return n, n / P.FPS_ANIM


def poca(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))


def _poca(k, cx, cy, rx, ry):
    kk = f"poca:{k}:{int(cx)}:{int(cy)}:{rx}:{ry}"
    if kk not in _CACHE: _CACHE[kk] = poca(cx, cy, rx, ry)
    return _CACHE[kk]


def camera(fundo, tl, d, z0=1.0, z1=1.05, px=(0.5, 0.5), jit=None):
    z = z0 + (z1 - z0) * min(1, tl / max(d, 1)); cw, ch = int(W / z), int(H / z)
    j = jit if jit is not None else (0, 0)
    x0 = int((fundo.shape[1] - cw) * px[0] + j[0]); y0 = int((fundo.shape[0] - ch) * px[1] + j[1])
    x0 = int(np.clip(x0, 0, fundo.shape[1] - cw)); y0 = int(np.clip(y0, 0, fundo.shape[0] - ch))
    return cv2.resize(fundo[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)


def tingir(img, A, luz_xy, L, cor_luz=(1.0, 0.62, 0.30), base=(0.016, 0.018, 0.024), rim=1.0, sombra=(12, 9, 5, 0.55), longe=False):
    """pinta o alfa A (bonecos) no quadro: sombra projetada, cartão escuro e a linha de luz do lado da chama"""
    if A.max() < 0.01: return img
    ys, xs = np.nonzero(A[::8, ::8] > 0.3)
    if len(xs): cx, cy = xs.mean() * 8, ys.mean() * 8
    else: cx, cy = W / 2, H / 2
    dx, dy = cx - luz_xy[0], cy - luz_xy[1]; n = math.hypot(dx, dy) + 1e-6; dx, dy = dx / n, dy / n
    if sombra:
        sx, sy, bl, k = sombra
        s = cv2.GaussianBlur(A, (0, 0), bl)
        M = np.float32([[1, 0, sx * (0.5 + dx)], [0, 1, sy * (0.6 + 0.4 * max(0, dy))]])
        s = cv2.warpAffine(s, M, (W, H))
        img = img * (1 - s[..., None] * k * min(1.2, L))
    if longe: A = cv2.GaussianBlur(A, (0, 0), 1.6) * 0.92
    Af = cv2.morphologyEx(A, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))   # sem luz nos furinhos
    sh = cv2.warpAffine(Af, np.float32([[1, 0, dx * 5], [0, 1, dy * 5]]), (W, H))
    r = np.clip(Af - sh, 0, 1); r = cv2.GaussianBlur(r, (0, 0), 1.4) * A
    r *= np.clip(cv2.GaussianBlur(A, (0, 0), 5) * 1.5, 0, 1)                                             # peça fina não acende
    cor = np.array(base, np.float32)[None, None, :] + r[..., None] * np.array(cor_luz, np.float32) * 0.75 * rim * min(1.3, L)
    if longe: cor = cor + np.array([0.022, 0.025, 0.03], np.float32)
    return img * (1 - A[..., None]) + cor * A[..., None]


def acabamento(img, n12, tl, d, seed=5, fumo=None, fumo_v=(7, -11)):
    """neblina na frente, borda do palco, película, vinheta, entrada e saída"""
    if fumo is not None:
        f0, f1 = fumo
        o0 = int(250 + tl * fumo_v[0]) % 400; o1 = int(500 + tl * fumo_v[1]) % 400
        img = P.sobre(img, f1[:, o1:o1 + W])
    bp = borda_palco(); img = P.sobre(img, bp)
    cl, es = P.pelicula(H, W, n12, seed)
    img = img * (1 - es[..., None] * 0.7) + cl[..., None] * 0.35
    img += np.random.default_rng(n12 + 5000).standard_normal((H, W, 1)).astype(np.float32) * 0.02
    return np.clip(img, 0, 1)


def fumos(seed=31, cor=(0.10, 0.11, 0.13), o=(0.30, 0.38)):
    k = f"fumo:{seed}:{cor}:{o}"
    if k not in _CACHE: _CACHE[k] = (P.fumaça(W + 400, H, seed, cor=cor, opac=o[0]), P.fumaça(W + 400, H, seed + 1, cor=cor, opac=o[1]))
    return _CACHE[k]


def fim(img):
    return np.ascontiguousarray(img[..., ::-1])            # RGB → BGR (o montar trabalha em BGR)


# ───────────────────────────── P1 os carregadores ─────────────────────────────
def P1(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("E01", sat=0.5, escuro=0.85)
    L = chama(t)
    lx, ly = 0.461 * W, 0.31 * H
    img = camera(fundo, tl, d, 1.0, 1.04, (0.5, 0.5), P.boil(n12, 9, 0.8))
    img = img * (0.95 + 1.1 * _poca("e01b", lx, ly, 640, 760) * L)[..., None]
    b = boneco("P1_carregador"); cx_al, cx_rgb = obj("P1_caixao", cor=True)
    vel = 120.0; x0 = -120 + vel * t                         # quem vai na frente (de trás para frente: x0, x0-340…)
    perto, longe = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    maos = []
    for k, (dx, esc, camada) in enumerate(((0, 0.40, "perto"), (-340, 0.40, "perto"), (-130, 0.34, "longe"), (-460, 0.34, "longe"))):
        x = x0 + dx; fase = (x / (1050 * esc)) + k * 0.23
        pose, sobe = BN.passo(b, fase, amp=0.30, joelho=0.55, bracos=False)
        pose["braco_t"] = 0.04 * math.sin(2 * math.pi * fase); pose["braco_f"] = 0.85 + 0.04 * math.sin(2 * math.pi * fase + 1); pose["antebraco_f"] = -0.45
        pose["cabeca"] = -0.05
        y = CHAO - (6 if camada == "perto" else 22) - 10 * sobe * esc + P.boil(n12, 20 + k, 0.6)[1]
        A = perto if camada == "perto" else longe
        col = b.desenhar(A, pose, x, y, esc)
        if camada == "perto": maos.append(b.ponto(pose, "antebraco_t", (800, 130), col))
    # caixão em cima das mãos dos dois da frente
    if len(maos) == 2:
        (xa, ya), (xb, yb) = maos[0], maos[1]
        ang = math.atan2(ya - yb, xa - xb)
        esc_c = 0.31; ccx, ccy = (xa + xb) / 2, (ya + yb) / 2 + 14
        h_c = cx_al.shape[0]
        cam_c = np.zeros((H, W), np.float32)
        M = BN.colar(cam_c, cx_al, ccx, ccy, esc_c, ang, centro=(765, 735))
        rgb = cv2.warpAffine(cx_rgb, M, (W, H))
    img = tingir(img, longe, (lx, ly), L, longe=True, sombra=None)
    img = tingir(img, perto, (lx, ly), L)
    if len(maos) == 2:                                        # o caixão: madeira bem escura, com a corrente pegando luz
        c = rgb * (0.30 + 0.25 * L)
        img = img * (1 - cam_c[..., None]) + c * cam_c[..., None]
    return fim(acabamento(img, n12, tl, d, fumo=fumos()))


# ───────────────────────────── P2 Geminiana na esquina ─────────────────────────────
def P2(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("P2_fundo", sat=0.5, escuro=0.78)
    L = chama(t, 6); lx, ly = 873, 321
    img = camera(fundo, tl, d, 1.0, 1.05, (0.45, 0.5), P.boil(n12, 9, 0.8))
    img = img * (0.60 + 0.9 * _poca("p2", lx, ly, 600, 660) * L)[..., None]
    # o cortejo pequeno passando na rua de trás (camada longe)
    b = boneco("P1_carregador"); longe = np.zeros((H, W), np.float32)
    x0 = 120 + 95 * t
    for k, dx in enumerate((0, -150, -60, -210)):
        x = x0 + dx; esc = 0.17; fase = x / (1050 * esc) + k * 0.25
        pose, sobe = BN.passo(b, fase, amp=0.3, joelho=0.5, bracos=False)
        b.desenhar(longe, pose, x, 800 - 3 * sobe, esc)
    cx_al = obj("P1_caixao", cor=True)[0]
    BN.colar(longe, cx_al, x0 - 75, 800 - 0.17 * 1400, 0.14, 0.0, centro=(765, 735))
    img = tingir(img, longe, (lx, ly), L, longe=True, sombra=None)
    # Geminiana: vira a cabeça acompanhando, a mão sobe ao peito
    m = boneco("P2_mulher"); perto = np.zeros((H, W), np.float32)
    sobe = T_suave(tl, 2.2, 3.6)
    pose = {"cabeca": -0.10 + 0.22 * T_suave(tl, 0.5, d * 0.8) - 0.06 * sobe,
            "braco_f": -1.10 * (1 - sobe), "antebraco_f": 0.55 * (1 - sobe),
            "braco_t": 0.03 * math.sin(t * 1.3), "antebraco_t": 0.04 * math.sin(t * 1.1)}
    resp = 1 + 0.004 * math.sin(t * 2.1)
    m.desenhar(perto, pose, 1430, CHAO - 4, 0.50 * resp, espelho=True)
    img = tingir(img, perto, (lx, ly), L)
    return fim(acabamento(img, n12, tl, d, fumo=fumos()))


def T_suave(t, a, b):
    x = min(1.0, max(0.0, (t - a) / max(1e-6, b - a))); return x * x * (3 - 2 * x)


# ───────────────────────────── P3 a mesa do visitador ─────────────────────────────
def P3(tl, d, entra=None):
    n12, t = tempo12(tl)
    fundo = noite("I01", sat=0.4, escuro=0.85)
    img = camera(fundo, tl, d, 1.02, 1.06, (0.5, 0.5), P.boil(n12, 9, 0.6))
    img = cv2.GaussianBlur(img, (0, 0), 3)                   # o fundo fica longe e mole, o palco é o papel
    mesa_al = obj("P3_mesa")[0]; esc_m = 0.62; mx = 1000
    # as duas velas da mesa são a luz da cena
    vel = [(mx + (460 - 768) * esc_m, CHAO - (1000 - 158) * esc_m), (mx + (1075 - 768) * esc_m, CHAO - (1000 - 158) * esc_m)]
    L = 0.5 * (chama(t, 11) + chama(t + 0.37, 12))
    lx, ly = (vel[0][0] + vel[1][0]) / 2, vel[0][1]
    img = img * (0.80 + 1.6 * _poca("p3", lx, ly, 820, 620) * L)[..., None]
    perto = np.zeros((H, W), np.float32)
    # o visitador, sentado à esquerda da mesa, escreve
    v = boneco("P3_visitador")
    esc_v = 0.62; vx = mx - 420
    escreve = math.sin(t * 5.2) * 0.5 + 0.5
    pose = {"braco_f": 0.10 + 0.12 * escreve, "antebraco_f": -0.25 + 0.25 * escreve + 0.05 * math.sin(t * 13),
            "cabeca": 0.08 * math.sin(t * 0.6), "braco_t": 0.02 * math.sin(t)}
    if entra is not None and tl > entra + 2.5:                 # levanta a cabeça para quem chegou
        k = T_suave(tl, entra + 2.5, entra + 3.5); pose["cabeca"] = -0.18 * k; pose["antebraco_f"] *= (1 - k)
    v.desenhar(perto, pose, vx, CHAO + 4, esc_v)
    # a mesa na frente
    BN.colar(perto, mesa_al, mx, CHAO + 2, esc_m, 0.0, centro=(768, 1000))
    # o denunciante entra pela direita, para diante da mesa e se curva
    if entra is not None and tl > entra:
        dn = boneco("P3_denunciante"); te = tl - entra
        anda = min(te, 4.0); x = 2150 - 165 * anda
        fase = (2150 - x) / (1050 * 0.6)
        if te < 4.0:
            pose_d, sobe = BN.passo(dn, fase, amp=0.32, joelho=0.6, braco=0.3)
            rot = 0.0
        else:
            pose_d, sobe = BN.passo(dn, 0.0, amp=0.0, joelho=0.0, braco=0.0); sobe = 0
            k = T_suave(te, 4.2, 5.6); rot = 0.16 * k
            pose_d["cabeca"] = 0.25 * k; pose_d["braco_f"] = 0.35 * k; pose_d["antebraco_f"] = 0.3 * k
        dn.desenhar(perto, pose_d, x, CHAO - 8 * sobe * 0.6, 0.6, rot=rot, espelho=True)
    img = tingir(img, perto, (lx, ly), L, sombra=(16, 10, 7, 0.5))
    # as chamas das velas
    for i, (fx, fy) in enumerate(vel):
        fl = chama(t + i * 0.37, 11 + i)
        g = _poca(f"vela{i}", fx, fy - 14, 16, 30) * fl
        img = img + g[..., None] * np.array([1.0, 0.72, 0.35], np.float32) * 0.95
        img = img + _poca(f"velab{i}", fx, fy - 10, 90, 110)[..., None] * fl * np.array([0.35, 0.2, 0.08], np.float32)
    return fim(acabamento(img, n12, tl, d, fumo=fumos(cor=(0.09, 0.08, 0.08), o=(0.18, 0.22))))


# ───────────────────────────── P4 a coluna do bandeirante ─────────────────────────────
def P4(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("P4_fundo", sat=0.75, escuro=0.8, frio=(0.85, 0.8, 0.85))
    pan = 0.25 + 0.5 * min(1, tl / max(d, 6))
    img = camera(fundo, tl, d, 1.04, 1.04, (pan, 0.5), P.boil(n12, 9, 0.7))
    sx, sy = 0.57 * W, 0.50 * H                              # o sol baixo
    L = 1.0 + 0.03 * math.sin(t * 2)
    perto = np.zeros((H, W), np.float32)
    bd, sd = boneco("P4_bandeirante"), boneco("P4_soldado")
    x0 = 560 + 70 * t - (pan - 0.25) * 400
    fila = [(bd, 0, 0.40)] + [(sd, -250 * (k + 1), 0.38 - 0.012 * k) for k in range(4)]
    for k, (b, dx, esc) in enumerate(fila):
        x = x0 + dx; fase = x / (1050 * esc) + k * 0.31
        pose, sobe = BN.passo(b, fase, amp=0.33, joelho=0.6, braco=0.3)
        if b is sd: pose.pop("braco_f", None); pose.pop("antebraco_f", None)   # a lança vai firme
        b.desenhar(perto, pose, x, CHAO - 6 - 9 * sobe * esc, esc)
    img = tingir(img, perto, (sx, sy), L, cor_luz=(1.0, 0.45, 0.22), sombra=(18, 6, 6, 0.4))
    # o mato da caatinga na frente, passando mais rápido (paralaxe)
    pp = obj("P4_primeiro_plano")[0]; fr = np.zeros((H, W), np.float32)
    BN.colar(fr, pp, 380 - (pan - 0.25) * 900, CHAO + 30, 0.62, 0.0, centro=(700, 990))
    BN.colar(fr, pp, 2100 - (pan - 0.25) * 900, CHAO + 40, 0.5, 0.0, centro=(700, 990), espelho=True)
    img = tingir(img, fr, (sx, sy), L, cor_luz=(1.0, 0.45, 0.22), base=(0.02, 0.018, 0.02), sombra=None, rim=0.6)
    return fim(acabamento(img, n12, tl, d, fumo=fumos(seed=41, cor=(0.30, 0.17, 0.10), o=(0.16, 0.20))))


# ───────────────────────────── P5 o porão ─────────────────────────────
def P5(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("P5_fundo", sat=0.4, escuro=0.88)
    img0 = camera(fundo, tl, d, 1.0, 1.04, (0.5, 0.5), P.boil(n12, 9, 0.6))
    b = boneco("P5_homem"); cao = boneco("P5_cachorro")
    lam = obj("P5_lampiao")[0]
    # caminho: desce a escada (diagonal) e depois anda no chão
    ax, ay, bx, by = 330, 238, 1290, 790                       # degrau de cima → pé da escada (tela)
    esc = 0.30
    s = min(1.0, 0.32 + 0.68 * t / max(1.0, d * 0.75))
    if s < 1.0: x = ax + (bx - ax) * s; y = ay + (by - ay) * s
    else: x = bx + 80 * (t - d * 0.75); y = by
    fase = (x - ax) / (1050 * esc * 0.8)
    pose, sobe = BN.passo(b, fase, amp=0.30, joelho=0.7, braco=0.25)
    pose["braco_f"] = -0.15; pose["antebraco_f"] = 0.0 + 0.03 * math.sin(t * 3)
    A = np.zeros((H, W), np.float32)
    col = b.desenhar(A, pose, x, y - 5 * sobe * esc, esc)
    px, py = b.ponto(pose, "antebraco_f", (920, 575), col)
    bal = 0.12 * math.sin(t * 2.6)
    BN.colar(A, lam, px, py, 0.16, bal, centro=(512, 60))
    fx, fy = px - math.sin(bal) * 0.16 * 760, py + 0.16 * 760          # a chama, dentro do vidro
    # o cachorro vem atrás
    xc = ax + (x - ax) * 0.82 - 120; s2 = min(1.0, max(0, (xc - ax) / (bx - ax))); yc = ay + (by - ay) * s2
    if xc > bx: yc = by
    pc, sc = BN.trote((xc - ax) / 260)
    cao.desenhar(A, pc, xc, yc - 4 * sc, 0.20)
    L = chama(t, 17)
    luz = 0.42 + 1.7 * poca(fx, fy, 640, 560) * L
    img = img0 * luz[..., None]
    # a sombra grande na parede: a silhueta projetada a partir da chama
    k = 1.9; M = np.float32([[k, 0, fx - k * fx], [0, k, fy - k * fy]])
    sh = cv2.GaussianBlur(cv2.warpAffine(A, M, (W, H)), (0, 0), 7)
    img = img * (1 - sh[..., None] * 0.55 * min(1, L))
    img = tingir(img, A, (fx, fy), L, sombra=None)
    g = poca(fx, fy, 14, 20) * L
    img = img + g[..., None] * np.array([1.0, 0.75, 0.38], np.float32)
    return fim(acabamento(img, n12, tl, d, fumo=fumos(cor=(0.07, 0.07, 0.08), o=(0.15, 0.2))))


# ───────────────────────────── P6 a carruagem de Donana ─────────────────────────────
def _sem_cabeca():
    k = "cavalo_sc"
    if k not in _CACHE:
        cv = boneco("P6_cavalo")
        for p in cv.partes:
            if p["n"] == "corpo":
                a = p["alfa"]; ox, oy = p["off"]
                yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
                X, Y = xx + ox, yy + oy
                corte = (X - 1180) * 0.75 + (Y - 300) * -0.9 > 0           # a cabeça e o alto do pescoço
                m = np.where(corte, 0, 1).astype(np.float32)
                p["alfa"] = a * cv2.GaussianBlur(m, (0, 0), 1.2)
        co = boneco("P6_cocheiro")
        co.partes = [p for p in co.partes if p["n"] != "cabeca"]
        _CACHE[k] = True


def P6(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("P6_fundo", sat=0.45, escuro=0.8)
    L = chama(t, 21); lx, ly = 350, 356
    img = camera(fundo, tl, d, 1.0, 1.03, (0.5, 0.5), P.boil(n12, 9, 0.8))
    img = img * (0.62 + 0.9 * _poca("p6", lx, ly, 520, 620) * L)[..., None]
    _sem_cabeca()
    cv, co = boneco("P6_cavalo"), boneco("P6_cocheiro")
    car_al = obj("P6_carruagem")[0]; roda = obj("P6_roda")[0]
    k = "car_sem_rodas"
    if k not in _CACHE:                                       # tira as rodas desenhadas: eu ponho as que giram
        a = car_al.copy()
        for (cx, cy, r) in ((205, 770, 195), (948, 800, 168)): cv2.circle(a, (cx, cy), r, 0, -1)
        _CACHE[k] = a
    car = _CACHE[k]
    passa = max(d * 0.85, 6.0); t0 = 0.3
    u = (t - t0) / passa; x = -900 + u * (W + 2200)            # a ponta da frente (focinho do cavalo da frente)
    esc_c = 0.42; cav_e = 0.34
    branco = np.zeros((H, W), np.float32); preto = np.zeros((H, W), np.float32)
    sacode = P.boil(n12, 70, 3.0)
    # cavalos brancos sem cabeça (dois, um mais longe)
    for kk, (dx, e, dy) in enumerate(((0, cav_e, 0), (-130, cav_e * 0.94, -18))):
        pg, sg = BN.galope(t * 2.2 + kk * 0.27, 0.5)
        cv.desenhar(branco, pg, x + dx - 0.34 * 600, CHAO - 4 - 14 * sg * e / 0.34 + dy, e)
    # carruagem atrás dos cavalos
    cx0 = x - 0.34 * 900 - esc_c * 1530 + 40
    rodas = ((205, 770, 195), (948, 800, 168))
    base_y = CHAO - esc_c * (970 - 770) - 4 + sacode[1]
    BN.colar(preto, car, cx0 + esc_c * 768, base_y - esc_c * (770 - 512) + 0, esc_c, 0.01 * math.sin(t * 9), centro=(768, 512))
    for (rx, ry, rr) in rodas:
        wx, wy = cx0 + esc_c * rx, base_y - esc_c * (770 - ry)
        ang = (x / (esc_c * rr)) % (2 * math.pi)
        BN.colar(preto, roda, wx, wy, esc_c * rr / 600, ang, centro=(627, 627))
    # o cocheiro sem cabeça no banco
    co.desenhar(preto, {"bracos": 0.06 * math.sin(t * 8)}, cx0 + esc_c * 1010, base_y - esc_c * (770 - 560) + 3 * math.sin(t * 9), 0.17)
    img = tingir(img, preto, (lx, ly), L)
    # os cavalos: papel branco translúcido, quase fantasma
    ab = cv2.GaussianBlur(branco, (0, 0), 1.2)
    glow = cv2.GaussianBlur(branco, (0, 0), 18)
    img = img + glow[..., None] * np.array([0.10, 0.12, 0.16], np.float32)
    img = img * (1 - ab[..., None] * 0.82) + ab[..., None] * 0.82 * np.array([0.70, 0.74, 0.80], np.float32) * P.textura(H, W, 12)[..., None]
    return fim(acabamento(img, n12, tl, d, fumo=fumos(o=(0.35, 0.45)), fumo_v=(40, -60)))


# ───────────────────────────── P7 as mulheres no portão ─────────────────────────────
def P7(tl, d):
    n12, t = tempo12(tl)
    fundo = noite("P7_fundo", sat=0.45, escuro=0.8, frio=(0.7, 0.78, 0.95))
    img = camera(fundo, tl, d, 1.0, 1.05, (0.5, 0.45), P.boil(n12, 9, 0.8))
    sx, sy = W * 0.5, H * 0.25
    L = 1.0
    img = img * (0.55 + 0.5 * _poca("p7", W * 0.5, H * 0.45, 700, 500))[..., None]
    # o portão de ferro fechado entre os pilares, tremendo quando elas empurram
    pt = obj("P7_portao")[0]; grade = np.zeros((H, W), np.float32)
    trem = 4 * math.sin(t * 23) * T_suave(tl, 2.0, 3.0)
    BN.colar(grade, pt, W * 0.5 + trem, CHAO - 10, 0.56, 0.004 * math.sin(t * 19), centro=(768, 1010))
    img = tingir(img, grade, (sx, sy), L, sombra=(8, 6, 3, 0.4), rim=0.3)
    m = boneco("P7_mulher_cesto"); A = np.zeros((H, W), np.float32)
    grupo = [(470, 0.46, False, 0.0), (300, 0.43, False, 1.3), (640, 0.44, False, 2.1), (1450, 0.46, True, 0.7), (1640, 0.43, True, 1.8), (1290, 0.42, True, 2.6)]
    for k, (x, e, esp, fo) in enumerate(grupo):
        chega = T_suave(tl, 0.0, 2.2 + 0.2 * k)
        xx = x + (-1 if not esp else 1) * (1 - chega) * 260
        ergue = 0.5 + 0.5 * math.sin(t * (2.4 + 0.3 * k) + fo)
        pose = {"braco_f": -0.55 * (1 - ergue), "antebraco_f": 0.35 * (1 - ergue) - 0.1,
                "cabeca": 0.06 * math.sin(t * 3 + fo), "perna_t": 0.05 * math.sin(t * 4 + fo), "perna_f": -0.05 * math.sin(t * 4 + fo)}
        m.desenhar(A, pose, xx, CHAO - 3 - 6 * abs(math.sin(t * 3 + fo)), e, rot=0.02 * math.sin(t * 2 + fo) * (1 if esp else -1), espelho=esp)
    img = tingir(img, A, (sx, sy), L, cor_luz=(0.75, 0.80, 0.95), sombra=(10, 8, 6, 0.45), rim=0.6)
    return fim(acabamento(img, n12, tl, d, fumo=fumos(seed=51, cor=(0.15, 0.17, 0.2), o=(0.2, 0.26))))


CENAS = {"P1": P1, "P2": P2, "P3": lambda tl, d: P3(tl, d, entra=3.0), "P4": P4, "P5": P5, "P6": P6, "P7": P7}

if __name__ == "__main__":
    nomes = [a for a in sys.argv[1:] if a in CENAS] or list(CENAS)
    dur = float(next((a for a in sys.argv[1:] if a.replace(".", "").isdigit()), "12"))
    for nome in nomes:
        fn = CENAS[nome]; arq = OUT / f"papel_{nome}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
        ult = None; folha = []
        for f in range(int(dur * 24)):
            tl = f / 24
            k = tempo12(tl)[0]
            if ult is None or ult[0] != k: ult = (k, (fn(tl, dur) * 255).astype(np.uint8))
            p.stdin.write(ult[1].tobytes())
            if f in [int(dur * 24 * q) for q in (0.1, 0.37, 0.63, 0.9)]: folha.append(cv2.resize(ult[1], (640, 360)))
        p.stdin.close(); p.wait()
        cv2.imwrite(str(V / f"papel_ver/folha_{nome}.jpg"), np.vstack([np.hstack(folha[:2]), np.hstack(folha[2:4])]))
        print(nome, "ok", flush=True)
    if len(nomes) > 1:
        lst = V / "_papel_lista.txt"; lst.write_text("".join(f"file '{OUT / f'papel_{n}.mp4'}'\n" for n in nomes))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(OUT / "Papel_7_cenas.mp4")], check=True)
