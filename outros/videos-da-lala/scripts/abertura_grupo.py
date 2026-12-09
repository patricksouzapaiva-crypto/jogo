"""Abertura do grupo (ILLIT), no estilo "vinheta de apresentação" — versão fofa da Meganzinha.

Estrutura (~10,6 s, 1920x1080, 30 fps):
  0.00  fitas pastel com "ILLIT" repetido entram na diagonal sobre o preto
  0.40  fundo amarelo estampado + carimbo "BORA!" que pula e explode num zoom
  1.15  desfile: a Meganzinha atravessa a faixa pulando, com corações
  2.05  5 cartões de integrante (0,66 s cada): cor dela, nome repetido na diagonal,
        recorte em movimento com borda branca de adesivo, brilhos e etiqueta do nome
  5.35  I-L-L-I-T letra a letra, o fundo troca de cor a cada letra
  6.55  foto do grupo recortada
  7.25  túnel de listras pastel
  7.65  4 cortes rápidos de momentos engraçados, com chiado de TV pastel entre eles
  9.45  carimbo do logo "Vixi é a Meganzinha"  → corta para os cartões amarelos

Recortes de cada integrante: PNGs em GRUPO/<NOME>/*.png (gerados por recortes_integrantes.py).
Cortes rápidos: GRUPO/cortes/*.mp4 (1920x1080, >= 0,45 s cada).

uso: python3 abertura_grupo.py [saida.mp4] [--previa]
"""
import math, os, random, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import abertura as A
from estilo_lala import INTEGRANTES

W, H, FPS = 1920, 1080, 30
BASE = "/tmp/claude-0/outros/videos-da-lala"
GRUPO = f"{BASE}/grupo"
FONTE = f"{BASE}/abertura/fontes/Fredoka-700.ttf"
PREVIA = "--previa" in sys.argv
SAIDA = next((a for a in sys.argv[1:] if not a.startswith("--")), f"{GRUPO}/abertura_grupo_sem_som.mp4")
ORDEM = ["YUNAH", "MINJU", "MOKA", "WONHEE", "IROHA"]
PLUM = (90, 26, 60)
random.seed(11)

T_FITAS, T_BORA, T_DESFILE, T_MEMB, D_MEMB = 0.0, 0.40, 1.15, 2.05, 0.66
T_LETRAS = T_MEMB + D_MEMB * 5          # 5.35
D_LETRA = 0.22
T_FOTO = T_LETRAS + D_LETRA * 5 + 0.1   # 6.55
T_TUNEL, T_CORTES, D_CORTE = 7.25, 7.65, 0.45
T_LOGO = T_CORTES + 4 * D_CORTE         # 9.45
DUR = T_LOGO + 1.6                      # 11.05


def escurece(c, k):
    return tuple(int(v * k) for v in c[:3])

def clareia(c, k):
    return tuple(int(v + (255 - v) * k) for v in c[:3])


