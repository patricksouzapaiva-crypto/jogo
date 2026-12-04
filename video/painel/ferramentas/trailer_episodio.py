"""Trailer de estreia de um episódio JÁ MONTADO, sem narração (04/12).
Pedido: "faça algo assim (como os trailers de Palhaços/Skinwalker) pro Junji Ito e pro Krampus".
O episódio final (Drive) é grande demais para baixar aqui, então o trailer é renderizado direto do montar.py do
episódio: monta os planos (montar()), desenha os quadros dos trechos escolhidos (quadro(t)) e usa SÓ as trilhas de
música e efeitos do episódio (sem a voz), nos mesmos tempos. Entre os trechos, cartelas digitadas curtas.
Saídas (fora do git): previas/<ep>_trailer_16x9.mp4 (trecho + cartela de data) e previas/<ep>_short_trailer.mp4
(9:16, REGRAS_SHORTS.md: 30–40 s, a regra/perigo escrita em cima desde o 1º quadro, a data embaixo).
Uso: python3 trailer_episodio.py junji|krampus"""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import trailers as TR  # noqa: cartela de data e moldura do Short

EPIS = Path(__file__).parents[2] / "episodios"; SAIDA = Path("/home/user/jogo/previas")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H, FPS, SR = 1920, 1080, 24, 44100

EPS = {
    "junji": dict(
        pasta=EPIS / "vigia15-junji-ito", stems="/tmp/claude-0/ji",
        data="15 DE DEZEMBRO", hora="TERÇA · 18H", curta="15/12 · 18H",
        gancho=["SE ACHAR UM BURACO", "COM O SEU FORMATO,", "NÃO ENTRE."],
        trailer=[(20, 4.5), ("A CASA DA FRENTE COMEÇOU A SE ESTICAR.", 2.6), (455, 3.5), (500, 4.0), (560, 3.0),
                 ("NA MONTANHA, BURACOS COM O FORMATO DE GENTE.", 2.8), (260, 4.0), (275, 3.5), (1115, 3.5),
                 ("E UMA MENINA QUE NÃO MORRE.", 2.4), (680, 3.0), (740, 3.5), (815, 3.5), (890, 3.0), (1085, 4.0)],
        short=[(260, 4.0), (275, 3.5), (20, 3.5), (500, 4.0), (560, 2.5), (740, 3.5), (815, 3.0), (890, 2.5), (1085, 3.5)]),
    "krampus": dict(
        pasta=EPIS / "vigia14-krampus", stems="/tmp/claude-0/kr",
        data="25 DE DEZEMBRO", hora="SEXTA · 18H", curta="25/12 · 18H",
        gancho=["SE CHEGAR UM CARTÃO", "DE NATAL SEM REMETENTE,", "NÃO ABRA A PORTA."],
        trailer=[(15, 4.0), (25, 3.5), ("TODO DEZEMBRO, CHEGAVA UM CARTÃO.", 2.4), (245, 3.5), (105, 3.5),
                 (113, 3.0), (325, 3.5), (335, 3.0), ("SE OUVIR OS SINOS, NÃO OLHE PELA JANELA.", 2.8), (405, 7.0),
                 (430, 6.0), (477, 3.5), (485, 3.0), (555, 3.5)],
        short=[(245, 3.5), (25, 3.0), (105, 3.0), (325, 3.0), (335, 2.5), (405, 6.5), (430, 6.0), (477, 3.0), (555, 3.0)]),
}


