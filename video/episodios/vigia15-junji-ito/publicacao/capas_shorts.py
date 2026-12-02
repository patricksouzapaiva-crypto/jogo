"""Capas dos 6 Shorts do Junji Ito (02/12): 1080×1920, o quadro mais forte de cada Short em tela cheia + o gancho
(Anton, branco + vermelho, contorno preto) no terço de baixo, onde a UI do YouTube não cobre. Sem rosto cortado.
Uso: python3 capas_shorts.py → /tmp/claude-0/ji/shorts/capa_short_N.jpg"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; DRV = Path("/tmp/claude-0/ji/drive"); SAI = Path("/tmp/claude-0/ji/shorts")
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H = 1080, 1920; VERM, BR = (225, 20, 24), (250, 246, 238)

CAPAS = {   # imagem, centro x (fração), zoom, linhas
    1: ("fresta_casas_antigas", 0.72, 1.0, ["A CASA DO LADO", "SÓ TEM UMA", "JANELA."]),
    2: ("N06_vara_vidro_dentro", 0.6, 1.0, ["ELA QUER", "ATRAVESSAR."]),
    3: ("parede_esticada", 0.34, 1.0, ["A CASA DELA", "CRESCEU."]),
    4: ("N14_tomie_porta_sala", 0.8, 1.05, ["42 PEDAÇOS.", "E ELA VOLTOU."]),
    5: ("N17_coracao_praia", 0.5, 1.0, ["O CORAÇÃO DELA", "CRIOU BRAÇOS."]),
    6: ("sorriso_janela_vizinha", 0.63, 1.1, ["NÃO OLHE", "PRA JANELA."]),
}


def capa(n):
    nome, cx, z, linhas = CAPAS[n]
    im = Image.open(DRV / f"{nome}.png").convert("RGB"); e = H * z / im.height
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    x0 = int(min(max(0, cx * im.width - W / 2), im.width - W)); y0 = (im.height - H) // 2
    im = ImageEnhance.Contrast(im.crop((x0, y0, x0 + W, y0 + H))).enhance(1.15)
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]
    a *= 1 - 0.75 * np.clip((y - 0.5) / 0.35, 0, 1) ** 1.3                      # escurece embaixo (o texto)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    tam = 170; yy = int(H * 0.60)
    for k, l in enumerate(linhas):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W - 110: t -= 4
        f = ImageFont.truetype(ANTON, t); x = (W - d.textlength(l, font=f)) / 2
        cor = VERM if k == len(linhas) - 1 else BR
        d.text((x, yy), l, font=f, fill=cor + (255,), stroke_width=11, stroke_fill=(5, 2, 2, 255)); yy += int(t * 1.08)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 220), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(cam)
    out = SAI / f"capa_short_{n}.jpg"; im.convert("RGB").save(out, quality=92); print("ok", out)


if __name__ == "__main__":
    for n in CAPAS: capa(n)
