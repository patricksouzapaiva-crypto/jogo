"""Smile Dog — exemplo da abertura (aviso + LEIAME + Mary em Chicago + SMILE.JPG + NOITE 1), 28/11.
Tudo desenhado em código (tela de DOS/Windows 95 num monitor CRT, envelope pardo), filme caseiro de Chicago em
domínio público (Prelinger, HMCTAClarkWentworth98222) com noite americana e VHS, e a imagem parte_01 na miniatura.
Som: zumbido de CRT, drive de disquete e HD sintetizados aqui; mouse, teclado e papel do Lumina SFX (CC0).
Narração: Vigia (Gemini TTS, Algenib) em SD/gancho_bruto.wav, cortada em frases com as pausas do roteiro.
Saída: SD/exemplo_gancho.mp4 (1920x1080, H.264 yuv420p). Nada de mídia vai para o git."""
import json, math, os, subprocess, wave
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
SD = Path(os.environ.get("SD_TMP", "/tmp/claude-0/sd"))
PD = Path(os.environ.get("AH_PD", "/tmp/claude-0/ah/pd"))
FPS, W, H = 24, 960, 720
SR = 48000
rng = np.random.default_rng(13)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MAO = str(AQUI.parents[1] / "painel" / "fontes" / "NanumPenScript-Regular.ttf")

# ---------------- narração: frases do bruto (s) → posição no vídeo (s) ----------------
FRASES = [(10.40, 13.65, 7.6),    # Esse disquete chegou numa terça-feira.
          (13.65, 17.60, 11.6),   # Num envelope pardo. Sem remetente. Sem carta.
          (18.00, 21.95, 16.2),   # Só uma frase, escrita à mão, do lado de fora.
          (21.95, 24.30, 21.4),   # "Espalhe a palavra."
          (24.60, 29.60, 25.2),   # Eu sei de onde essa frase vem…
          (29.90, 40.40, 31.0),   # Em 1992, uma mulher em Chicago…
          (40.70, 46.50, 42.2),   # Ela guardou esse disquete por quinze anos…
          (46.70, 50.40, 49.6),   # Tem um arquivo aqui chamado smile.jpg.
          (50.70, 52.60, 54.2),   # Eu ainda não abri.
          (53.10, 59.37, 56.6)]   # Hoje eu vou abrir os outros…
DUR = 69.0
# cenas: (início, fim) — cada troca é uma fusão de 1 s
CENAS = {"aviso": (0.0, 4.5), "dos": (4.0, 12.2), "envelope": (11.2, 30.6), "chicago": (29.6, 48.6),
         "pasta": (47.6, 64.0), "noite": (63.0, DUR)}
FUSAO = 1.0


def ler_wav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


# ======================= IMAGEM =======================
def txt_img(w, h, linhas, fonte, tam, cor=(200, 200, 200), x=24, y=20, passo=None, fundo=(0, 0, 0)):
    img = Image.new("RGB", (w, h), fundo); d = ImageDraw.Draw(img); f = ImageFont.truetype(fonte, tam)
    passo = passo or int(tam * 1.35)
    for i, l in enumerate(linhas):
        d.text((x, y + i * passo), l, font=f, fill=cor)
    return img


# --- monitor CRT: curvatura, linhas, brilho que vaza, vinheta, cintilação ---
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_nx, _ny = (_xx / W - 0.5) * 2, (_yy / H - 0.5) * 2
_r2 = _nx ** 2 + _ny ** 2
_k = 0.07
MAPX = ((_nx * (1 + _k * _r2)) / 2 + 0.5) * W
MAPY = ((_ny * (1 + _k * _r2)) / 2 + 0.5) * H
VIN = np.clip(1.15 - 0.55 * _r2, 0, 1)[..., None]
FORA = ((np.abs(_nx * (1 + _k * _r2)) > 0.985) | (np.abs(_ny * (1 + _k * _r2)) > 0.985))[..., None]
LINHAS = (0.80 + 0.20 * (np.arange(H) % 3 != 0))[:, None, None].astype(np.float32)