def carregar_montar(pasta):
    sys.argv = ["montar.py"]; sys.path.insert(0, str(pasta))
    spec = importlib.util.spec_from_file_location("montar_ep", pasta / "montar.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); m.montar(); return m


def cartela(s, p):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(MONO, 46)
    n = int(len(s) * min(1, p / 0.7)); x = (W - d.textlength(s, font=f)) / 2
    d.text((x, H / 2 - 30), s[:n] + ("_" if int(p * 10) % 2 else ""), font=f, fill=(215, 215, 215))
    return np.asarray(im)[..., ::-1]


def trilha(stems, ini, dur):
    """música + efeitos do episódio nesse trecho (sem voz), com rampas curtas pra não estalar"""
    a, b = int(ini * SR), int((ini + dur) * SR); x = 0
    for nome, g in (("trilha_musica.wav", 0.55), ("trilha_sfx.wav", 0.9)):
        y, _ = sf.read(f"{stems}/{nome}", start=a, stop=b, dtype="float32", always_2d=True)
        y = np.pad(y, ((0, b - a - len(y)), (0, 0))); x = x + y * g
    r = int(0.03 * SR); e = np.ones(len(x)); e[:r] = np.linspace(0, 1, r); e[-r:] = np.linspace(1, 0, r)
    return x * e[:, None]


def render(m, ep, plano, arq_mp4):
    tmp = Path(tempfile.mkdtemp(dir="/tmp/claude-0")); audio = []; ultimo = 0.0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", str(tmp / "v.mp4")],
                         stdin=subprocess.PIPE)
    for item in plano:
        if isinstance(item[0], str):                      # cartela: tela preta digitada, a música continua de onde parou
            s, d = item
            for k in range(int(round(d * FPS))): p.stdin.write(cartela(s, k / FPS / d).tobytes())
            audio.append(trilha(ep["stems"], ultimo, d) * 0.7)
        else:
            t0, d = item; ultimo = t0 + d
            for k in range(int(round(d * FPS))):
                t = t0 + k / FPS; p.stdin.write((np.clip(m.quadro(t, int(t * FPS)), 0, 1) * 255).astype(np.uint8).tobytes())
            audio.append(trilha(ep["stems"], t0, d))
    p.stdin.close(); p.wait()
    x = np.concatenate(audio); x = x / (np.abs(x).max() or 1) * 0.89; sf.write(tmp / "a.wav", x, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "v.mp4", "-i", tmp / "a.wav", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-shortest", str(arq_mp4)], check=True)
    return tmp


def fazer(nome):
    ep = EPS[nome]; m = carregar_montar(ep["pasta"]); SAIDA.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    tmp = render(m, ep, ep["trailer"], Path("/tmp/claude-0") / f"_{nome}_trailer_corpo.mp4")
    # cartela de data (a mesma dos trailers de Palhaços/Skinwalker), com o fim da música do episódio por baixo
    TR.cartela_data(ep, tmp / "data.png"); fim = ep["trailer"][-1]
    sf.write(tmp / "data.wav", trilha(ep["stems"], fim[0] + fim[1], 4.0) * 0.8, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "4", "-i", tmp / "data.png", "-i", tmp / "data.wav",
                    "-vf", "fade=in:0:6,fade=out:st=3.5:d=0.5", "-af", "afade=t=out:st=3.2:d=0.8", *enc, "-shortest", tmp / "data.mp4"], check=True)
    corpo = Path("/tmp/claude-0") / f"_{nome}_trailer_corpo.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", corpo, "-i", tmp / "data.mp4", "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", *enc,
                    SAIDA / f"{nome}_trailer_16x9.mp4"], check=True)
    # Short: os trechos do short + data, na moldura vertical
    curto = Path("/tmp/claude-0") / f"_{nome}_short_corpo.mp4"; render(m, ep, ep["short"], curto)
    TR.moldura_short(ep, tmp / "moldura.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", curto, "-i", tmp / "data.mp4", "-i", tmp / "moldura.png", "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[c][a];color=black:s=1080x1920:r=24[bg];[c]scale=1080:608[m];"
                    "[bg][m]overlay=0:656:shortest=1[b];[b][2:v]overlay=0:0[v]", "-map", "[v]", "-map", "[a]", *enc,
                    SAIDA / f"{nome}_short_trailer.mp4"], check=True)
    for a in (corpo, curto): a.unlink()
    print("ok", nome)


if __name__ == "__main__":
    fazer(sys.argv[1])
