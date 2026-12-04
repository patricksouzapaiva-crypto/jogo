"""Trailer de estreia feito com os CLIPES próprios do episódio (sem narração) — 04/12.
Pedido: o mesmo trailer de Junji/Krampus para o Sorria (sex 18/12 18h).
O Sorria é um episódio "cinema" (usa trechos do filme), então o trailer usa SÓ os clipes gerados pro episódio
(sem trecho do filme → sem risco de Content ID no Short), com grão/vinheta, cartelas digitadas e a música do
próprio episódio (tema_v2) + golpes de susto nos cortes.
Saídas (fora do git): previas/<ep>_trailer_16x9.mp4 e previas/<ep>_short_trailer.mp4, normalizados a -14 LUFS.
Uso: python3 trailer_clipes.py sorria"""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np, cv2, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, str(Path(__file__).parent))
import terror as T          # noqa
import trailers as TR       # noqa
from trailer_episodio import cartela  # noqa: cartela digitada (mesma dos outros trailers)

W, H, FPS, SR = 1920, 1080, 24, 48000
SAIDA = Path("/home/user/jogo/previas")

EPS = {
    "sorria": dict(
        clipes="/tmp/claude-0/sorria/clipes", tema="/tmp/claude-0/sorria/tema_v2.wav",
        data="18 DE DEZEMBRO", hora="SEXTA · 18H", curta="18/12 · 18H",
        gancho=["SE ALGUÉM SORRIR PRA", "VOCÊ SEM MOTIVO,", "NÃO SORRIA DE VOLTA."],
        # (clipe, início, duração, golpe?) ou ("CARTELA", duração)
        trailer=[("C11_consultorio", 0.0, 4.0, 0), ("ELA DISSE QUE ALGUMA COISA IA MATÁ-LA.", 2.6),
                 ("C02a_polaroids", 0.5, 4.5, 0), ("C04a_corredor", 1.0, 4.0, 0),
                 ("UMA COISA QUE USA O ROSTO DAS PESSOAS.", 2.6), ("C04b_corredor", 3.5, 4.4, 1),
                 ("C09_bocas", 0.0, 4.0, 1), ("E QUE SORRI.", 1.8), ("C05a_palco", 2.0, 4.0, 0),
                 ("C10_casa", 0.0, 4.0, 0), ("C08_espelho", 0.0, 6.0, 1), ("C12_parede", 4.0, 6.1, 1)],
        musica_trailer=10.0,
        short=[("C08_espelho", 0.0, 5.0, 1), ("C04b_corredor", 3.5, 4.0, 1), ("C02a_polaroids", 1.0, 4.0, 0),
               ("C09_bocas", 0.0, 4.0, 1), ("C11_consultorio", 0.0, 3.0, 0), ("C05a_palco", 2.0, 3.0, 0),
               ("C12_parede", 4.0, 6.1, 1)],
        musica_short=40.0),
}


def ler(arq, ini, dur):
    c = cv2.VideoCapture(str(arq)); fps = c.get(cv2.CAP_PROP_FPS) or 24; out = []
    for k in range(int(round(dur * FPS))):
        c.set(cv2.CAP_PROP_POS_FRAMES, int((ini + k / FPS) * fps)); ok, im = c.read()
        if not ok: im = out[-1] if out else np.zeros((H, W, 3), np.uint8)
        out.append(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA))
    return out


def tratar(im, k, n, f):
    x = im.astype(np.float32) / 255
    x = T.camera(x, k / max(1, n - 1), 1.0, 1.04)                  # empurrão lento
    x = T.vinheta(x, 0.55); x = T.grao(x, f, 0.05)
    a = min(1, k / 4, (n - 1 - k) / 4)                              # entra e sai do preto em 4 quadros
    return x * a


def render(ep, plano, arq, ini_musica):
    tmp = Path(tempfile.mkdtemp(dir="/tmp/claude-0"))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", str(tmp / "v.mp4")],
                         stdin=subprocess.PIPE)
    t, golpes, f = 0.0, [], 0
    for item in plano:
        if len(item) == 2:
            s, d = item; n = int(round(d * FPS))
            for k in range(n): p.stdin.write(cartela(s, k / FPS / d).tobytes())
        else:
            nome, a, d, g = item; quadros = ler(Path(ep["clipes"]) / f"{nome}.mp4", a, d); n = len(quadros)
            if g: golpes.append(t)
            for k, im in enumerate(quadros):
                p.stdin.write((np.clip(tratar(im, k, n, f + k), 0, 1) * 255).astype(np.uint8).tobytes())
        t += n / FPS; f += n
    p.stdin.close(); p.wait()
    # música do episódio (44.1k → 48k), com os golpes de susto nos cortes marcados
    y, sr = sf.read(ep["tema"], dtype="float32", always_2d=True); y = y.mean(1)
    y = resample_poly(y[int(ini_musica * sr): int((ini_musica + t + 1) * sr)], 160, 147).astype(np.float32)
    faixas = [(0, y, 1.0), (0, T.drone(t, 38, 0.6), 0.5)] + [(g, T.stinger(0.9), 0.8) for g in golpes]
    x = T.misturar(t, faixas); r = int(0.5 * SR); x[:r] *= np.linspace(0, 1, r); T.salvar_wav(tmp / "a.wav", x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp / "v.mp4", "-i", tmp / "a.wav", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-shortest", str(arq)], check=True)
    return tmp, ini_musica + t


def fazer(nome):
    ep = EPS[nome]; SAIDA.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    norm = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11"]
    corpo = Path("/tmp/claude-0") / f"_{nome}_trailer_corpo.mp4"
    tmp, fim = render(ep, ep["trailer"], corpo, ep["musica_trailer"])
    TR.cartela_data(ep, tmp / "data.png")
    y, sr = sf.read(ep["tema"], dtype="float32", always_2d=True)
    sf.write(tmp / "data.wav", y[int(fim * sr): int((fim + 4) * sr)] * 0.9, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "4", "-i", tmp / "data.png", "-i", tmp / "data.wav",
                    "-vf", "fade=in:0:6,fade=out:st=3.5:d=0.5", "-af", "afade=t=out:st=3.2:d=0.8", *enc, "-shortest", tmp / "data.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", corpo, "-i", tmp / "data.mp4", "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a0];[a0]loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                    "-map", "[v]", "-map", "[a]", *enc, SAIDA / f"{nome}_trailer_16x9.mp4"], check=True)
    curto = Path("/tmp/claude-0") / f"_{nome}_short_corpo.mp4"; render(ep, ep["short"], curto, ep["musica_short"])
    TR.moldura_short(ep, tmp / "moldura.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", curto, "-i", tmp / "data.mp4", "-i", tmp / "moldura.png", "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[c][a0];[a0]loudnorm=I=-14:TP=-1.5:LRA=11[a];"
                    "color=black:s=1080x1920:r=24[bg];[c]scale=1080:608[m];[bg][m]overlay=0:656:shortest=1[b];[b][2:v]overlay=0:0[v]",
                    "-map", "[v]", "-map", "[a]", *enc, SAIDA / f"{nome}_short_trailer.mp4"], check=True)
    for a in (corpo, curto): a.unlink()
    print("ok", nome)


if __name__ == "__main__":
    fazer(sys.argv[1])
