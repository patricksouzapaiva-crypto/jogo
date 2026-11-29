"""Capas (1080×1920) dos Shorts do Smile Dog, do Juiz Holden e do Obsessão (30/11; pedido do usuário: "mande separado por
episódio com tudo, inclusive capa"). Mesmo desenho das capas dos Shorts do Ep. 12 (que o usuário aprovou): topo preto com
o gancho em Anton (branco + cor de destaque), a cena embaixo, ocupando de TOPO ao fim, e o selo do episódio.
O texto da capa é um GANCHO (pergunta aberta), não um resumo ("ELA RACHOU." foi achado fraco, 29/11).
Cena: um quadro do episódio final (as imagens não estão no git).
Uso: python3 capas_shorts_30nov.py SAIDA_DIR"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

F = Path(__file__).resolve().parents[1] / "fontes"; ANTON = str(F / "Anton-400-latin.ttf")
W, H, TOPO = 1080, 1920, 560
BRANCO, AMAR, VERM = (252, 248, 240), (255, 205, 40), (232, 18, 26)
SD = "/tmp/claude-0/sd/final/SmileDog_final_1080p.mp4"
JH = "/tmp/claude-0/jh/final/JuizHolden_final_1080p.mp4"
OB = str(Path(__file__).resolve().parents[2] / "episodios/cinema02-obsessao/previas/O_Que_E_A_Criatura_02_Obsessao_1080p.mp4")
# faixa útil do quadro (x0, x1, y0, y1): o Smile Dog é 4:3 com barras pretas; o Obsessão tem a legenda queimada embaixo
F_SD, F_JH, F_OB = (0.125, 0.875, 0.0, 1.0), (0.0, 1.0, 0.0, 1.0), (0.0, 1.0, 0.0, 0.82)
# 29/11, usuário: "em vídeos de filmes quero partes do filme como capa pra ajudar no engajamento" → as capas dos Shorts
# do Obsessão usam um quadro do PRÓPRIO FILME (o .mkv tem barras pretas laterais: conteúdo em x 152–1770) e clareado
FILME = str(Path(__file__).resolve().parents[2] / "episodios/cinema02-obsessao/filme/obsessao.mkv")
F_FILME = (0.079, 0.921, 0.0, 1.0)
CLAREAR = {"ob1_mary_blandy": 1.35, "ob2_boneca": 1.35, "ob3_amarracao": 1.3}   # gama (o filme é muito escuro)

CAPAS = [  # nome, vídeo, tempo, faixa, centro x, linhas, cor de destaque, selo
    ("sd1_disquete", SD, 61.0, F_SD, 0.52, ["NÃO ABRA", "ESSE ARQUIVO."], VERM, "SMILE DOG"),
    ("sd2_quinze_anos", SD, 212.0, F_SD, 0.5, ["ELE VOLTOU", "TODA NOITE."], VERM, "SMILE DOG"),
    ("sd3_regra", SD, 400.9, F_SD, 0.5, ["ESPALHE…", "OU ELE VEM."], VERM, "SMILE DOG"),
    ("jh1_tenda", JH, 52.4, F_JH, 0.4, ["ELE MENTIU.", "ELES MATARAM."], AMAR, "JUIZ HOLDEN"),
    ("jh2_existiu", JH, 156.6, F_JH, 0.40, ["ELE", "EXISTIU."], AMAR, "JUIZ HOLDEN"),
    ("jh3_frase", JH, 340.1, F_JH, 0.5, ["A PIOR FRASE", "JÁ ESCRITA."], AMAR, "JUIZ HOLDEN"),
    ("jh4_nunca_dorme", JH, 807.1, F_JH, 0.45, ["ELE NUNCA", "DORME."], AMAR, "JUIZ HOLDEN"),
    ("ob1_mary_blandy", FILME, 6200.0, F_FILME, 0.60, ["NÃO ERA", "AMOR."], VERM, "CASO REAL"),
    ("ob2_boneca", FILME, 3897.0, F_FILME, 0.42, ["FURADA COM", "13 AGULHAS."], VERM, "CASO REAL"),
    ("ob3_amarracao", FILME, 4228.0, F_FILME, 0.47, ["OBRIGAR ALGUÉM", "A TE AMAR."], VERM, "1.600 ANOS"),
]


def quadro(video, t, arq):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-q:v", "2", arq], check=True)
    return Image.open(arq).convert("RGB")


def fundo(img, faixa, cx):
    iw, ih = img.size; x0, x1, y0, y1 = faixa
    img = img.crop((int(x0 * iw), int(y0 * ih), int(x1 * iw), int(y1 * ih)))
    alt = H - TOPO; esc = alt / img.height
    img = img.resize((int(img.width * esc), alt), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    xa = int(min(max(0, cx * img.width - W / 2), img.width - W))
    tela = Image.new("RGB", (W, H)); tela.paste(img.crop((xa, 0, xa + W, alt)), (0, TOPO))
    tela = ImageEnhance.Contrast(ImageEnhance.Color(tela).enhance(1.1)).enhance(1.12)
    a = np.asarray(tela).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]
    a *= (1 - 0.85 * np.clip((0.40 - y) / 0.12, 0, 1) ** 0.8) * (1 - 0.75 * np.clip((y - 0.80) / 0.20, 0, 1) ** 1.5)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def capa(base, linhas, cor, selo, saida):
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); y = 150
    for l, c in zip(linhas, [BRANCO, cor]):
        t = 250
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W - 120: t -= 6
        d.text((60, y), l, font=ImageFont.truetype(ANTON, t), fill=c + (255,), stroke_width=10, stroke_fill=(5, 2, 2, 255))
        y += int(t * 1.08)
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 230), mask=cam.split()[3])
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18))); base.alpha_composite(cam)
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); fs = ImageFont.truetype(ANTON, 58)
    tw = d.textlength(selo, font=fs); x = (W - tw) / 2; ys = H - 190
    d.rectangle((x - 30, ys - 12, x + tw + 30, ys + 80), fill=cor + (255,))
    d.text((x, ys), selo, font=fs, fill=((10, 8, 8) if cor == AMAR else BRANCO) + (255,))
    base.alpha_composite(cam)
    base.convert("RGB").save(saida, quality=93, optimize=True, subsampling=0); print("ok", saida)


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for nome, v, t, faixa, cx, linhas, cor, selo in CAPAS:
        img = quadro(v, t, str(out / f"_{nome}_quadro.jpg"))
        if nome in CLAREAR:
            a = np.asarray(img).astype(np.float32) / 255; img = Image.fromarray((a ** (1 / CLAREAR[nome]) * 255).astype(np.uint8))
        capa(fundo(img, faixa, cx), linhas, cor, selo, out / f"capa_{nome}.jpg")


if __name__ == "__main__":
    main()
