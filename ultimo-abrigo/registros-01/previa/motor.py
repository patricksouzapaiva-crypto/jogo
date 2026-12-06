"""Motor da prévia dos Registros do Abrigo (v2, com o pacote de identidade do episódio): o clipe ocupa o quadro
inteiro com tratamento de tubo (varredura 8%, bordas curvas, vinheta); a mesa é P1/P1b/P9/P10 com o clipe encaixado
na máscara do vidro; a entrada no monitor é um zoom na moldura P3; as fichas são as 01-A..F reais sobre o mata-borrão
P2 (lamparinas nascem em seis quadros, depois ARQUIVADO); carimbos P5; OSD em VT323; vermelho #E0261B.
Marcação feita à mão: UM círculo, ou um retângulo, por vez. Medidas de clipe em % do quadro original."""
import math, os, subprocess, wave
from collections import OrderedDict
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1920, 1080, 30, 48000
TMP = Path(os.environ.get("ABRIGO_TMP", "/tmp/claude-0/abrigo/previa"))
VID = Path(os.environ.get("ABRIGO_VID", "/tmp/claude-0/abrigo/videos"))
ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade"))
FD = Path(os.environ.get("ABRIGO_FONTES", "/tmp/claude-0/abrigo/fontes"))
NARR = TMP / "narracao"
F_MONO = str(FD / "VT323-Regular.ttf")             # OSD (identidade)
F_MAQ = str(FD / "SpecialElite-Regular.ttf")       # máquina de escrever das fichas
F_AVISO = str(FD / "CourierPrime-Regular.ttf")     # aviso final
VERM = (27, 38, 224)  # #E0261B em BGR
_fontes = {}


def fonte(p, s):
    k = (p, s)
    if k not in _fontes: _fontes[k] = ImageFont.truetype(p, s)
    return _fontes[k]


def suave(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def texto(img, s, xy, tam, cor=(235, 235, 235), f=F_MONO, sombra=True, ancora="la", alfa=1.0):
    """escreve com PIL numa região recortada (rápido o bastante para OSD)"""
    if alfa <= 0.01 or not s: return img
    ft = fonte(f, tam); x0, y0, x1, y1 = ft.getbbox(s, anchor=ancora)
    x, y = xy; bx0, by0 = int(x + x0 - 6), int(y + y0 - 6); bx1, by1 = int(x + x1 + 6), int(y + y1 + 6)
    bx0, by0 = max(0, bx0), max(0, by0); bx1, by1 = min(img.shape[1], bx1), min(img.shape[0], by1)
    if bx1 <= bx0 or by1 <= by0: return img
    reg = Image.fromarray(img[by0:by1, bx0:bx1][..., ::-1].copy()); d = ImageDraw.Draw(reg)
    if sombra: d.text((x - bx0 + 3, y - by0 + 3), s, font=ft, fill=(0, 0, 0), anchor=ancora)
    d.text((x - bx0, y - by0), s, font=ft, fill=tuple(int(c) for c in cor[::-1]), anchor=ancora)
    novo = np.asarray(reg)[..., ::-1]
    img[by0:by1, bx0:bx1] = novo if alfa >= 0.99 else (img[by0:by1, bx0:bx1] * (1 - alfa) + novo * alfa).astype(np.uint8)
    return img


# ---------------------------------------------------------------- fontes de vídeo
class Fonte:
    def __init__(self, nome, recorte=None):
        self.path = str(VID / nome); self.cap = cv2.VideoCapture(self.path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)); self.h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.cache = OrderedDict(); self.pos = -1
        # recorte = área útil em % (x0,y0,x1,y1): tira tarja de TV / faixa preta do arquivo
        r = recorte or (0, 0, 100, 100)
        self.base = (r[0] * self.w / 100, r[1] * self.h / 100, (r[2] - r[0]) * self.w / 100, (r[3] - r[1]) * self.h / 100)

    def quadro(self, t):
        i = max(0, min(self.n - 1, int(round(t * self.fps))))
        if i in self.cache: self.cache.move_to_end(i); return self.cache[i]
        if not (self.pos < i <= self.pos + 40): self.cap.set(cv2.CAP_PROP_POS_FRAMES, i); self.pos = i - 1
        fr = None
        while self.pos < i:
            ok, q = self.cap.read()
            if not ok: break
            self.pos += 1; fr = q; self.cache[self.pos] = q
            while len(self.cache) > 120: self.cache.popitem(last=False)
        return self.cache.get(i, fr if fr is not None else np.zeros((self.h, self.w, 3), np.uint8))


