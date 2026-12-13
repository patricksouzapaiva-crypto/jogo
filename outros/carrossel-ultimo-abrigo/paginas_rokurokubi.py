"""Carrossel completo (6 páginas) da Rokurokubi para o Instagram do Último Abrigo.

Páginas 1 e 2 vêm de capa_rokurokubi.py (a capa com o pescoço que atravessa). As páginas 3 a 6 contam a
lenda com as gravuras do short (03, 05, 07, 12), em quadros com zoom lento, texto no mesmo estilo e as
mesmas luzes vivas (hitodama, poeira, lamparinas tremendo).

Uso: python3 paginas_rokurokubi.py PASTA_IMAGENS PASTA_SAIDA [--video]
Saídas: pagina_01..06.png; com --video também pagina_01..06.mp4 (um vídeo por página, para postar como
carrossel de vídeos) e carrossel_completo.mp4 (prévia passando por todas as páginas).
"""
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
_e = importlib.util.spec_from_file_location("capa_rok", AQUI / "capa_rokurokubi.py")
C = importlib.util.module_from_spec(_e)
_e.loader.exec_module(C)

PW, PH = C.PW, C.PH
OURO, CREME = C.OURO, C.CREME
SERIFA, ANTON, SCRIPT = C.SERIFA, C.ANTON, C.SCRIPT
FPS = 30


def fonte(f, s):
    return ImageFont.truetype(f, s)


def fundo_de(img):
    s = max(PW / img.width, PH / img.height)
    f = img.convert("RGB").resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    f = f.crop(((f.width - PW) // 2, (f.height - PH) // 2, (f.width - PW) // 2 + PW, (f.height - PH) // 2 + PH))
    f = np.asarray(f.filter(ImageFilter.GaussianBlur(22)), np.float32) / 255
    yy, xx = np.mgrid[0:PH, 0:PW]
    vin = np.clip(1 - 0.6 * (((xx / PW) - 0.5) ** 2 * 2.2 + (yy / PH - 0.45) ** 2 * 2.0), 0, 1)
    return f * 0.40 * vin[..., None] * np.array([0.85, 0.92, 1.08])


class Pagina:
    """uma página: fundo, quadro com a gravura (zoom lento), textos por cima e luzes"""

    def __init__(self, n, img, quadro, foco, zoom=(1.0, 1.10), lampadas=(), hito=()):
        self.n, self.img = n, img.convert("RGB")
        self.quadro, self.foco, self.zoom = quadro, foco, zoom
        self.lampadas = lampadas          # posições (u, v) na gravura com chama/brilho quente
        self.hito = hito                  # (x, y, raio, fase) na página
        self.fundo = fundo_de(self.img)
        self.texto = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        x0, y0, x1, y1 = quadro
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=26, fill=255)
        self.mascara = np.asarray(m, np.float32)[..., None] / 255
        # sombra do quadro e moldura (no fundo)
        sb = Image.new("L", (PW, PH), 0)
        ImageDraw.Draw(sb).rounded_rectangle((x0 + 14, y0 + 22, x1 + 14, y1 + 22), radius=30, fill=200)
        sb = np.asarray(sb.filter(ImageFilter.GaussianBlur(22)), np.float32)[..., None] / 255
        self.fundo = self.fundo * (1 - 0.75 * sb)
        self.moldura = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        ImageDraw.Draw(self.moldura).rounded_rectangle((x0 - 1, y0 - 1, x1, y1), radius=27, outline=CREME + (150,),
                                                       width=2)
        self.cabecalho()

    def cabecalho(self):
        d = ImageDraw.Draw(self.texto)
        fp = fonte(SERIFA, 26)
        d.rounded_rectangle((PW / 2 - 60, 50, PW / 2 + 60, 90), radius=20, outline=CREME + (120,), width=2)
        t = f"{self.n:02d} / 06"
        d.text(((PW - d.textlength(t, font=fp)) / 2, 54), t, font=fp, fill=CREME + (200,))
        d.rounded_rectangle((22, 22, PW - 22, PH - 22), radius=34, outline=CREME + (70,), width=2)

    def linhas(self, y, itens, x=None, centro=False, sombra=True):
        """itens: (texto, fonte, cor); devolve o y final"""
        cam = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(cam)
        for txt, fo, cor in itens:
            if txt:
                xx = (PW - d.textlength(txt, font=fo)) / 2 if centro else x
                d.text((xx, y), txt, font=fo, fill=cor)
            y += int(fo.size * 1.32)
        if sombra:
            s = cam.split()[-1].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.8)
            self.texto.alpha_composite(Image.merge("RGBA", [Image.new("L", (PW, PH), 0)] * 3 + [s]))
        self.texto.alpha_composite(cam)
        return y

    def gravura(self, t, dur):
        x0, y0, x1, y1 = self.quadro
        w, h = x1 - x0, y1 - y0
        u = min(1.0, t / dur)
        u = u * u * (3 - 2 * u)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * u
        iw, ih = self.img.size
        s = max(w / iw, h / ih) * z
        cw, ch = w / s, h / s                                   # recorte na gravura
        cx = np.clip(self.foco[0] * iw, cw / 2, iw - cw / 2)
        cy = np.clip(self.foco[1] * ih, ch / 2, ih - ch / 2)
        M = np.array([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]], np.float32)
        if not hasattr(self, "_arr"):
            self._arr = np.asarray(self.img, np.float32) / 255
        out = cv2.warpAffine(self._arr, M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REFLECT)
        return out, (M, x0, y0)

    def render(self, t, dur=6.0):
        arr = self.fundo.copy()
        x0, y0, x1, y1 = self.quadro
        g, (M, ox, oy) = self.gravura(t, dur)
        # lamparinas da gravura: brilho quente que treme
        fl = 1 + 0.10 * math.sin(t * 12.7) + 0.07 * math.sin(t * 7.9 + 1) + 0.04 * math.sin(t * 21.3)
        for (u, v, r) in self.lampadas:
            px = M[0, 0] * u * self.img.width + M[0, 2]
            py = M[1, 1] * v * self.img.height + M[1, 2]
            C.somar(g, luz((255, 170, 80), r), (px, py), 0.55 * fl)
        g = np.clip(g, 0, 1)
        arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1 - self.mascara) + g * self.mascara
        cam = sobre(arr, self.moldura)
        cam = sobre(cam, self.texto)
        poeira(cam, t, self.n)
        for (x, y, r, f) in self.hito:
            dx = 24 * math.sin(t * 0.55 + f) + 9 * math.sin(t * 1.3 + 2 * f)
            dy = 20 * math.sin(t * 0.42 + 1.7 * f) - 5 * t
            C.somar(cam, luz((125, 190, 255), r), (x + dx, y + dy), 0.75 + 0.25 * math.sin(t * 1.9 + f))
        return cam


