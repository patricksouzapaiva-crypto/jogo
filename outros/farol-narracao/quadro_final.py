"""Quadro de encerramento no MESMO estilo do vídeo: última cena (farol, lua, barco), ornamento do topo mantido,
legenda antiga apagada (céu refeito linha a linha a partir das bordas, com grão e estrelinhas) e frase final na mesma
tipografia (Fraunces: creme regular + dourado itálico, OFL).
Uso: python3 quadro_final.py QUADRO.png SAIDA.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = "/tmp/claude-0/outros/farol-narracao/fonte/"
CREME, OURO = (246, 238, 222), (242, 192, 112)
Y0, Y1 = 238, 448          # faixa da legenda antiga (o ornamento fica acima, em ~150–210)


def fonte(nome, tam, peso, soft=100):
    f = ImageFont.truetype(F + nome, tam)
    f.set_variation_by_axes([72, peso, soft, 0])  # ordem real: opsz, wght, SOFT, WONK
    return f


def main(ent, sai):
    im = Image.open(ent).convert("RGB"); a = np.asarray(im).astype(np.float32)
    W = a.shape[1]
    rng = np.random.default_rng(7)
    ceu = a.copy()
    for y in range(Y0 - 10, Y1 + 10):
        e = np.median(a[y, 0:55], axis=0); d = np.median(a[y, W - 55:W], axis=0)
        t = np.linspace(0, 1, W)[:, None]
        ceu[y] = e * (1 - t) + d * t
    ceu[Y0 - 10:Y1 + 10] += rng.normal(0, 2.2, ceu[Y0 - 10:Y1 + 10].shape)          # grão do céu
    m = np.zeros(a.shape[:2], np.float32); m[Y0:Y1] = 1
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))) / 255.0
    b = a * (1 - m[..., None]) + ceu * m[..., None]
    out = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    for _ in range(26):                                                              # estrelinhas como no resto do céu
        x, y = rng.integers(30, W - 30), rng.integers(Y0, Y1 + 120)
        r = rng.choice([1, 1, 1, 2]); c = int(rng.integers(150, 230))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 15)))
    out.save(sai.replace(".png", "_limpo.png"))  # céu sem legenda: ponte entre a última cena e o quadro final
    linhas = [("Da próxima vez que você vir", "Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", 66, 480, CREME, 292),
              ("um farol piscando…", "Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", 66, 480, CREME, 372),
              ("lembre: ele nunca apagou.", "Fraunces-Italic%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", 76, 520, OURO, 464)]
    sombra = Image.new("RGBA", out.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    for txt, f, tam, peso, cor, y in linhas:
        ds.text((W // 2 + 2, y + 4), txt, font=fonte(f, tam, peso), fill=(5, 10, 30, 150), anchor="mm")
    out = Image.alpha_composite(out.convert("RGBA"), sombra.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(out)
    for txt, f, tam, peso, cor, y in linhas:
        d.text((W // 2, y), txt, font=fonte(f, tam, peso), fill=cor, anchor="mm")
    out.convert("RGB").save(sai)
    print("ok", sai)


if __name__ == "__main__":
    main(*sys.argv[1:3])
