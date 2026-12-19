"""Abertura: vale calmo -> entra na casa -> vela -> livro 百物語 abre -> zoom no primeiro conto.
Uso: python3 abertura.py SAIDA.mp4 [t0 t1] [--quadros t1,t2,...]"""
import sys, cv2, numpy as np, math
from motor import *
from livro import Livro, mapa_luz, P, PR, HD, K

import os
EP = int(os.environ.get("CONTOS_EP", 2))
CONTO1 = tuple(os.environ.get("CONTOS_CONTO1", "K01|O Rosto na Xícara").split("|"))


class Paisagem:
    """casa calma, porta de correr aberta; a câmera avança e atravessa a porta."""
    porta = (950, 640); lua = (1555, 130); lanterna = (173, 706); vela = (948, 690)
    def __init__(s):
        s.tex = ler(f"{HD}/E01.png", f"{P}/E01_paisagem.jpg")
        d = np.load(f"{PR}/prof_E01.npy").astype(np.float32)
        s.dep = cv2.resize(d, (s.tex.shape[1], s.tex.shape[0]), interpolation=cv2.INTER_LINEAR)
        # 06/12 (usuário: "a casa corta a parte esquerda da parede enquanto dá zoom"): o salto de profundidade
        # entre a parede da frente e o fundo da sala rasgava a borda; profundidade bem suavizada = deformação macia
        s.dep = cv2.GaussianBlur(s.dep, (0, 0), 3)
        # a casa inteira (telhado, paredes, varanda e o fundo da sala) vira UM bloco rígido: dentro dele a
        # profundidade é constante (linhas retas continuam retas); a transição fica toda do lado de fora,
        # nas árvores e no jardim, onde a deformação não aparece.
        k = s.tex.shape[1] / 1920
        casa = np.array([(225, 372), (940, 104), (1685, 372), (1585, 392), (1585, 915), (335, 915), (335, 392)], np.float32) * k
        Mh = np.zeros(s.dep.shape, np.uint8); cv2.fillPoly(Mh, [casa.astype(np.int32)], 1)
        dcasa = float(np.median(s.dep[Mh > 0]))
        dm = np.where(Mh > 0, dcasa, s.dep).astype(np.float32)
        dm = cv2.GaussianBlur(dm, (0, 0), 22 * k)
        dentro = cv2.erode(Mh, np.ones((int(9 * k), int(9 * k)), np.uint8)).astype(np.float32)
        dentro = cv2.GaussianBlur(dentro, (0, 0), 3 * k)
        s.dep_n = dm * (1 - dentro) + dcasa * dentro
        s.nev = [textura_nevoa(1440, 540, 3), textura_nevoa(1440, 540, 9)]
        r = np.random.default_rng(5)
        s.vaga = np.c_[r.uniform(150, 1800, 22), r.uniform(760, 1040, 22), r.uniform(0, 6.28, 22), r.uniform(0.2, 0.45, 22)]
    def cam(s, t):
        u = ease2(seg(t, 0, 8.8))
        Z = lerp(1.0, 1.85, u)
        if t > 8.0: Z *= 1 + 1.0 * ease(seg(t, 8.0, 10.6)) ** 1.6
        cx = lerp(960, s.porta[0], ease2(seg(t, 0.3, 9.0))); cy = lerp(545, s.porta[1], ease2(seg(t, 0.3, 9.0)))
        a = lerp(0.0, 0.34, ease(seg(t, 0, 6))) * (1 - 0.45 * ease(seg(t, 6, 10.5)))
        return (cx, cy), Z, a
    def tela(s, p, d, c, Z, a):
        f = c; wx = f[0] + (p[0] - f[0]) * (1 + a * d); wy = f[1] + (p[1] - f[1]) * (1 + a * d)
        return (wx - c[0]) * Z + W / 2, (wy - c[1]) * Z + H / 2, Z * (1 + a * d)
    def quadro(s, t):
        c, Z, a = s.cam(t)
        fr, (px, py) = paralaxe(s.tex, s.dep_n, c, Z, a)
        fr = fr.astype(np.float32)
        sx = s.tex.shape[1] / W
        d = cv2.remap(s.dep, px * sx, py * sx, cv2.INTER_LINEAR)
        # névoa baixa atrás da casa e entre as árvores
        for i, (vel, esc, forca) in enumerate([(7.0, 0.75, 0.26), (-4.0, 1.1, 0.18)]):
            nv = s.nev[i]
            mx = ((px * esc * 0.75 + t * vel) % 1440).astype(np.float32); my = np.clip(py * esc * 0.5, 0, 539).astype(np.float32)
            n = cv2.remap(nv, mx, my, cv2.INTER_LINEAR)
            banda = np.clip(1 - np.abs(d - 0.18) / 0.16, 0, 1) * np.clip(1 - np.abs(py - 700) / 320, 0, 1)
            al = (np.clip(n - 0.35, 0, 1) * 1.6) ** 1.3 * banda * forca
            fr = fr * (1 - al[:, :, None]) + np.array([196, 182, 160], np.float32) * al[:, :, None]
        lx, ly, _ = s.tela(s.lua, 0.0, c, Z, a)
        fr = brilho(fr, lx, ly, 80 * Z, (150, 200, 235), 0.09 + 0.02 * math.sin(t * 0.7))
        cb = chama_brilho(t, 4)
        vx, vy, e = s.tela(s.vela, 0.45, c, Z, a)
        fr = brilho(fr, vx, vy, 60 * e, (60, 150, 255), 0.16 * cb)
        kx, ky, e2 = s.tela(s.lanterna, 0.7, c, Z, a)
        fr = brilho(fr, kx, ky, 26 * e2, (60, 150, 255), 0.18 * chama_brilho(t, 9))
        for x, y, ph, dd in s.vaga:
            xx = x + 40 * math.sin(t * 0.31 + ph) + 8 * math.sin(t * 1.7 + ph * 2); yy = y + 18 * math.sin(t * 0.43 + ph * 1.3) - 4 * t
            gx, gy, e = s.tela((xx, yy), dd + 0.4, c, Z, a)
            b = max(0.0, math.sin(t * 0.9 + ph)) ** 6
            if b > 0.02: fr = brilho(fr, gx, gy, 3.0 * e, (90, 230, 255), 0.8 * b)
        return fr


