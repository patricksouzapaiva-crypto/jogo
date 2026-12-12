"""Monta o Short da Rokurokubi (Ultimo Abrigo), no formato aprovado dos shorts dos Contos
(video/episodios/contos01-kaidan/shorts.py): gancho fixo em cima, legenda grande embaixo (até 3 palavras),
Ken Burns lento com grão, troca suave entre as gravuras. Aqui as gravuras já são verticais (9:16), então
ocupam a tela inteira, com sombra em cima e embaixo para o texto.

Entradas (fora do git):
  /tmp/claude-0/outros/rokurokubi-shorts/imagens/01..12.png   (Drive do usuário)
  /tmp/claude-0/outros/rokurokubi-shorts/narracao.json e fala-dela.json (tempos do Whisper)
  previas/outros/rokurokubi-narracao/narracao.wav, fala-dela.wav, trilha_contos_pesada.wav
Uso: python3 montar_short.py  → /tmp/claude-0/outros/rokurokubi-shorts/Rokurokubi_short.mp4
"""
import difflib
import json
import math
import os
import re
import subprocess
import unicodedata
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]


def _constante(nome):
    """lê TEXTO e FALA_DELA de gerar_narracao.py sem importar (o import colide com o da Hasshaku)"""
    import ast
    arv = ast.parse((AQUI / "gerar_narracao.py").read_text())
    return next(ast.literal_eval(n.value) for n in arv.body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == nome)


TEXTO, FALA_DELA = _constante("TEXTO"), _constante("FALA_DELA")

