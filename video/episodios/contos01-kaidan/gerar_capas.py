"""Contos do Abrigo #1 (Kaidan) — capas 1280×720 (03/12, sai dom 06/12). As gravuras ukiyo-e do usuário (kc1/kc2) +
gancho em Anton (branco + vermelho) do lado escuro, e a marca da série em cima ("CONTOS DO ABRIGO · 怪談").
A: a Okiku no poço — "ELA CONTA / ATÉ NOVE."   B: a Yuki-onna — "NUNCA CONTE / O QUE VIU."
Uso: python3 gerar_capas.py → /tmp/claude-0/kaidan/capas/"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
AQUI = Path(__file__).parent; DRV = Path("/tmp/claude-0/kaidan/drive"); SAI = Path("/tmp/claude-0/kaidan/capas")
SAI.mkdir(parents=True, exist_ok=True)
FONTES = AQUI.parents[1] / "painel" / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
SHIPPORI = next((str(p) for p in FONTES.glob("Shippori*") if p.suffix in (".ttf", ".otf")), None)
W, H = 1280, 720; VERM, BR = (215, 28, 24), (246, 238, 222)


def base(arq, cx=0.5, cy=0.5, zoom=1.0, lado="esq", contraste=1.2, brilho=1.0):
    im = Image.open(DRV / arq).convert("RGB"); im = im.crop((16, 16, im.width - 16, im.height - 16))  # a borda de papel
    e = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    x0 = int(min(max(0, cx * im.width - W / 2), im.width - W)); y0 = int(min(max(0, cy * im.height - H / 2), im.height - H))
    im = ImageEnhance.Brightness(ImageEnhance.Contrast(im.crop((x0, y0, x0 + W, y0 + H))).enhance(contraste)).enhance(brilho)
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    g = np.clip((0.55 - x) / 0.35, 0, 1) if lado == "esq" else np.clip((x - 0.45) / 0.35, 0, 1)
    a *= 1 - 0.85 * g ** 1.2
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.4 * np.clip(((xx - W / 2) / W) ** 2 * 2 + ((yy - H / 2) / H) ** 2 * 2 - 0.2, 0, 1)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA")


def texto(im, linhas, x, y, tam):
    cam = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for l, c in zip(linhas, [BR, VERM]):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W * 0.5: t -= 4
        f = ImageFont.truetype(ANTON, t)
        d.text((x, y), l, font=f, fill=c + (255,), stroke_width=7, stroke_fill=(5, 2, 2, 255)); y += int(t * 1.05)
    # a marca da série, pequena, em cima
    fm = ImageFont.truetype(SHIPPORI or ANTON, 40)
    d.text((x, 70), "怪談 · CONTOS DO ABRIGO" if SHIPPORI else "CONTOS DO ABRIGO", font=fm, fill=BR + (230,),
           stroke_width=3, stroke_fill=(5, 2, 2, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 220), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(cam); return im


for nome, arq, kw, linhas in (("A_okiku", "kc1_capa_okiku.png", dict(cx=0.55, zoom=1.03, brilho=1.05), ["ELA CONTA", "ATÉ NOVE."]),
                              ("B_yukionna", "kc2_capa_yukionna.png", dict(cx=0.55, zoom=1.03, brilho=1.05), ["NUNCA CONTE", "O QUE VIU."])):
    im = texto(base(arq, **kw), linhas, 60, 200, 175)
    im.convert("RGB").save(SAI / f"capa_{nome}.jpg", quality=93); print("ok", nome)
