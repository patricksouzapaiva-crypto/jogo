"""Motor da prévia dos Registros do Abrigo: monitor de tubo, fichas, lamparinas, carimbo, marcação feita à mão
(UM círculo, ou um retângulo, por vez, só nos quadros que o roteiro pede), zoom, câmera lenta, congelar, clarear,
trilha e efeitos sintetizados. As medidas vêm de marcacoes.py (todas em % do quadro do clipe original)."""
import math, os, subprocess, wave
from collections import OrderedDict
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1920, 1080, 30, 48000
TMP = Path(os.environ.get("ABRIGO_TMP", "/tmp/claude-0/abrigo/previa"))
VID = Path(os.environ.get("ABRIGO_VID", "/tmp/claude-0/abrigo/videos"))
NARR = TMP / "narracao"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
F_MAQ = "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
VERM = (38, 30, 222)  # BGR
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
    if sombra: d.text((x - bx0 + 2, y - by0 + 2), s, font=ft, fill=(0, 0, 0), anchor=ancora)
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


# ---------------------------------------------------------------- cenário fixo: sala escura e monitor de tubo
SX0, SY0, SX1, SY1 = 175, 52, 1745, 1028          # tela do monitor (área de imagem)
SW, SH = SX1 - SX0, SY1 - SY0


def _cenario():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.zeros((H, W, 3), np.float32)
    bez = np.array([38, 40, 44], np.float32) / 255     # plástico escuro
    g = 0.75 + 0.35 * (1 - y / H) ** 1.5
    bg[:] = bez * g[..., None]
    rng = np.random.default_rng(3); bg += rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)
    # chanfro em volta da tela
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (SX0 - 26, SY0 - 26), (SX1 + 26, SY1 + 26), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 14).astype(np.float32) / 255
    bg *= (1 - 0.45 * m)[..., None]
    bg = np.clip(bg, 0, 1)
    out = (bg * 255).astype(np.uint8)
    cv2.circle(out, (1840, 1052), 6, (30, 30, 200), -1, cv2.LINE_AA)     # led
    cv2.circle(out, (1840, 1052), 14, (20, 20, 90), 2, cv2.LINE_AA)
    # máscara da tela com cantos arredondados (vidro curvo)
    tela = np.zeros((SH, SW), np.uint8); r = 70
    cv2.rectangle(tela, (r, 0), (SW - r, SH), 255, -1); cv2.rectangle(tela, (0, r), (SW, SH - r), 255, -1)
    for cx, cy in [(r, r), (SW - r, r), (r, SH - r), (SW - r, SH - r)]: cv2.circle(tela, (cx, cy), r, 255, -1, cv2.LINE_AA)
    tela = tela.astype(np.float32) / 255
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    d = ((xx - SW / 2) / (SW / 2)) ** 2 + ((yy - SH / 2) / (SH / 2)) ** 2
    vin = np.clip(1.0 - 0.32 * d ** 1.6, 0.25, 1)                   # vidro: cantos mais escuros
    linhas = np.where((yy.astype(int) % 3) == 0, 0.86, 1.0)          # linhas de varredura
    reflexo = np.clip(0.06 * np.exp(-(((xx - SW * 0.28) / (SW * 0.22)) ** 2 + ((yy - SH * 0.18) / (SH * 0.16)) ** 2)), 0, 1)
    return out, tela, (vin * linhas).astype(np.float32), reflexo.astype(np.float32)


CEN, TELA_M, TELA_V, TELA_R = _cenario()