TMP = Path("/tmp/claude-0/outros/rokurokubi-shorts")
IMG = TMP / "imagens"
PREV = RAIZ / "previas" / "outros" / "rokurokubi-narracao"
ANTON = str(RAIZ / "video" / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H, FPS = 1080, 1920, 30
VERM, BR = (225, 20, 24), (250, 246, 238)
SR = 44100

FALA = 33.40            # onde a fala dela entra (o mesmo da trilha)
DUR = 40.0
GANCHO = ("A LAMPARINA", "AMANHECEU SEM ÓLEO?")

# (início, imagem, (cx0, cy0, z0), (cx1, cy1, z1), troca)   troca: "suave" | "seco"
PLANOS = [
    (0.00, "01", (0.50, 0.40, 1.12), (0.42, 0.33, 1.30), "suave"),   # a cabeça na lamparina (gancho)
    (4.55, "02", (0.50, 0.55, 1.00), (0.62, 0.70, 1.15), "suave"),   # o viajante na estrada
    (8.60, "03", (0.55, 0.40, 1.05), (0.58, 0.30, 1.20), "suave"),   # a dona servindo, sem levantar os olhos
    (11.30, "04", (0.50, 0.40, 1.05), (0.55, 0.35, 1.22), "suave"),  # ele acorda
    (14.00, "05", (0.50, 0.50, 1.02), (0.55, 0.42, 1.18), "suave"),  # a sombra no shoji: lap lap lap
    (16.30, "06", (0.40, 0.50, 1.02), (0.62, 0.48, 1.20), "suave"),  # pela porta entreaberta
    (18.85, "07", (0.48, 0.80, 1.35), (0.48, 0.22, 1.35), "suave"),  # o pescoço sobe: a câmera sobe junto
    (23.22, "08", (0.45, 0.45, 1.20), (0.50, 0.38, 1.05), "seco"),   # A cabeça estava lá em cima
    (26.60, "09", (0.50, 0.55, 1.05), (0.42, 0.55, 1.25), "suave"),  # ele não se mexe
    (28.25, "10", (0.55, 0.45, 1.02), (0.55, 0.40, 1.15), "suave"),  # de manhã, o chá
    (31.00, "11", (0.45, 0.50, 1.02), (0.48, 0.55, 1.18), "suave"),  # a mão, a xícara
    (33.25, "12", (0.50, 0.40, 1.00), (0.50, 0.50, 1.32), "suave"),  # o rosto dela... a linha no pescoço
]
ESCURO = (22.55, 23.22)   # o silêncio antes de "A cabeça…": a imagem some no escuro


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def alinhar(texto, ws, desloc=0.0):
    """o texto do roteiro, palavra a palavra, nos tempos do Whisper (casado por difflib; o resto interpolado)"""
    rot = texto.replace("…", "… ").split()
    A, B = [norm(w) for w in rot], [norm(w[0]) for w in ws]
    t = [None] * len(rot)
    for bl in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for u in range(bl.size):
            t[bl.a + u] = (ws[bl.b + u][1], ws[bl.b + u][2])
    for i in range(len(t)):
        if t[i] is None:
            a = next((t[j][1] for j in range(i - 1, -1, -1) if t[j]), 0.0)
            b = next((t[j][0] for j in range(i + 1, len(t)) if t[j]), a + 0.4)
            t[i] = (a, max(a + 0.15, b))
    return [(w, a + desloc, b + desloc) for w, (a, b) in zip(rot, t) if norm(w)]


def pedacos(pal, cor):
    """até 3 palavras (quebra em pontuação); fica na tela até a próxima entrar"""
    out, cur = [], []
    for i, (w, a, b) in enumerate(pal):
        cur.append((w, a, b))
        if len(cur) == 3 or re.search(r"[.,!?…:]$", w) or i == len(pal) - 1:
            out.append((" ".join(x[0] for x in cur).upper(), cur[0][1], cur[-1][2], cor))
            cur = []
    return out


def texto_rgba(linhas, tam, larg_max, cores, contorno=9):
    im = Image.new("RGBA", (W, int(tam * 1.25 * len(linhas)) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 10
    for l, c in zip(linhas, cores):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > larg_max:
            t -= 4
        f = ImageFont.truetype(ANTON, t)
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c + (255,),
               stroke_width=contorno, stroke_fill=(5, 2, 2, 255))
        y += int(t * 1.12)
    return np.asarray(im).astype(np.float32) / 255


def por(tela, rgba, y, alfa=1.0):
    h = min(rgba.shape[0], H - y)
    a = rgba[:h, :, 3:4] * alfa
    tela[y:y + h] = tela[y:y + h] * (1 - a) + rgba[:h, :, 2::-1] * a   # RGBA (PIL) → BGR


def janela(im, p, ini, fim, zx=1.0, dx=0.0, dy=0.0, matriz=False):
    """recorte 9:16 com zoom e deslocamento suaves (p 0→1); zx = zoom extra (pulso, impacto), dx/dy = tremor (px)"""
    h, w = im.shape[:2]
    s = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, p)))
    cx, cy, z = [a + (b - a) * s for a, b in zip(ini, fim)]
    z *= zx
    ch, cw = h / z, w / z
    x = min(max(0, cx * w - cw / 2), w - cw)
    y = min(max(0, cy * h - ch / 2), h - ch)
    M = np.float32([[W / cw, 0, -x * W / cw + dx], [0, H / ch, -y * H / ch + dy]])
    q = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    return (q, M) if matriz else q


# ------------------------------------------------------------------ efeitos
# luz das lamparinas: (x, y, raio) em fração da imagem
LUZES = {"01": [(0.36, 0.52, 0.09), (0.31, 0.68, 0.17)], "05": [(0.47, 0.62, 0.20)],
         "07": [(0.47, 0.70, 0.08)], "08": [(0.30, 0.56, 0.08), (0.30, 0.74, 0.18)], "09": [(0.82, 0.48, 0.11)]}
POEIRA = {"01", "05", "08"}
NEVOA = {"02": 0.20, "04": 0.09, "06": 0.10, "07": 0.12, "09": 0.07}
PESCOCO_LINHA = [(0.375, 0.613), (0.42, 0.638), (0.47, 0.652), (0.51, 0.654), (0.56, 0.645), (0.62, 0.628)]
LAP = [14.20, 14.92, 15.60]
IMPACTO = 23.22
GONGO_FIM = FALA + 2.66 + 0.12      # o golpe final da trilha
FLASH = (GONGO_FIM, GONGO_FIM + 0.10)   # 3 quadros da cabeça na lamparina (subliminar)
Q = 4                                # máscaras em 1/4 da resolução


