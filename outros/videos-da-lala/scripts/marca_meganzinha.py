"""Marca d'água / logo do canal, refeito a partir da imagem que a Lala usa:
"vixi é a" pequeno em cima, "Meganzinha" grande, letras brancas gordinhas (fonte Gluten 900, a mais
parecida livre), sombra escura deslocada para baixo-esquerda, coelhinho de pelúcia à esquerda,
cereja holográfica à direita e enfeites ".*°9❄+‿⁀" brilhando embaixo.

Tudo desenhado aqui (o coelho e a cereja são desenhos nossos, não recortes).
Se a imagem original for enviada, dá para trocar os desenhos por ela: ver COELHO_ARQ / CEREJA_ARQ.

As camadas ficam separadas para animar: texto_linhas(), coelho(), cereja(), enfeites().
uso (teste): python3 marca_meganzinha.py [saida.png]
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

BASE = "/tmp/claude-0/outros/videos-da-lala/abertura"
FONTE = f"{BASE}/fontes/Gluten-900.ttf"
SIMB = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
COELHO_ARQ = f"{BASE}/src/marca_coelho.png"     # opcional (recorte da imagem original)
CEREJA_ARQ = f"{BASE}/src/marca_cereja.png"
SOMBRA = (12, 22, 16)


def palavra(txt, tam, track=-0.06, cortar=True):
    """Uma palavra/linha: letras brancas com leve sobreposição + sombra dura deslocada (baixo-esquerda)."""
    f = ImageFont.truetype(FONTE, tam)
    asc, desc = f.getmetrics()
    letras, x = [], 0
    for ch in txt:
        letras.append((x, ch))
        x += f.getlength(ch) + tam * track
    w, h = int(x + tam * 0.6), asc + desc + int(tam * 0.5)
    pad = int(tam * 0.25)
    branco = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    d = ImageDraw.Draw(branco)
    for lx, ch in letras:
        d.text((pad + lx, pad + asc), ch, font=f, fill=255, anchor="ls")
    # sombra: duas camadas (a dura e uma mais suave e mais longe)
    dx, dy = -int(tam * 0.09), int(tam * 0.075)
    out = Image.new("RGBA", branco.size, (0, 0, 0, 0))
    suave = ImageChops.offset(branco, int(dx * 1.8), int(dy * 1.8)).filter(ImageFilter.GaussianBlur(tam * 0.04))
    s2 = Image.new("RGBA", branco.size, SOMBRA + (0,)); s2.putalpha(suave.point(lambda v: v * 0.45))
    out.alpha_composite(s2)
    dura = ImageChops.offset(branco, dx, dy).filter(ImageFilter.GaussianBlur(1.2))
    s1 = Image.new("RGBA", branco.size, SOMBRA + (0,)); s1.putalpha(dura.point(lambda v: v * 0.9))
    out.alpha_composite(s1)
    b = Image.new("RGBA", branco.size, (255, 255, 255, 0)); b.putalpha(branco.filter(ImageFilter.GaussianBlur(0.6)))
    out.alpha_composite(b)
    return out.crop(out.getbbox()) if cortar else out


def letras_soltas(txt, tam, track=-0.06):
    """Cada letra num quadro próprio, com (dx, dy) do centro do quadro em relação ao centro da palavra
    inteira já recortada (assim o logo animado termina exatamente igual ao parado)."""
    f = ImageFont.truetype(FONTE, tam)
    asc, desc = f.getmetrics()
    pad = int(tam * 0.25)
    inteira = palavra(txt, tam, track, cortar=False)
    bx = inteira.getbbox()
    bcx, bcy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
    out, x = [], 0
    for ch in txt:
        if ch != " ":
            im = palavra(ch, tam, 0, cortar=False)
            out.append((x + im.width / 2 - bcx, im.height / 2 - bcy, im))
        x += f.getlength(ch) + tam * track
    return out


def brilho_texto(txt, tam, glow=10):
    f = ImageFont.truetype(SIMB, tam)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("L", (r - l + glow * 6, b - t + glow * 6), 0)
    ImageDraw.Draw(im).text((glow * 3 - l, glow * 3 - t), txt, font=f, fill=255)
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    g = im.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: min(255, v * 2.2))
    out.putalpha(ImageChops.lighter(g.point(lambda v: v * 0.7), im))
    return out


def enfeites():
    """Linha de símbolos embaixo à esquerda + '+' e '°' soltos no meio (como na marca)."""
    return {"linha": brilho_texto(".*°9❄+‿⁀", 92), "mais": brilho_texto("+", 70), "grau": brilho_texto("°", 60)}


# ---------------- coelhinho de pelúcia ----------------
def _sombreado(mascara, cor, luz=(0.35, 0.3), forca=0.22):
    """Pinta a máscara com volume: claro em cima-esquerda, mais escuro nas bordas."""
    w, h = mascara.size
    yy, xx = np.mgrid[0:h, 0:w]
    bx = mascara.getbbox() or (0, 0, w, h)
    cx, cy = bx[0] + (bx[2] - bx[0]) * luz[0], bx[1] + (bx[3] - bx[1]) * luz[1]
    r = np.hypot(xx - cx, yy - cy) / max(bx[2] - bx[0], bx[3] - bx[1])
    borda = np.asarray(mascara.filter(ImageFilter.GaussianBlur(w * 0.03)), np.float32) / 255
    k = (1 - forca * r - 0.25 * (1 - borda)).clip(0.55, 1.05)
    rgb = (np.array(cor, np.float32)[None, None, :] * k[..., None]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(rgb).convert("RGBA")
    im.putalpha(mascara)
    return im


def coelho(alt=310):
    if os.path.exists(COELHO_ARQ):
        im = Image.open(COELHO_ARQ).convert("RGBA")
        return im.resize((int(im.width * alt / im.height), alt), Image.LANCZOS)
    S = 4; W, H = 260 * S, 300 * S
    tela = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def oval(box, cor=(250, 248, 244), luz=(0.35, 0.3), forca=0.25, rot=0):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([v * S for v in box], fill=255)
        if rot:
            c = ((box[0] + box[2]) / 2 * S, (box[1] + box[3]) / 2 * S)
            m = m.rotate(rot, center=c, resample=Image.BICUBIC)
        tela.alpha_composite(_sombreado(m, cor, luz, forca))
    oval((40, 150, 220, 295))                         # corpo
    oval((30, 250, 105, 298), forca=0.2)              # pé esq
    oval((155, 250, 230, 298), forca=0.2)             # pé dir
    oval((12, 40, 70, 230), rot=-12, forca=0.3)       # orelha caída esq
    oval((190, 40, 248, 230), rot=12, forca=0.3)
    oval((22, 70, 58, 200), cor=(250, 228, 228), rot=-12, forca=0.15)  # dentro da orelha
    oval((202, 70, 238, 200), cor=(250, 228, 228), rot=12, forca=0.15)
    oval((45, 25, 215, 175))                          # cabeça
    d = ImageDraw.Draw(tela)
    for ex in (100, 160):                              # olhinhos
        d.ellipse(((ex - 6) * S, 100 * S, (ex + 6) * S, 114 * S), fill=(40, 30, 35))
        d.ellipse(((ex - 3) * S, 102 * S, (ex) * S, 106 * S), fill=(255, 255, 255))
    d.ellipse((122 * S, 118 * S, 138 * S, 128 * S), fill=(245, 150, 165))   # nariz rosa
    d.arc((112 * S, 122 * S, 130 * S, 138 * S), 20, 160, fill=(170, 130, 130), width=S * 2)
    d.arc((130 * S, 122 * S, 148 * S, 138 * S), 20, 160, fill=(170, 130, 130), width=S * 2)
    for ex in (80, 180):                               # bochechas
        b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(b).ellipse(((ex - 14) * S, 122 * S, (ex + 14) * S, 138 * S), fill=(255, 170, 180, 120))
        tela.alpha_composite(b.filter(ImageFilter.GaussianBlur(4 * S)))
    laco = (222, 196, 140)                             # laço dourado no pescoço
    d.polygon([(130 * S, 172 * S), (88 * S, 150 * S), (92 * S, 196 * S)], fill=laco)
    d.polygon([(130 * S, 172 * S), (172 * S, 150 * S), (168 * S, 196 * S)], fill=laco)
    d.polygon([(124 * S, 176 * S), (104 * S, 225 * S), (116 * S, 228 * S), (130 * S, 182 * S)], fill=(205, 176, 120))
    d.polygon([(136 * S, 176 * S), (156 * S, 225 * S), (144 * S, 228 * S), (130 * S, 182 * S)], fill=(205, 176, 120))
    d.ellipse((120 * S, 162 * S, 140 * S, 182 * S), fill=(235, 210, 155))
    tela = tela.resize((W // S, H // S), Image.LANCZOS)
    # sombrinha no chão
    return tela.resize((int(tela.width * alt / tela.height), alt), Image.LANCZOS)


# ---------------- cereja holográfica ----------------
def holo(w, h, fase=0.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / w * 1.2 + yy / h * 0.8 + fase) * math.tau
    cores = np.stack([200 + 55 * np.sin(t), 170 + 70 * np.sin(t + 2.1), 235 + 20 * np.sin(t + 4.2)], -1)
    return Image.fromarray(cores.clip(0, 255).astype(np.uint8)).convert("RGBA")


def cereja(alt=300, fase=0.0):
    if os.path.exists(CEREJA_ARQ):
        im = Image.open(CEREJA_ARQ).convert("RGBA")
        return im.resize((int(im.width * alt / im.height), alt), Image.LANCZOS)
    S = 3; W, H = 300 * S, 340 * S
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((20 * S, 175 * S, 135 * S, 290 * S), fill=255)            # bolinha esq
    d.ellipse((120 * S, 165 * S, 240 * S, 285 * S), fill=255)           # bolinha dir
    for a in range(40):   # cabinhos curvos que se juntam no alto
        u = a / 39
        d.ellipse([(78 + (150 - 78) * u + 40 * math.sin(u * math.pi) - 7) * S, (180 - 158 * u - 7) * S, (78 + (150 - 78) * u + 40 * math.sin(u * math.pi) + 7) * S, (180 - 158 * u + 7) * S], fill=255)
        d.ellipse([(182 - 32 * u - 7) * S, (170 - 148 * u - 7) * S, (182 - 32 * u + 7) * S, (170 - 148 * u + 7) * S], fill=255)
    m = ImageChops.offset(m, 20 * S, 20 * S).filter(ImageFilter.GaussianBlur(2 * S))
    cor = holo(W, H, fase)
    # volume: brilho branco no alto das bolinhas, borda lilás
    luz = Image.new("L", (W, H), 0); dl = ImageDraw.Draw(luz)
    dl.ellipse((40 * S, 190 * S, 80 * S, 220 * S), fill=255); dl.ellipse((145 * S, 180 * S, 190 * S, 212 * S), fill=255)
    dl.line([(105 * S, 70 * S), (138 * S, 30 * S)], fill=220, width=4 * S)
    luz = ImageChops.offset(luz, 20 * S, 20 * S).filter(ImageFilter.GaussianBlur(7 * S))
    cor = Image.composite(Image.new("RGBA", (W, H), (255, 255, 255, 255)), cor, luz)
    borda = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(27))).filter(ImageFilter.GaussianBlur(2 * S))
    cor = Image.composite(Image.new("RGBA", (W, H), (150, 110, 230, 255)), cor, borda.point(lambda v: v * 0.6))
    cor.putalpha(m)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (190, 200, 255, 0)); glow.putalpha(m.filter(ImageFilter.GaussianBlur(14 * S)).point(lambda v: v * 0.8))
    out.alpha_composite(glow); out.alpha_composite(cor)
    # estrelinha de brilho em cima da bolinha direita
    st = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(st)
    cx, cy, r = 205 * S, 200 * S, 26 * S
    ds.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
                (cx, cy + r), (cx - r * 0.22, cy + r * 0.22), (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], fill=255)
    st = ImageChops.offset(st, 20 * S, 20 * S)
    stw = Image.new("RGBA", (W, H), (255, 255, 255, 0)); stw.putalpha(ImageChops.lighter(st, st.filter(ImageFilter.GaussianBlur(5 * S))))
    out.alpha_composite(stw)
    out = out.resize((W // S, H // S), Image.LANCZOS)
    return out.resize((int(out.width * alt / out.height), alt), Image.LANCZOS)


# posições relativas ao centro do logo (logo ~1500 px de largura em 1920x1080)
LAYOUT = {"linha1": (-150, -135), "linha2": (0, 40), "coelho": (-835, 95), "cereja": (845, 35),
          "enfeite_linha": (-440, 235), "mais": (60, 205), "grau": (-20, 125)}
TAM1, TAM2 = 140, 235


def montar(fundo, cx, cy, escala=1.0):
    """Logo parado completo (para teste/miniatura)."""
    def por(im, dx, dy):
        im = im.resize((int(im.width * escala), int(im.height * escala)), Image.LANCZOS)
        fundo.alpha_composite(im, (int(cx + dx * escala - im.width / 2), int(cy + dy * escala - im.height / 2)))
    e = enfeites()
    por(e["linha"], *LAYOUT["enfeite_linha"]); por(e["grau"], *LAYOUT["grau"]); por(e["mais"], *LAYOUT["mais"])
    por(palavra("Meganzinha", TAM2), *LAYOUT["linha2"])
    por(palavra("vixi é a", TAM1), *LAYOUT["linha1"])
    por(coelho(), *LAYOUT["coelho"])
    por(cereja(), *LAYOUT["cereja"])
    return fundo


if __name__ == "__main__":
    saida = sys.argv[1] if len(sys.argv) > 1 else f"{BASE}/marca_teste.png"
    im = Image.new("RGBA", (1920, 1080), (52, 114, 82, 255))
    montar(im, 960, 520)
    im.convert("RGB").save(saida)
    print(saida)
