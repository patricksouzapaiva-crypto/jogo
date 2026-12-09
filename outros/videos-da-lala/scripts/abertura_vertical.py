"""Abertura curta e vertical (1080x1920, 3 s) para os Shorts, reaproveitando peças de abertura.py e som_abertura.py.

Uso: python3 abertura_vertical.py [--previa]
"""
import math, os, subprocess, sys
sys.argv = [sys.argv[0]] + [a for a in sys.argv[1:] if a == "--previa"]
import numpy as np
import soundfile as sf
from PIL import Image

import abertura as A
import som_abertura as S

W, H, FPS, DUR = 1080, 1920, 30, 3.0
BASE = A.BASE
PREVIA = "--previa" in sys.argv

# quarto escalado para 1920 de altura e recortado em volta do puff
q = Image.open(f"{BASE}/src/quarto.png").convert("RGBA")
esc = H / q.height
q = q.resize((int(q.width * esc), H), Image.LANCZOS)
X0 = 330
quarto = q.crop((X0, 0, X0 + W, H))

PES = (540, 1660)
P_LIGHT = A.spr("poses_03", altura=1000)
P_CORACAO = A.spr("poses_04", altura=950)
L1 = A.letras("Vixi é a", 92)
L2 = A.letras("Meganzinha", 138)
LOGO = (540, 430)
EXPLOSAO = A.particulas(14, 0.05, (PES[0], PES[1] - 600), vel=(600, 1000))
pisca = [(x, y, im, f, v) for (x, y, im, f, v) in A.pisca]


def quadro(t):
    cena = Image.new("RGBA", (W, H))
    cena.alpha_composite(quarto)
    for k, (x, y, im, fase, vel) in enumerate(pisca):
        a = 0.5 + 0.5 * math.sin(t * vel + fase)
        A.colar(cena, im, (x * 0.56) % W, 120 + (y * 1.5) % 1100, escala=0.8 + 0.5 * a, alfa=a * 0.9)

    cx, cy = PES
    if t < 1.55:                                   # entra pulando com o lightstick
        u = A.ease_out_back(t / 0.35)
        A.colar(cena, P_LIGHT, cx, cy, escala=0.6 + 0.4 * u, rot=7 * math.sin(t * 7), ancora="base")
    else:                                          # coraçãozinho e piscadinha
        u = t - 1.55
        A.colar(cena, P_CORACAO, cx, cy, escala=0.85 + 0.15 * A.ease_out_back(u / 0.3), sy=1 + 0.02 * math.sin(u * 8),
                rot=3 * math.sin(u * 4), ancora="base")

    for p in EXPLOSAO:
        u = t - p["t0"]
        if 0 <= u <= 1.3:
            A.colar(cena, p["im"], p["x"] + p["vx"] * u, p["y"] + p["vy"] * u + 900 * u * u,
                    escala=p["esc"] * 1.3 * A.ease_out_back(u / 0.2), rot=p["rot"] + p["vr"] * u, alfa=min(1, (1.3 - u) * 2.5))

    for linha, base_y, t_ini in ((L1, LOGO[1] - 85, 0.35), (L2, LOGO[1] + 60, 0.5)):
        for i, (x, im) in enumerate(linha):
            ti = t_ini + i * 0.035
            u = A.prog(t, ti, ti + 0.5)
            if u <= 0:
                continue
            y = base_y - (1 - A.ease_out_bounce(u)) * 800
            onda = 8 * math.sin((t - ti) * 5 + i * 0.7) if u >= 1 else 0
            A.colar(cena, im, LOGO[0] + x, y + onda, rot=4 * math.sin(i * 1.7) * (1 - u) + 2 * math.sin(t * 3 + i))
    if t > 1.2:
        for k, (dx, dy) in enumerate(((-430, -170), (440, -150), (-420, 170), (450, 160))):
            a = 0.5 + 0.5 * math.sin(t * 7 + k * 1.6)
            A.colar(cena, A.estrelas[k % 2], LOGO[0] + dx, LOGO[1] + dy, escala=(0.6 + 0.5 * a) * A.ease_out_back(A.prog(t, 1.2, 1.5)),
                    rot=20 * a)

    if t > 2.35:
        u = A.ease_in_out(A.prog(t, 2.35, 2.9))
        A.colar(cena, A.coracao_grande, W / 2, H / 2 + 60, escala=0.05 + u * 9, rot=-8 * (1 - u))
        if t > 2.8:
            cena.alpha_composite(Image.new("RGBA", (W, H), (255, 133, 192, int(255 * A.prog(t, 2.8, 2.95)))))
    return cena.convert("RGB")


def som(saida):
    S.L = np.zeros(int(S.SR * DUR)); S.R = np.zeros_like(S.L)
    for k, n in enumerate(["C6", "E6", "G6", "C7"]):
        S.por(0.0 + k * 0.07, S.sino(S.hz(n), 0.8), 0.13)
    S.por(0.0, S.boing(330, 820, 0.45), 0.22)
    for k in range(7):
        S.por(0.05 + k * 0.035, S.pop(700 + 130 * k), 0.14, pan=0.3 * math.sin(k * 2))
    b = 60 / 150
    for c, (raiz, notas) in enumerate([("C3", ["C5", "E5", "G5"]), ("F2", ["C5", "F5", "A5"]), ("G2", ["B4", "D5", "G5"])]):
        S.por(0.3 + c * 2 * b, S.baixo(S.hz(raiz)), 0.22)
        S.por(0.3 + c * 2 * b, S.pad([S.hz(n) for n in notas], 2 * b + 0.1), 0.07)
    for k, n in enumerate(["E6", "G6", "C7", "G6", "A6", "C7", "F6", "A6", "B6", "D7"]):
        S.por(0.3 + k * b / 2, S.sino(S.hz(n), 0.6), 0.13, pan=0.25 * math.sin(k * 1.3))
    for k in range(18):
        S.por(0.35 + (k if k < 6 else k - 6 + 4.3) * 0.035 + 0.3, S.pop(600 + 60 * k, 0.07), 0.12)
    S.por(1.2, S.brilho(0.8, 14, 2200, 6000), 0.16)
    S.por(1.55, S.pop(1300), 0.18)
    S.por(2.3, S.whoosh(0.6), 0.22)
    for n in ["C5", "E5", "G5", "C6", "E6"]:
        S.por(2.85, S.sino(S.hz(n), 0.15), 0.12)
    st = np.stack([S.L, S.R], 1)
    fim = np.linspace(1, 0, int(0.12 * S.SR)); st[-len(fim):] *= fim[:, None]
    st = np.tanh(st * 1.4) / np.tanh(1.4) * 0.9
    sf.write(saida, st, S.SR)


if __name__ == "__main__":
    if PREVIA:
        from PIL import Image as I
        ims = [quadro(s).resize((360, 640)) for s in (0.2, 0.8, 1.4, 2.0, 2.6)]
        o = I.new("RGB", (360 * 5, 640))
        for k, im in enumerate(ims):
            o.paste(im, (k * 360, 0))
        o.save(f"{BASE}/previa_vertical.jpg", quality=88)
        sys.exit()
    sem_som, wav = f"{BASE}/abertura_vertical_sem_som.mp4", f"{BASE}/som_vertical.wav"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", sem_som],
                          stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write(quadro(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    som(wav)
    final = f"{BASE}/abertura_meganzinha_vertical.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sem_som, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", final], check=True)
    print("ok", final)