def monitor(tela_img, ruido=0.035, seed=0):
    """tela_img: SHxSW BGR → quadro 1920x1080 com o monitor"""
    t = tela_img.astype(np.float32) / 255 * TELA_V[..., None]
    if ruido:
        rng = np.random.default_rng(seed)
        t += rng.normal(0, ruido, (SH // 2, SW // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    t += TELA_R[..., None]
    t = np.clip(t, 0, 1) * TELA_M[..., None]
    out = CEN.copy().astype(np.float32) / 255
    reg = out[SY0:SY1, SX0:SX1]; out[SY0:SY1, SX0:SX1] = reg * (1 - TELA_M[..., None]) + t
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


# ---------------------------------------------------------------- clipe dentro da tela, com zoom e marcação
def area_clipe(f):
    bw, bh = f.base[2], f.base[3]; mw, mh = SW - 120, SH - 150
    e = min(mw / bw, mh / bh); cw, ch = int(bw * e), int(bh * e)
    return ((SW - cw) // 2, (SH - ch) // 2 - 10, cw, ch)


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
    img = cv2.warpAffine(fr, M, (aw, ah), flags=cv2.INTER_LINEAR if z < 1.6 else cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    tela = np.zeros((SH, SW, 3), np.uint8)
    if aw < SW * 0.7:   # clipe vertical: fundo borrado e escuro
        fundo = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (64, 40)), (0, 0), 3), (SW, SH)) // 4
        tela[:] = fundo
    tela[ay:ay + ah, ax:ax + aw] = img
    return tela, jan


def osd(tela, reg, credito, modo, tc, t_beat, clareada=False, extra=None):
    """letreiros do aparelho: registro, modo (▶ 1x / ▶ 0,25x / ❚❚ / ◀◀ / ▶▶), contador, crédito"""
    texto(tela, f"REG {reg}", (60, 40), 30)
    pisca = modo == "pausa" and (t_beat * 2) % 1 < 0.5
    rot = {"normal": "▶ 1x", "lento": "▶ 0,25x", "pausa": "▌▌ PAUSA", "volta": "◀◀", "avanca": "▶▶", "ao vivo": ""}[modo]
    texto(tela, rot, (SW - 60, 40), 30, ancora="ra", cor=(80, 80, 240) if modo == "pausa" else (235, 235, 235))
    if not pisca:
        m, s = divmod(max(0.0, tc), 60); texto(tela, f"{int(m):02d}:{s:05.2f}".replace(".", ","), (SW - 60, SH - 40), 30, ancora="rd")
    texto(tela, credito, (60, SH - 40), 24, ancora="ld", cor=(210, 210, 210))
    if clareada: texto(tela, "IMAGEM CLAREADA", (60, SH - 80), 26, ancora="ld", cor=(120, 210, 255))
    if extra: texto(tela, extra, (SW // 2, SH - 40), 30, ancora="md", cor=(255, 255, 255))
    return tela


def faixas_rebobina(tela, seed):
    rng = np.random.default_rng(seed)
    for _ in range(3):
        y = int(rng.uniform(0, SH - 40)); h = int(rng.uniform(8, 30))
        tela[y:y + h] = np.roll(tela[y:y + h], int(rng.uniform(-80, 80)), axis=1)
        tela[y:y + h] = cv2.add(tela[y:y + h], np.full_like(tela[y:y + h], 40))
    return tela


# ---------------------------------------------------------------- mesa, ficha, lamparinas, carimbo
def _papel(w, h, seed):
    rng = np.random.default_rng(seed)
    p = np.zeros((h, w, 3), np.float32); p[:] = np.array([168, 196, 214], np.float32) / 255   # bege (BGR)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 18)
    p *= (1 + 0.05 * n / (n.std() + 1e-6))[..., None]; p += rng.normal(0, 0.018, (h, w, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]; d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    p *= (1 - 0.18 * d ** 2)[..., None]
    return (np.clip(p, 0, 1) * 255).astype(np.uint8)


def _mesa():
    rng = np.random.default_rng(7); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    veio = np.sin(y / 9 + 3 * np.sin(x / 300) + rng.normal(0, 0.2)) * 0.5 + 0.5
    base = np.stack([0.06 + 0.03 * veio, 0.09 + 0.04 * veio, 0.13 + 0.05 * veio], -1)
    luz = np.exp(-(((x - W * 0.45) / (W * 0.5)) ** 2 + ((y - H * 0.45) / (H * 0.55)) ** 2))
    base *= (0.25 + 0.95 * luz)[..., None]
    return (np.clip(base, 0, 1) * 255).astype(np.uint8)


MESA = _mesa()
PAPEL = _papel(980, 700, 11)


def ficha_img(reg, linhas, n_car, lamp=None, t_lamp=0.0, carimbo=None, seed=0):
    """o papel da ficha (980x700). n_car: quantos caracteres das linhas já foram datilografados"""
    p = PAPEL.copy()
    texto(p, "ÚLTIMO ABRIGO · ARQUIVO DE REGISTROS", (50, 50), 22, cor=(60, 70, 80), f=F_MAQ, sombra=False)
    cv2.line(p, (50, 88), (930, 88), (70, 80, 95), 2, cv2.LINE_AA)
    texto(p, f"REGISTRO {reg}", (50, 115), 64, cor=(30, 30, 150), f=F_MAQ, sombra=False)
    y, resto = 225, n_car
    for ln in linhas:
        if resto <= 0: break
        s = ln[:resto]; resto -= len(ln)
        texto(p, s, (50, y), 30, cor=(35, 35, 40), f=F_MAQ, sombra=False); y += 52
    if lamp is not None: lamparinas(p, lamp[0], lamp[1], lamp[2], t_lamp, lamp[3] if len(lamp) > 3 else False)
    if carimbo is not None: carimbar(p, carimbo)
    return p


def lamparinas(p, n_acesas, t_ini, intervalo, t, treme_ultima=False):
    """5 lamparinas a óleo no rodapé da ficha; acendem uma a uma a partir de t_ini"""
    for i in range(5):
        cx, base_y = 140 + i * 175, 640
        acesa = i < n_acesas and t >= t_ini + i * intervalo
        cor = (60, 95, 120) if acesa else (120, 125, 128)
        cv2.ellipse(p, (cx, base_y), (52, 16), 0, 0, 360, cor, -1, cv2.LINE_AA)               # pé
        cv2.ellipse(p, (cx, base_y - 30), (42, 26), 0, 0, 360, cor, -1, cv2.LINE_AA)          # bojo
        cv2.rectangle(p, (cx - 10, base_y - 58), (cx + 10, base_y - 46), cor, -1)
        vidro = np.array([[cx - 22, base_y - 58], [cx - 30, base_y - 100], [cx - 16, base_y - 140],
                          [cx + 16, base_y - 140], [cx + 30, base_y - 100], [cx + 22, base_y - 58]], np.int32)
        cv2.polylines(p, [vidro], True, (90, 95, 100) if not acesa else (70, 120, 150), 3, cv2.LINE_AA)
        if acesa:
            dt = t - (t_ini + i * intervalo); k = min(1.0, dt / 0.25)
            fl = 1 + 0.12 * math.sin(t * 23 + i * 2) + 0.08 * math.sin(t * 37 + i)
            if treme_ultima and i == n_acesas - 1 and dt < 1.2: fl *= 0.5 + 0.5 * abs(math.sin(dt * 18))
            hh = int(30 * k * fl); ww = int(9 * k * fl)
            brilho = np.zeros(p.shape[:2], np.float32)
            cv2.circle(brilho, (cx, base_y - 95), int(60 * k), 1, -1); brilho = cv2.GaussianBlur(brilho, (0, 0), 25)
            p[:] = np.clip(p + brilho[..., None] * np.array([40, 120, 170]) * 0.5 * k, 0, 255).astype(np.uint8)
            if hh > 2:
                cv2.ellipse(p, (cx, base_y - 88), (ww, hh), 0, 0, 360, (40, 140, 245), -1, cv2.LINE_AA)
                cv2.ellipse(p, (cx, base_y - 82), (max(1, ww // 2), max(1, hh // 2)), 0, 0, 360, (170, 235, 255), -1, cv2.LINE_AA)


_TINTA = None


def carimbar(p, k):
    """carimbo ARQUIVADO torto; k de 0 a 1 (bate rápido: grande → tamanho final)"""
    global _TINTA
    if k <= 0: return
    if _TINTA is None:
        rng = np.random.default_rng(5); t = np.zeros((200, 640), np.uint8)
        cv2.rectangle(t, (8, 8), (632, 192), 255, 12); cv2.rectangle(t, (26, 26), (614, 174), 255, 4)
        im = Image.fromarray(t); ImageDraw.Draw(im).text((320, 104), "ARQUIVADO", font=fonte(F_SERIF, 118), fill=255, anchor="mm")
        t = np.asarray(im).astype(np.float32) / 255
        grao = cv2.GaussianBlur(rng.uniform(0, 1, t.shape).astype(np.float32), (0, 0), 1.5)
        _TINTA = t * (grao > 0.42) * (0.75 + 0.25 * rng.uniform(0, 1, t.shape))
    esc = 1 + 0.6 * (1 - suave(k)); ang = -9
    M = cv2.getRotationMatrix2D((320, 100), ang, esc); M[0, 2] += 560 - 320; M[1, 2] += 330 - 100
    m = cv2.warpAffine(_TINTA, M, (p.shape[1], p.shape[0])) * min(1, k * 1.5) * 0.85
    tinta = np.array([40, 30, 170], np.float32)
    p[:] = (p * (1 - m[..., None]) + tinta * m[..., None]).astype(np.uint8)


def na_mesa(papel, t, ang=-2.0, esc=1.0, dx=0, dy=0, fundo=None, sombra=True):
    """põe a ficha na mesa com um empurrão lento de câmera"""
    out = (MESA if fundo is None else fundo).copy()
    h, w = papel.shape[:2]; s = esc * (1.0 + 0.02 * t)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s); M[0, 2] += W / 2 - w / 2 + dx; M[1, 2] += H / 2 - h / 2 + dy
    m = cv2.warpAffine(np.ones((h, w), np.float32), M, (W, H))
    if sombra:
        sm = cv2.GaussianBlur(np.roll(np.roll(m, 18, 0), 12, 1), (0, 0), 14); out = (out * (1 - 0.6 * sm[..., None])).astype(np.uint8)
    pw = cv2.warpAffine(papel, M, (W, H))
    return (out * (1 - m[..., None]) + pw * m[..., None]).astype(np.uint8)


def mesa_monitor(quadro_monitor, esc=0.46, cx=1180, cy=470, fichas=0, luz=1.0):
    """plano aberto da mesa: o monitor menor, pilha de fitas e fichas (quadro_monitor = saída de monitor() ou None=desligado)"""
    out = MESA.copy()
    if quadro_monitor is None: quadro_monitor = monitor(np.full((SH, SW, 3), 6, np.uint8), ruido=0)
    mw, mh = int(W * esc), int(H * esc); mini = cv2.resize(quadro_monitor, (mw, mh), interpolation=cv2.INTER_AREA)
    x0, y0 = cx - mw // 2, cy - mh // 2
    cv2.rectangle(out, (x0 - 30, y0 - 30), (x0 + mw + 30, y0 + mh + 60), (22, 24, 27), -1)        # gabinete
    out[y0:y0 + mh, x0:x0 + mw] = mini
    for i in range(4):   # fitas VHS empilhadas
        y = 860 - i * 46; cv2.rectangle(out, (180 + i * 6, y), (520 + i * 6, y + 40), (18, 18, 20), -1)
        cv2.rectangle(out, (230 + i * 6, y + 8), (430 + i * 6, y + 30), (70, 82, 92), -1)
    for i in range(fichas):  # fichas carimbadas
        p = PAPEL.copy(); carimbar(p, 1.0); p = cv2.resize(p, (300, 214), interpolation=cv2.INTER_AREA)
        x, y = 120 + (i % 3) * 40, 180 + i * 70
        out[y:y + 214, x:x + 300] = p
    return (out * luz).astype(np.uint8)