FONTES = {}


def F(nome, recorte=None):
    if nome not in FONTES: FONTES[nome] = Fonte(nome, recorte)
    return FONTES[nome]


# ---------------------------------------------------------------- realce ("imagem clareada")
def realce(fr, forte=True):
    lab = cv2.cvtColor(fr, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=3.0 if forte else 2.0, tileGridSize=(8, 8)).apply(lab[..., 0])
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255
    return (np.clip(out ** (0.7 if forte else 0.85), 0, 1) * 255).astype(np.uint8)


# ---------------------------------------------------------------- o tubo: o clipe no quadro inteiro
SX0, SY0, SX1, SY1 = 0, 0, W, H
SW, SH = W, H


def _tubo():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
    r2 = u * u + v * v; k = 0.035                                   # bordas levemente curvas
    mx = (u * (1 + k * r2)) * (W / 2) + W / 2; my = (v * (1 + k * r2)) * (H / 2) + H / 2
    d = r2 / 2
    vin = np.clip(1.0 - 0.30 * d ** 1.5, 0.3, 1)
    linhas = np.where((yy.astype(int) % 3) == 0, 0.92, 1.0)          # varredura discreta (8%)
    fora = ((mx < 0) | (mx > W - 1) | (my < 0) | (my > H - 1)).astype(np.float32)
    canto = cv2.GaussianBlur(1 - fora, (0, 0), 3)
    return mx, my, (vin * linhas * canto).astype(np.float32)


MAPX, MAPY, TUBO_V = _tubo()


