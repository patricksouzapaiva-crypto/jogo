"""Cartões no estilo de edição da Lala (fundo amarelo-claro, letra arredondada branca com contorno preto, colagem de
fotos), melhorados: palavras que entram quicando, fotos-adesivo com borda e sombra balançando, brilhos, a Meganzinha
no canto e "pop" a cada palavra. Também desenha as legendas em português no mesmo estilo.

Uso como biblioteca:
    c = Cartao(["nesse vídeo, a gente", "vai ver..."], dur=2.6, mascote="poses_05")
    render_cartoes([c1, c2, ...], "saida.mp4")       # vídeo 1920x1080 30 fps + lista de tempos dos pops
"""
import math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "/tmp/claude-0/outros/videos-da-lala/abertura"
FONTE = f"{BASE}/fontes/Mali-700.ttf"
W, H, FPS = 1920, 1080, 30
AMARELO = (255, 246, 184)
# fundos pastel por clima do cartão (a Lala pediu: "varie as cores de acordo com o que encaixar melhor")
CORES = {"amarelo": (255, 246, 184), "rosa": (255, 214, 232), "lilas": (230, 218, 255), "menta": (208, 245, 226),
         "ceu": (205, 232, 255), "pessego": (255, 221, 196), "creme": (255, 240, 222)}
# cor de cada integrante (etiqueta do nome e tom da legenda)
INTEGRANTES = {"YUNAH": (196, 160, 255), "MINJU": (130, 190, 255), "MOKA": (255, 130, 185), "WONHEE": (110, 215, 170),
               "IROHA": (255, 170, 120)}

import abertura as A   # easing, colar, sprites (estrelas, coração)


def _mistura(c, k):   # escurece um pouco a cor (bolinhas e borda da vinheta)
    return tuple(int(v * k) for v in c)


def fundo_cor(cor=AMARELO):
    im = Image.new("RGBA", (W, H), cor + (255,))
    d = ImageDraw.Draw(im)
    for y in range(0, H + 60, 60):          # bolinhas bem suaves
        for x in range((y // 60) % 2 * 30, W + 60, 60):
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=_mistura(cor, 0.965) + (255,))
    vin = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vin).ellipse((-300, -250, W + 300, H + 250), fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(180))
    escuro = Image.new("RGBA", (W, H), _mistura(cor, 0.9) + (255,))
    return Image.composite(im, escuro, vin)


_FUNDOS = {}


def fundo(nome_ou_cor="amarelo"):
    cor = CORES.get(nome_ou_cor, nome_ou_cor) if isinstance(nome_ou_cor, str) else nome_ou_cor
    if cor not in _FUNDOS:
        _FUNDOS[cor] = fundo_cor(cor)
    return _FUNDOS[cor]


def palavra_img(txt, tam=96, cor=(255, 255, 255, 255), borda=(0, 0, 0, 255), sb=None):
    f = ImageFont.truetype(FONTE, tam)
    sb = sb or max(4, int(tam * 0.085))
    l, t, r, b = f.getbbox(txt, stroke_width=sb)
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (r - l + 20, asc + desc + 2 * sb + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 + sb + asc), txt, font=f, fill=cor, anchor="ls", stroke_width=sb, stroke_fill=borda)
    return im