def batidas():
    """o coração da trilha (o mesmo cálculo de trilha_contos_pesada.py): tum-tum acelerando"""
    out, tb, iv = [], 11.46 - 0.2, 1.5
    while tb < 22.5 - 0.2:
        out += [(tb, 1.0), (tb + 0.22, 0.55)]
        tb += iv
        iv = max(0.62, iv * 0.93)
    return out


BATIDAS = batidas()


def ruido_suave(t, semente, freqs=(0.7, 1.9, 4.3, 7.7)):
    r = np.random.default_rng(semente)
    fases = r.uniform(0, 2 * np.pi, len(freqs))
    return sum(math.sin(2 * math.pi * f * t + ph) / (1 + k) for k, (f, ph) in enumerate(zip(freqs, fases))) / 1.8


def chama(t, semente):
    """tremulação da chama: rápida, irregular, com quedas de vez em quando"""
    v = 1 + 0.16 * ruido_suave(t, semente, (2.1, 5.3, 9.7, 13.1))
    queda = max(0.0, ruido_suave(t * 0.6, semente + 9, (0.9, 1.7)) - 0.55) * 0.8
    return v - queda


def mascara_luz(img, nome):
    h, w = img.shape[0] // Q, img.shape[1] // Q
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.zeros((h, w), np.float32)
    for x, y, r in LUZES.get(nome, []):
        m += np.exp(-(((xx - x * w) ** 2 + (yy - y * h) ** 2) / (2 * (r * w) ** 2)))
    return np.clip(m, 0, 1)


