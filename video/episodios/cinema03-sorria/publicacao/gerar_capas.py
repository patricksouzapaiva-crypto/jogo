"""O QUE É A CRIATURA? #3 — Sorria: capas 1280×720 (02/12, v2: "faça as melhores"). Regra do usuário (29/11): em
vídeo de filme, a capa é um QUADRO DO PRÓPRIO FILME, com gancho (não resumo). Anton, branco + vermelho.
v2: os quadros saem dos trechos já cortados (filmes_prontos/, o filme dentro da moldura de arquivo: recorta-se só o
filme), o ROSTO grande ocupando um lado inteiro (olhos e sorriso inteiros, nada cortado por texto), o texto do outro
lado sobre escuro, um leve vermelho só nas bordas (a marca da série) e o olhar clareado (os olhos é que prendem).
A: a Laura em close, olhos arregalados — "NÃO SORRIA / DE VOLTA."
B: a Rose sorrindo no escuro com o fósforo — "ISSO NÃO / É ELA."
C: o Carl sorrindo — "ELE ESTAVA / DORMINDO."
Uso: python3 gerar_capas.py → /tmp/claude-0/sorria/capas/"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; FP = AQUI.parent / "filmes_prontos"
SAI = Path("/tmp/claude-0/sorria/capas"); SAI.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H = 1280, 720; VERM, BR = (225, 20, 24), (250, 246, 238)
FILME = (172, 156, 1588, 984)          # o filme dentro da moldura de arquivo (1920×1080)


def quadro(nome, frac):
    if nome.startswith("S2@"):                       # 02/12: direto do Sorria 2 (o filme inteiro, fora do git), no segundo t
        arq = SAI / f"_q_{nome}.png"; t = float(nome[3:])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", "/tmp/claude-0/sorria/filme/sorria2.mkv",
                        "-frames:v", "1", str(arq)], check=True)
        return Image.open(arq).convert("RGB")
    v = FP / f"{nome}.mp4"; arq = SAI / f"_q_{nome}_{frac}.png"
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                             capture_output=True, text=True).stdout)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * frac:.2f}", "-i", str(v), "-frames:v", "1", str(arq)], check=True)
    return Image.open(arq).convert("RGB").crop(FILME)


def base(im, cx, cy, zoom, lado_texto, brilho=1.15, contraste=1.18, cor=1.1, borda=0.52):
    e = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS)
    # x0 pode ficar negativo: a imagem anda pra direita e a sobra (atrás do texto) fica preta
    x0 = int(min(cx * im.width - W / 2, im.width - W)); y0 = int(min(max(0, cy * im.height - H / 2), im.height - H))
    im = im.crop((x0, y0, x0 + W, y0 + H))
    im = ImageEnhance.Color(ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(contraste)).enhance(brilho)).enhance(cor)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    g = np.clip((borda - x) / 0.28, 0, 1) if lado_texto == "esq" else np.clip((x - (1 - borda)) / 0.28, 0, 1)
    a *= 1 - 0.88 * g ** 1.1                                                   # escuro só do lado do texto
    yy, xx = np.mgrid[0:H, 0:W]; r = ((xx - W / 2) / W) ** 2 * 2.2 + ((yy - H / 2) / H) ** 2 * 2.2
    v = np.clip(r - 0.35, 0, 1)[..., None]
    a = a * (1 - 0.45 * v) + np.array([120, 0, 0], np.float32) * 0.35 * v          # bordas puxando pro vermelho
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def texto(im, linhas, lado, tam=200, y0=None, larg=0.46):
    cam = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    fs = []
    for l in linhas:
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > W * larg: t -= 4
        fs.append(ImageFont.truetype(ANTON, t))
    alt = sum(int(f.size * 1.02) for f in fs); y = y0 if y0 is not None else (H - alt) // 2 - 10
    for k, (l, f) in enumerate(zip(linhas, fs)):
        lw = d.textlength(l, font=f); x = 56 if lado == "esq" else W - 56 - lw
        d.text((x, y), l, font=f, fill=(VERM if k == len(linhas) - 1 else BR) + (255,), stroke_width=9, stroke_fill=(5, 2, 2, 255))
        y += int(f.size * 1.02)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 230), mask=cam.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(cam)
    return im


CAPAS = [  # nome, trecho, momento, cx, cy, zoom, lado do texto, linhas, brilho  (cx=0 encosta a imagem à esquerda)
    ("A_nao_sorria", "p_close", 0.5, 0.41, 0.47, 1.05, "esq", ["NÃO SORRIA", "DE VOLTA."], 1.2),
    # 02/12 (usuário: "a capa B também, mude e melhore"): duas opções
    ("B1_se_voce_viu", "s_olhos", 0.45, 0.27, 0.5, 1.15, "esq", ["SE VOCÊ VIU,", "JÁ ERA."], 1.1),
    ("B2_nao_e_ela", "s_boca", 0.65, 0.375, 0.45, 1.6, "esq", ["ISSO NÃO", "É ELA."], 1.45),
    # 02/12 (usuário: "a capa 3 não gostei, quero algo melhor"): no lugar do Carl, duas opções mais fortes
    ("C1_o_que_e_isso", "s_skye", 0.45, 0.64, 0.5, 1.3, "dir", ["O QUE É", "ISSO?"], 1.3),
    ("C2_nao_e_sua_mae", "p_mae", 0.75, 0.40, 0.33, 1.65, "esq", ["ELA NÃO É", "SUA MÃE."], 1.45),
    # 02/12 (usuário: "use imagens do filme 2"): a fã de marias-chiquinhas (38:15) e o rosto da coisa (1:54:00)
    ("D1_ela_sorriu", "S2@2296", 0, 0.35, 0.36, 1.6, "esq", ["ELA SORRIU", "PRA VOCÊ."], 1.15),
    ("D2_essa_e_a_coisa", "S2@6840", 0, 0.47, 0.5, 1.4, "esq", ["ESSA É", "A COISA."], 1.35),
    # a cena mais icônica do Sorria 2 (pesquisa: "o exército de rostos sorrindo" dos trailers): os fãs no closet (1:23:50)
    ("E_todos_sorrindo", "S2@5030.5", 0, 0.62, 0.4, 1.45, "dir", ["ELES ESTÃO", "SORRINDO."], 1.45),
]

if __name__ == "__main__":
    for nome, trecho, fr, cx, cy, z, lado, linhas, bri in CAPAS:
        estreito = nome.startswith("A")                     # a Laura: rosto largo, o texto cabe numa faixa menor
        im = base(quadro(trecho, fr), cx, cy, z, lado, brilho=bri, borda=0.42 if estreito else 0.52)
        texto(im, linhas, lado, larg=0.38 if estreito else 0.46).convert("RGB").save(SAI / f"capa_{nome}.jpg", quality=94); print("ok", nome)
