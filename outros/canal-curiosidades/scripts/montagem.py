#!/usr/bin/env python3
"""Motor de montagem "dossiê animado": tomadas curtas presas às palavras da narração, câmera sempre andando,
recortes que caem na mesa, carimbos, fitas, círculos e setas que se desenham, transições (chicote, flash, zoom),
legenda palavra por palavra e mixagem (voz + trilha abaixada + efeitos).

Uso: montagem.py plano.py saida.mp4 [--escala 0.5] [--de 0] [--ate 40]
O plano é um arquivo Python com TOMADAS e SOBREPOSICOES (veja roteiros/montagem_voynich.py).
Âncora de tempo: "4:Roma" (1ª palavra da cena 4 que começa com 'Roma'), "1:nem#3" (3ª ocorrência),
"2:" (início da cena 2), "+0.3"/"-0.2" no fim desloca; número puro = segundos.
"""
import glob, json, math, os, random, re, subprocess, sys, unicodedata
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MIDIA = "/tmp/claude-0/outros/canal-curiosidades"
FONTES = f"{RAIZ}/video/painel/fontes"
SONS = f"{RAIZ}/video/painel/sons"
FPS = 30
VERMELHO = (40, 30, 200)  # BGR


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def ease(x, tipo="cub"):
    x = min(1.0, max(0.0, x))
    if tipo == "cub":
        return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
    if tipo == "out":
        return 1 - (1 - x) ** 3
    if tipo == "back":
        c1 = 1.9; c3 = c1 + 1
        return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
    if tipo == "expo":
        return x if x in (0, 1) else (2 ** (20 * x - 10) / 2 if x < .5 else (2 - 2 ** (-20 * x + 10)) / 2)
    return x


# ------------------------------------------------------------------ tempo
class Relogio:
    def __init__(self, pasta_voz, corrige=None):
        pal = json.load(open(f"{pasta_voz}/palavras.json"))
        # junta números que o whisper partiu ("1" + ".665." -> "1665.") e aplica correções de grafia
        out = []
        for w in pal:
            if out and re.match(r"^\.\d{3}", w["w"]) and re.match(r"^\d$", out[-1]["w"]):
                out[-1] = dict(out[-1], w=out[-1]["w"] + w["w"][1:], f=w["f"])
                continue
            out.append(dict(w, w=(corrige or {}).get(w["w"], w["w"])))
        self.pal = out
        dur = json.load(open(f"{pasta_voz}/duracoes.json"))
        self.ini, t = {}, 0.0
        for n in range(1, len(dur) + 1):
            self.ini[n] = t; t += dur[str(n)]
        self.total = t

    def __call__(self, a):
        if isinstance(a, (int, float)):
            return float(a)
        m = re.match(r"^(\d+):([^#+\-]*)(?:#(\d+))?([+\-][\d.]+)?$", a)
        if not m:
            raise ValueError(a)
        c, p, k, off = int(m.group(1)), norm(m.group(2)), int(m.group(3) or 1), float(m.group(4) or 0)
        if not p:
            return self.ini[c] + off
        achadas = [w for w in self.pal if w["cena"] == c and norm(w["w"]).startswith(p)]
        if len(achadas) < k:
            raise ValueError(f"âncora não achada: {a}")
        return achadas[k - 1]["t"] - 0.06 + off


# ------------------------------------------------------------------ imagens
_cache = {}
def carregar(caminho, recorte=False):
    """BGR (ou BGRA se recorte) + pirâmide (1, 1/2, 1/4) para reduzir sem serrilhar"""
    chave = (caminho, recorte)
    if chave in _cache:
        return _cache[chave]
    p = caminho if caminho.startswith("/") else f"{MIDIA}/{caminho}"
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None:
        raise FileNotFoundError(p)
    if recorte:
        im = recortar_pagina(im)
    pir = [im]
    while min(pir[-1].shape[:2]) > 300 and len(pir) < 4:
        pir.append(cv2.pyrDown(pir[-1]))
    _cache[chave] = pir
    return pir


