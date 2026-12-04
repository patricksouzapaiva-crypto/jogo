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


def ler(arq, ini, dur):
    a, b = int(ini * SR), int((ini + dur) * SR)
    y, _ = sf.read(arq, start=a, stop=b, dtype="float32", always_2d=True)
    return np.pad(y, ((0, b - a - len(y)), (0, 0)))


def rampa(x, ms=30):
    r = int(ms / 1000 * SR); e = np.ones(len(x), np.float32); e[:r] = np.linspace(0, 1, r); e[-r:] = np.linspace(1, 0, r)
    return x * e[:, None]


def achar_musica(stems, dur, passo=2.0):
    """04/12 (usuário: "a trilha deve ser inteira… tem que dar a sensação que é uma coisa só"): a música é UM trecho
    contínuo do episódio. Escolhe a janela de `dur` s com mais música (RMS médio), pra não cair num silêncio."""
    y, sr = sf.read(f"{stems}/trilha_musica.wav", dtype="float32", always_2d=True); y = y.mean(1)
    blk = int(passo * sr); e = np.sqrt(np.add.reduceat(y[: len(y) // blk * blk] ** 2, np.arange(0, len(y) // blk * blk, blk)) / blk)
    n = int(np.ceil(dur / passo)); c = np.convolve(e, np.ones(n) / n, "valid")
    return float(np.argmax(c) * passo)


def render(m, plano, arq_mp4):
    """só o vídeo; devolve a duração e os efeitos (onde entram no trailer, de onde vêm no episódio)"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", str(arq_mp4)],
                         stdin=subprocess.PIPE)
    t, sfx = 0.0, []
    for item in plano:
        if isinstance(item[0], str):                      # cartela: tela preta digitada
            s, d = item; n = int(round(d * FPS))
            for k in range(n): p.stdin.write(cartela(s, k / FPS / d).tobytes())
        else:
            t0, d = item; n = int(round(d * FPS)); sfx.append((t, t0, n / FPS))
            for k in range(n):
                tt = t0 + k / FPS; p.stdin.write((np.clip(m.quadro(tt, int(tt * FPS)), 0, 1) * 255).astype(np.uint8).tobytes())
        t += n / FPS
    p.stdin.close(); p.wait(); return t, sfx


def audio(ep, total, sfx, arq):
    """música contínua (um trecho só, do começo ao fim, com a cartela de data) + os efeitos de cada corte por cima"""
    m0 = ep.get("musica") if ep.get("musica") is not None else achar_musica(ep["stems"], total)
    x = ler(f"{ep['stems']}/trilha_musica.wav", m0, total) * 0.75
    r = int(1.0 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; r = int(1.2 * SR); x[-r:] *= np.linspace(1, 0, r)[:, None]
    for t_out, t_src, d in sfx:
        y = rampa(ler(f"{ep['stems']}/trilha_sfx.wav", t_src, d), 60) * 0.8; i = int(t_out * SR); x[i:i + len(y)] += y[: len(x) - i]
    x = x / (np.abs(x).max() or 1) * 0.89; sf.write(arq, x, SR); print(f"  música contínua a partir de {m0:.0f}s do episódio")


def fazer(nome):
    ep = EPS[nome]; m = carregar_montar(ep["pasta"]); SAIDA.mkdir(exist_ok=True); tmp = Path(tempfile.mkdtemp(dir="/tmp/claude-0"))
    enc = ["-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    TR.cartela_data(ep, tmp / "data.png"); TR.moldura_short(ep, tmp / "moldura.png"); CART = 4.0
    for tipo in ("trailer", "short"):
        dur, sfx = render(m, ep[tipo], tmp / "corpo.mp4"); total = dur + CART
        audio(ep, total, sfx, tmp / "a.wav")
        base = (f"[0:v]setpts=PTS-STARTPTS[c];[1:v]fade=in:0:6,fade=out:st={CART - 0.5}:d=0.5,setpts=PTS-STARTPTS[d];"
                "[c][d]concat=n=2:v=1:a=0[v0]")
        if tipo == "trailer":
            fil, ins, saida = base + ";[v0]null[v]", [], SAIDA / f"{nome}_trailer_16x9.mp4"
        else:
            fil = base + (";color=black:s=1080x1920:r=24[bg];[v0]scale=1080:608[mm];[bg][mm]overlay=0:656:shortest=1[b];"
                          "[b][3:v]overlay=0:0[v]")
            ins, saida = ["-i", tmp / "moldura.png"], SAIDA / f"{nome}_short_trailer.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "corpo.mp4", "-loop", "1", "-t", str(CART), "-framerate", "24",
                        "-i", tmp / "data.png", "-i", tmp / "a.wav", *ins, "-filter_complex", fil, "-map", "[v]", "-map", "2:a",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", *enc, "-shortest", saida], check=True)
    print("ok", nome)


if __name__ == "__main__":
    fazer(sys.argv[1])
