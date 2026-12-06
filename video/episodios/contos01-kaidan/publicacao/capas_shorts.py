"""Capas dos Shorts 3–5 do Contos do Abrigo #1, Kaidan (06/12; mesmo padrão dos Shorts do Junji Ito): 1080×1920, o quadro mais forte de cada Short em tela cheia + o gancho
(Anton, branco + vermelho, contorno preto) no terço de baixo, onde a UI do YouTube não cobre. Sem rosto cortado.
Uso: python3 capas_shorts.py → /tmp/claude-0/kaidan/shorts_capas/capa_short_N.jpg"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; DRV = Path("/tmp/claude-0/kaidan/drive"); SAI = Path("/tmp/claude-0/kaidan/shorts_capas")
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H = 1080, 1920; VERM, BR = (225, 20, 24), (250, 246, 238)

CAPAS = {   # imagem, centro x (fração), zoom, linhas
    3: ("k03_sem_rosto", 0.665, 1.0, ["ELA NÃO", "TINHA ROSTO."]),
    4: ("k29_orelhas", 0.52, 1.0, ["NÃO", "RESPONDA."]),
    5: ("k21_cabeca_ataca", 0.66, 1.0, ["AS CABEÇAS", "VOAM À NOITE."]),
}


def capa(n):
    nome, cx, z, linhas = CAPAS[n]
    im = Image.open(DRV / f"{nome}.png").convert("RGB"); im = im.crop((16, 16, im.width - 16, im.height - 16)); e = H * z / im.height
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
