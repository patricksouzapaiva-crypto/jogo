"""Trailers de estreia a partir das prévias de tratamento (sem narração) — 04/12.
Pedido do usuário: usar as prévias como trailers para chamar o público para o dia do episódio.
Para cada episódio gera:
  1. trailer 16:9 = a prévia inteira + cartela de data (vai como "trailer da estreia" na Premiere do YouTube e no
     fim de vídeos anteriores);
  2. Short 9:16 (30–40 s, REGRAS_SHORTS.md): os melhores sustos da prévia em ordem nova, vídeo no meio da tela,
     a REGRA/perigo escrita em cima desde o 1º quadro (o Short não tem narração, então o texto faz o papel da
     1ª frase) e a data embaixo o tempo todo; fecha na cartela de data.
Uso: python3 trailers.py [palhacos|skinwalker]  → /home/user/jogo/previas/<ep>_trailer_16x9.mp4 e <ep>_short_trailer.mp4
(as prévias brutas precisam estar em /tmp/claude-0/pa e /tmp/claude-0/sk; rodar os previa_tratamento_v* antes)"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTES = Path(__file__).parents[1] / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SAIDA = Path("/home/user/jogo/previas")
BR, VERM, CINZA = (236, 236, 236), (205, 22, 22), (150, 150, 150)

EPS = {
    "skinwalker": dict(
        previa="/tmp/claude-0/sk/previa_tratamento_v3.mp4",
        data="1º DE JANEIRO", hora="SEXTA · 18H", curta="01/01 · 18H",
        gancho=["SE A CÂMERA DE CAÇA", "DISPARAR SOZINHA,", "NÃO OLHE A FOTO."],
        # (início, duração) na prévia v3: quase1, quase2, "um segundo", lanterna, janela, estrobo
        cortes=[(12.0, 6.0), (18.0, 4.4), (22.4, 3.4), (25.8, 6.0), (36.0, 4.6), (43.0, 5.6)],
        som_cartela=(50.0, 3.8)),
    "palhacos": dict(
        previa="/tmp/claude-0/pa/previa_tratamento_v2.mp4",
        data="29 DE DEZEMBRO", hora="TERÇA · 18H", curta="29/12 · 18H",
        gancho=["SE AS CANECAS DO NATAL", "COMEÇAREM A SORRIR,", "SAIA DA COZINHA."],
        # café (a troca das canecas), aquecedor, alçapão, festa (a cabeça), cinema, câmera de 2016 + a porta
        cortes=[(17.4, 5.6), (23.0, 4.8), (29.4, 3.6), (33.0, 4.4), (12.4, 3.8), (40.8, 4.5)],
        som_cartela=(46.5, 4.4)),
}


def sh(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


def centro(d, y, s, f, cor, W):
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=cor)


def cartela_data(ep, arq, W=1920, H=1080):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); k = W / 1920
    centro(d, H * 0.24, "O EPISÓDIO COMPLETO", ImageFont.truetype(ANTON, int(64 * k)), CINZA, W)
    centro(d, H * 0.36, ep["data"], ImageFont.truetype(ANTON, int(190 * k)), BR, W)
    centro(d, H * 0.60, ep["hora"], ImageFont.truetype(ANTON, int(110 * k)), VERM, W)
    centro(d, H * 0.80, "ATIVE O LEMBRETE DA ESTREIA", ImageFont.truetype(MONO, int(40 * k)), CINZA, W)
    im.save(arq)


def moldura_short(ep, arq):
    """camada 1080×1920 com o gancho em cima e a data embaixo; o meio fica transparente para o vídeo"""
    W, H = 1080, 1920; im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 656, W, 656 + 608], fill=(0, 0, 0, 0))
    f = ImageFont.truetype(ANTON, 92); y = 250
    for i, l in enumerate(ep["gancho"]):
        centro(d, y, l, f, VERM if i == len(ep["gancho"]) - 1 else BR, W); y += 112
    centro(d, 1340, "EPISÓDIO COMPLETO", ImageFont.truetype(ANTON, 64), CINZA, W)
    centro(d, 1425, ep["curta"], ImageFont.truetype(ANTON, 150), BR, W)
    centro(d, 1625, "NO CANAL", ImageFont.truetype(ANTON, 64), VERM, W)
    im.save(arq)


def fazer(nome):
    ep = EPS[nome]; SAIDA.mkdir(exist_ok=True); tmp = Path(tempfile.mkdtemp(dir="/tmp/claude-0"))
    enc = ["-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    # cartela de data com o som do fim da prévia (a batida / as três notas)
    cartela_data(ep, tmp / "data.png"); s0, sd = ep["som_cartela"]
    sh("-loop", "1", "-t", sd, "-i", tmp / "data.png", "-ss", s0, "-t", sd, "-i", ep["previa"],
       "-map", "0:v", "-map", "1:a", "-vf", f"fade=in:0:6,fade=out:st={sd - 0.5}:d=0.5", *enc, "-shortest", tmp / "data.mp4")
    # 1) trailer 16:9 = prévia inteira + data
    sh("-i", ep["previa"], "-i", tmp / "data.mp4", "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
       "-map", "[v]", "-map", "[a]", *enc, SAIDA / f"{nome}_trailer_16x9.mp4")
    # 2) Short: os cortes + data, no meio da moldura vertical
    ins, fil = [], ""
    for i, (a, d) in enumerate(ep["cortes"]):
        ins += ["-ss", a, "-t", d, "-i", ep["previa"]]; fil += f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS[a{i}];"
    n = len(ep["cortes"]); ins += ["-i", tmp / "data.mp4"]
    fil += f"[{n}:v]setpts=PTS-STARTPTS[v{n}];[{n}:a]asetpts=PTS-STARTPTS[a{n}];"
    fil += "".join(f"[v{i}][a{i}]" for i in range(n + 1)) + f"concat=n={n + 1}:v=1:a=1[v][a]"
    sh(*ins, "-filter_complex", fil, "-map", "[v]", "-map", "[a]", *enc, tmp / "corte.mp4")
    moldura_short(ep, tmp / "moldura.png")
    sh("-i", tmp / "corte.mp4", "-i", tmp / "moldura.png", "-filter_complex",
       "color=black:s=1080x1920:r=24[bg];[0:v]scale=1080:608[m];[bg][m]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0[v]",
       "-map", "[v]", "-map", "0:a", *enc, SAIDA / f"{nome}_short_trailer.mp4")
    print("ok", nome)


if __name__ == "__main__":
    for n in (sys.argv[1:] or EPS): fazer(n)
