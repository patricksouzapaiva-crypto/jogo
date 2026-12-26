"""O livro 百物語 sobre o tatame: capa abrindo, ilustração impressa na folha, página virando, zoom até a imagem."""
import cv2, os, numpy as np, math
from motor import *

P = f"{B}/pecas"; PR = f"{B}/prep"; HD = f"{B}/hd"; K = os.environ.get("CONTOS_K", f"{B}/k")   # episódio 3+: CONTOS_K=/tmp/claude-0/contos3/k
def _rom(n):
    r = ""
    for v, c in ((100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v: r += c; n -= v
    return r
ROM = [_rom(i) for i in range(1, 101)]   # as cem histórias (o #5 já passa da XX)
EP = int(os.environ.get("CONTOS_EP", 2))
KAN = ["一", "二", "三", "四", "五"]

# geometria da textura E05 (em unidades de 2048 px)
GX_T, Y0_T, Y1_T, XL_T, XR_T = 1010, 17, 1108, 85, 1976
PB = (166, 90, 1872, 1040)          # área de impressão (dentro dos fios)
CY_T = (Y0_T + Y1_T) / 2


def _hd(nome_hd, nome_base, alvo_w=None):
    a = ler(f"{HD}/{nome_hd}", nome_base)
    return a


class Livro:
    def __init__(s, gx=1180.0, cy=600.0, k=0.52):
        s.gx, s.cy, s.k = gx, cy, k
        e5 = _hd("E05.png", f"{P}/E05_aberto.jpg")
        al = cv2.imread(f"{PR}/aberto.png", cv2.IMREAD_UNCHANGED)[:, :, 3]
        al = cv2.resize(al, (e5.shape[1], e5.shape[0]), interpolation=cv2.INTER_LINEAR)
        s.f = e5.shape[1] / 2048.0
        s.papel = np.dstack([e5[:, :, :3], al])
        capa = _hd("capa.png", f"{PR}/capa.png" if EP == 2 else f"{PR}/capa_ep{EP}.png")
        s.capa = np.dstack([capa[:, :, :3], np.full(capa.shape[:2], 255, np.uint8)])
        s.T = 9.0                      # espessura (mundo)
        s.cache = {}

    # mundo
    def wx(s, tx): return s.gx + (tx - GX_T) * s.k
    def wy(s, ty): return s.cy + (ty - CY_T) * s.k
    def area_impressa(s):
        return s.wx(PB[0]), s.wy(PB[1]), s.wx(PB[2]), s.wy(PB[3])
    def cam_cheia(s):
        x0, y0, x1, y1 = s.area_impressa()
        return ((x0 + x1) / 2, (y0 + y1) / 2), max(W / (x1 - x0), H / (y1 - y0)) * 1.004

    # texturas impressas
    def impresso(s, kimg, n=None, titulo=None):
        chave = (id(kimg), n, titulo)
        if chave in s.cache: return s.cache[chave]
        f = s.f; t = s.papel.copy()
        x0, y0, x1, y1 = [int(v * f) for v in PB]
        kk = cv2.resize(kimg[:, :, :3], (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        pap = t[y0:y1, x0:x1, :3].astype(np.float32)
        ref = np.median(pap.reshape(-1, 3), 0)
        mod = np.clip(pap / ref, 0.5, 1.12)
        # dobra central um pouco mais funda + tinta absorvida
        out = kk * (0.82 + 0.18 * mod) * np.clip(mod, 0.55, 1.0) ** 0.9
        bordas = np.ones((y1 - y0, x1 - x0), np.float32)
        cv2.rectangle(bordas, (0, 0), (x1 - x0 - 1, y1 - y0 - 1), 0, 2)
        bordas = cv2.GaussianBlur(bordas, (0, 0), 1.2)[:, :, None]
        t[y0:y1, x0:x1, :3] = np.clip(pap * (1 - bordas) + out * bordas, 0, 255).astype(np.uint8)
        if titulo:
            s._cartela(t, n, titulo)
        s.cache[chave] = t
        return t

    def _cartela(s, t, n, titulo):
        f = s.f
        cw = int(380 * f); ch = int(118 * f)
        x1 = int((PB[2] - 46) * f); y0 = int((PB[1] + 46) * f); x0 = x1 - cw
        reg = t[y0:y0 + ch, x0:x1, :3].astype(np.float32)
        papel = np.array([178, 205, 222], np.float32)
        # papel da cartela com fibra do washi por baixo
        fibra = cv2.cvtColor(reg.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        fibra = (fibra - fibra.mean()) * 0.25
        reg = np.clip(papel + fibra[:, :, None] * 0.6, 0, 255)
        sumi = (40, 32, 30)
        cv2.rectangle(reg, (int(6 * f), int(6 * f)), (cw - int(6 * f), ch - int(6 * f)), sumi, max(1, int(1.6 * f)), cv2.LINE_AA)
        cv2.rectangle(reg, (int(11 * f), int(11 * f)), (cw - int(11 * f), ch - int(11 * f)), sumi, max(1, int(0.8 * f)), cv2.LINE_AA)
        tam = int(38 * f)
        while ImageFont.truetype(MIN_B, tam).getlength(titulo) > cw * 0.86: tam -= 1
        num = ROM[5 * (EP - 1) + n]
        tx = texto_img([(f"CONTOS DO ABRIGO  ·  {num}", MIN_R, int(16 * f), (52, 42, 40, 255), int(20 * f)),
                        (titulo, MIN_B, tam, (30, 24, 26, 255), int(50 * f + (38 * f - tam) * 0.4))], cw, ch)
        a = tx[:, :, 3:4].astype(np.float32) / 255
        reg = reg * (1 - a) + tx[:, :, :3].astype(np.float32) * a
        t[y0:y0 + ch, x0:x1, :3] = reg.astype(np.uint8)

    def k_alinhada(s, kimg):
        """a ilustração limpa exatamente onde ela está impressa no quadro do zoom final"""
        c, Z = s.cam_cheia(); cam = Camera3D(c, Z); z = s.T * 0.6
        x0, y0, x1, y1 = s.area_impressa()
        dst = np.float32([cam.proj(x0, y0, z), cam.proj(x1, y0, z), cam.proj(x1, y1, z), cam.proj(x0, y1, z)])
        h, w = kimg.shape[:2]
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), dst)
        return cv2.warpPerspective(kimg[:, :, :3], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def metades(s, tex):
        f = s.f
        dire = (tex, GX_T * f, Y0_T * f, XR_T * f, Y1_T * f)
        esq = (tex, XL_T * f, Y0_T * f, GX_T * f, Y1_T * f)
        return esq, dire

    # desenho
    def desenha(s, canvas, cam, luz_tela, luz_w, esq_tex, dir_tex, capa_th=None, capa_verso=None,
                virar=None, mistura_luz=0.0, ilum=1.0, sombra_dir=(0.42, 0.34)):
        """esq_tex/dir_tex: textura (BGRA) para as metades paradas (None = não desenha a esquerda).
        capa_th: ângulo da capa (None = sem capa). virar: (p, tex_frente, tex_verso)."""
        k, gx = s.k, s.gx
        ya, yb = s.wy(Y0_T), s.wy(Y1_T); xr = s.wx(XR_T); xl = s.wx(XL_T)
        # sombra de contato no chão
        sm = np.zeros((H // 4, W // 4), np.float32)
        x_esq = xl if esq_tex is not None else gx
        pts = [cam.proj(x_esq + 10, ya + 8, 0), cam.proj(xr + 12, ya + 8, 0), cam.proj(xr + 12, yb + 12, 0), cam.proj(x_esq + 10, yb + 12, 0)]
        cv2.fillConvexPoly(sm, np.int32(np.array(pts) / 4 * 16), 1.0, cv2.LINE_AA, 4)
        sm = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR)
        canvas *= (1 - 0.55 * sm)[:, :, None]
        # camada do livro parado
        lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
        borda = np.full((8, 8, 4), (120, 150, 172, 255), np.uint8)   # lombada das folhas
        z = s.T * 0.6
        for tex_m, x0, x1 in [(esq_tex, xl, gx), (dir_tex, gx, xr)]:
            if tex_m is None: continue
            quad_para(lay, al, borda, [(0, 0), (8, 0), (8, 8), (0, 8)],
                      [cam.proj(x0, ya, 0), cam.proj(x1, ya, 0), cam.proj(x1, yb, 0), cam.proj(x0, yb, 0)], sombra=0.8)
        esq, dire = s.metades(dir_tex if dir_tex is not None else esq_tex)
        if esq_tex is not None:
            e, _ = s.metades(esq_tex); t_, a0, b0, a1, b1 = e
            quad_para(lay, al, t_, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)],
                      [cam.proj(xl, ya, z), cam.proj(gx, ya, z), cam.proj(gx, yb, z), cam.proj(xl, yb, z)])
        _, d = s.metades(dir_tex); t_, a0, b0, a1, b1 = d
        quad_para(lay, al, t_, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)],
                  [cam.proj(gx, ya, z), cam.proj(xr, ya, z), cam.proj(xr, yb, z), cam.proj(gx, yb, z)])
        L = (luz_tela * (1 - mistura_luz) + mistura_luz) * ilum
        lay *= L[:, :, None]
        canvas[:] = canvas * (1 - al[:, :, None]) + lay * al[:, :, None]

        def luz_fn(x, y):
            xi = int(min(W - 1, max(0, x))); yi = int(min(H - 1, max(0, y)))
            return (luz_w[yi, xi] * (1 - mistura_luz) + mistura_luz) * ilum
        if virar is not None:
            p, tf, tv = virar
            ef, df = s.metades(tf); ev, dv = s.metades(tv)
            folha(canvas, cam, df, ev, gx, ya, yb, xr - gx, math.pi * p, 0.9, z + 0.5, luz_fn, n=40, sombra_luz=sombra_dir)
        if capa_th is not None:
            h_, w_ = s.capa.shape[:2]
            ev, _ = s.metades(capa_verso)
            folha(canvas, cam, (s.capa, 0, 0, w_, h_), ev, gx, ya - 3, yb + 3, xr - gx + 4, capa_th, 0.12, s.T,
                  luz_fn, n=24, sombra_luz=sombra_dir)


def mapa_luz(img, sig=60):
    """luz do mundo a partir da própria pintura (onde a vela ilumina o tatame)."""
    g = cv2.cvtColor(cv2.resize(img[:, :, :3], (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), sig / 4)
    g = (g - np.percentile(g, 2)) / (np.percentile(g, 99.5) - np.percentile(g, 2))
    return cv2.resize(np.clip(g, 0, 1), (W, H), interpolation=cv2.INTER_CUBIC)