def adesivo(foto, larg=360, redondo=False, borda=12, rot=0):
    """foto (PIL) -> adesivo com borda branca e sombra"""
    f = foto.convert("RGBA")
    if redondo:
        s = min(f.size); f = f.crop(((f.width - s) // 2, (f.height - s) // 2, (f.width + s) // 2, (f.height + s) // 2))
    f = f.resize((larg, int(f.height * larg / f.width)), Image.LANCZOS)
    m = Image.new("L", f.size, 0); d = ImageDraw.Draw(m)
    (d.ellipse if redondo else (lambda b, fill: d.rounded_rectangle(b, 22, fill=fill)))((0, 0, f.width - 1, f.height - 1), fill=255)
    f.putalpha(m)
    tela = Image.new("RGBA", (f.width + 2 * borda + 40, f.height + 2 * borda + 40), (0, 0, 0, 0))
    mb = Image.new("L", (f.width + 2 * borda, f.height + 2 * borda), 0); db = ImageDraw.Draw(mb)
    (db.ellipse if redondo else (lambda b, fill: db.rounded_rectangle(b, 30, fill=fill)))((0, 0, mb.width - 1, mb.height - 1), fill=255)
    sombra = Image.new("RGBA", tela.size, (0, 0, 0, 0)); sombra.paste((90, 60, 20, 90), (26, 30), mb)
    tela.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    tela.paste((255, 255, 255, 255), (20, 20), mb)
    tela.alpha_composite(f, (20 + borda, 20 + borda))
    return tela.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else tela


class Cartao:
    """linhas de texto que entram palavra a palavra; fotos = [(PIL, x, y, larg, redondo, rot)]; mascote = sprite"""

    def __init__(self, linhas, dur=2.6, tam=96, fotos=(), mascote=None, mascote_pos=(1650, 1060), brilhos=False, y_texto=None,
                 cor="amarelo"):
        self.dur, self.tam, self.cor = dur, tam, cor
        self.linhas = linhas
        self.fotos = [(adesivo(p, lg, red, rot=rot), x, y) for (p, x, y, lg, red, rot) in fotos]
        self.mascote = A.spr(mascote, altura=430) if mascote else None
        self.mascote_pos = mascote_pos
        self.brilhos = brilhos
        f = ImageFont.truetype(FONTE, tam)
        alt = tam * 1.25
        y0 = (y_texto or H / 2) - alt * (len(linhas) - 1) / 2
        self.pals = []   # (img, cx, cy, t_entrada)
        k = 0
        for i, ln in enumerate(linhas):
            ws = ln.split(" ")
            total = f.getlength(ln)
            x = W / 2 - total / 2
            for w in ws:
                lw = f.getlength(w)
                self.pals.append((palavra_img(w, tam), x + lw / 2, y0 + i * alt, 0.15 + k * 0.09))
                x += lw + f.getlength(" ")
                k += 1
        self.pops = [p[3] for p in self.pals]

    def quadro(self, t):
        cena = fundo(self.cor).copy()
        for j, (im, x, y) in enumerate(self.fotos):
            u = A.ease_out_back(A.prog(t, 0.1 + j * 0.12, 0.45 + j * 0.12))
            A.colar(cena, im, x, y + 6 * math.sin(t * 2.2 + j), escala=u, rot=3 * math.sin(t * 1.6 + j * 2))
        if self.mascote:
            u = A.ease_out_back(A.prog(t, 0.3, 0.7))
            mx, my = self.mascote_pos
            A.colar(cena, self.mascote, mx, my + (1 - u) * 450, rot=4 * math.sin(t * 3), ancora="base")
        for im, x, y, te in self.pals:
            u = A.prog(t, te, te + 0.28)
            if u <= 0:
                continue
            A.colar(cena, im, x, y + 4 * math.sin(t * 3 + x / 200), escala=A.ease_out_back(u, 2.4))
        if self.brilhos:
            for k, (dx, dy) in enumerate(((-760, -60), (760, -40), (-700, 120), (720, 140))):
                a = 0.5 + 0.5 * math.sin(t * 6 + k * 1.7)
                A.colar(cena, A.estrelas[k % 2], W / 2 + dx, H / 2 + dy, escala=(0.6 + 0.5 * a) * A.ease_out_back(A.prog(t, 0.2, 0.5)), rot=15 * a)
        # transição: os últimos 0.18 s encolhem um pouquinho (corte "macio" como no CapCut)
        return cena.convert("RGB")


def render_cartoes(cartoes, saida):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", saida],
                          stdin=subprocess.PIPE)
    pops, t0 = [], 0.0
    for c in cartoes:
        for i in range(int(c.dur * FPS)):
            ff.stdin.write(c.quadro(i / FPS).tobytes())
        pops += [t0 + p for p in c.pops]
        t0 += int(c.dur * FPS) / FPS
    ff.stdin.close(); ff.wait()
    return t0, pops


# ---------------------------------------------------------------- legendas no mesmo estilo
def legenda_png(texto, larg_max=1600, tam=62, quem=None, cor_quem=None):
    """PNG transparente 1920x1080 com a legenda embaixo (quebra de linha automática); 'quem' vira uma etiqueta colorida."""
    f = ImageFont.truetype(FONTE, tam)
    palavras, linhas, atual = texto.split(), [], ""
    for p in palavras:
        teste = (atual + " " + p).strip()
        if f.getlength(teste) > larg_max and atual:
            linhas.append(atual); atual = p
        else:
            atual = teste
    linhas.append(atual)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sb = max(4, int(tam * 0.1)); alt = tam * 1.22
    base = INTEGRANTES.get((quem or "").upper())
    cor_quem = cor_quem or (base + (255,) if base else (255, 120, 180, 255))
    # texto: branco puxado para a cor de quem fala (fica legível com o contorno preto)
    cor_txt = tuple(int(255 * 0.72 + v * 0.28) for v in base) + (255,) if base else (255, 255, 255, 255)
    y = H - 70 - alt * (len(linhas) - 1)
    for i, ln in enumerate(linhas):
        d.text((W / 2, y + i * alt), ln, font=f, fill=cor_txt, anchor="ms", stroke_width=sb, stroke_fill=(0, 0, 0, 255))
    if quem:
        fq = ImageFont.truetype(FONTE, int(tam * 0.62))
        l = fq.getlength(quem); x = W / 2 - f.getlength(linhas[0]) / 2
        yq = y - tam * 1.05
        d.rounded_rectangle((x - 16, yq - tam * 0.62, x + l + 16, yq + 12), 18, fill=cor_quem, outline=(0, 0, 0, 255), width=4)
        d.text((x, yq), quem, font=fq, fill=(255, 255, 255, 255), anchor="ls", stroke_width=3, stroke_fill=(0, 0, 0, 255))
    return im
