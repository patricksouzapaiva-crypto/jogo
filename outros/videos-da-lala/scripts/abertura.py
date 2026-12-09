"""Abertura animada da Meganzinha (1920x1080, 30 fps), desenhada quadro a quadro com PIL e codificada com ffmpeg.

Uso: python3 abertura.py [saida.mp4] [--previa]
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "/tmp/claude-0/outros/videos-da-lala/abertura"
SPR = f"{BASE}/sprites"
W, H, FPS = 1920, 1080, 30
DUR = 6.5
PREVIA = "--previa" in sys.argv
SAIDA = next((a for a in sys.argv[1:] if not a.startswith("--")), f"{BASE}/abertura_sem_som.mp4")
FONTE_LOGO = f"{BASE}/fontes/Fredoka-700.ttf"
FONTE_KO = "/home/user/jogo/video/painel/fontes/NanumPenScript-Regular.ttf"
PLUM, ROSA, BRANCO = (90, 26, 60, 255), (255, 105, 170, 255), (255, 255, 255, 255)
random.seed(7)


def spr(nome, largura=None, altura=None):
    im = Image.open(f"{SPR}/{nome}.png").convert("RGBA")
    if largura:
        im = im.resize((int(largura), int(im.height * largura / im.width)), Image.LANCZOS)
    elif altura:
        im = im.resize((int(im.width * altura / im.height), int(altura)), Image.LANCZOS)
    return im


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_back(x, s=1.9):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def ease_out_bounce(x):
    x = clamp(x)
    n, d = 7.5625, 2.75
    if x < 1 / d: return n * x * x
    if x < 2 / d: x -= 1.5 / d; return n * x * x + .75
    if x < 2.5 / d: x -= 2.25 / d; return n * x * x + .9375
    x -= 2.625 / d; return n * x * x + .984375

def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def prog(t, a, b):
    return clamp((t - a) / (b - a))


# ---------- composição ----------
def colar(fundo, im, cx, cy, escala=1.0, rot=0.0, alfa=1.0, ancora="centro", sx=1.0, sy=1.0):
    """Cola im com centro (ou pés, ancora='base') em (cx, cy)."""
    if escala <= 0.01 or alfa <= 0.01:
        return
    w, h = max(1, int(im.width * escala * sx)), max(1, int(im.height * escala * sy))
    s = im.resize((w, h), Image.BILINEAR)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alfa < 1:
        a = s.getchannel("A").point(lambda v: int(v * alfa))
        s.putalpha(a)
    x = int(cx - s.width / 2)
    y = int(cy - s.height / 2) if ancora == "centro" else int(cy - s.height + (s.height - h) / 2)
    if x >= fundo.width or y >= fundo.height or x + s.width <= 0 or y + s.height <= 0:
        return
    fundo.alpha_composite(s, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def sticker_texto(txt, tam, fonte=FONTE_LOGO, cor=ROSA, contorno=BRANCO, borda=PLUM, sombra=True):
    f = ImageFont.truetype(fonte, tam)
    l, t, r, b = f.getbbox(txt, stroke_width=22)
    im = Image.new("RGBA", (r - l + 40, b - t + 50), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = (20 - l, 20 - t)
    if sombra:
        d.text((o[0] + 6, o[1] + 12), txt, font=f, fill=(200, 60, 130, 150), stroke_width=22, stroke_fill=(200, 60, 130, 150))
    d.text(o, txt, font=f, fill=borda, stroke_width=22, stroke_fill=borda)
    d.text(o, txt, font=f, fill=cor, stroke_width=10, stroke_fill=contorno)
    return im


# ---------- recursos ----------
quarto = Image.open(f"{BASE}/src/quarto.png").convert("RGBA")
ESC_Q = W / quarto.width * 1.0006
quarto = quarto.resize((W, int(quarto.height * ESC_Q) + 1), Image.LANCZOS).crop((0, 0, W, H))

# brilho da TV (retângulo da tela, em coordenadas 1920x1080)
TV = (1475, 300, 1905, 600)
glow_tv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow_tv).rounded_rectangle((TV[0] - 30, TV[1] - 30, TV[2] + 30, TV[3] + 30), 40, fill=(255, 190, 235, 255))
glow_tv = glow_tv.filter(ImageFilter.GaussianBlur(45))
flash_tv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(flash_tv).rounded_rectangle(TV, 18, fill=(255, 235, 248, 255))
flash_tv = flash_tv.filter(ImageFilter.GaussianBlur(30))

ALT = 560  # altura da personagem em pé
P_SENTADA = spr("poses_01", altura=ALT * 0.98)
P_PULO = spr("poses_02", altura=ALT * 0.98)
P_LIGHT = spr("poses_03", altura=ALT * 1.05)
P_CORACAO = spr("poses_04", altura=ALT)
PES = (560, 905)   # ponto dos pés/base da personagem

coracoes = [spr("enfeites_01", 90), spr("enfeites_02", 90), spr("enfeites_03", 80)]
estrelas = [spr("enfeites_04", 70), spr("enfeites_05", 55), spr("enfeites_06", 40), spr("enfeites_07", 60), spr("enfeites_08", 60)]
notas = [spr("enfeites_10", 60), spr("enfeites_11", 70)]
balao = spr("enfeites_12", 300)
fb = ImageFont.truetype(FONTE_KO, 120)
d = ImageDraw.Draw(balao)
d.text((balao.width / 2, balao.height * 0.44), "꺄아~!", font=fb, fill=PLUM, anchor="mm")
coracao_grande = spr("enfeites_01")
cara_coracao = Image.open(f"{BASE}/src/icone.png").convert("RGBA")
_m = Image.new("L", cara_coracao.size, 0); ImageDraw.Draw(_m).ellipse((8, 8, cara_coracao.width - 8, cara_coracao.height - 8), fill=255)
cara_coracao.putalpha(_m); cara_coracao = cara_coracao.resize((330, 330), Image.LANCZOS)

# logo letra a letra
LINHA1, LINHA2 = "Vixi é a", "Meganzinha"
def letras(txt, tam):
    """Cada letra num quadro de mesma altura e mesma linha de base, para alinhar ao animar."""
    f = ImageFont.truetype(FONTE_LOGO, tam)
    asc, desc = f.getmetrics()
    track = tam * 0.12                       # espaço extra entre letras, para o contorno grosso não engolir o "i"
    sb, sf = int(tam * 0.13), int(tam * 0.06)
    total = f.getlength(txt) + track * (len(txt) - 1)
    out = []
    for i, ch in enumerate(txt):
        if ch == " ":
            continue
        larg = f.getlength(ch)
        im = Image.new("RGBA", (int(larg) + 80, asc + desc + 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        o = (40, 40 + asc)
        d.text((o[0] + 6, o[1] + 12), ch, font=f, fill=(200, 60, 130, 150), anchor="ls", stroke_width=sb, stroke_fill=(200, 60, 130, 150))
        d.text(o, ch, font=f, fill=PLUM, anchor="ls", stroke_width=sb, stroke_fill=PLUM)
        d.text(o, ch, font=f, fill=ROSA, anchor="ls", stroke_width=sf, stroke_fill=BRANCO)
        x = f.getlength(txt[:i]) + track * i - total / 2 + (larg + 80) / 2 - 40
        out.append((x, im))
    return out
L1 = letras(LINHA1, 105)
L2 = letras(LINHA2, 175)
LOGO_C = (1215, 235)

# brilhos fixos piscando pelo quarto
pisca = [(random.randint(60, W - 60), random.randint(40, 600), random.choice(estrelas[1:3]), random.random() * 6.28,
          random.uniform(1.5, 3.0)) for _ in range(14)]

# partículas da explosão de corações (no pulo)
def particulas(n, t0, origem, vel=(500, 900)):
    ps = []
    for _ in range(n):
        ang = random.uniform(-math.pi * 0.95, -math.pi * 0.05)
        v = random.uniform(*vel)
        ps.append(dict(t0=t0 + random.uniform(0, 0.12), x=origem[0], y=origem[1], vx=math.cos(ang) * v,
                       vy=math.sin(ang) * v, im=random.choice(coracoes + estrelas[:2] + estrelas[3:]),
                       esc=random.uniform(0.45, 0.95), rot=random.uniform(-30, 30), vr=random.uniform(-160, 160)))
    return ps
EXPLOSAO = particulas(16, 1.45, (PES[0], PES[1] - 420))
EXPLOSAO2 = particulas(12, 4.05, (LOGO_C[0], LOGO_C[1] + 40), vel=(350, 700))
NOTAS = [dict(t0=2.3 + i * 0.28, x=TV[0] + 60 + (i * 97) % 300, im=notas[i % 2]) for i in range(8)]


def quadro(t):
    # câmera: zoom lento de 1.00 a 1.06 em direção ao centro da cena
    z = 1 + 0.06 * ease_in_out(t / DUR)
    cena = Image.new("RGBA", (W, H))
    cena.alpha_composite(quarto)

    # TV pulsando + flash
    puls = 0.45 + 0.2 * math.sin(t * 5)
    flash = max(0.0, 1 - abs(t - 1.25) / 0.18) if t < 1.6 else 0.0
    g = glow_tv.copy(); g.putalpha(glow_tv.getchannel("A").point(lambda v: int(v * min(1, puls + flash))))
    cena.alpha_composite(g)
    if flash > 0:
        f2 = flash_tv.copy(); f2.putalpha(flash_tv.getchannel("A").point(lambda v: int(v * flash * 0.6)))
        cena.alpha_composite(f2)

    for (x, y, im, fase, vel) in pisca:
        a = 0.5 + 0.5 * math.sin(t * vel + fase)
        colar(cena, im, x, y, escala=0.6 + 0.4 * a, alfa=a * 0.9)

    # notas saindo da TV
    for n in NOTAS:
        u = (t - n["t0"]) / 1.6
        if 0 <= u <= 1:
            colar(cena, n["im"], n["x"] + 25 * math.sin(u * 9), TV[1] - 10 - 260 * u, escala=0.9, rot=15 * math.sin(u * 7),
                  alfa=min(1, (1 - u) * 2, u * 6))

    # ----- personagem -----
    cx, cy = PES
    if t < 1.32:                                   # sentada, respirando; susto no flash
        resp = 1 + 0.012 * math.sin(t * 6)
        susto = max(0.0, 1 - abs(t - 1.27) / 0.08)
        colar(cena, P_SENTADA, cx, cy + 10, sy=resp * (1 + 0.05 * susto), sx=1 - 0.03 * susto, ancora="base")
    elif t < 2.45:                                 # pulo de alegria com estica-e-puxa
        u = (t - 1.32) / 1.13
        if u < 0.12:                                # agacha
            k = u / 0.12; colar(cena, P_PULO, cx, cy, sx=1 + 0.12 * k, sy=1 - 0.15 * k, ancora="base")
        else:
            v = (u - 0.12) / 0.88
            alt = 330 * 4 * v * (1 - v)
            estica = 1 + 0.1 * (1 - abs(2 * v - 1)) if v < 0.92 else 1 - 0.1 * math.sin((v - 0.92) / 0.08 * math.pi)
            colar(cena, P_PULO, cx, cy - alt, sx=2 - estica, sy=estica, rot=8 * math.sin(v * math.pi * 2), ancora="base")
    elif t < 3.95:                                 # balançando o lightstick
        u = t - 2.45
        entra = ease_out_back(u / 0.25)
        colar(cena, P_LIGHT, cx, cy, escala=0.85 + 0.15 * entra, rot=7 * math.sin(u * 6.5), ancora="base")
        # balão "꺄아~!"
        bp = ease_out_back(prog(t, 2.6, 2.9))
        if t < 3.85:
            colar(cena, balao, cx + 300, cy - 590, escala=bp * (1 + 0.03 * math.sin(t * 14)), rot=-6)
        # rostinho de olhos de coração aparece no canto
        cp = ease_out_back(prog(t, 2.95, 3.25)) * (1 - prog(t, 3.75, 3.95))
        colar(cena, cara_coracao, 250, 260, escala=cp, rot=10 * math.sin(t * 4))
    else:                                          # coraçãozinho de dedo e piscadinha
        u = t - 3.95
        entra = ease_out_back(u / 0.3)
        bob = 1 + 0.02 * math.sin(u * 8)
        colar(cena, P_CORACAO, cx, cy, escala=(0.85 + 0.15 * entra), sy=bob, rot=3 * math.sin(u * 4), ancora="base")

    # explosões de corações
    for ps in (EXPLOSAO, EXPLOSAO2):
        for p in ps:
            u = t - p["t0"]
            if 0 <= u <= 1.3:
                x = p["x"] + p["vx"] * u
                y = p["y"] + p["vy"] * u + 700 * u * u
                colar(cena, p["im"], x, y, escala=p["esc"] * ease_out_back(u / 0.2), rot=p["rot"] + p["vr"] * u,
                      alfa=min(1, (1.3 - u) * 2.5))

    # ----- logo -----
    for linha, base_y, t_ini in ((L1, LOGO_C[1] - 95, 3.9), (L2, LOGO_C[1] + 60, 4.05)):
        for i, (x, im) in enumerate(linha):
            ti = t_ini + i * 0.045
            u = prog(t, ti, ti + 0.55)
            if u <= 0:
                continue
            y = base_y - (1 - ease_out_bounce(u)) * 700
            onda = 8 * math.sin((t - ti) * 5 + i * 0.7) if u >= 1 else 0
            colar(cena, im, LOGO_C[0] + x, y + onda, rot=4 * math.sin(i * 1.7) * (1 - u) + 2 * math.sin(t * 3 + i))
    if t > 4.6:
        for k, (dx, dy) in enumerate(((-560, -150), (560, -120), (-520, 140), (590, 120))):
            a = 0.5 + 0.5 * math.sin(t * 7 + k * 1.6)
            colar(cena, estrelas[k % 2], LOGO_C[0] + dx, LOGO_C[1] + dy, escala=(0.6 + 0.5 * a) * ease_out_back(prog(t, 4.6, 4.9)),
                  rot=20 * a)

    # câmera
    if z != 1:
        zw, zh = W / z, H / z
        fx, fy = 0.55, 0.55
        x0, y0 = (W - zw) * fx, (H - zh) * fy
        cena = cena.crop((int(x0), int(y0), int(x0 + zw), int(y0 + zh))).resize((W, H), Image.BILINEAR)

    # transição: coração cresce e cobre a tela
    if t > 5.55:
        u = ease_in_out(prog(t, 5.55, 6.25))
        colar(cena, coracao_grande, W / 2, H / 2 + 40, escala=0.05 + u * 7.5, rot=-8 * (1 - u))
        if t > 6.1:
            rosa = Image.new("RGBA", (W, H), (255, 133, 192, int(255 * prog(t, 6.1, 6.3))))
            cena.alpha_composite(rosa)
    return cena.convert("RGB")


if __name__ == "__main__":
    n = int(DUR * FPS)
    if PREVIA:
        for s in (0.5, 1.25, 1.8, 3.1, 4.6, 5.3, 5.9):
            quadro(s).resize((960, 540)).save(f"{BASE}/previa_{s:.2f}.jpg", quality=88)
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", SAIDA],
                          stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(quadro(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    print("ok", SAIDA)