# ---------- estampa diagonal com palavra repetida ----------
_EST = {}
def estampa(palavra, fundo, tinta, tam=120, ang=18, desloc=0.0):
    """Fundo liso com a palavra repetida em linhas tortas (cada linha anda para um lado)."""
    chave = (palavra, fundo, tinta, tam, ang)
    if chave not in _EST:
        f = ImageFont.truetype(FONTE, tam)
        lado = int(math.hypot(W, H)) + 400
        linha_w = int(f.getlength(palavra + "  "))
        reps = lado // linha_w + 3
        alt = int(tam * 1.05)
        linhas = []
        for i in range(lado // alt + 2):
            im = Image.new("RGBA", (linha_w * reps, alt), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for k in range(reps):
                d.text((k * linha_w, alt // 2), palavra, font=f, fill=tinta, anchor="lm")
            linhas.append(im)
        _EST[chave] = (linhas, linha_w, alt, lado)
    linhas, linha_w, alt, lado = _EST[chave]
    tela = Image.new("RGBA", (lado, lado), fundo)
    for i, im in enumerate(linhas):
        dx = ((desloc * (1 if i % 2 else -1) * 220) + (i * linha_w * 0.37)) % linha_w
        tela.alpha_composite(im, (int(-dx), i * alt))
    tela = tela.rotate(ang, resample=Image.BILINEAR)
    x0, y0 = (lado - W) // 2, (lado - H) // 2
    return tela.crop((x0, y0, x0 + W, y0 + H))


# ---------- texto grosso com contorno ----------
def texto_grosso(txt, tam, cor=(255, 255, 255), borda=PLUM, sombra=True, sb=None):
    f = ImageFont.truetype(FONTE, tam)
    sb = sb or int(tam * 0.09)
    l, t, r, b = f.getbbox(txt, stroke_width=sb)
    im = Image.new("RGBA", (r - l + 60, b - t + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = (30 - l, 30 - t)
    if sombra:
        d.text((o[0] + 8, o[1] + 14), txt, font=f, fill=borda + (120,), stroke_width=sb, stroke_fill=borda + (120,))
    d.text(o, txt, font=f, fill=cor + (255,), stroke_width=sb, stroke_fill=borda + (255,))
    return im


def borda_adesivo(rgba, grossura=14, cor=(255, 255, 255), sombra=True):
    """Contorno branco grosso em volta do recorte (cara de adesivo) + sombra suave."""
    pad = grossura * 2 + 20
    big = Image.new("RGBA", (rgba.width + pad * 2, rgba.height + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(rgba, (pad, pad))
    a = big.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    contorno = a.filter(ImageFilter.MaxFilter(grossura * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if sombra:
        sh = Image.new("RGBA", big.size, PLUM + (0,))
        sh.putalpha(contorno.point(lambda v: v * 0.35).filter(ImageFilter.GaussianBlur(10)))
        out.alpha_composite(sh, (10, 16))
    cam = Image.new("RGBA", big.size, cor + (255,))
    cam.putalpha(contorno)
    out.alpha_composite(cam)
    out.alpha_composite(big)
    return out


# ---------- material ----------
def carregar_recortes(nome, altura):
    arqs = sorted(glob.glob(f"{GRUPO}/{nome}/*.png"))
    if not arqs:   # sem recorte ainda: usa a Meganzinha como marcador de lugar
        im = A.spr(f"poses_0{ORDEM.index(nome) % 5 + 1}" if nome in ORDEM else "poses_04", altura=altura)
        return [borda_adesivo(im)]
    out = []
    for a in arqs:
        im = Image.open(a).convert("RGBA")
        im = im.resize((int(im.width * altura / im.height), int(altura)), Image.LANCZOS)
        out.append(borda_adesivo(im))
    return out


REC = {n: carregar_recortes(n, 900) for n in ORDEM}
REC_GRUPO = carregar_recortes("GRUPO", 700)
CORTES = sorted(glob.glob(f"{GRUPO}/cortes/*.mp4"))[:4]

def ler_corte(arq, n):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", arq, "-frames:v", str(n),
                          "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    q = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [Image.fromarray(x).convert("RGBA") for x in q]

N_CORTE = int(D_CORTE * FPS) + 1
QUADROS_CORTES = [ler_corte(c, N_CORTE) for c in CORTES]

BRILHOS = [A.spr(f"enfeites_0{i}", largura=90) for i in (4, 5, 6, 7)]
CORACOES = [A.spr(f"enfeites_0{i}", largura=110) for i in (1, 2, 3)]
POSE_PULO = A.spr("poses_02", altura=380)
POSE_LIGHT = A.spr("poses_03", altura=400)
POSE_CORA = A.spr("poses_04", altura=380)
BORA = texto_grosso("BORA!", 330, cor=(255, 255, 255), borda=PLUM, sb=26)
LETRAS_ILLIT = [texto_grosso(c, 520, cor=(255, 255, 255), borda=PLUM, sb=34) for c in "ILLIT"]
CORES_LETRAS = [INTEGRANTES[n] for n in ORDEM]
ETIQUETAS = {n: texto_grosso(n, 120, cor=(255, 255, 255), borda=escurece(INTEGRANTES[n], 0.45), sb=12) for n in ORDEM}

# fundos prontos (as estampas andam devagar, então recalcula só a cada 3 quadros)
AMARELO_FX = (255, 226, 120)
FITAS = [((255, 190, 215), (235, 120, 170)), ((190, 225, 255), (110, 160, 230)), ((255, 236, 150), (235, 180, 60))]


def fundo_membro(nome, t):
    c = INTEGRANTES[nome]
    return estampa(nome, clareia(c, 0.08) + (255,), escurece(c, 0.78) + (255,), tam=110, desloc=round(t * 10) / 10)


def estatica(t, seed):
    """Chiado de TV em listras pastel (não o cinza agressivo)."""
    rng = np.random.default_rng(seed)
    faixas = rng.integers(0, 6, size=H // 12 + 1)
    pal = np.array([(255, 190, 215), (190, 225, 255), (255, 236, 150), (200, 240, 215), (225, 205, 255), (255, 255, 255)], np.uint8)
    img = pal[faixas].repeat(12, axis=0)[:H][:, None, :].repeat(W, axis=1)
    ruido = rng.integers(-40, 40, size=(H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1)
    img = np.clip(img.astype(int) + ruido, 0, 255).astype(np.uint8)
    off = int(math.sin(t * 90) * 30)
    img = np.roll(img, off, axis=1)
    return Image.fromarray(img).convert("RGBA")


# ---------- cenas ----------
def cena_fitas(t):
    tela = Image.new("RGBA", (W, H), (20, 12, 24, 255))
    for i, (fundo, tinta) in enumerate(FITAS[:2]):
        p = A.ease_out_back(A.prog(t, 0.04 + i * 0.1, 0.28 + i * 0.1), 1.2)
        fita = estampa("ILLIT", fundo + (255,), tinta + (255,), tam=70, ang=0, desloc=t * 2)
        fita = fita.crop((0, 0, W + 400, 210)) if False else fita.crop((0, 0, W, 210))
        fita = fita.rotate(-6 + i * 9, expand=True, resample=Image.BICUBIC)
        x = (-W - 200) * (1 - p) * (1 if i % 2 == 0 else -1) + W / 2
        A.colar(tela, fita, x, 400 + i * 260)
    return tela


def cena_bora(t):
    tl = t - T_BORA
    tela = estampa("ILLIT", AMARELO_FX + (255,), (240, 180, 70, 255), tam=95, desloc=tl * 2)
    if tl < 0.55:
        e = 0.2 + 0.8 * A.ease_out_back(A.prog(tl, 0.0, 0.25), 2.4)
        A.colar(tela, BORA, W / 2, H / 2, escala=e, rot=-6 + 6 * A.prog(tl, 0, 0.3))
    else:  # explode: zoom enorme + gira
        p = A.prog(tl, 0.55, 0.75)
        A.colar(tela, BORA, W / 2 + 200 * p, H / 2, escala=1 + 7 * p ** 1.6, rot=-25 * p)
    return tela


def cena_desfile(t):
    tl = t - T_DESFILE
    tela = Image.new("RGBA", (W, H), (34, 20, 40, 255))
    d = ImageDraw.Draw(tela)
    d.rectangle((0, 210, W, 870), fill=(255, 246, 250))
    for x in range(-60, W + 60, 120):  # bolinhas na faixa
        for y in (250, 830):
            d.ellipse((x + (tl * 300) % 120 - 10, y - 10, x + (tl * 300) % 120 + 10, y + 10), fill=(255, 205, 225))
    poses = [POSE_PULO, POSE_LIGHT, POSE_CORA]
    for i, p in enumerate(poses):
        x = -300 + (tl * 2300) - i * 380
        pulo = abs(math.sin((tl * 9) + i * 1.3)) * 90
        A.colar(tela, p, x, 800 - pulo, ancora="base", rot=math.sin(tl * 12 + i) * 6)
    for k in range(7):  # corações que sobem
        tk = tl - k * 0.1
        if tk > 0:
            A.colar(tela, CORACOES[k % 3], 200 + k * 250, 760 - tk * 650, escala=0.6 + 0.2 * (k % 2), alfa=A.clamp(1.4 - tk * 1.6))
    return tela


def cena_membro(t):
    i = int((t - T_MEMB) // D_MEMB)
    nome = ORDEM[i]
    tl = t - T_MEMB - i * D_MEMB
    tela = fundo_membro(nome, tl)
    fr = REC[nome]
    im = fr[min(int(tl * FPS), len(fr) - 1)]
    # entra de lado com um "tum" e respira
    lado = -1 if i % 2 == 0 else 1
    p = A.ease_out_back(A.prog(tl, 0, 0.16), 1.6)
    x = W * (0.42 if i % 2 == 0 else 0.58) + lado * 900 * (1 - p)
    esc = 1.0 + 0.04 * math.sin(tl * 7)
    A.colar(tela, im, x, H + 20, escala=esc, ancora="base", rot=lado * -2)
    # brilhos piscando
    for k, b in enumerate(BRILHOS):
        bx = [260, 1660, 1500, 380][k]
        by = [220, 260, 820, 860][k]
        piscar = 0.6 + 0.4 * math.sin(tl * 14 + k * 1.7)
        A.colar(tela, b, bx, by, escala=piscar * A.ease_out_back(A.prog(tl, 0.05 + k * 0.04, 0.2 + k * 0.04)), rot=tl * 90)
    # etiqueta do nome
    pe = A.ease_out_back(A.prog(tl, 0.12, 0.3), 2.2)
    ex = 1440 if i % 2 == 0 else 480
    A.colar(tela, ETIQUETAS[nome], ex, 930, escala=pe, rot=-5 * lado)
    # flash no corte
    if tl < 0.05:
        tela.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - tl / 0.05)))))
    return tela


def cena_letras(t):
    tl = t - T_LETRAS
    k = min(int(tl // D_LETRA), 4)
    c = CORES_LETRAS[k]
    tela = estampa("ILLIT", clareia(c, 0.1) + (255,), escurece(c, 0.8) + (255,), tam=95, desloc=tl * 2)
    larg = [l.width * 0.9 for l in LETRAS_ILLIT]
    total = sum(larg) - 160
    x = W / 2 - total / 2
    for j in range(k + 1):
        tj = tl - j * D_LETRA
        e = 0.9 * (1 + 0.6 * (1 - A.ease_out_back(A.prog(tj, 0, 0.14), 2.5)))
        rot = [-8, 5, -4, 7, -6][j]
        A.colar(tela, LETRAS_ILLIT[j], x + larg[j] / 2, H / 2 + [0, -20, 15, -10, 5][j], escala=e, rot=rot)
        x += larg[j] - 40
    return tela


def cena_foto(t):
    tl = t - T_FOTO
    tela = estampa("ILLIT", (255, 240, 222, 255), (245, 205, 175, 255), tam=95, desloc=tl * 2)
    im = REC_GRUPO[min(int(tl * FPS), len(REC_GRUPO) - 1)]
    p = A.ease_out_back(A.prog(tl, 0, 0.22), 1.8)
    A.colar(tela, im, W / 2, H + 30 + 500 * (1 - p), ancora="base", escala=1.0 + 0.03 * tl)
    for k in range(6):
        ang = k / 6 * math.tau + tl * 2
        A.colar(tela, CORACOES[k % 3], W / 2 + math.cos(ang) * 760, H / 2 + math.sin(ang) * 380,
                escala=0.7 * A.ease_out_back(A.prog(tl, 0.1 + k * 0.03, 0.3 + k * 0.03)))
    return tela


def cena_tunel(t):
    tl = t - T_TUNEL
    tela = Image.new("RGBA", (W, H), (34, 20, 40, 255))
    d = ImageDraw.Draw(tela)
    cores = [(255, 160, 200), (150, 205, 255), (255, 225, 120), (160, 230, 190), (205, 180, 255)]
    cx, cy = W / 2, H / 2
    for k in range(14, -1, -1):  # retângulos concêntricos que crescem (sensação de mergulho)
        s = ((k + tl * 9) % 15) / 15
        s = s ** 2.2
        w, h = W * 1.3 * s, H * 1.3 * s
        d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), outline=cores[k % 5], width=max(4, int(70 * s)))
    return tela


def cena_cortes(t):
    tl = t - T_CORTES
    i = min(int(tl // D_CORTE), 3)
    tj = tl - i * D_CORTE
    if tj < 0.07 or not QUADROS_CORTES:
        return estatica(t, int(t * FPS))
    q = QUADROS_CORTES[i % len(QUADROS_CORTES)]
    im = q[min(int(tj * FPS), len(q) - 1)].copy()
    # zoom leve tipo "punch"
    z = 1.0 + 0.06 * A.ease_out_back(A.prog(tj, 0.07, 0.2))
    im = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))


import marca_meganzinha as MM
ESC_M = 0.82
VERDE = (52, 114, 82)
MEGA = MM.letras_soltas("Meganzinha", MM.TAM2)
VIXI = MM.palavra("vixi é a", MM.TAM1)
COELHO = MM.coelho()
CEREJAS = [MM.cereja(fase=k / 8) for k in range(8)]
ENF = MM.enfeites()
_yy, _xx = np.mgrid[0:H, 0:W]
_v = (1 - 0.35 * (((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)).clip(0.5, 1)
FUNDO_VERDE = Image.fromarray((np.array(VERDE)[None, None] * _v[..., None]).astype(np.uint8)).convert("RGBA")
PONTINHOS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0, math.tau), random.choice([3, 4, 5])) for _ in range(40)]


def cena_logo(t):
    tl = t - T_LOGO
    tela = FUNDO_VERDE.copy()
    d = ImageDraw.Draw(tela)
    for x, y, f, r in PONTINHOS:   # pontinhos brilhando no fundo
        a = int(90 + 90 * math.sin(tl * 6 + f))
        d.ellipse((x - r, y - r - tl * 30, x + r, y + r - tl * 30), fill=(255, 255, 255, a) if False else (min(255, VERDE[0] + a), min(255, VERDE[1] + a), min(255, VERDE[2] + a), 255))
    cx, cy, e = W / 2 + 20, H / 2 - 10, ESC_M
    L = MM.LAYOUT
    # enfeites: aparecem e o brilho pulsa
    pe = A.prog(tl, 0.45, 0.7)
    puls = 0.85 + 0.15 * math.sin(tl * 10)
    for nome, chave in (("linha", "enfeite_linha"), ("grau", "grau"), ("mais", "mais")):
        A.colar(tela, ENF[nome], cx + L[chave][0] * e, cy + L[chave][1] * e, escala=e * (0.8 + 0.2 * pe), alfa=pe * puls)
    # Meganzinha letra a letra
    for k, (dx, dy, im) in enumerate(MEGA):
        pk = A.ease_out_back(A.prog(tl, 0.03 * k, 0.03 * k + 0.2), 2.6)
        A.colar(tela, im, cx + (L["linha2"][0] + dx) * e, cy + (L["linha2"][1] + dy) * e, escala=e * pk, rot=(1 - pk) * 20)
    # "vixi é a" cai de cima com quique
    pv = A.ease_out_bounce(A.prog(tl, 0.15, 0.5))
    A.colar(tela, VIXI, cx + L["linha1"][0] * e, cy + L["linha1"][1] * e - 500 * (1 - pv), escala=e)
    # coelhinho entra pela esquerda e balança
    pc = A.ease_out_back(A.prog(tl, 0.3, 0.6), 1.6)
    A.colar(tela, COELHO, cx + L["coelho"][0] * e - 700 * (1 - pc), cy + L["coelho"][1] * e,
            escala=e, rot=math.sin(tl * 7) * 5 * pc)
    # cereja entra girando pela direita, com o holográfico correndo
    pr = A.ease_out_back(A.prog(tl, 0.35, 0.65), 1.4)
    cer = CEREJAS[int(tl * 16) % len(CEREJAS)]
    A.colar(tela, cer, cx + L["cereja"][0] * e + 700 * (1 - pr), cy + L["cereja"][1] * e,
            escala=e * (0.9 + 0.1 * pr), rot=(1 - pr) * -200 + math.sin(tl * 5) * 4)
    if tl > DUR - T_LOGO - 0.12:  # saída: flash branco
        tela.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * A.prog(tl, DUR - T_LOGO - 0.12, DUR - T_LOGO)))))
    return tela


def quadro(t):
    if t < T_BORA:
        return cena_fitas(t)
    if t < T_DESFILE:
        return cena_bora(t)
    if t < T_MEMB:
        return cena_desfile(t)
    if t < T_LETRAS:
        return cena_membro(t)
    if t < T_FOTO:
        return cena_letras(t)
    if t < T_TUNEL:
        return cena_foto(t)
    if t < T_CORTES:
        return cena_tunel(t)
    if t < T_LOGO:
        return cena_cortes(t)
    return cena_logo(t)


# momentos de corte (para o som): usados por som_abertura_grupo.py
BATIDAS = ([T_BORA, T_DESFILE] + [T_MEMB + i * D_MEMB for i in range(5)] +
           [T_LETRAS + i * D_LETRA for i in range(5)] + [T_FOTO, T_TUNEL] +
           [T_CORTES + i * D_CORTE for i in range(4)] + [T_LOGO])


if __name__ == "__main__":
    os.makedirs(GRUPO, exist_ok=True)
    if PREVIA:
        ts = [0.25, 0.6, 1.6, 2.3, 3.0, 5.5, 6.9, 8.0, 9.6, 9.8, 10.1, 10.8]
        ims = [quadro(t).convert("RGB").resize((480, 270)) for t in ts]
        g = Image.new("RGB", (480 * 4, 270 * 3))
        for k, im in enumerate(ims):
            g.paste(im, ((k % 4) * 480, (k // 4) * 270))
        g.save(f"{GRUPO}/previa_abertura_grupo.jpg", quality=88)
        print(f"{GRUPO}/previa_abertura_grupo.jpg")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                           "-preset", "medium", "-pix_fmt", "yuv420p", SAIDA], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        ff.stdin.write(quadro(k / FPS).convert("RGB").tobytes())
        if k % 60 == 0:
            print(f"{k}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    print(SAIDA, DUR)