_cache = {}


def luz(cor, r):
    k = (cor, int(r * 2))
    if k not in _cache:
        _cache[k] = C.brilho(int(r * 6) | 1, cor, r)
    return _cache[k]


def sobre(arr, rgba):
    a = np.asarray(rgba, np.float32) / 255
    return arr * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


_rp = np.random.default_rng(11)
POEIRA = {n: [(_rp.uniform(0, PW), _rp.uniform(0, PH), _rp.uniform(2, 4.5), _rp.uniform(8, 24), _rp.uniform(0, 6.3))
              for _ in range(55)] for n in range(3, 7)}


def poeira(arr, t, n):
    for x, y, r, v, f in POEIRA[n]:
        yy = (y - v * t) % PH
        xx = x + 8 * math.sin(t * 0.8 + f)
        C.somar(arr, luz((255, 220, 170), r), (xx, yy), 0.5 + 0.5 * math.sin(t * 2.6 + f))


# ------------------------------------------------------------------ as páginas 3 a 6
def paginas(pasta):
    im = lambda k: Image.open(pasta / f"{k:02d}.png")
    f_corpo, f_ouro = fonte(SERIFA, 46), fonte(SERIFA, 58)
    ps = []

    # 03: a pousada e a dona que não levanta os olhos
    p = Pagina(3, im(3), (80, 130, PW - 80, 840), (0.62, 0.55), (1.02, 1.12),
               hito=[(140, 980, 44, 0.4), (960, 1180, 36, 2.2)])
    p.linhas(900, [("Contam que um viajante parou", f_corpo, CREME),
                   ("numa pousada de estrada,", f_corpo, CREME),
                   ("no velho Japão.", f_corpo, CREME)], x=110)
    p.linhas(1110, [("A dona era jovem...", f_ouro, OURO), ("e nunca levantava os olhos.", fonte(SERIFA, 44), OURO)], x=110)
    ps.append(p)

    # 04: o som de madrugada e a sombra no papel da porta
    p = Pagina(4, im(5), (80, 470, PW - 80, PH - 80), (0.5, 0.42), (1.0, 1.12),
               lampadas=[(0.44, 0.64, 120)], hito=[(950, 180, 40, 1.1)])
    p.linhas(130, [("De madrugada, ele acordou", f_corpo, CREME), ("com um som baixinho:", f_corpo, CREME)], x=110)
    fa = fonte(ANTON, 124)
    p.linhas(275, [("LAP… LAP… LAP…", fa, OURO)], centro=True)
    ps.append(p)

    # 05: o pescoço sobe
    p = Pagina(5, im(7), (80, 130, PW - 80, 930), (0.5, 0.52), (1.10, 1.0),
               lampadas=[(0.50, 0.72, 90)], hito=[(170, 1060, 40, 3.0), (980, 1000, 30, 4.4)])
    p.linhas(985, [("O pescoço dela saía do travesseiro", fonte(SERIFA, 42), CREME),
                   ("e subia, subia...", f_ouro, OURO)], x=110)
    p.linhas(1150, [("Lá em cima, a cabeça lambia", fonte(SERIFA, 38), CREME + (215,)),
                    ("o óleo da lamparina.", fonte(SERIFA, 38), CREME + (215,))], x=110)
    ps.append(p)

    # 06: de manhã, a pergunta — e o chamado para seguir
    p = Pagina(6, im(12), (80, 130, PW - 80, 760), (0.5, 0.40), (1.0, 1.10),
               hito=[(130, 820, 40, 0.9), (960, 760, 34, 2.7)])
    p.linhas(790, [("De manhã, ela serviu o chá", f_corpo, CREME), ("e perguntou, baixinho:", f_corpo, CREME)],
             centro=True)
    fs = fonte(SCRIPT, 76)
    p.linhas(925, [("“O senhor dormiu bem…", fs, OURO), ("ou ficou olhando?”", fs, OURO)], centro=True)
    d = ImageDraw.Draw(p.texto)
    d.line((PW / 2 - 160, 1150, PW / 2 + 160, 1150), fill=CREME + (90,), width=2)
    p.linhas(1168, [("Siga @ultimoabrigo", fonte(SERIFA, 40), CREME),
                    ("e manda pra quem dorme de luz acesa.", fonte(SERIFA, 30), CREME + (200,))], centro=True)
    ps.append(p)
    return ps