def mascara_pescoco(img):
    h, w = img.shape[0] // Q, img.shape[1] // Q
    m = np.zeros((h, w), np.float32)
    pts = np.array([(x * w, y * h) for x, y in PESCOCO_LINHA], np.int32)
    cv2.polylines(m, [pts], False, 1.0, max(2, w // 260), cv2.LINE_AA)
    nucleo = m.copy()
    brilho = cv2.GaussianBlur(m, (0, 0), w / 90)
    return np.clip(nucleo + brilho * 2.5, 0, 1)


def para_tela(masc, M):
    Mq = M.copy()
    Mq[:, :2] *= Q
    return cv2.warpAffine(masc, Mq, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]


def textura_nevoa(semente=5):
    r = np.random.default_rng(semente)
    h, w = H // 8, W // 4
    tex = np.zeros((h, w), np.float32)
    for esc, g in ((6, 1.0), (12, 0.5), (24, 0.25)):
        n = r.random((h // esc + 2, w // esc + 2)).astype(np.float32)
        tex += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * g
    tex = cv2.GaussianBlur(tex, (0, 0), 3)
    tex = (tex - tex.min()) / (tex.max() - tex.min())
    return np.tile(tex, (1, 2))   # dá a volta (rola na horizontal)


NEVOA_TEX = textura_nevoa()
PERFIL_NEVOA = (np.clip((np.linspace(0, 1, H) - 0.35) / 0.65, 0, 1) ** 1.2)[:, None, None].astype(np.float32)


def nevoa(t, alfa):
    h, w = NEVOA_TEX.shape[0], NEVOA_TEX.shape[1] // 2
    x0 = int(t * 6) % w
    fat = cv2.resize(NEVOA_TEX[:, x0:x0 + w], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return fat * PERFIL_NEVOA * alfa


class Poeira:
    def __init__(self, n=70, semente=11):
        r = np.random.default_rng(semente)
        self.x, self.y = r.uniform(0, W, n), r.uniform(0, H, n)
        self.vx, self.vy = r.uniform(-6, 6, n), r.uniform(-22, -6, n)
        self.tam, self.fase = r.uniform(1.2, 3.2, n), r.uniform(0, 6.3, n)

    def camada(self, t, luz):
        c = np.zeros((H // 2, W // 2), np.float32)
        xs = (self.x + self.vx * t + 8 * np.sin(t * 0.7 + self.fase)) % W
        ys = (self.y + self.vy * t) % H
        for x, y, s, f in zip(xs, ys, self.tam, self.fase):
            b = 0.5 + 0.5 * math.sin(t * 2.3 + f)
            cv2.circle(c, (int(x / 2), int(y / 2)), max(1, int(s / 2 + 0.5)), b, -1, cv2.LINE_AA)
        c = cv2.GaussianBlur(c, (0, 0), 1.2)
        return cv2.resize(c, (W, H))[..., None] * (0.15 + 0.85 * luz)


POEIRA_P = Poeira()
QUENTE = np.float32([0.55, 0.82, 1.0])     # cor da luz da chama (BGR)


def aberracao(q, px):
    if px < 0.6:
        return q
    k = int(round(px))
    out = q.copy()
    out[..., 0] = np.roll(q[..., 0], -k, axis=1)
    out[..., 2] = np.roll(q[..., 2], k, axis=1)
    return out


def sombras():
    """escurece em cima (gancho) e embaixo (legenda) e uma vinheta leve"""
    y = np.linspace(0, 1, H)[:, None]
    cima = np.clip(1 - y / 0.22, 0, 1) ** 1.6 * 0.70
    baixo = np.clip((y - 0.70) / 0.30, 0, 1) ** 1.4 * 0.72
    x = np.linspace(-1, 1, W)[None, :]
    vin = np.clip(1 - 0.28 * (x ** 2 + ((y - 0.5) * 2) ** 2) ** 1.2, 0, 1)
    return ((1 - cima) * (1 - baixo) * vin)[..., None].astype(np.float32)


def audio(saida):
    """narração + fala dela (eco e um leve grave por baixo) + trilha, já sincronizada"""
    def ler(p):
        v, sr = sf.read(str(p), always_2d=True)
        v = v.mean(1)
        return resample_poly(v, SR, sr) if sr != SR else v
    nar, dela, tri = ler(PREV / "narracao.wav"), ler(PREV / "fala-dela.wav"), sf.read(str(PREV / "trilha_contos_pesada.wav"), always_2d=True)[0]
    n = int(DUR * SR)
    voz = np.zeros(n)
    voz[:len(nar)] += nar / np.abs(nar).max()
    dela = dela / np.abs(dela).max()
    grave = resample_poly(dela, 4, 3)   # uma quarta abaixo (mais lenta), bem baixinho por baixo
    grave = grave[:len(dela)] * 0.18
    d = np.zeros(len(dela) + int(1.2 * SR))
    d[:len(dela)] += dela + grave
    for atraso, g in ((0.11, 0.30), (0.23, 0.17), (0.37, 0.09)):   # eco curto de quarto de madeira
        k = int(atraso * SR)
        d[k:k + len(dela)] += dela * g
    i = int(FALA * SR)
    voz[i:i + len(d)] += d[:n - i] * 0.9
    tri = tri[:n]
    nivel = np.convolve(np.abs(voz), np.ones(int(0.3 * SR)) / (0.3 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    mix = voz[:, None] * 0.9 + tri * 0.40 * (1 - 0.4 * presenca)[:, None]
    f = int(1.5 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(str(saida), mix / (np.abs(mix).max() + 1e-9) * 0.93, SR)


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    pal = alinhar(TEXTO, json.load(open(TMP / "narracao.json")))
    pal_dela = alinhar(FALA_DELA, json.load(open(TMP / "fala-dela.json")), FALA)
    chunks = pedacos(pal, BR) + pedacos(pal_dela, VERM)
    # a legenda fica até a próxima entrar (no máximo +1,2 s)
    chunks = [(tx, a, min(chunks[k + 1][1], b + 1.2) if k + 1 < len(chunks) else b + 1.2, c)
              for k, (tx, a, b, c) in enumerate(chunks)]
    cache = {}
    fontes = {p[1]: cv2.imread(str(IMG / f"{p[1]}.png")).astype(np.float32) / 255 for p in PLANOS}
    luzes = {n: mascara_luz(im, n) for n, im in fontes.items() if n in LUZES}
    pescoco = mascara_pescoco(fontes["12"])
    gan = texto_rgba(list(GANCHO), 112, W - 110, [BR, VERM])
    rotulo = texto_rgba(["ÚLTIMO ABRIGO"], 54, W - 200, [BR], 5)
    somb = sombras()
    ini = [p[0] for p in PLANOS]

    def plano(k, tt, p=None):
        """um plano com os efeitos do seu momento"""
        t0, nome, a0, a1, _ = PLANOS[k]
        prox = ini[k + 1] if k + 1 < len(PLANOS) else DUR
        if p is None:
            p = (tt - t0) / (prox - t0)
        zx, dx, dy, ca = 1.0, 0.0, 0.0, 0.0
        if 11.3 <= tt < 22.55:                                   # o coração: pulso no zoom
            zx += 0.014 * sum(v * math.exp(-(tt - b) / 0.09) for b, v in BATIDAS if 0 <= tt - b < 0.5)
        if nome == "07":                                         # o pescoço sobe: tremor e cores se separando
            u = min(1.0, max(0.0, (tt - 18.85) / (22.55 - 18.85)))
            dx = 7 * u ** 2 * ruido_suave(tt * 3, 1)
            dy = 7 * u ** 2 * ruido_suave(tt * 3, 2)
            ca = 6 * u ** 2
        if nome == "08" and tt >= IMPACTO:                       # o impacto do gongo
            e = tt - IMPACTO
            zx *= 1 + 0.10 * math.exp(-e / 0.18)
            dx += 16 * math.exp(-e / 0.35) * ruido_suave(tt * 9, 3)
            dy += 16 * math.exp(-e / 0.35) * ruido_suave(tt * 9, 4)
            ca = max(ca, 14 * math.exp(-e / 0.30))
        if nome == "12" and tt >= GONGO_FIM:                     # o golpe final no rosto dela
            e = tt - GONGO_FIM
            zx *= 1 + 0.05 * math.exp(-e / 0.25)
            dx += 10 * math.exp(-e / 0.4) * ruido_suave(tt * 9, 5)
            ca = max(ca, 8 * math.exp(-e / 0.35))
        img, M = janela(fontes[nome], p, a0, a1, zx, dx, dy, matriz=True)
        if nome in luzes:                                        # a chama tremendo e a luz quente
            fl = chama(tt, int(nome))
            luz = para_tela(luzes[nome], M)
            img = img * (1 + luz * (0.30 * (fl - 1) + 0.10)) + luz * QUENTE * 0.10 * fl
            img = img * (1 + 0.035 * (fl - 1))
            if nome in POEIRA:
                img = img + POEIRA_P.camada(tt, luz) * QUENTE * 0.55
        if nome == "05":                                         # lap… a luz atrás do shoji falha
            img = img * (1 - sum(0.22 * math.exp(-(tt - l) / 0.22) for l in LAP if 0 <= tt - l < 1.2))
        if nome in NEVOA:
            n = nevoa(tt, NEVOA[nome])
            img = img * (1 - n) + n * np.float32([0.80, 0.78, 0.74])
        if nome == "12" and tt >= GONGO_FIM + 0.2:               # a linha no pescoço acende em vermelho
            u = min(1.0, (tt - GONGO_FIM - 0.2) / 2.5)
            pulso = 0.85 + 0.15 * math.sin(2 * math.pi * 0.8 * tt)
            m = para_tela(pescoco, M) * u * pulso
            img = img * (1 - 0.55 * m) + m * np.float32([0.10, 0.06, 0.80])
        return aberracao(img, ca)

    video = TMP / "_video.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
                           "-tune", "grain", "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
    fim_voz = FALA + 2.66
    teste = [float(x) for x in os.environ.get("QUADROS", "").split(",") if x]   # conferência: só esses tempos
    for q in ([round(x * FPS) for x in teste] or range(int(DUR * FPS))):
        tt = q / FPS
        k = max(i for i in range(len(PLANOS)) if ini[i] <= tt)
        if FLASH[0] <= tt < FLASH[1]:                            # subliminar: a cabeça na lamparina, avermelhada
            img = janela(fontes["08"], 0.0, (0.60, 0.40, 1.45), (0.60, 0.40, 1.45),
                         dx=12 * ruido_suave(tt * 20, 7))
            img = np.clip((img - 0.5) * 1.5 + 0.5, 0, 1) * np.float32([0.45, 0.45, 1.15])
            quadro = aberracao(img, 12)
        else:
            quadro = plano(k, tt)
            if k > 0 and PLANOS[k][4] == "suave" and tt - ini[k] < 0.45:
                u = (tt - ini[k]) / 0.45
                quadro = plano(k - 1, tt, 1.0) * (1 - u) + quadro * u
        if ESCURO[0] <= tt < ESCURO[1]:                          # some no escuro, segura, corta seco
            quadro = quadro * max(0.0, 1 - (tt - ESCURO[0]) / 0.3)
        if tt >= IMPACTO:                                        # clarão quente no corte
            quadro = quadro + 0.45 * math.exp(-(tt - IMPACTO) / 0.10) * np.float32([0.75, 0.88, 1.0])
        # grão de filme: em meia resolução e trocando a cada 2 quadros (aparência igual, arquivo bem menor)
        grao = np.random.default_rng(q // 2).normal(0, 0.028, (H // 2, W // 2)).astype(np.float32)
        quadro = quadro + cv2.resize(grao, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        tela = quadro * somb
        if 11.3 <= tt < 22.55:                                   # o coração também aperta as bordas
            pulso = sum(v * math.exp(-(tt - b) / 0.12) for b, v in BATIDAS if 0 <= tt - b < 0.6)
            tela = tela * (1 - 0.10 * pulso * (1 - somb))
        flash = FLASH[0] <= tt < FLASH[1]
        sai_gancho = 1.0 - min(1.0, max(0.0, (tt - fim_voz - 0.5) / 0.8))   # no fim fica só o rosto dela
        # gancho: entra crescendo de leve no começo
        if flash:
            pass
        elif tt < 0.6:
            g = cv2.resize(gan, None, fx=0.9 + 0.1 * tt / 0.6, fy=0.9 + 0.1 * tt / 0.6)
            gg = np.zeros_like(gan)
            x0 = (W - g.shape[1]) // 2
            gg[:g.shape[0], x0:x0 + g.shape[1]] = g[:gan.shape[0]]
            por(tela, gg, 80 + (gan.shape[0] - g.shape[0]) // 2, min(1.0, tt / 0.4))
        elif sai_gancho > 0:
            por(tela, gan, 80, sai_gancho)
        for tx, a, b, cor in ([] if flash else chunks):                             # legenda: cada bloco entra com um "pop"
            if a - 0.05 <= tt < b:
                chave = (tx, cor)
                if chave not in cache:
                    cache[chave] = texto_rgba([tx], 108, W - 100, [cor], 9)
                leg = cache[chave]
                e = tt - (a - 0.05)
                if e < 0.14:
                    f = 0.82 + 0.18 * (e / 0.14) + 0.05 * math.sin(math.pi * e / 0.14)
                    g = cv2.resize(leg, None, fx=f, fy=f)
                    lg = np.zeros_like(leg)
                    hh, ww = min(g.shape[0], leg.shape[0]), min(g.shape[1], W)
                    y0, x0 = (leg.shape[0] - hh) // 2, (W - ww) // 2
                    lg[y0:y0 + hh, x0:x0 + ww] = g[:hh, (g.shape[1] - ww) // 2:(g.shape[1] - ww) // 2 + ww]
                    leg = lg
                por(tela, leg, 1500)
                break
        if tt > fim_voz + 0.9:                                   # o nome do canal, só no fim, discreto
            por(tela, rotulo, 1760, min(1.0, (tt - fim_voz - 0.9) / 0.6))
        if tt < 0.3:
            tela = tela * (tt / 0.3)
        if tt > DUR - 1.0:
            tela = tela * ((DUR - tt) / 1.0)
        if teste:
            cv2.imwrite(str(TMP / f"teste_{tt:05.2f}.jpg"), (np.clip(tela, 0, 1) * 255).astype(np.uint8))
            continue
        pr.stdin.write((np.clip(tela, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close()
    pr.wait()
    if teste:
        return

    som = TMP / "_audio.wav"
    audio(som)
    saida = TMP / "Rokurokubi_short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(som), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(saida)], check=True)
    video.unlink()
    som.unlink()
    print("ok", saida)


if __name__ == "__main__":
    main()
