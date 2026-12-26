"""Contos do Abrigo #5 (As Coisas Esquecidas) — cópia do #4 aprovado, com a CHUVA do #2 no lugar da neve e o selo
"SOM DE CHUVA · JAPÃO ANTIGO". As capas do usuário (KC1–KC3, 1280×720) entram sem ampliar.
A: o quimono em chamas voando (KC1) · B: o desfile dos objetos (KC2) · C: a moça e o jovem no espelho (KC3).
--- texto do #4 ---
Contos do Abrigo #4 (A Última Noite do Ano) — cópia do #3 aprovado; selo "ÚLTIMA NOITE DO ANO · JAPÃO ANTIGO".
--- texto do #3 ---
Contos do Abrigo #3 (noites de neve) — 3 capas 1280×720 para o teste A/B/C do YouTube (sai dom 20/12).
Cópia do gerar_capas.py do #2 (aprovado), com NEVE caindo no lugar da chuva e o selo "VENTO E NEVE · JAPÃO ANTIGO".
A: a mulher de gelo na porta (KC1) · B: a mãe com o bebê na cascata congelada (KC2) · C: os seis Jizō de chapéu (KC3).
--- texto original do #2 ---
Mesma fórmula do #1 (gerar_capas.py do Kaidan): o gênero escrito grande ("HISTÓRIAS DE TERROR / PARA DORMIR"),
o número de histórias, chuva na imagem e o selo "SOM DE CHUVA · JAPÃO ANTIGO". A gravura fica à direita e o lado
esquerdo escurece para o texto. Quando a figura cairia sob o texto, a gravura é empurrada para a direita (desloca) ou espelhada.
A: o rosto na xícara (K03) · B: O-Sono se apagando diante do gaveteiro (K25) · C: a fileira de velas (K00b).
Uso: python3 gerar_capas.py → previas/contos02/capas/ (fora do git)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
AQUI = Path(__file__).parent; RAIZ = AQUI.parents[2]
IMG = Path("/tmp/claude-0/contos5/k_orig"); SAI = RAIZ / "previas" / "contos05" / "capas"; SAI.mkdir(parents=True, exist_ok=True)
FONTES = RAIZ / "video" / "painel" / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
SHIPPORI = str(FONTES / "ShipporiMincho-800.ttf")
W, H = 1280, 720; VERM, BR, LUA = (220, 30, 26), (246, 240, 228), (178, 214, 240)


def base(arq, cx=0.5, cy=0.5, zoom=1.0, contraste=1.2, brilho=1.0, espelho=False, desloca=0):
    im = Image.open(IMG / arq).convert("RGB"); im = im.crop((16, 16, im.width - 16, im.height - 16))
    if espelho: im = ImageOps.mirror(im)
    e = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    x0 = int(min(max(0, cx * im.width - W / 2), im.width - W)); y0 = int(min(max(0, cy * im.height - H / 2), im.height - H))
    im = ImageEnhance.Brightness(ImageEnhance.Contrast(im.crop((x0, y0, x0 + W, y0 + H))).enhance(contraste)).enhance(brilho)
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    if desloca:  # empurra a gravura para a direita; a faixa que sobra à esquerda é a borda esticada e borrada
        a = np.concatenate([np.repeat(a[:, :1], desloca, axis=1), a[:, :W - desloca]], axis=1)
        a[:, :desloca + 40] = np.asarray(Image.fromarray(a[:, :desloca + 40].astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)
    a *= 1 - 0.88 * np.clip((0.62 - x) / 0.40, 0, 1) ** 1.1
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.4 * np.clip(((xx - W / 2) / W) ** 2 * 2 + ((yy - H / 2) / H) ** 2 * 2 - 0.2, 0, 1)
    a = a * v[..., None]
    rng = np.random.default_rng(7); chuva = Image.new("L", (W, H), 0); d = ImageDraw.Draw(chuva)   # a chuva do #2
    for _ in range(900):
        x1, y1, n = rng.uniform(-100, W), rng.uniform(-60, H), rng.uniform(18, 46)
        d.line([(x1, y1), (x1 + n * 0.28, y1 + n)], fill=int(rng.uniform(40, 110)), width=1)
    c = np.asarray(chuva.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[..., None] / 255
    a = a + (215 - a) * c * 0.55
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def caber(d, txt, fonte, tam, larg):
    while d.textlength(txt, font=ImageFont.truetype(fonte, tam)) > larg: tam -= 2
    return ImageFont.truetype(fonte, tam)


def textos(im, x=56):
    cam = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); larg = 640
    pr = dict(stroke_width=6, stroke_fill=(4, 3, 6, 255))
    d.text((x, 40), "怪談 · CONTOS DO ABRIGO #5", font=ImageFont.truetype(SHIPPORI, 34), fill=BR + (225,),
           stroke_width=3, stroke_fill=(4, 3, 6, 255))
    f5 = ImageFont.truetype(ANTON, 200); d.text((x, 92), "5", font=f5, fill=VERM + (255,), **pr)
    x5 = x + d.textlength("5", font=f5) + 22
    f1 = caber(d, "HISTÓRIAS", ANTON, 96, larg - (x5 - x)); f2 = caber(d, "DE TERROR", ANTON, 96, larg - (x5 - x))
    d.text((x5, 112), "HISTÓRIAS", font=f1, fill=BR + (255,), **pr)
    d.text((x5, 112 + int(f1.size * 1.08)), "DE TERROR", font=f2, fill=VERM + (255,), **pr)
    fd = caber(d, "PARA DORMIR", ANTON, 190, larg); yd = 352
    d.text((x, yd), "PARA DORMIR", font=fd, fill=LUA + (255,), **pr)
    fs = ImageFont.truetype(ANTON, 44); s = "SOM DE CHUVA  ·  JAPÃO ANTIGO"; ys = yd + int(fd.size * 1.18)
    ws = d.textlength(s, font=fs)
    d.rounded_rectangle((x, ys, x + ws + 44, ys + 66), radius=33, fill=(10, 18, 30, 235), outline=LUA + (255,), width=3)
    d.text((x + 22, ys + 4), s, font=fs, fill=BR + (255,))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 210), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(cam); return im


for nome, arq, kw in (("A_quimono_em_chamas", "KC1.png", dict(cx=0.5, zoom=1.0, desloca=180, brilho=1.10)),
                      ("B_objetos_desfile", "KC2.png", dict(cx=0.62, zoom=1.12, brilho=1.08)),
                      ("C_espelho", "KC3.png", dict(cx=0.70, zoom=1.12, brilho=1.08))):
    textos(base(arq, **kw)).convert("RGB").save(SAI / f"capa_{nome}.jpg", quality=93); print("ok", nome)