# ------------------------------------------------------------------ saída
def gravar(caminho, quadros, total):
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{PW}x{PH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(caminho)], stdin=subprocess.PIPE)
    for q in range(total):
        pr.stdin.write((np.clip(quadros(q / FPS), 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close()
    pr.wait()


def main(pasta, saida, video=False):
    pasta, saida = Path(pasta), Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    capa, chama = C.montar(pasta)

    def capa_em(t):
        a = capa.copy()
        C.luzes(a, t, chama)
        return a

    ps = paginas(pasta)

    def pagina_em(k, t, dur=6.0):          # k = 1..6
        if k <= 2:
            return capa_em(t)[:, (k - 1) * PW:k * PW]
        return ps[k - 3].render(t, dur)

    for k in range(1, 7):
        Image.fromarray((np.clip(pagina_em(k, 2.0), 0, 1) * 255).astype(np.uint8)).save(
            saida / f"pagina_{k:02d}.png", optimize=True)
    print("ok imagens", saida, flush=True)
    if not video:
        return

    DUR = 6.0
    for k in range(1, 7):
        gravar(saida / f"pagina_{k:02d}.mp4", lambda t, k=k: pagina_em(k, t, DUR), int(DUR * FPS))
        print("ok", f"pagina_{k:02d}.mp4", flush=True)

    # prévia: passa por todas as páginas com o arrastar do Instagram
    PARA, ARR = 3.4, 0.7
    total = 6 * PARA + 5 * ARR

    def previa(t):
        k = min(5, int(t // (PARA + ARR)))
        r = t - k * (PARA + ARR)
        u = 0.0 if r < PARA else (r - PARA) / ARR
        u = 1 - (1 - min(u, 1)) ** 3 if u > 0 else 0.0
        a = pagina_em(k + 1, t, total)
        if u <= 0 or k == 5:
            return a
        b = pagina_em(k + 2, t, total)
        x = int(round(u * PW))
        return np.concatenate([a, b], 1)[:, x:x + PW]

    gravar(saida / "carrossel_completo.mp4", previa, int(total * FPS))
    print("ok carrossel_completo.mp4", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--video" in sys.argv)