def recortar_pagina(im):
    """páginas de Yale fotografadas no preto -> BGRA com a página recortada (borda suave)"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    m = (g > 50).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        m = (lab == k).astype(np.uint8) * 255
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros_like(m); cv2.drawContours(m, cs, -1, 255, -1)
    m = cv2.erode(m, np.ones((5, 5), np.uint8))
    m = cv2.GaussianBlur(m, (5, 5), 0)
    x, y, w, h = cv2.boundingRect((m > 0).astype(np.uint8))
    out = np.dstack([im, m])[y:y + h, x:x + w]
    return out


def nivel(pir, escala):
    """escolhe o nível da pirâmide e corrige a escala"""
    i = 0
    while i + 1 < len(pir) and escala * (2 ** (i + 1)) <= 1.0:
        i += 1
    return pir[i], escala * (2 ** i), 2 ** i


def warp(src, M, W, H, borda=cv2.BORDER_REFLECT):
    if src.shape[2] == 4:
        return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                              borderValue=(0, 0, 0, 0))
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borda)


def matriz(cx, cy, s, ang, x, y):
    """leva o ponto (cx,cy) da imagem para (x,y) da tela, com escala s e rotação ang (graus)"""
    M = cv2.getRotationMatrix2D((cx, cy), ang, s)
    M[0, 2] += x - cx; M[1, 2] += y - cy
    return M


def colar(fundo, rgba, sombra=True, desl=(10, 14), forca=0.55):
    """compõe BGRA (já no tamanho da tela) sobre fundo BGR, com sombra"""
    a = rgba[:, :, 3:4].astype(np.float32) / 255
    if sombra:
        H, W = fundo.shape[:2]
        k = max(3, int(W * 0.012) | 1)
        sa = cv2.GaussianBlur(rgba[:, :, 3], (k * 2 + 1, k * 2 + 1), 0)
        M = np.float32([[1, 0, desl[0] * W / 1920], [0, 1, desl[1] * W / 1920]])
        sa = cv2.warpAffine(sa, M, (W, H)).astype(np.float32)[:, :, None] / 255 * forca
        fundo[:] = (fundo * (1 - sa)).astype(np.uint8)
    fundo[:] = (fundo * (1 - a) + rgba[:, :, :3] * a).astype(np.uint8)


_mesa = {}
def mesa(W, H, tom="madeira"):
    """fundo de mesa de madeira escura procedural"""
    if (W, H, tom) in _mesa:
        return _mesa[(W, H, tom)]
    rng = np.random.default_rng(7)
    Wb, Hb = int(W * 1.3), int(H * 1.3)
    n = rng.random((Hb // 6 + 1, 24)).astype(np.float32)
    n = cv2.resize(n, (Wb, Hb), interpolation=cv2.INTER_CUBIC)
    veios = (np.sin(np.linspace(0, 60, Hb))[:, None] * 0.5 + 0.5) * 0.25
    fino = cv2.resize(rng.random((Hb // 2, Wb // 40)).astype(np.float32), (Wb, Hb))
    v = np.clip(0.55 * n + veios + 0.2 * fino, 0, 1.2)
    base = np.array([28, 52, 88], np.float32)  # BGR marrom
    img = base * (0.55 + 0.6 * v[:, :, None])
    yy, xx = np.mgrid[0:Hb, 0:Wb]
    vin = 1 - 0.55 * (((xx - Wb / 2) / (Wb / 1.4)) ** 2 + ((yy - Hb / 2) / (Hb / 1.3)) ** 2)
    img = np.clip(img * np.clip(vin, 0.25, 1)[:, :, None], 0, 255).astype(np.uint8)
    _mesa[(W, H, tom)] = img
    return img


# ------------------------------------------------------------------ textos (PIL -> BGRA)
_fontes = {}
def fonte(nome, tam):
    k = (nome, tam)
    if k not in _fontes:
        arq = {"anton": f"{FONTES}/Anton-400-latin.ttf",
               "mont": f"{FONTES}/Montserrat-900-latin.ttf",
               "mao": f"{FONTES}/NothingYouCouldDo.ttf",
               "maq": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"}[nome]
        _fontes[k] = ImageFont.truetype(arq, tam)
    return _fontes[k]


def pil_bgra(im):
    a = np.array(im)
    return np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], a[:, :, 3]])


_spr = {}
def sprite_carimbo(texto, tam):
    k = ("carimbo", texto, tam)
    if k in _spr:
        return _spr[k]
    f = fonte("anton", tam)
    bb = f.getbbox(texto); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = int(tam * 0.35); b = max(3, tam // 12)
    W, H = tw + pad * 2 + b * 4, th + pad * 2 + b * 4
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cor = (200, 30, 40, 255)
    d.rounded_rectangle([b, b, W - b, H - b], radius=tam // 6, outline=cor, width=b)
    d.rounded_rectangle([b * 3, b * 3, W - b * 3, H - b * 3], radius=tam // 8, outline=cor, width=max(2, b // 2))
    d.text((W / 2, H / 2), texto, font=f, fill=cor, anchor="mm")
    a = pil_bgra(im)
    rng = np.random.default_rng(len(texto) * 31 + tam)
    ruido = cv2.resize(rng.random((H // 6 + 1, W // 6 + 1)).astype(np.float32), (W, H))
    a[:, :, 3] = (a[:, :, 3] * np.clip(ruido * 1.5 + 0.1, 0.25, 1)).astype(np.uint8)
    _spr[k] = a
    return a


def sprite_fita(texto, tam, fonte_nome="maq", cor_txt=(25, 20, 20)):
    """etiqueta de papel com fita adesiva"""
    k = ("fita", texto, tam, fonte_nome)
    if k in _spr:
        return _spr[k]
    f = fonte(fonte_nome, tam)
    linhas = texto.split("\n")
    larg = max(f.getbbox(l)[2] for l in linhas); alt = int(tam * 1.25) * len(linhas)
    padx, pady = int(tam * 0.7), int(tam * 0.5)
    W, H = larg + padx * 2, alt + pady * 2
    im = Image.new("RGBA", (W, H + tam // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = random.Random(texto)
    pts = [(0, tam // 4)]
    for x in range(0, W + 1, max(8, W // 30)):
        pts.append((x, tam // 4 + rng.randint(-3, 3)))
    for x in range(W, -1, -max(8, W // 30)):
        pts.append((x, H + tam // 4 + rng.randint(-4, 4)))
    d.polygon(pts, fill=(236, 226, 200, 255))
    for i, l in enumerate(linhas):
        d.text((W / 2, tam // 4 + pady + i * int(tam * 1.25) + tam * 0.6), l, font=f, fill=cor_txt + (255,), anchor="mm")
    # fita translúcida no topo
    fw = int(W * 0.32)
    d.rectangle([W // 2 - fw // 2, 0, W // 2 + fw // 2, tam // 2], fill=(240, 235, 210, 150))
    a = pil_bgra(im)
    _spr[k] = a
    return a


def sprite_nota(texto, tam):
    """recado escrito à mão em vermelho, sem papel"""
    k = ("nota", texto, tam)
    if k in _spr:
        return _spr[k]
    f = fonte("mao", tam)
    linhas = texto.split("\n")
    larg = max(f.getbbox(l)[2] for l in linhas) + tam; alt = int(tam * 1.2) * len(linhas) + tam // 2
    im = Image.new("RGBA", (larg, alt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(linhas):
        for dx in (0, 1, 2):
            d.text((tam // 2 + dx, i * int(tam * 1.2)), l, font=f, fill=(190, 25, 30, 255))
    a = pil_bgra(im); _spr[k] = a
    return a


def por_sprite(fr, spr, x, y, s=1.0, ang=0.0, alfa=1.0, sombra=True):
    H, W = fr.shape[:2]
    h, w = spr.shape[:2]
    M = matriz(w / 2, h / 2, s, ang, x, y)
    r = warp(spr, M, W, H)
    if alfa < 1:
        r[:, :, 3] = (r[:, :, 3] * alfa).astype(np.uint8)
    colar(fr, r, sombra=sombra, desl=(6, 8), forca=0.35)


# ------------------------------------------------------------------ tomadas
class Tomada:
    def __init__(self, d, rel, ini, fim):
        self.d, self.ini, self.fim, self.rel = d, ini, fim, rel
        self.dur = fim - ini

    def quadro(self, t, W, H):  # t relativo
        raise NotImplementedError


class Cam(Tomada):
    """câmera passeando numa imagem: chaves (âncora, cx, cy, largura[, giro, tempo_movimento])"""
    def __init__(self, d, rel, ini, fim):
        super().__init__(d, rel, ini, fim)
        self.pir = carregar(d["img"])
        self.ch = []
        for c in d["chaves"]:
            a, cx, cy, w = c[:4]
            g = c[4] if len(c) > 4 else 0.0
            mv = c[5] if len(c) > 5 else 0.32
            t = 0.0 if a is None else rel(a) - ini
            self.ch.append((t, cx, cy, w, g, mv))
        self.deriva = d.get("deriva", 0.035)   # aproximação lenta por segundo
        self.semente = random.random() * 100

    def pose(self, t):
        ch = self.ch
        p = ch[0][1:5]; t_ult = 0.0
        for i in range(1, len(ch)):
            ti, mv = ch[i][0], ch[i][5]
            if t >= ti + mv:
                p = ch[i][1:5]; t_ult = ti + mv
            elif t > ti:
                e = ease((t - ti) / mv, "expo" if mv < 0.5 else "cub")
                q = ch[i][1:5]
                p = tuple(a + (b - a) * e for a, b in zip(p, q))
                return p, 0.0, True
            else:
                break
        return p, t - t_ult, False

    def quadro(self, t, W, H):
        (cx, cy, w, g), parado, movendo = self.pose(t)
        w = w / (1 + self.deriva * parado)
        sm = self.semente
        cx += 0.0025 * w * math.sin(t * 1.3 + sm); cy += 0.0025 * w * math.sin(t * 1.7 + sm * 2)
        g += 0.25 * math.sin(t * 0.9 + sm)
        img0 = self.pir[0]; ih, iw = img0.shape[:2]
        s = W / (w * iw)
        src, s2, f = nivel(self.pir, s)
        M = matriz(cx * iw / f, cy * ih / f, s2, g, W / 2, H / 2)
        return warp(src, M, W, H), movendo


class Mesa(Tomada):
    """recortes caindo/deslizando numa mesa; câmera aproximando devagar"""
    def __init__(self, d, rel, ini, fim):
        super().__init__(d, rel, ini, fim)
        self.itens = []
        for it in d["itens"]:
            t = 0.0 if it.get("em") is None else rel(it["em"]) - ini
            self.itens.append(dict(it, t=t, pir=carregar(it["img"], recorte=it.get("recorte", True))))
        self.zoom = d.get("zoom", (1.0, 1.10))
        self.foco = d.get("foco", (0.5, 0.5))

    def quadro(self, t, W, H):
        fr = cv2.resize(mesa(W, H), (W, H))
        tremor = 0.0
        for it in self.itens:
            dt = t - it["t"]
            if dt < 0:
                continue
            pir = it["pir"]; ih, iw = pir[0].shape[:2]
            s = it["w"] * W / iw
            x, y, g = it["x"] * W, it["y"] * H, it.get("giro", 0)
            de = it.get("de", "queda"); dur = 0.38
            e = ease(dt / dur, "back" if de != "queda" else "out")
            if de == "queda":
                s *= 1 + 0.5 * (1 - e); g += 6 * (1 - e)
                if dt < 0.2:
                    tremor = max(tremor, 1 - dt / 0.2)
            else:
                dx, dy = {"esq": (-1, 0), "dir": (1, 0), "cima": (0, -1), "baixo": (0, 1)}[de]
                x += dx * W * 0.9 * (1 - e); y += dy * H * 1.0 * (1 - e); g += 12 * dx * (1 - e)
            src, s2, f = nivel(pir, s)
            M = matriz(src.shape[1] / 2, src.shape[0] / 2, s2, g, x, y)
            colar(fr, warp(src, M, W, H), desl=(14 + 30 * (1 - e), 18 + 30 * (1 - e)))
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * ease(t / max(self.dur, 0.1), "cub")
        fx, fy = self.foco
        ox = math.sin(t * 40) * tremor * W * 0.006
        M = matriz(fx * W, fy * H, z, 0.3 * math.sin(t * 0.8), W / 2 + ox, H / 2 + ox * 0.6)
        return warp(fr, M, W, H), False


class Folhear(Tomada):
    """páginas trocando rápido como animação quadro a quadro"""
    def __init__(self, d, rel, ini, fim):
        super().__init__(d, rel, ini, fim)
        fs = []
        for padrao in d["paginas"]:
            fs += sorted(glob.glob(f"{MIDIA}/{padrao}"))
        self.fs = fs[::max(1, d.get("pula", 1))]
        self.passo = d.get("passo", 0.11)
        self.rng = random.Random(3)
        self.poses = [(self.rng.uniform(-5, 5), self.rng.uniform(-0.03, 0.03), self.rng.uniform(-0.02, 0.02))
                      for _ in self.fs]

    def quadro(self, t, W, H):
        fr = cv2.resize(mesa(W, H), (W, H))
        k = min(len(self.fs) - 1, int(t / self.passo))
        for j in range(max(0, k - 2), k + 1):
            pir = carregar(self.fs[j], recorte=True)
            ih, iw = pir[0].shape[:2]
            s = 0.86 * H / ih
            g, dx, dy = self.poses[j]
            src, s2, f = nivel(pir, s)
            M = matriz(src.shape[1] / 2, src.shape[0] / 2, s2, g, W / 2 + dx * W, H / 2 + dy * H)
            colar(fr, warp(src, M, W, H))
        z = 1.0 + 0.04 * t
        return warp(fr, matriz(W / 2, H / 2, z, 0, W / 2, H / 2), W, H), False


class Video(Tomada):
    def __init__(self, d, rel, ini, fim):
        super().__init__(d, rel, ini, fim)
        self.cap = cv2.VideoCapture(f"{MIDIA}/{d['arq']}")
        self.vfps = self.cap.get(cv2.CAP_PROP_FPS) or 25
        self.cap.set(cv2.CAP_PROP_POS_MSEC, d.get("de", 0) * 1000)
        self.ult, self.n = None, -1

    def quadro(self, t, W, H):
        alvo = int(t * self.vfps * self.d.get("vel", 1.0))
        while self.n < alvo:
            ok, f = self.cap.read()
            if not ok:
                break
            self.ult = f; self.n += 1
        f = self.ult if self.ult is not None else np.zeros((H, W, 3), np.uint8)
        h, w = f.shape[:2]
        z = self.d.get("zoom", 1.08) + 0.03 * t
        s = max(W / w, H / h) * z
        cx, cy = self.d.get("foco", (0.5, 0.5))
        fr = warp(f, matriz(cx * w, cy * h, s, 0, W / 2, H / 2), W, H)
        if self.d.get("sepia", True):
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
            fr = np.clip(np.dstack([g * 0.72, g * 0.88, g * 1.05]) + 8, 0, 255).astype(np.uint8)
        return fr, False


TIPOS = {"cam": Cam, "mesa": Mesa, "folhear": Folhear, "video": Video}


# ------------------------------------------------------------------ efeitos de quadro
def borrao_dir(fr, dx, dy):
    n = int(max(abs(dx), abs(dy)))
    if n < 2:
        return fr
    k = np.zeros((2 * n + 1, 2 * n + 1), np.float32)
    cv2.line(k, (n - int(dx), n - int(dy)), (n + int(dx), n + int(dy)), 1, 1)
    k /= k.sum()
    return cv2.filter2D(fr, -1, k)


def deslocar(fr, dx, dy):
    H, W = fr.shape[:2]
    return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)


def glitch(fr, t, forca=1.0):
    rng = random.Random(int(t * 12))
    if rng.random() > 0.45:
        return fr
    H, W = fr.shape[:2]
    out = fr.copy()
    d = int(W * 0.012 * forca * rng.uniform(0.5, 1.5))
    out[:, :, 2] = np.roll(fr[:, :, 2], d, axis=1); out[:, :, 0] = np.roll(fr[:, :, 0], -d, axis=1)
    for _ in range(rng.randint(2, 6)):
        y = rng.randint(0, H - 10); h = rng.randint(4, H // 12)
        out[y:y + h] = np.roll(out[y:y + h], rng.randint(-W // 10, W // 10), axis=1)
    return out


_grao = {}
def acabamento(fr, t):
    H, W = fr.shape[:2]
    if (W, H) not in _grao:
        rng = np.random.default_rng(1)
        yy, xx = np.mgrid[0:H, 0:W]
        vin = 1 - 0.42 * (((xx - W / 2) / (W / 1.5)) ** 2 + ((yy - H / 2) / (H / 1.5)) ** 2) * 1.6
        _grao[(W, H)] = ([rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(6)],
                         np.clip(vin, 0.35, 1).astype(np.float32)[:, :, None])
    graos, vin = _grao[(W, H)]
    f = fr.astype(np.float32)
    f = f * np.float32([0.94, 1.0, 1.06])            # leve calor
    f = f * vin + graos[int(t * FPS) % 6]
    f *= 1 + 0.015 * math.sin(t * 23)                # cintilar de projetor
    return np.clip(f, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ sobreposições
class Sobre:
    def __init__(self, d, rel, ini, fim):
        self.d, self.ini, self.fim = d, ini, fim

    def desenhar(self, fr, t):
        d = self.d; W = fr.shape[1]; H = fr.shape[0]; dt = t - self.ini
        x, y = d.get("x", 0.5) * W, d.get("y", 0.5) * H
        tipo = d["tipo"]
        if tipo == "carimbo":
            spr = sprite_carimbo(d["texto"], int(d.get("tam", 120) * W / 1920))
            e = ease(dt / 0.13, "out")
            por_sprite(fr, spr, x, y, s=1 + 1.2 * (1 - e), ang=d.get("giro", -8), alfa=0.92 * min(1, e * 1.5), sombra=False)
        elif tipo in ("fita", "nota"):
            tam = int(d.get("tam", 56 if tipo == "fita" else 70) * W / 1920)
            spr = sprite_fita(d["texto"], tam) if tipo == "fita" else sprite_nota(d["texto"], tam)
            e = ease(dt / 0.3, "back")
            de = d.get("de", "cima")
            dx, dy = {"esq": (-1, 0), "dir": (1, 0), "cima": (0, -1), "baixo": (0, 1), "pop": (0, 0)}[de]
            s = 1.0 if de != "pop" else max(0.01, e)
            por_sprite(fr, spr, x + dx * W * 0.6 * (1 - e), y + dy * H * 0.6 * (1 - e), s=s,
                       ang=d.get("giro", -3) + 10 * (1 - e) * (dx or 1), sombra=(tipo == "fita"))
        elif tipo == "circulo":
            e = ease(dt / 0.4, "out")
            rx, ry = d.get("rx", 0.1) * W, d.get("ry", 0.1) * W
            lw = max(2, int(7 * W / 1920))
            ang0 = d.get("giro", -20)
            cv2.ellipse(fr, (int(x), int(y)), (int(rx), int(ry)), ang0, -100, -100 + 380 * e, VERMELHO, lw, cv2.LINE_AA)
        elif tipo == "seta":
            e = ease(dt / 0.3, "out")
            x2, y2 = d["x2"] * W, d["y2"] * H
            xe, ye = x + (x2 - x) * e, y + (y2 - y) * e
            lw = max(2, int(8 * W / 1920))
            cv2.arrowedLine(fr, (int(x), int(y)), (int(xe), int(ye)), VERMELHO, lw, cv2.LINE_AA, tipLength=0.25 * e)
        elif tipo == "barras":
            cw, ch = d.get("w", .34) * W, d.get("h", .30) * H
            x0, y0 = int(x - cw / 2), int(y - ch / 2)
            sub = fr[max(0, y0):y0 + int(ch), max(0, x0):x0 + int(cw)]
            papel = np.full_like(sub, (200, 222, 236))
            fr[max(0, y0):y0 + int(ch), max(0, x0):x0 + int(cw)] = cv2.addWeighted(sub, 0.08, papel, 0.92, 0)
            alt = d.get("valores", [.9, .62, .5, .34, .26, .18, .12])
            n = len(alt); bw = cw * 0.8 / n
            for i, v in enumerate(alt):
                e = ease((dt - i * 0.08) / 0.35, "back")
                if e <= 0:
                    continue
                bx = x0 + cw * 0.1 + i * bw; by = y0 + ch * 0.9
                cv2.rectangle(fr, (int(bx + bw * .12), int(by - ch * .75 * v * e)), (int(bx + bw * .88), int(by)),
                              VERMELHO if i == 0 else (60, 45, 40), -1, cv2.LINE_AA)
            cv2.line(fr, (int(x0 + cw * .06), int(y0 + ch * .9)), (int(x0 + cw * .94), int(y0 + ch * .9)), (40, 30, 30), 2)
        elif tipo == "xis":
            e = ease(dt / 0.25, "out"); r = d.get("r", 0.08) * W; lw = max(3, int(14 * W / 1920))
            e1, e2 = min(1, e * 2), max(0, e * 2 - 1)
            cv2.line(fr, (int(x - r), int(y - r)), (int(x - r + 2 * r * e1), int(y - r + 2 * r * e1)), VERMELHO, lw, cv2.LINE_AA)
            if e2 > 0:
                cv2.line(fr, (int(x + r), int(y - r)), (int(x + r - 2 * r * e2), int(y - r + 2 * r * e2)), VERMELHO, lw, cv2.LINE_AA)


# ------------------------------------------------------------------ legenda
class Legenda:
    def __init__(self, rel, max_pal=3):
        pal = rel.pal
        self.grupos, g = [], []
        for i, w in enumerate(pal):
            g.append(w)
            fim_frase = w["w"][-1] in ",.?!…:" or len(g) >= max_pal
            prox = pal[i + 1] if i + 1 < len(pal) else None
            if fim_frase or prox is None or prox["t"] - w["f"] > 0.3 or prox["cena"] != w["cena"]:
                self.grupos.append(g); g = []
        self.cache = {}

    def desenhar(self, fr, t):
        W = fr.shape[1]; H = fr.shape[0]
        for gi, g in enumerate(self.grupos):
            fim = self.grupos[gi + 1][0]["t"] if gi + 1 < len(self.grupos) else g[-1]["f"] + 0.4
            fim = min(fim, g[-1]["f"] + 0.5)
            if g[0]["t"] <= t < fim:
                ativo = max(i for i, w in enumerate(g) if w["t"] <= t)
                k = (gi, ativo, W)
                if k not in self.cache:
                    self.cache[k] = self.render(g, ativo, W)
                spr = self.cache[k]
                dt = t - g[0]["t"]
                s = 1 + 0.18 * (1 - ease(dt / 0.12, "out"))
                por_sprite(fr, spr, W / 2, H * 0.86, s=s, sombra=False)
                return

    def render(self, g, ativo, W):
        tam = int(66 * W / 1920)
        f = fonte("mont", tam)
        txt = [w["w"].upper().strip(",.") for w in g]
        esp = int(tam * 0.3)
        larg = sum(f.getbbox(x)[2] for x in txt) + esp * (len(txt) - 1) + tam
        im = Image.new("RGBA", (larg, int(tam * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = tam // 2
        for i, s in enumerate(txt):
            cor = (255, 212, 0, 255) if i == ativo else (255, 255, 255, 255)
            d.text((x, tam * 0.2), s, font=f, fill=cor, stroke_width=max(3, tam // 9), stroke_fill=(0, 0, 0, 255))
            x += f.getbbox(s)[2] + esp
        return pil_bgra(im)


# ------------------------------------------------------------------ áudio
# Sem whoosh e sem chiado de TV/"glitch": soam como falha (pedido do usuário, vale para todos os projetos).
# Transições "chicote", "zoom" e "glitch" ficam só na imagem; mixar() ignora nomes fora deste dicionário.
SFX = {"carimbo": ("ep08_carimbo.mp3", 0.9), "flash": ("ep10_obturador.mp3", 0.6),
       "papel": ("ep09_papel.mp3", 0.5), "impacto": ("impacto.mp3", 0.35), "tecla": ("tecla.mp3", 0.5)}


def mixar(video_mudo, saida, voz_wav, trilha, sfx, de, ate):
    ent = ["-i", video_mudo, "-i", voz_wav, "-i", trilha]
    filtros = [f"[1:a]atrim={de}:{ate},asetpts=PTS-STARTPTS,aresample=48000,volume=1.15[voz]",
               f"[2:a]atrim={de}:{ate},asetpts=PTS-STARTPTS,aresample=48000,volume=0.30[tr]",
               "[voz]asplit=2[v1][v2]",
               "[tr][v2]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[trd]"]
    rot = ["[v1]", "[trd]"]
    i = 3
    for t, nome in sfx:
        if not (de <= t < ate) or nome not in SFX:
            continue
        arq, vol = SFX[nome]
        ent += ["-i", f"{SONS}/{arq}"]
        ms = int((t - de) * 1000)
        filtros.append(f"[{i}:a]atrim=0:1.5,afade=t=out:st=1.0:d=0.5,aresample=48000,volume={vol},adelay={ms}|{ms}[s{i}]")
        rot.append(f"[s{i}]"); i += 1
    filtros.append("".join(rot) + f"amix=inputs={len(rot)}:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(filtros),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", saida],
                   check=True)


# ------------------------------------------------------------------ principal
def montar(plano_py, saida, escala=0.5, de=0.0, ate=None):
    ns = {}
    exec(open(plano_py).read(), ns)
    voz = ns.get("VOZ", f"{MIDIA}/narracao/sadaltager")
    rel = Relogio(voz, ns.get("CORRIGE"))
    total = rel.total + ns.get("CAUDA", 2.0)
    ate = min(ate or total, total)
    W, H = int(1920 * escala) // 2 * 2, int(1080 * escala) // 2 * 2

    ts = [rel(t["em"]) for t in ns["TOMADAS"]] + [total]
    tomadas = []
    for i, d in enumerate(ns["TOMADAS"]):
        if ts[i + 1] > de and ts[i] < ate:
            tomadas.append(TIPOS[d["tipo"]](d, rel, ts[i], ts[i + 1]))
    sobre = []
    for d in ns.get("SOBREPOSICOES", []):
        ini = rel(d["em"])
        fim = rel(d["ate"]) if "ate" in d else next((x for x in ts if x > ini + 0.01), total)
        if "dur" in d:
            fim = ini + d["dur"]
        sobre.append(Sobre(d, rel, ini, fim))
    leg = Legenda(rel) if ns.get("LEGENDA", True) else None

    sfx = []
    for tm in tomadas:
        tr = tm.d.get("trans", "corte")
        if tr in ("chicote", "flash", "zoom"):
            sfx.append((tm.ini, tr))
        if tm.d.get("glitch"):
            sfx.append((tm.ini, "glitch"))
        if isinstance(tm, Folhear):
            for k in range(0, len(tm.fs), 3):
                sfx.append((tm.ini + k * tm.passo, "papel"))
        if isinstance(tm, Mesa):
            for it in tm.itens:
                sfx.append((tm.ini + it["t"], "impacto" if it.get("de", "queda") == "queda" else "papel"))
    for s in sobre:
        snd = {"carimbo": "carimbo", "fita": "papel", "xis": "tecla"}.get(s.d["tipo"])
        if snd:
            sfx.append((s.ini, snd))
    for t, n in ns.get("SONS", []):
        sfx.append((rel(t), n))

    mudo = saida.replace(".mp4", "_mudo.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20" if escala >= 1 else "23", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    n0, n1 = int(de * FPS), int(ate * FPS)
    for n in range(n0, n1):
        t = n / FPS
        tm = next((x for x in tomadas if x.ini <= t < x.fim), tomadas[-1])
        lt = t - tm.ini
        fr, movendo = tm.quadro(lt, W, H)
        if movendo and isinstance(tm, Cam):   # borrão de movimento nos passeios rápidos
            f2, _ = tm.quadro(lt - 0.5 / FPS, W, H)
            fr = cv2.addWeighted(fr, 0.5, f2, 0.5, 0)
        if tm.d.get("glitch"):
            fr = glitch(fr, t)
        # transições
        tr = tm.d.get("trans", "corte")
        if tr == "chicote" and lt < 0.14:
            p = 1 - ease(lt / 0.14, "out")
            fr = borrao_dir(deslocar(fr, W * 0.35 * p, 0), W * 0.06 * p, 0)
        elif tr == "flash" and lt < 0.12:
            a = 1 - lt / 0.12
            fr = cv2.addWeighted(fr, 1 - a, np.full_like(fr, 255), a, 0)
        elif tr == "zoom" and lt < 0.16:
            p = 1 - ease(lt / 0.16, "out")
            fr = warp(fr, matriz(W / 2, H / 2, 1 + 0.35 * p, 0, W / 2, H / 2), W, H)
        prox = next((x for x in tomadas if x.ini >= tm.fim - 1e-6), None)
        if prox is not None and prox.d.get("trans") == "chicote" and tm.fim - t < 0.1:
            p = ease(1 - (tm.fim - t) / 0.1, "cub")
            fr = borrao_dir(deslocar(fr, -W * 0.35 * p, 0), W * 0.06 * p, 0)
        # sobreposições
        tremor = 0.0
        for s in sobre:
            if s.ini <= t < s.fim:
                s.desenhar(fr, t)
                if s.d["tipo"] == "carimbo" and t - s.ini < 0.2:
                    tremor = max(tremor, 1 - (t - s.ini) / 0.2)
        if tremor:
            fr = deslocar(fr, math.sin(t * 90) * W * 0.008 * tremor, math.cos(t * 70) * H * 0.008 * tremor)
        fr = acabamento(fr, t)
        if t > total - 1.2:
            fr = (fr * max(0.0, (total - t) / 1.2)).astype(np.uint8)
        if leg:
            leg.desenhar(fr, t)
        ff.stdin.write(fr.tobytes())
        if n % 150 == 0:
            print(f"  {t:6.1f}s / {ate:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    mixar(mudo, saida, f"{voz}/narracao.wav", ns.get("TRILHA", f"{MIDIA}/trilha_dossie.wav"), sfx, de, ate)
    os.remove(mudo)
    print("ok", saida)


if __name__ == "__main__":
    a = sys.argv[1:]
    op = {"--escala": 0.5, "--de": 0.0, "--ate": None}
    pos = []
    i = 0
    while i < len(a):
        if a[i] in op:
            op[a[i]] = float(a[i + 1]); i += 2
        else:
            pos.append(a[i]); i += 1
    montar(pos[0], pos[1], op["--escala"], op["--de"], op["--ate"])
