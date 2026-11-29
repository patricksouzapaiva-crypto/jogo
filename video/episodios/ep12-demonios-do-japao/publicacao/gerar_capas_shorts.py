"""Capas dos 3 Shorts do Ep. 12 (29/11; pedido do usuário: "faça as capas dos shorts dos onis e yokais").
Vertical 1080×1920, mesma identidade das capas do episódio (gerar_capas_v2.py): kanji vermelho de pincel com brilho,
texto Anton branco/vermelho, selo "LENDAS REAIS DO JAPÃO". A imagem é um quadro do episódio completo (as imagens soltas
não estão no git): ffmpeg tira o quadro no tempo dado, a capa recorta o miolo vertical.
Uso: python3 gerar_capas_shorts.py EPISODIO.mp4 SAIDA_DIR"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

F = Path(__file__).resolve().parents[3] / "painel" / "fontes"
ANTON, PINCEL = str(F / "Anton-400-latin.ttf"), str(F / "YujiSyuku-400.ttf")
W, H = 1080, 1920
VERM, BRANCO = (232, 18, 26), (252, 248, 240)

# nome, tempo do quadro no episódio (s), centro x do recorte, faixa vertical útil do quadro (sem a legenda queimada),
# kanji, linhas do texto
CAPAS = [
    ("capa_short1_matsudo", 13.0, 0.40, (0.0, 0.85), "呪", ["NÃO SEJA", "VISTO."]),
    ("capa_short2_praia", 926.0, 0.34, (0.05, 0.81), "牛鬼", ["NÃO", "SEGURE."]),
    # 29/11: "ELA RACHOU." ficou fraco, sem gancho (usuário); duas versões com pergunta aberta
    ("capa_short3_pedra_saiu", 1055.0, 0.55, (0.07, 0.80), "殺生石", ["A PEDRA RACHOU.", "ELA SAIU."]),
    ("capa_short3_pedra_encosta", 1055.0, 0.55, (0.07, 0.80), "殺生石", ["QUEM ENCOSTA", "MORRE."]),
]
TOPO = 560     # a imagem ocupa de TOPO até o fim; em cima, o preto do texto


def quadro(video, t, arq):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-q:v", "2", arq], check=True)
    return Image.open(arq).convert("RGB")


def fundo(img, cx, faixa):
    iw, ih = img.size; img = img.crop((0, int(faixa[0] * ih), iw, int(faixa[1] * ih)))
    alt = H - TOPO; esc = alt / img.height
    img = img.resize((int(img.width * esc), alt), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    x0 = int(min(max(0, cx * img.width - W / 2), img.width - W))
    tela = Image.new("RGB", (W, H)); tela.paste(img.crop((x0, 0, x0 + W, alt)), (0, TOPO)); img = tela
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.1)).enhance(1.15)
    a = np.asarray(img).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None, None]
    topo = np.clip((0.48 - y) / 0.20, 0, 1) ** 0.8; base = np.clip((y - 0.80) / 0.20, 0, 1) ** 1.5
    a = a * (1 - 0.85 * topo) * (1 - 0.75 * base)                     # topo escuro pro texto
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.5 * np.clip(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.6) / (H * 0.6)) ** 2 - 0.3, 0, 1)
    a = np.clip((a * v[..., None] / 255 - 0.03) / 0.97, 0, 1) * 255
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def com_brilho(base, cam, raio, forca=1.0):
    g = cam.filter(ImageFilter.GaussianBlur(raio))
    if forca != 1.0:
        a = np.asarray(g).astype(np.float32); a[..., 3] *= forca; g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    base.alpha_composite(g); base.alpha_composite(cam)


def capa(img, kanji, linhas, saida):
    d0 = ImageDraw.Draw(base := img)
    # kanji vertical à direita, grande, de pincel
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    tam = {1: 360, 2: 300, 3: 250}[len(kanji)]; fk = ImageFont.truetype(PINCEL, tam); y = TOPO + 30   # sobre a imagem, à direita
    for k in kanji:
        d.text((W - tam - 40, y), k, font=fk, fill=VERM + (235,)); y += int(tam * 0.95)
    com_brilho(base, cam, 28)
    # texto
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); y = 150
    for i, (l, c) in enumerate(zip(linhas, [BRANCO, VERM])):
        t = 250
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W - 120: t -= 6
        f = ImageFont.truetype(ANTON, t)
        d.text((60, y), l, font=f, fill=c + (255,), stroke_width=10, stroke_fill=(5, 2, 2, 255)); y += int(t * 1.08)
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 230), mask=cam.split()[3])
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18))); base.alpha_composite(cam)
    # selo
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); fs = ImageFont.truetype(ANTON, 58)
    s = "LENDAS REAIS DO JAPÃO"; tw = d.textlength(s, font=fs); x = (W - tw) / 2; y = H - 190
    d.rectangle((x - 30, y - 12, x + tw + 30, y + 80), fill=VERM + (255,))
    d.text((x, y), s, font=fs, fill=BRANCO + (255,))
    base.alpha_composite(cam)
    base.convert("RGB").save(saida, quality=93, optimize=True, subsampling=0)
    print("ok", saida)


def main():
    video, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    tempos = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    for i, (nome, t, cx, faixa, k, linhas) in enumerate(CAPAS):
        t = tempos[i] if tempos else t
        img = quadro(video, t, str(out / f"{nome}_quadro.jpg"))
        capa(fundo(img, cx, faixa), k, linhas, out / f"{nome}.jpg")


if __name__ == "__main__":
    main()