def monitor(tela_img, ruido=0.018, seed=0):
    """tela_img: HxW BGR → o mesmo quadro com cara de tubo"""
    t = cv2.remap(tela_img, MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    t *= TUBO_V[..., None] / 255
    if ruido:
        rng = np.random.default_rng(seed)
        t += rng.normal(0, ruido, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return (np.clip(t, 0, 1) * 255).astype(np.uint8)


# ---------------------------------------------------------------- cenas do pacote (P1, P1b, P9, P10, P2, P3)
_CENAS = {}
ARQ_CENA = {"P1": "P1_Mesa_Mestra_CRT_Desligado.jpg", "P1b": "P1b_Mesa_Mestra_CRT_Ligado.jpg",
            "P9": "P9_Fechamento_Seis_Fichas.jpg", "P10": "P10_Luminaria_Apagada.jpg",
            "P2": "P2_Mata_Borrao_Vista_de_Cima.jpg"}
MASCARA = {"P1": "P1b", "P1b": "P1b", "P9": "P9", "P10": "P10"}


def cena_base(nome):
    if nome not in _CENAS:
        img = cv2.resize(cv2.imread(str(ID / ARQ_CENA[nome])), (W, H), interpolation=cv2.INTER_AREA)
        m = bb = None
        if nome in MASCARA:
            mk = cv2.imread(str(ID / "mask" / f"{MASCARA[nome]}.png"), 0)
            mk = cv2.resize(mk, (W, H), interpolation=cv2.INTER_AREA)
            bb = cv2.boundingRect((mk > 127).astype(np.uint8))
            m = cv2.GaussianBlur(mk.astype(np.float32) / 255, (0, 0), 1.2)
        _CENAS[nome] = (img, m, bb)
    return _CENAS[nome]


def _encaixe(conteudo, bw, bh):
    """o quadro 16:9 dentro do vidro 4:3, com faixas pretas, como um vídeo largo num tubo"""
    e = min(bw / W, bh / H); cw, ch = max(2, int(W * e)), max(2, int(H * e))
    out = np.full((bh, bw, 3), 8, np.uint8)
    out[(bh - ch) // 2:(bh - ch) // 2 + ch, (bw - cw) // 2:(bw - cw) // 2 + cw] = cv2.resize(conteudo, (cw, ch), interpolation=cv2.INTER_AREA)
    return out


def cena(nome, conteudo=None, zoom=1.0, centro=None, brilho=1.0):
    """a cena com o clipe (HxW) aceso no vidro; zoom digital lento em volta de centro (px)"""
    img, m, bb = cena_base(nome)
    out = img.copy()
    if conteudo is not None and m is not None:
        x, y, bw, bh = bb
        tela = _encaixe(conteudo, bw, bh).astype(np.float32)
        tela = cv2.GaussianBlur(tela, (0, 0), 0.8)
        tela[::3] *= 0.9
        tela = tela * 0.93 + np.array([14, 12, 10], np.float32)               # vidro aceso nunca é preto
        mm = m[y:y + bh, x:x + bw, None]
        out[y:y + bh, x:x + bw] = np.clip(out[y:y + bh, x:x + bw] * (1 - mm) + tela * mm, 0, 255).astype(np.uint8)
    if brilho != 1.0: out = np.clip(out.astype(np.float32) * brilho, 0, 255).astype(np.uint8)
    if zoom != 1.0:
        cx, cy = centro or (W / 2, H / 2)
        M = np.float32([[zoom, 0, W / 2 - zoom * cx], [0, zoom, H / 2 - zoom * cy]])
        M[0, 2] = min(0, max(W - zoom * W, M[0, 2])); M[1, 2] = min(0, max(H - zoom * H, M[1, 2]))
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR)
    return out


def centro_tela(nome):
    _, _, (x, y, bw, bh) = cena_base(nome); return x + bw / 2, y + bh / 2


_P3 = {}


def p3_zoom(conteudo, k):
    """a moldura frontal P3 com o clipe no vidro; k=0 moldura inteira, k=1 o vidro enche o quadro"""
    if not _P3:
        _P3["img"] = cv2.imread(str(ID / "P3_Moldura_Frontal_do_CRT.jpg"))
        mk = cv2.imread(str(ID / "mask" / "P3.png"), 0); _P3["bb"] = bb = cv2.boundingRect((mk > 127).astype(np.uint8))
        x, y, bw, bh = bb; _P3["m"] = cv2.GaussianBlur(mk.astype(np.float32) / 255, (0, 0), 2)[y:y + bh, x:x + bw, None]
    img, (x, y, bw, bh), mm = _P3["img"], _P3["bb"], _P3["m"]
    s0, s1 = W / img.shape[1], W / bw; k = suave(k)
    s = s0 * (s1 / s0) ** k
    cx = img.shape[1] / 2 + (x + bw / 2 - img.shape[1] / 2) * k; cy = img.shape[0] / 2 + (y + bh / 2 - img.shape[0] / 2) * k
    # recorta só o que vai aparecer, para não compor a moldura 4K inteira
    hw, hh = W / 2 / s + 4, H / 2 / s + 4
    x0, y0 = int(max(0, cx - hw)), int(max(0, cy - hh)); x1, y1 = int(min(img.shape[1], cx + hw)), int(min(img.shape[0], cy + hh))
    reg = img[y0:y1, x0:x1].astype(np.float32)
    tela = _encaixe(conteudo, bw, bh).astype(np.float32); tela[::3] *= 0.92; tela = tela * 0.94 + 10
    ax0, ay0, ax1, ay1 = max(x, x0), max(y, y0), min(x + bw, x1), min(y + bh, y1)
    if ax1 > ax0 and ay1 > ay0:
        t = tela[ay0 - y:ay1 - y, ax0 - x:ax1 - x]; m = mm[ay0 - y:ay1 - y, ax0 - x:ax1 - x]
        r = reg[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]; reg[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] = r * (1 - m) + t * m
    M = np.float32([[s, 0, W / 2 - s * (cx - x0)], [0, s, H / 2 - s * (cy - y0)]])
    return np.clip(cv2.warpAffine(reg, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR), 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- clipe dentro da tela, com zoom e marcação
def area_clipe(f):
    bw, bh = f.base[2], f.base[3]
    e = min(SW / bw, SH / bh); cw, ch = int(bw * e), int(bh * e)
    return ((SW - cw) // 2, (SH - ch) // 2, cw, ch)


def janela(f, z, cx, cy):
    """viewport (x,y,w,h) em px do arquivo, zoom z centrado no alvo e empurrado para dentro da área útil"""
    bx, by, bw, bh = f.base; vw, vh = bw / z, bh / z
    x = min(max(cx - vw / 2, bx), bx + bw - vw); y = min(max(cy - vh / 2, by), by + bh - vh)
    return x, y, vw, vh


def para_tela(f, jan, px, py):
    ax, ay, aw, ah = area_clipe(f); x, y, vw, vh = jan
    return ax + (px - x) / vw * aw, ay + (py - y) / vh * ah


def caixa_px(f, c):
    x, y, w, h = c; return x * f.w / 100, y * f.h / 100, w * f.w / 100, h * f.h / 100


def circulo(img, cx, cy, rx, ry, prog, seed=1, alfa=1.0, esp=11):
    """traço à mão, levemente tremido, que se fecha passando um pouco do começo"""
    if prog <= 0 or alfa <= 0: return
    rng = np.random.default_rng(seed); f1, f2 = rng.uniform(0, 6.28, 2)
    th0 = -2.1 + rng.uniform(-0.3, 0.3); n = max(3, int(160 * prog))
    th = th0 + np.linspace(0, 2 * math.pi * 1.1 * prog, n)
    k = (th - th0) / (2 * math.pi * 1.1)
    r = 1 + 0.035 * np.sin(3 * th + f1) + 0.015 * np.sin(7 * th + f2) + 0.05 * k
    pts = np.stack([cx + rx * r * np.cos(th), cy + ry * r * np.sin(th)], 1)
    _traco(img, pts, alfa, esp)


def retangulo(img, x, y, w, h, prog, seed=2, alfa=1.0, esp=10):
    rng = np.random.default_rng(seed); j = lambda: rng.uniform(-0.012, 0.012) * max(w, h)
    cs = [(x + j(), y + j()), (x + w + j(), y + j()), (x + w + j(), y + h + j()), (x + j(), y + h + j()), (x + j() + w * 0.08, y + j())]
    seg = []
    for a, b in zip(cs[:-1], cs[1:]):
        for s in np.linspace(0, 1, 30): seg.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s))
    pts = np.array(seg[:max(2, int(len(seg) * prog))]); _traco(img, pts, alfa, esp)


def _traco(img, pts, alfa, esp):
    cam = img.copy() if alfa < 0.99 else img
    p = np.round(pts * 4).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(cam, [p], False, (10, 8, 60), esp + 4, cv2.LINE_AA, shift=2)
    cv2.polylines(cam, [p], False, VERM, esp, cv2.LINE_AA, shift=2)
    if alfa < 0.99: img[:] = cv2.addWeighted(cam, alfa, img, 1 - alfa, 0)


def linha_trajeto(img, pts, prog, esp=7):
    if prog <= 0 or len(pts) < 2: return
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; alvo = d[-1] * prog
    k = np.searchsorted(d, alvo); sel = list(pts[:k])
    if 0 < k < len(pts):
        s = (alvo - d[k - 1]) / max(1e-6, d[k] - d[k - 1]); sel.append(pts[k - 1] + (pts[k] - pts[k - 1]) * s)
    if len(sel) >= 2: _traco(img, np.array(sel, np.float32), 0.95, esp)


def interp_chaves(chaves, t):
    """chaves [(t, x, y, w, h)] em % → caixa interpolada em linha reta"""
    if t <= chaves[0][0]: return chaves[0][1:]
    for a, b in zip(chaves[:-1], chaves[1:]):
        if a[0] <= t <= b[0]:
            s = (t - a[0]) / max(1e-6, b[0] - a[0]); return tuple(a[i] + (b[i] - a[i]) * s for i in range(1, 5))
    return chaves[-1][1:]


def tela_clipe(f, t, z=1.0, alvo=None, clarear=0.0, alvo_clarear=None, tremor=0.0):
    """renderiza o quadro t do arquivo dentro da tela (SHxSW) com zoom z no centro do alvo (caixa %)"""
    fr = f.quadro(t)
    if alvo is None: cx, cy = f.base[0] + f.base[2] / 2, f.base[1] + f.base[3] / 2
    else:
        x, y, w, h = caixa_px(f, alvo); cx, cy = x + w / 2, y + h / 2
    jan = janela(f, z, cx, cy)
    if clarear > 0:
        en = realce(fr, True)
        if alvo_clarear is not None:
            x, y, w, h = caixa_px(f, alvo_clarear); m = np.zeros(fr.shape[:2], np.float32)
            cv2.ellipse(m, (int(x + w / 2), int(y + h / 2)), (int(w * 1.3 + f.w * 0.04), int(h * 1.3 + f.h * 0.04)), 0, 0, 360, 1, -1)
            m = cv2.GaussianBlur(m, (0, 0), max(3, f.w * 0.03))[..., None] * clarear
        else: m = clarear
        fr = (fr * (1 - m) + en * m).astype(np.uint8)
    ax, ay, aw, ah = area_clipe(f); x, y, vw, vh = jan
    M = np.float32([[aw / vw, 0, -x * aw / vw], [0, ah / vh, -y * ah / vh]])
    img = cv2.warpAffine(fr, M, (aw, ah), flags=cv2.INTER_CUBIC if z < 2.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    tela = np.zeros((SH, SW, 3), np.uint8)
    if aw < SW * 0.97:   # clipe vertical ou 4:3: laterais com o próprio clipe borrado e escuro
        fundo = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (64, 36)), (0, 0), 3), (SW, SH)) // 3
        tela[:] = fundo
    tela[ay:ay + ah, ax:ax + aw] = img
    return tela, jan


