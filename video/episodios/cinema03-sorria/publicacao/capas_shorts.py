"""Capas dos Shorts do Sorria (02/12): 1080×1920, quadro do próprio filme em tela cheia (o rosto/sorriso no terço de
cima) + o gancho (Anton, branco + vermelho) no terço de baixo, fora da UI do YouTube.
Uso: python3 capas_shorts.py [1 4 ...] → /tmp/claude-0/sorria/shorts/capa_short_N.jpg"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; FP = AQUI.parent / "filmes_prontos"; SAI = Path("/tmp/claude-0/sorria/shorts")
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H = 1080, 1920; VERM, BR = (225, 20, 24), (250, 246, 238)
FILME = (172, 156, 1588, 984)

CAPAS = {   # fonte (F:trecho@fração | S2@segundo), centro x, centro y, zoom, brilho, linhas
    1: ("F:p_close@0.5", 0.62, 0.45, 1.0, 1.15, ["TEM ALGUÉM", "SORRINDO", "PRA MIM."], "alto"),   # rosto inteiro (olho + sorriso) em cima
    2: ("F:p_arquivos@0.5", 0.5, 0.45, 1.0, 1.2, ["SETE DIAS", "PRA MORRER."]),
    3: ("F:p_mae@0.75", 0.55, 0.35, 1.0, 1.4, ["ELA NÃO É", "A MINHA MÃE."]),
    4: ("S2@5030.5", 0.33, 0.4, 1.0, 1.4, ["ELES ESTÃO", "SORRINDO."]),
    5: ("S2@6840", 0.5, 0.5, 1.0, 1.3, ["EU USO O ROSTO", "DE QUEM", "VOCÊ AMA."]),
}


def quadro(fonte):
    arq = SAI / f"_capa_{fonte.replace(':', '_').replace('@', '_')}.png"
    if fonte.startswith("S2@"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", fonte[3:], "-i", "/tmp/claude-0/sorria/filme/sorria2.mkv",
                        "-frames:v", "1", str(arq)], check=True)
        return Image.open(arq).convert("RGB")
    nome, fr = fonte[2:].split("@"); v = FP / f"{nome}.mp4"
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                             capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * float(fr):.2f}", "-i", str(v), "-frames:v", "1", str(arq)], check=True)
    return Image.open(arq).convert("RGB").crop(FILME)


def capa(n):
    fonte, cx, cy, z, bri, linhas, *op = CAPAS[n]; topo = "topo" in op
    alto = "alto" in op                                   # rosto alto demais: a imagem ocupa 72% de cima, texto no preto
    Hi = int(H * 0.72) if alto else H
    im = quadro(fonte); e = Hi * z / im.height
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    x0 = int(min(max(0, cx * im.width - W / 2), im.width - W)); y0 = int(min(max(0, cy * im.height - Hi / 2), im.height - Hi))
    im = im.crop((x0, y0, x0 + W, y0 + Hi))
    if alto:
        fundo = Image.new("RGB", (W, H), (8, 4, 4)); a_ = np.asarray(im).astype(np.float32)
        f_ = np.clip((np.arange(Hi) - Hi * 0.8) / (Hi * 0.2), 0, 1)[:, None, None]; a_ *= 1 - f_
        fundo.paste(Image.fromarray(a_.astype(np.uint8)), (0, 0)); im = fundo
    im = ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.15)).enhance(bri).filter(ImageFilter.UnsharpMask(2, 50, 2))
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]
    a *= 1 - 0.8 * (np.clip((0.3 - y) / 0.25, 0, 1) if topo else np.clip((y - 0.5) / 0.32, 0, 1)) ** 1.2   # escurece onde vai o texto
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam); yy = int(H * (0.05 if topo else 0.66 if alto else 0.6))
    for k, l in enumerate(linhas):
        t = 170
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W - 110: t -= 4
        f = ImageFont.truetype(ANTON, t); x = (W - d.textlength(l, font=f)) / 2
        d.text((x, yy), l, font=f, fill=(VERM if k == len(linhas) - 1 else BR) + (255,), stroke_width=11, stroke_fill=(5, 2, 2, 255))
        yy += int(t * 1.08)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 220), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(cam)
    out = SAI / f"capa_short_{n}.jpg"; im.convert("RGB").save(out, quality=92); print("ok", out)


if __name__ == "__main__":
    for n in (map(int, sys.argv[1:]) if sys.argv[1:] else CAPAS): capa(n)