class Interior:
    chama = (956, 560); pavio = (956, 637); livro = (1291, 826)   # pavio = topo da cera (prep semchama)
    def __init__(s):
        s.tex = ler(f"{HD}/E02_semchama.png", f"{P}/E02_interior.jpg")   # a chama pintada foi apagada (prep semchama)
        d = np.load(f"{PR}/prof_E02.npy").astype(np.float32)
        s.dep = cv2.GaussianBlur(cv2.resize(d, (s.tex.shape[1], s.tex.shape[0])), (0, 0), 3)
        b = cv2.resize(s.tex, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        quente = np.clip((b[:, :, 2] - b[:, :, 0]) / 120, 0, 1)
        s.luz = cv2.GaussianBlur(quente, (0, 0), 40)
        s.luz /= s.luz.max()
        s.chama_spr = cv2.imread(f"{PR}/chama.png", cv2.IMREAD_UNCHANGED)
        s.poeira = Poeira(70, (600, 250, 1450, 950), 21, (1.0, 2.4))
        s.fim_c = None
    def cam(s, t):
        u = ease2(seg(t, 0, 8.6))
        Z = lerp(1.0, 1.7, u); a = lerp(0.05, 0.45, u)
        alvo = (1060, 660)
        c = (lerp(960, alvo[0], u), lerp(540, alvo[1], u))
        if t > 8.2:
            v = ease(seg(t, 8.2, 9.6)); Z *= 1 + 0.6 * v
            if s.fim_c is not None: c = (lerp(c[0], s.fim_c[0], v), lerp(c[1], s.fim_c[1], v))
        return c, Z, a
    def tela(s, p, d, c, Z, a):
        wx = c[0] + (p[0] - c[0]) * (1 + a * d); wy = c[1] + (p[1] - c[1]) * (1 + a * d)
        return (wx - c[0]) * Z + W / 2, (wy - c[1]) * Z + H / 2, Z * (1 + a * d)
    def quadro(s, t):
        c, Z, a = s.cam(t)
        fr, mapa = paralaxe(s.tex, s.dep, c, Z, a); fr = fr.astype(np.float32)
        cb = chama_brilho(t, 7)
        lt = placa((s.luz * 255).astype(np.uint8), c, Z).astype(np.float32) / 255
        fr *= (1 + (cb - 1) * 2.2 * lt)[:, :, None]
        dd = 0.59                                  # profundidade real do pavio no mapa (era 0.35: a chama escorregava)
        px, py, e = s.tela(s.pavio, dd, c, Z, a)
        px, py = onde(mapa, s.pavio, (px, py))     # colada no pavio pintado
        fr = desenha_chama(fr, s.chama_spr, px, py, 0.72 * e, t, 7)
        fx, fy = px, py - (s.pavio[1] - s.chama[1]) * e
        fr = brilho(fr, fx, fy, 60 * e, (70, 160, 255), 0.30 * cb)
        fr = s.poeira.desenha(fr, t, lambda x, y: s.tela((x, y), 0.3, c, Z, a), luz=lt, cor=(120, 190, 255), forca=0.55)
        return fr


def desenha_chama(fr, spr, px, py, esc, t, seed):
    """chama viva: o sprite estica, encolhe e balança; px,py = base do pavio na tela."""
    h, w = spr.shape[:2]
    n1 = ruido1(t * 3.1, seed); n2 = ruido1(t * 7.3, seed + 3); sw = ruido1(t * 1.9, seed + 9)
    sy = esc * (1 + 0.09 * n1 + 0.04 * n2); sx = esc * (1 - 0.05 * n1)
    # a base do pavio do sprite (80, 248) fica plantada em (px, py); o balanço inclina a partir dela
    M = np.float32([[sx, -0.10 * sw * sy, 0], [0, sy, 0]])
    M[0, 2] = px - (80 * sx - 0.10 * sw * sy * 248); M[1, 2] = py - 248 * sy
    out = cv2.warpAffine(spr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    al = out[:, :, 3:4].astype(np.float32) / 255
    cor = out[:, :, :3].astype(np.float32) * (1.05 + 0.05 * n2)
    return fr * (1 - al) + cor * al


class Chao:
    chama = (384, 186); pavio = (386, 232)
    def __init__(s, conto=CONTO1):
        s.tex = ler(f"{HD}/E03.png", f"{P}/E03_chao.jpg")
        s.lw = mapa_luz(s.tex); s.lw8 = (s.lw * 255).astype(np.uint8)
        s.livro = Livro()
        k = cv2.imread(f"{K}/{conto[0]}.png"); s.k = k
        s.sp = s.livro.impresso(k, 0, conto[1])
        s.kc = s.livro.k_alinhada(k)
        s.chama_spr = cv2.imread(f"{PR}/chama.png", cv2.IMREAD_UNCHANGED)
        s.poeira = Poeira(60, (150, 60, 900, 600), 33, (1.0, 2.2))
        s.c0, s.Z0 = (560, 420), 2.2
        s.cf, s.Zf = s.livro.cam_cheia()
    def cam(s, t):
        u = ease2(seg(t, 0, 5.0))
        c = (lerp(s.c0[0], 1000, u), lerp(s.c0[1], 580, u)); Z = lerp(s.Z0, 1.12, u)
        v = ease2(seg(t, 5.0, 10.6))
        c = (lerp(c[0], 1185, v), lerp(c[1], 600, v)); Z = lerp(Z, 1.42, v)
        w = ease2(seg(t, 11.6, 16.6))
        c = (lerp(c[0], s.cf[0], w), lerp(c[1], s.cf[1], w)); Z = lerp(Z, s.Zf, w)
        return c, Z, w
    def quadro(s, t):
        c, Z, w = s.cam(t)
        if t >= 17.0:   # já é a ilustração limpa, câmera respirando
            u = seg(t, 17.0, 40); Zk = 1.0 + 0.05 * u
            return placa(s.kc, (960, 540), Zk).astype(np.float32), 1.0
        cam = Camera3D(c, Z)
        cb = chama_brilho(t + 20, 7)
        fr = placa(s.tex, c, Z).astype(np.float32)
        lt = placa(s.lw8, c, Z).astype(np.float32) / 255
        fr *= (1 + (cb - 1) * 1.8 * lt)[:, :, None]
        th = math.pi * ease2(seg(t, 5.6, 9.0)) if t < 9.0 else None
        aberto = t >= 9.0
        mist = ease(seg(t, 13.6, 16.6))
        ilum = lerp(cb, 1.0, mist)
        s.livro.desenha(fr, cam, 0.32 + 0.9 * lt, 0.32 + 0.9 * s.lw, s.sp if aberto else None, s.sp,
                        capa_th=th, capa_verso=s.sp, mistura_luz=mist, ilum=ilum)
        px, py = (s.pavio[0] - c[0]) * Z + W / 2, (s.pavio[1] - c[1]) * Z + H / 2
        fr = desenha_chama(fr, s.chama_spr, px, py, 0.5 * Z, t + 20, 7)
        fx, fy = (s.chama[0] - c[0]) * Z + W / 2, (s.chama[1] - c[1]) * Z + H / 2
        fr = brilho(fr, fx, fy, 70 * Z, (70, 160, 255), 0.26 * cb)
        if mist < 1:
            fr = s.poeira.desenha(fr, t, lambda x, y: ((x - c[0]) * Z + W / 2, (y - c[1]) * Z + H / 2, Z), luz=lt,
                                  cor=(110, 185, 255), forca=0.5 * (1 - mist))
        # troca para a ilustração limpa no fim do zoom
        x = ease(seg(t, 16.0, 17.0))
        if x > 0: fr = fr * (1 - x) + s.kc.astype(np.float32) * x
        return fr, 1 - mist


def render(saida, t0=0.0, t1=None, quadros=None):
    pai, inte, chao = Paisagem(), Interior(), Chao()
    T_I, T_C = 10.0, 19.4           # início do interior e do chão
    DUR = T_C + 22.0
    # alinha a chama do interior com a do chão no corte
    c3, Z3, _ = chao.cam(0)
    s3 = ((chao.chama[0] - c3[0]) * Z3 + W / 2, (chao.chama[1] - c3[1]) * Z3 + H / 2)
    Zf = 1.7 * 1.6
    inte.fim_c = (inte.chama[0], inte.chama[1] + 25)   # a câmera entra direto na chama (a luz cobre o corte)

    # 06/12 (usuário: "a chama e a vela se duplicam"): as duas passagens agora não mostram duas velas.
    # 1) porta -> sala: dissolve CASADO — a vela e o livro de fora e de dentro são levados um sobre o outro
    #    (semelhança por 2 pontos: pavio e livro), as duas imagens deformando-se ao mesmo tempo, sem fantasma.
    # 2) sala -> chão: a câmera entra na chama; o brilho dela cobre a tela, e o chão nasce de dentro da luz.
    pA = [(947, 666), (947, 719)]           # E01 (1920): pavio, tampo da mesinha
    pB = [(953, 603), (956, 770)]           # E02

    def proj(cena, p, t, dd):
        c, Z, a = cena.cam(t); x, y, _ = cena.tela(p, dd, c, Z, a); return np.array([x, y])

    def semelhanca(a1, a2, b1, b2):
        va, vb = a2 - a1, b2 - b1
        k = np.linalg.norm(vb) / np.linalg.norm(va); ang = math.atan2(vb[1], vb[0]) - math.atan2(va[1], va[0])
        R = k * np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
        return np.hstack([R, (b1 - R @ a1)[:, None]])

    def parcial(Mx, x):                      # caminho de I até Mx (escala em log, translação linear)
        k = math.hypot(Mx[0, 0], Mx[1, 0]); ang = math.atan2(Mx[1, 0], Mx[0, 0])
        kx = k ** x; ax = ang * x
        R = kx * np.array([[math.cos(ax), -math.sin(ax)], [math.sin(ax), math.cos(ax)]])
        # mantém fixo o centro da tela no caminho; a translação cresce até a de Mx
        cen = np.array([W / 2, H / 2]); alvo = Mx[:, :2] @ cen + Mx[:, 2]
        return np.hstack([R, ((cen + (alvo - cen) * x) - R @ cen)[:, None]])

    def borrao_zoom(fr, cx, cy, forca):
        """borrão radial de movimento (a câmera avançando rápido), centrado na vela"""
        if forca <= 0.01: return fr
        acc = np.zeros_like(fr); n = 9
        for k in range(n):
            e = 1 + forca * 0.12 * k / (n - 1)
            M = np.float32([[e, 0, cx * (1 - e)], [0, e, cy * (1 - e)]])
            acc += cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return acc / n

    # corte no movimento: no instante T_I a vela de dentro nasce no mesmo lugar e tamanho da de fora
    _m = {}
    def casamento():
        if "M" not in _m:
            a1, a2 = proj(pai, pA[0], T_I, 0.45), proj(pai, pA[1], T_I, 0.45)
            b1, b2 = proj(inte, pB[0], 0.6, 0.59), proj(inte, pB[1], 0.6, 0.59)
            _m["M"] = cv2.invertAffineTransform(semelhanca(a1, a2, b1, b2)); _m["c"] = a1
        return _m["M"], _m["c"]

    def entrada(t):
        Mba, (cx, cy) = casamento()
        if t < T_I:
            fr = pai.quadro(t); f = ease(seg(t, T_I - 0.45, T_I))
            return borrao_zoom(fr, cx, cy, 1.6 * f)
        tb = t - T_I + 0.6; x = ease2(seg(t, T_I, T_I + 1.1))
        fb = inte.quadro(tb)
        fb = cv2.warpAffine(fb, parcial(Mba, 1 - x), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = borrao_zoom(fb, cx, cy, 1.6 * (1 - ease(seg(t, T_I, T_I + 0.45))))
        if t < T_I + 0.12:                                  # 4 quadros de cruzamento, escondidos no borrão
            fa = borrao_zoom(pai.quadro(t), cx, cy, 1.6); y = seg(t, T_I, T_I + 0.12)
            fr = fa * (1 - y) + fr * y
        return fr

    def luz_da_chama(fr, cx, cy, g):
        if g <= 0: return fr
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((xx - cx) ** 2 + (yy - cy) ** 2)
        sig = 60 + 1500 * g ** 1.6
        m = np.exp(-r2 / (2 * sig ** 2)) * min(1.0, 1.15 * g)
        cor = np.array([150, 215, 255], np.float32) * (0.9 + 0.1 * g)
        return fr * (1 - m[:, :, None]) + cor * m[:, :, None]

    def quadro(t):
        quente = 0.0
        if t < T_I - 0.45:
            fr = pai.quadro(t)
            fr *= ease(seg(t, 0, 2.2))           # abre do preto
            b = ease(seg(t, 9.0, T_I + 0.6)) ** 1.5
            fr = fr * (1 + b * np.array([0.05, 0.18, 0.32], np.float32)); quente = 0.2
        elif t < T_I + 1.2:
            fr = entrada(t)
            b = ease(seg(t, 9.0, T_I)) ** 1.5 * (1 - ease(seg(t, T_I, T_I + 1.2)))
            fr = fr * (1 + b * np.array([0.05, 0.18, 0.32], np.float32)); quente = 0.25
        elif t < T_C:
            tl = t - T_I + 0.6
            fr = inte.quadro(tl)
            g = ease(seg(t, T_C - 1.1, T_C))
            c, Z, a = inte.cam(tl); fx, fy, _ = inte.tela(inte.chama, 0.59, c, Z, a)
            fr = luz_da_chama(fr, fx, fy, g); quente = 0.35
        else:
            fr, q = chao.quadro(t - T_C); quente = 0.35 * q
            g = 1 - ease(seg(t, T_C, T_C + 1.4))
            fr = luz_da_chama(fr, s3[0], s3[1], g)
        return pos(fr, t, quente=quente)

    if quadros:
        return [quadro(t) for t in quadros]
    out = Saida(saida)
    t1 = DUR if t1 is None else t1
    for i in range(int(t0 * FPS), int(t1 * FPS)):
        out.put(quadro(i / FPS))
        if i % 60 == 0: print(f"{i / FPS:.1f}s", flush=True)
    out.fim()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--quadros":
        ts = [float(x) for x in a[1].split(",")]
        fs = render(None, quadros=ts)
        sm = [cv2.resize(f, (640, 360)) for f in fs]
        while len(sm) % 3: sm.append(np.zeros_like(sm[0]))
        cv2.imwrite(a[2], np.vstack([np.hstack(sm[i:i + 3]) for i in range(0, len(sm), 3)]))
    else:
        render(a[0], float(a[1]) if len(a) > 1 else 0.0, float(a[2]) if len(a) > 2 else None)