def osd(tela, reg, credito, modo, tc, t_beat, clareada=False, extra=None):
    """letreiros do aparelho em VT323: registro, modo (▶ 1x / ▶ 0,25x / ❚❚ / ◀◀ / ▶▶), contador, crédito"""
    texto(tela, f"REG {reg}", (80, 60), 58)
    pisca = modo == "pausa" and (t_beat * 2) % 1 < 0.5
    rot = {"normal": "PLAY ▶", "lento": "0,25x ▶", "pausa": "PAUSA ▌▌", "volta": "◀◀ REW", "avanca": "FF ▶▶", "ao vivo": ""}[modo]
    texto(tela, rot, (SW - 80, 60), 58, ancora="ra", cor=VERM if modo == "pausa" else (235, 235, 235))
    if not pisca:
        m, s = divmod(max(0.0, tc), 60); texto(tela, f"{int(m):02d}:{s:05.2f}".replace(".", ","), (SW - 80, 118), 46, ancora="ra")
    texto(tela, credito, (80, 118), 36, ancora="la", cor=(215, 215, 215))
    if clareada: texto(tela, "IMAGEM CLAREADA", (80, 162), 40, ancora="la", cor=(120, 210, 255))
    if extra: texto(tela, extra, (SW // 2, SH - 60), 50, ancora="md", cor=(255, 255, 255))
    return tela


def faixas_rebobina(tela, seed):
    rng = np.random.default_rng(seed)
    for _ in range(3):
        y = int(rng.uniform(0, SH - 40)); h = int(rng.uniform(8, 30))
        tela[y:y + h] = np.roll(tela[y:y + h], int(rng.uniform(-80, 80)), axis=1)
        tela[y:y + h] = cv2.add(tela[y:y + h], np.full_like(tela[y:y + h], 40))
    return tela


# ---------------------------------------------------------------- fichas reais sobre o mata-borrão P2
CW, CH = 1600, 1000                                  # fichas do pacote (3200x2000) pela metade
LAMPS = [(x // 2, 1539 // 2, 172 // 2, 242 // 2) for x in (1577, 1889, 2202, 2515, 2827)]
CARIMBO = (1782 // 2 - 10, 688 // 2 - 10, 1197 // 2 + 20, 369 // 2 + 20)
_FICHAS = {}


def _ler(p, alfa=False):
    i = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    i = cv2.resize(i, (CW, CH), interpolation=cv2.INTER_AREA)
    if not alfa and i.ndim == 3 and i.shape[2] == 4: i = i[..., :3]
    return i


def _mascara_cartao():
    g = cv2.cvtColor(_ler(ID / "P4_Ficha_em_Branco.png"), cv2.COLOR_BGR2GRAY)
    m = (g > 24).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return cv2.GaussianBlur((lab == k).astype(np.float32), (0, 0), 1.0)


def _linhas_texto(alfa):
    """grupos de linhas datilografadas (y0, y1, x0, x1) na camada de texto"""
    rows = np.where((alfa > 40).sum(1) > 0)[0]
    if not len(rows): return []
    g, s, p = [], rows[0], rows[0]
    for r in rows[1:]:
        if r > p + 4: g.append((s, p)); s = r
        p = r
    g.append((s, p)); out = []
    for y0, y1 in g:
        xs = np.where((alfa[y0:y1 + 1] > 40).sum(0) > 0)[0]; out.append((y0, y1 + 1, xs.min(), xs.max() + 1))
    return out


def camada(linhas):
    """camada de texto nova (para a ficha da Escala): lista de (y_topo_4k, texto, tamanho_4k)"""
    m = Image.new("L", (3200, 2000), 0); d = ImageDraw.Draw(m)
    for item in linhas:
        y, s_, tam = item[:3]; x = item[3] if len(item) > 3 else 226
        ft = fonte(F_MAQ, tam); d.text((x, y - ft.getbbox("D")[1]), s_, font=ft, fill=255)
    a = cv2.resize(np.asarray(m), (CW, CH), interpolation=cv2.INTER_AREA)
    out = np.zeros((CH, CW, 4), np.uint8); out[..., :3] = (18, 23, 26); out[..., 3] = a
    return out


def ficha_dados(letra):
    if letra in _FICHAS: return _FICHAS[letra]
    nov = ID / "novas"
    if letra in "CDF":
        ini, arq, txt = nov / f"01-{letra}_Inicio.png", nov / f"01-{letra}_Arquivado.png", nov / f"01-{letra}_Apenas_Texto.png"
    elif letra in "ABE":
        n = {"A": 4, "B": 5, "E": 5}[letra]
        ini, arq, txt = ID / f"01-{letra}_Inicio.jpg", ID / f"01-{letra}_Arquivado_{n}_Lamparinas.jpg", ID / f"01-{letra}_Apenas_Texto.png"
    base = _ler(ID / "P4_Ficha_em_Branco.png")
    base[CH * 740 // 1000:CH * 915 // 1000, 770:1520] = _ler(ID / "01-A_Inicio.jpg")[CH * 740 // 1000:CH * 915 // 1000, 770:1520]
    if letra == "?":                                     # a ficha da Escala, na abertura
        t = camada([(250, "ESCALA DO ABRIGO", 96, 429), (638, "De 1 a 5 lamparinas,", 75),
                    (708, "pelo quanto o registro perturba.", 75), (1620, "ESCALA DO ABRIGO", 60)])
        al = t[..., 3:4].astype(np.float32) / 255; inicio = (base * (1 - al) + t[..., :3] * al).astype(np.uint8)
        arquivado = inicio.copy(); src = _ler(ID / "01-B_Arquivado_5_Lamparinas.jpg")
        for x, y, w, h in LAMPS: arquivado[y - 12:y + h + 8, x - 14:x + w + 14] = src[y - 12:y + h + 8, x - 14:x + w + 14]
    else:
        t = _ler(txt, True); inicio, arquivado = _ler(ini), _ler(arq)
    _FICHAS[letra] = d = dict(base=base, txt=t, ini=inicio, arq=arquivado, linhas=_linhas_texto(t[..., 3]))
    return d


MASC_CARTAO = None


def cartao(letra, dig=1.0, lamp=None, t=0.0, carimbo=None):
    """a ficha (CHxCW): dig = fração datilografada; lamp = (n, t_ini, intervalo); carimbo = 0..1"""
    d = ficha_dados(letra)
    if dig >= 1: img = d["ini"].copy()
    else:
        img = d["base"].copy(); al = np.zeros((CH, CW), np.float32)
        tot = sum(x1 - x0 for _, _, x0, x1 in d["linhas"]); falta = dig * tot
        for y0, y1, x0, x1 in d["linhas"]:
            w = x1 - x0; v = int(min(w, max(0, falta))); falta -= w
            if v > 0: al[y0:y1, x0:x0 + v] = d["txt"][y0:y1, x0:x0 + v, 3] / 255.0
        img = (img * (1 - al[..., None]) + d["txt"][..., :3] * al[..., None]).astype(np.uint8)
    if lamp:
        n, t0, it = lamp[:3]
        for i in range(n):
            k = (t - (t0 + i * it)) / 0.2                        # a chama nasce em seis quadros
            if k <= 0: continue
            k = min(1.0, k) * (0.9 + 0.1 * math.sin(t * 21 + i * 1.7) * math.sin(t * 13 + i))
            x, y, w, h = LAMPS[i]; sl = (slice(y - 12, y + h + 8), slice(x - 14, x + w + 14))
            img[sl] = (img[sl] * (1 - k) + d["arq"][sl] * k).astype(np.uint8)
    if carimbo is not None and carimbo > 0:
        x, y, w, h = CARIMBO; sl = (slice(y, y + h), slice(x, x + w)); k = min(1.0, carimbo)
        img[sl] = (img[sl] * (1 - k) + d["arq"][sl] * k).astype(np.uint8)
    return img


def na_mesa(papel, t, ang=-1.2, esc=1.0, dx=0, dy=0, tremor=0.0, mascara=None):
    """põe a ficha (ou o retrato) no mata-borrão P2, com sombra e um empurrão lento de câmera"""
    global MASC_CARTAO
    if mascara is None:
        if MASC_CARTAO is None: MASC_CARTAO = _mascara_cartao()
        mascara = MASC_CARTAO
    out = cena_base("P2")[0].astype(np.float32)
    h, w = papel.shape[:2]; s = esc * (1.0 + 0.012 * t) * min(1460 / w, 940 / h)
    if tremor: dx += tremor * math.sin(t * 90); dy += tremor * math.cos(t * 77)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s); M[0, 2] += W / 2 - w / 2 + dx; M[1, 2] += H / 2 - h / 2 + dy
    m = cv2.warpAffine(mascara, M, (W, H))
    sm = cv2.GaussianBlur(np.roll(np.roll(m, 22, 0), 14, 1), (0, 0), 16); out *= (1 - 0.65 * sm[..., None])
    pw = cv2.warpAffine(papel, M, (W, H)).astype(np.float32)
    luz = np.float32(0.92)
    return np.clip(out * (1 - m[..., None]) + pw * luz * m[..., None], 0, 255).astype(np.uint8)


_RET = {}


def retrato():
    if not _RET:
        i = cv2.imread(str(ID / "P7_Retrato_Imaginado_Catarina_Howard.jpg")); i = cv2.resize(i, (750, 1000), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(i, cv2.COLOR_BGR2GRAY); m = (g > 22).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = cv2.morphologyEx((lab == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        _RET["img"], _RET["m"] = i, cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
    return _RET["img"], _RET["m"]


# ---------------------------------------------------------------- telas cheias: abertura, carimbos, aviso
_PNG = {}


def png(nome, tam=None):
    if (nome, tam) not in _PNG:
        i = cv2.imread(str(ID / nome), cv2.IMREAD_UNCHANGED)
        _PNG[(nome, tam)] = cv2.resize(i, tam or (W, H), interpolation=cv2.INTER_AREA)
    return _PNG[(nome, tam)]


FUNDO_ESCURO = (10, 11, 11)                          # #0B0B0A


def bate_carimbo(fundo, nome_png, k, largura=820, cx=W / 2, cy=H / 2, ang=0.0):
    """um carimbo P5 (transparente) batendo: grande → tamanho final em k 0..1"""
    if k <= 0: return fundo
    st = png(nome_png, (largura, largura // 3)); al = st[..., 3].astype(np.float32) / 255 * min(1, k * 1.6)
    esc = 1 + 0.55 * (1 - suave(k)); h, w = st.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, esc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    a = cv2.warpAffine(al, M, (W, H))[..., None]; c = cv2.warpAffine(st[..., :3], M, (W, H)).astype(np.float32)
    return np.clip(fundo * (1 - a) + c * a, 0, 255).astype(np.uint8)


AVISO = [["Os trechos usados aqui pertencem", "a quem os gravou ou publicou, e", "aparecem para análise e comentário."],
         ["Se você é dono de algum desses vídeos", "e não quer que ele apareça, entre em contato",
          "conosco pelo e-mail que está na descrição."]]
_AV = {}


def tela_aviso(n):
    """as telas finais do modelo SVG: fundo #0B0B0A, Courier Prime 104 px em 4K, #EDE6D6 a 85%, linhas a cada 150 px
    começando em y=935 (aqui tudo pela metade, em 1080p)"""
    if n not in _AV:
        bg = np.array([11, 11, 10], np.float32); fg = np.array([237, 230, 214], np.float32)
        cor = tuple(int(c) for c in bg + 0.85 * (fg - bg))
        im = Image.new("RGB", (W, H), (11, 11, 10)); d = ImageDraw.Draw(im); ft = fonte(F_AVISO, 52)
        for k, s_ in enumerate(AVISO[n]): d.text((W / 2, 467.5 + 75 * k), s_, font=ft, fill=cor, anchor="ms")
        _AV[n] = np.asarray(im)[..., ::-1].copy()
    return _AV[n]