def crt(im, f, liga=1.0):
    """im: float32 BGR 0..1, W×H (o conteúdo da tela)"""
    im = cv2.remap(im, MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    b, g, r = cv2.split(im)
    r = np.roll(r, 1, 1); b = np.roll(b, -1, 1)                              # convergência imperfeita
    im = cv2.merge([b, g, r])
    im = im + cv2.GaussianBlur(im, (0, 0), 6) * 0.55                          # brilho que vaza do fósforo
    im = im * LINHAS * VIN
    im = im * (1 + 0.025 * math.sin(f * 2.1) + rng.normal(0, 0.01))          # cintilação
    im = im + 0.018 + rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)     # vidro aceso + ruído
    im = np.where(FORA, 0.0, im) * liga
    return np.clip(im, 0, 1).astype(np.float32)


def vhs(im, f, forca=1.0, osd=None):
    im = np.clip(im, 0, 1).astype(np.float32)
    y = cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb)
    y[..., 1] = np.roll(cv2.blur(y[..., 1], (13, 1)), 4, 1); y[..., 2] = np.roll(cv2.blur(y[..., 2], (13, 1)), 4, 1)
    lum = y[..., 0]; y[..., 0] = np.clip(lum + (lum - cv2.blur(lum, (5, 1))) * 0.5, 0, 1)
    im = cv2.cvtColor(y, cv2.COLOR_YCrCb2BGR)
    im = im + rng.normal(0, 0.03 * forca, (H, W, 1)).astype(np.float32)
    im[::2] *= 0.94
    if rng.random() < 0.05 * forca:
        yy = int(rng.integers(0, H)); hh = int(rng.integers(2, 8))
        im[yy:yy + hh] = np.roll(im[yy:yy + hh], int(rng.integers(-30, 30)), 1) + 0.08
    pe = im[H - 16:]; im[H - 16:] = np.roll(pe, int(rng.integers(-8, 8)), 1) + rng.normal(0, 0.1, pe.shape)
    im = np.clip(im, 0, 1)
    if osd:
        img = Image.fromarray((im[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
        fo = ImageFont.truetype(MONO_B, 30)
        for t, (x, yy) in osd:
            d.text((x + 2, yy + 2), t, font=fo, fill=(15, 15, 15)); d.text((x, yy), t, font=fo, fill=(232, 232, 225))
        im = np.asarray(img)[..., ::-1].astype(np.float32) / 255
    return im


def pil2cv(img):
    return np.asarray(img.convert("RGB"))[..., ::-1].astype(np.float32) / 255


def suave(p):
    p = min(1, max(0, p)); return 0.5 - 0.5 * math.cos(math.pi * p)


def zoom(im, z, cx=0.5, cy=0.5):
    M = np.float32([[z, 0, W / 2 - z * cx * W], [0, z, H / 2 - z * cy * H]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# ---------- cena: aviso ----------
AVISO = pil2cv(txt_img(W, H, ["AVISO", "", "Este vídeo contém luzes piscando", "e imagens perturbadoras."],
                       SANS, 34, (225, 225, 225), x=0, y=250))
def _centro(img_linhas):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for txt, fo, tam, y, cor in img_linhas:
        f = ImageFont.truetype(fo, tam); w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=cor)
    return pil2cv(img)
AVISO = _centro([("AVISO", SANS_B, 44, 250, (235, 235, 235)), ("Este vídeo contém luzes piscando", SANS, 32, 335, (210, 210, 210)),
                 ("e imagens perturbadoras.", SANS, 32, 380, (210, 210, 210))])


def cena_aviso(t, f):
    a = suave(t / 0.6) * (1 - suave((t - 3.6) / 0.8))
    return AVISO * a + rng.normal(0, 0.01, (H, W, 1)).astype(np.float32)


# ---------- cena: DOS ----------
LISTA = [r"C:\>A:", r"A:\>", " Volume in drive A has no label", r" Directory of A:\\".replace("\\\\", "\\"), "",
         "LEIAME   TXT          412  13-03-92  23:47",
         "MARY_E   LOG       18.203  02-03-08   3:12",
         "REGRA    TXT           61  13-03-92  23:47",
         "VERSOES       <DIR>        ??-??-??  ??:??",
         "ATAQUE   HTM        4.880  21-08-02   0:00",
         "SMILE    JPG       47.104  13-03-92  23:47",
         "        5 file(s)     70.660 bytes", "        1 dir(s)     1.386.240 bytes free", "", r"A:\>"]
T_DIR = 6.2      # começa a digitar DIR
T_LISTA = 7.4    # a lista aparece (linha a linha, o drive lendo)


def cena_dos(t, f):
    tt = t - CENAS["dos"][0]
    liga = suave(tt / 0.5)
    linhas = LISTA[:2]
    if t >= T_DIR:
        n = min(3, int((t - T_DIR) / 0.16)); linhas = [LISTA[0], r"A:\>" + "DIR"[:n]]
    if t >= T_LISTA:
        k = int((t - T_LISTA) / 0.09)
        linhas = [LISTA[0], r"A:\>DIR"] + LISTA[2:2 + k]
    cursor = "_" if int(t * 2.2) % 2 == 0 else " "
    linhas = linhas[:-1] + [linhas[-1] + cursor]
    img = txt_img(W, H, linhas, MONO, 25, (190, 192, 190), x=70, y=70, passo=34)
    im = pil2cv(img)
    if t > 9.0:  # a câmera se aproxima devagar de SMILE.JPG
        im = zoom(im, 1 + 0.10 * suave((t - 9.0) / 3.5), 0.42, 0.55)
    return crt(im, f, liga)


# ---------- cena: envelope pardo ----------
def _envelope():
    EW, EH = 1600, 1200
    base = np.zeros((EH, EW, 3), np.float32)
    papel = np.array([62, 104, 150], np.float32) / 255                      # pardo (BGR)
    n = sum(cv2.resize(rng.random((EH // s, EW // s)).astype(np.float32), (EW, EH)) * a
            for s, a in [(2, 0.05), (8, 0.06), (40, 0.08)])
    fib = cv2.blur(rng.random((EH, EW)).astype(np.float32), (25, 1)) * 0.08
    env = papel * (0.88 + n + fib)[..., None]
    # a aba de cima (triângulo um pouco mais escuro com vinco)
    aba = np.zeros((EH, EW), np.uint8)
    cv2.fillPoly(aba, [np.array([[150, 230], [1450, 230], [800, 640]])], 1)
    env = env * (1 - 0.07 * aba[..., None])
    for p, q in [((150, 230), (800, 640)), ((1450, 230), (800, 640))]:
        cv2.line(env, p, q, tuple(float(c) * 0.75 for c in papel), 2, cv2.LINE_AA)
    mask = np.zeros((EH, EW), np.float32); cv2.rectangle(mask, (150, 230), (1450, 1080), 1, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.5)[..., None]
    mesa = np.array([20, 24, 30], np.float32) / 255 * (0.8 + cv2.resize(rng.random((60, 80)).astype(np.float32), (EW, EH))[..., None] * 0.3)
    im = mesa * (1 - mask) + env * mask
    # a frase escrita à mão (tinta azul-escura, levemente torta)
    tinta = Image.new("L", (EW, EH), 0); d = ImageDraw.Draw(tinta)
    d.text((470, 700), "Espalhe a palavra.", font=ImageFont.truetype(MAO, 118), fill=255)
    tinta = tinta.rotate(-3.5, resample=Image.BICUBIC, center=(800, 760))
    tn = cv2.GaussianBlur(np.asarray(tinta).astype(np.float32) / 255, (0, 0), 0.9)[..., None]
    im = im * (1 - tn * 0.85) + np.array([40, 22, 18], np.float32) / 255 * tn * 0.85
    # luz de abajur vindo de cima à esquerda; o resto cai no escuro
    yy, xx = np.mgrid[0:EH, 0:EW].astype(np.float32)
    luz = np.exp(-(((xx - 600) / 900) ** 2 + ((yy - 500) / 700) ** 2))
    luz2 = np.exp(-(((xx - 900) / 650) ** 2 + ((yy - 760) / 420) ** 2))
    return np.clip(im * (0.05 + 0.55 * luz + 0.35 * luz2)[..., None], 0, 1).astype(np.float32)
ENV = None


def cena_envelope(t, f):
    global ENV
    if ENV is None: ENV = _envelope()
    p = (t - CENAS["envelope"][0]) / (CENAS["envelope"][1] - CENAS["envelope"][0])
    EH, EW = ENV.shape[:2]
    # plano aberto → a frase (empurra devagar) → segura na frase
    z = 1.0 + 0.6 * suave(p * 1.35)
    cx = 800 + 40 * suave(p * 1.35); cy = 650 + 110 * suave(p * 1.35)
    cw, ch = EW / z * 0.82, EH / z * 0.82
    x0, y0 = cx - cw / 2, cy - ch / 2
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    im = cv2.warpAffine(ENV, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    im = im * (1 + 0.03 * math.sin(t * 1.7))                                 # a luz do abajur oscila
    return vhs(im, f, 0.8)


# ---------- cena: Chicago (filme caseiro, noite americana) ----------
def _quadros(arq, ini, dur, cache):
    if not cache.exists():
        cache.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", str(PD / arq), "-vf",
                        f"fps={FPS},crop=600:450:20:15,scale={W}:{H}", str(cache / "q%04d.png")], check=True)
    return sorted(cache.glob("q*.png"))
CHI = {}


def noite(im, exp=0.55):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    im = im * 0.45 + g * 0.55                                                # tira cor
    im = im * np.array([1.18, 1.0, 0.80], np.float32) * exp                 # frio e escuro
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    return np.clip(im * (0.55 + 0.45 * yy), 0, 1)                             # o céu desce mais


def cena_chicago(t, f):
    t0 = CENAS["chicago"][0]
    if not CHI:
        CHI["a"] = _quadros("CTA98222.mp4", 36.0, 10.5, SD / "cache_chi_a")
        CHI["b"] = _quadros("CTA98222.mp4", 400.0, 10.0, SD / "cache_chi_b")
    meio = t0 + 9.6                                                          # troca de plano no "Ela guardou"
    def q(lista, tt):
        return cv2.imread(str(lista[min(len(lista) - 1, max(0, int(tt * FPS)))])).astype(np.float32) / 255
    a = noite(q(CHI["a"], t - t0), 0.95); b = noite(q(CHI["b"], t - meio + 1.0), 0.9)
    k = suave((t - meio) / FUSAO)
    im = a * (1 - k) + b * k
    data = "MAR 13 1992" if t < meio + 0.5 else "MAR 14 1992"
    hora = f"11:{47 + int((t - t0) / 60):02d} PM" if t < meio + 0.5 else "3:12 AM"
    return vhs(im, f, 1.0, osd=[("▶ PLAY", (60, 50)), (data, (60, H - 110)), (hora, (60, H - 72))])


# ---------- cena: a pasta A:\ (Windows 95) ----------
CINZA = (192, 192, 192)
def _icone_txt(d, x, y):
    d.polygon([(x, y), (x + 34, y), (x + 46, y + 12), (x + 46, y + 56), (x, y + 56)], fill=(250, 250, 250), outline=(0, 0, 0))
    d.line([(x + 34, y), (x + 34, y + 12), (x + 46, y + 12)], fill=(0, 0, 0))
    for i in range(6): d.line([(x + 7, y + 20 + i * 6), (x + 38, y + 20 + i * 6)], fill=(90, 90, 90))
def _icone_pasta(d, x, y):
    d.rectangle([x, y + 8, x + 52, y + 50], fill=(230, 200, 70), outline=(0, 0, 0))
    d.rectangle([x, y, x + 22, y + 8], fill=(230, 200, 70), outline=(0, 0, 0))
def _icone_htm(d, x, y):
    _icone_txt(d, x, y); d.ellipse([x + 10, y + 22, x + 36, y + 48], fill=(40, 90, 200), outline=(0, 0, 30))
    d.text((x + 16, y + 22), "e", font=ImageFont.truetype(SANS_B, 20), fill=(255, 255, 255))

THUMB = None
def _pasta(selecionado=False):
    global THUMB
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 60, 60, 900, 640
    d.rectangle([x0, y0, x1, y1], fill=CINZA)
    d.line([(x0, y0), (x1, y0)], fill=(255, 255, 255)); d.line([(x0, y0), (x0, y1)], fill=(255, 255, 255))
    d.line([(x1, y0), (x1, y1)], fill=(60, 60, 60)); d.line([(x0, y1), (x1, y1)], fill=(60, 60, 60))
    for i in range(x1 - x0 - 8):                                             # barra de título em degradê
        c = (int(0 + 16 * i / (x1 - x0)), int(0 + 132 * i / (x1 - x0)), int(128 + 80 * i / (x1 - x0)))
        d.line([(x0 + 4 + i, y0 + 4), (x0 + 4 + i, y0 + 30)], fill=c)
    ft = ImageFont.truetype(SANS_B, 18); fs = ImageFont.truetype(SANS, 16)
    d.text((x0 + 12, y0 + 7), "3½ Disquete (A:)", font=ft, fill=(255, 255, 255))
    for i, s in enumerate(["_", "□", "X"]):
        bx = x1 - 82 + i * 26; d.rectangle([bx, y0 + 8, bx + 22, y0 + 27], fill=CINZA, outline=(0, 0, 0))
        d.text((bx + 6, y0 + 5), s, font=fs, fill=(0, 0, 0))
    d.text((x0 + 12, y0 + 40), "Arquivo   Editar   Exibir   Ajuda", font=fs, fill=(0, 0, 0))
    d.rectangle([x0 + 8, y0 + 66, x1 - 8, y1 - 34], fill=(232, 232, 228), outline=(90, 90, 90))
    d.text((x0 + 12, y1 - 28), "6 objeto(s)      70,6 KB", font=fs, fill=(0, 0, 0))
    itens = [("LEIAME.TXT", _icone_txt), ("MARY_E.LOG", _icone_txt), ("REGRA.TXT", _icone_txt),
             ("VERSOES", _icone_pasta), ("ATAQUE.HTM", _icone_htm)]
    for i, (nome, ic) in enumerate(itens):
        x = x0 + 50 + (i % 4) * 190; y = y0 + 100 + (i // 4) * 150
        ic(d, x + 40, y); w = d.textlength(nome, font=fs); d.text((x + 63 - w / 2, y + 66), nome, font=fs, fill=(0, 0, 0))
    # SMILE.JPG — miniatura de verdade (a parte_01)
    if THUMB is None:
        THUMB = Image.open(SD.parent / "smile_thumb.png") if (SD.parent / "smile_thumb.png").exists() else \
            Image.open(AQUI / "imagens" / "sequencia" / "parte_01.png")
        THUMB = THUMB.convert("RGB").resize((150, 113), Image.LANCZOS)
    x = x0 + 50 + 1 * 190; y = y0 + 100 + 150
    tx, ty = x + 63 - 75, y - 10
    img.paste(THUMB, (tx, ty)); d.rectangle([tx - 1, ty - 1, tx + 150, ty + 113], outline=(0, 0, 0))
    nome = "SMILE.JPG"; w = d.textlength(nome, font=fs)
    if selecionado:
        d.rectangle([x + 63 - w / 2 - 3, y + 108, x + 63 + w / 2 + 3, y + 128], fill=(0, 0, 128))
        d.text((x + 63 - w / 2, y + 108), nome, font=fs, fill=(255, 255, 255))
    else:
        d.text((x + 63 - w / 2, y + 108), nome, font=fs, fill=(0, 0, 0))
    return img, (tx + 75, ty + 56)
SETA = [(0, 0), (0, 24), (6, 18), (10, 28), (14, 26), (10, 17), (18, 17)]


def cena_pasta(t, f):
    t0 = CENAS["pasta"][0]
    T_CLIQUE = 51.2
    img, (alx, aly) = _pasta(selecionado=t >= T_CLIQUE)
    # o cursor vem do canto e para em cima do SMILE.JPG
    p = suave((t - (t0 + 1.2)) / 2.6)
    cx = 820 + (alx - 820) * p; cy = 600 + (aly - 600) * p
    d = ImageDraw.Draw(img)
    d.polygon([(cx + a, cy + b) for a, b in SETA], fill=(255, 255, 255), outline=(0, 0, 0))
    im = pil2cv(img)
    z = 1 + 0.55 * suave((t - 53.0) / 9.0)                                   # aproxima devagar da miniatura
    im = zoom(im, z, alx / W, aly / H)
    return crt(im * 0.62, f)


# ---------- cena: NOITE 1 ----------
def cena_noite(t, f):
    t0 = CENAS["noite"][0] + 0.8
    txt = "NOITE 1"[:max(0, int((t - t0) / 0.14))]
    img = txt_img(W, H, [txt + ("_" if int(t * 2.2) % 2 == 0 else " ")], MONO_B, 40, (205, 205, 205), x=360, y=330)
    a = 1 - suave((t - (DUR - 1.6)) / 1.4)
    return crt(pil2cv(img), f) * a


ORDEM = [("aviso", cena_aviso), ("dos", cena_dos), ("envelope", cena_envelope), ("chicago", cena_chicago),
         ("pasta", cena_pasta), ("noite", cena_noite)]


def quadro(t, f):
    ativos = [(n, fn) for n, fn in ORDEM if CENAS[n][0] <= t < CENAS[n][1]]
    if len(ativos) == 1:
        return ativos[0][1](t, f)
    (n1, f1), (n2, f2) = ativos[:2]
    k = suave((t - CENAS[n2][0]) / FUSAO)
    return f1(t, f) * (1 - k) + f2(t, f) * k


def video(saida_mudo):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-vf", "scale=1440:1080:flags=lanczos,pad=1920:1080:240:0",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(saida_mudo)],
                         stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        im = quadro(f / FPS, f)
        p.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
        if f % 240 == 0: print(f"  quadro {f}/{n}", flush=True)
    p.stdin.close(); p.wait()


# ======================= SOM =======================
def env_ar(n, a, r):
    e = np.ones(n, np.float32); a = int(a * SR); r = int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e


def passa_banda(x, f0, q=8):
    from scipy.signal import iirpeak, lfilter
    b, a = iirpeak(f0, q, SR); return lfilter(b, a, x).astype(np.float32)


def zumbido_crt(n):
    t = np.arange(n) / SR
    z = sum(np.sin(2 * np.pi * 60 * k * t) / k ** 1.6 for k in range(1, 7)) * 0.010
    z += np.sin(2 * np.pi * 15734 * t) * 0.0025                                # o apito do flyback
    ar = np.cumsum(rng.normal(0, 1, n)).astype(np.float32); ar -= np.convolve(ar, np.ones(4800) / 4800, "same")
    return (z + ar / (np.abs(ar).max() + 1e-9) * 0.006).astype(np.float32)


def liga_crt():
    n = int(1.6 * SR); t = np.arange(n) / SR
    baque = rng.normal(0, 1, n) * np.exp(-t * 30) * 0.25
    degauss = np.sin(2 * np.pi * (55 + 5 * np.sin(2 * np.pi * 3 * t)) * t) * np.exp(-t * 2.5) * 0.18
    return (passa_banda(baque, 180, 2) + degauss).astype(np.float32)


def drive_passos(dur, rapido=False):
    """motor de passo do drive de disquete: estalos secos com ressonância"""
    n = int(dur * SR); x = np.zeros(n, np.float32)
    t = 0.0
    while t < dur - 0.05:
        i = int(t * SR); x[i:i + 60] += rng.normal(0, 1, 60).astype(np.float32) * np.exp(-np.arange(60) / 12)
        t += rng.choice([0.012, 0.016, 0.03, 0.09, 0.2]) if not rapido else 0.012
    s = passa_banda(x, 900, 3) * 0.5 + passa_banda(x, 2600, 4) * 0.25
    motor = np.sin(2 * np.pi * 300 * np.arange(n) / SR) * 0.008 + passa_banda(rng.normal(0, 1, n).astype(np.float32), 600, 2) * 0.012
    return (s + motor * env_ar(n, 0.05, 0.1)).astype(np.float32)


def disquete_entra():
    n = int(0.5 * SR); t = np.arange(n) / SR
    deslize = passa_banda(rng.normal(0, 1, n).astype(np.float32), 2200, 1.5) * np.clip(t / 0.25, 0, 1) * (t < 0.3) * 0.05
    clac = np.zeros(n, np.float32); i = int(0.3 * SR); clac[i:i + 400] = rng.normal(0, 1, 400) * np.exp(-np.arange(400) / 60)
    return (deslize + passa_banda(clac, 1400, 2) * 0.6).astype(np.float32)


def hd(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    giro = np.sin(2 * np.pi * 90 * t) * 0.006 + passa_banda(rng.normal(0, 1, n).astype(np.float32), 4200, 6) * 0.004
    x = np.zeros(n, np.float32)
    for c in np.sort(rng.uniform(0, dur, int(dur * 3))):
        i = int(c * SR); x[i:i + 200] += rng.normal(0, 1, 200).astype(np.float32) * np.exp(-np.arange(200) / 30)
    return (giro + passa_banda(x, 3000, 3) * 0.12).astype(np.float32) * env_ar(n, 0.5, 0.8)


def fita(n):
    chiado = rng.normal(0, 1, n).astype(np.float32)
    return passa_banda(chiado, 5000, 0.7) * 0.010


def cidade(n):
    from scipy.signal import butter, lfilter
    b, a = butter(2, 220 / (SR / 2)); r = lfilter(b, a, rng.normal(0, 1, n)).astype(np.float32)
    return r / np.abs(r).max() * 0.05


def por(mix, x, t, g=1.0):
    i = int(t * SR); x = x[:max(0, len(mix) - i)]; mix[i:i + len(x)] += x * g


def faixa(mix, x, ini, fim, fade=FUSAO, g=1.0):
    n = int((fim - ini) * SR); x = np.resize(x, n) * env_ar(n, fade, fade); por(mix, x, ini, g)


def som(saida_wav):
    n = int(DUR * SR); mix = np.zeros(n, np.float32)
    # narração
    bruto = ler_wav(SD / "gancho_bruto.wav")
    voz = np.zeros(n, np.float32)
    for a, b, onde in FRASES:
        pedaco = bruto[int(a * SR):int(b * SR)]; pedaco = pedaco * env_ar(len(pedaco), 0.02, 0.08)
        por(voz, pedaco, onde)
    voz = voz / (np.abs(voz).max() + 1e-9) * 0.72
    # o fundo de toda a peça: a máquina ligada (nunca silêncio)
    faixa(mix, zumbido_crt(n), 0, DUR, 0.8, 1.0)
    faixa(mix, rng.normal(0, 1, n).astype(np.float32) * 0.0025, 0, DUR, 0.5)       # sala
    por(mix, liga_crt(), 4.0, 1.0)
    por(mix, disquete_entra(), 4.7, 1.0)
    por(mix, drive_passos(0.9), 5.25, 1.0)
    por(mix, ler_wav(SD / "sons" / "sd-teclado-comando.wav"), T_DIR - 0.05, 0.5)
    por(mix, drive_passos(1.7), T_LISTA - 0.1, 1.0)
    por(mix, ler_wav(SD / "sons" / "sd-papel.wav"), CENAS["envelope"][0] + 0.6, 0.45)
    faixa(mix, fita(n), CENAS["envelope"][0], CENAS["chicago"][1], 1.0)
    faixa(mix, cidade(n), CENAS["chicago"][0], CENAS["chicago"][1], 1.5)
    faixa(mix, hd(CENAS["pasta"][1] - CENAS["pasta"][0]), CENAS["pasta"][0], CENAS["pasta"][1], 1.0)
    por(mix, ler_wav(SD / "sons" / "sd-clique.wav"), 51.15, 0.6)
    por(mix, drive_passos(0.6), 51.4, 0.7)
    # NOITE 1: um grave que sobe devagar e some
    t = np.arange(int(6 * SR)) / SR
    grave = (np.sin(2 * np.pi * 41 * t) + 0.5 * np.sin(2 * np.pi * 61.5 * t)) * 0.05 * np.sin(np.pi * t / 6) ** 2
    por(mix, grave.astype(np.float32), CENAS["noite"][0], 1.0)
    out = mix + voz
    out *= env_ar(n, 0.3, 1.2)
    out = np.clip(out / max(1.0, np.abs(out).max() / 0.95), -1, 1)
    st = np.repeat(out[:, None], 2, 1)
    with wave.open(str(saida_wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    som(SD / "exemplo_gancho.wav"); print("som ok", flush=True)
    video(SD / "exemplo_gancho_mudo.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SD / "exemplo_gancho_mudo.mp4"), "-i", str(SD / "exemplo_gancho.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(SD / "exemplo_gancho.mp4")], check=True)
    print("FIM", SD / "exemplo_gancho.mp4")
