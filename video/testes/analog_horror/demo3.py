"""Demonstração 3 (28/11): a demo 2 com a CRIATURA gerada pelo usuário (6 poses em tela verde, recortadas aqui)
encaixada na luz/cor/grão de cada cena. Cenários continuam reais (domínio público).
Demonstração 2 (28/11): analog horror com as melhorias — "TV Vale Verde, Canal 4, 1987". Sem imagem de IA.
Formatos: barras de cor → aviso de emergência (voz eSpeak, robótica, sem IA) → filme caseiro de 8 mm EM MOVIMENTO com
a figura presa ao chão por rastreamento (fluxo óptico) e a cabeça que inclina → câmera de segurança a 4 q/s → slides de
projetor → secretária eletrônica (vozes Gemini, tratadas como fita/telefone) → regra final e fim da transmissão.
Filmes: Prelinger Archives (domínio público). Sons gravados: Lumina SFX (LuminaBench, gravações CC0 — créditos em /tmp/claude-0/ah/sons/creditos.jsonl).
Uso: AH_PD=<pasta> python3 demo2.py <pasta das vozes> <saida.mp4>"""
import math, os, subprocess, sys, wave
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from ah_lib import *   # noqa

VOZ = Path(sys.argv[1]); SAIDA = Path(sys.argv[2])
Q = TMP / "demo2"; Q.mkdir(exist_ok=True)
for f in Q.glob("f*.png"): f.unlink()
DIXIE = "206224_Home_Movie_002414.mp4"; MAINE = "HMMaine97378.mp4"
FILME_FPS = 16.0


def fonte(tam, negrito=False):
    return ImageFont.truetype(FONTE_B if negrito else FONTE, tam)


def texto_pil(img, linhas, y0, tam=26, cor=(235, 235, 235), centro=True, negrito=False, sombra=True):
    p = Image.fromarray(cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(p)
    f = fonte(tam, negrito); y = y0
    for l in linhas:
        w = d.textlength(l, font=f); x = (W - w) / 2 if centro else 30
        if sombra:
            d.text((x + 2, y + 2), l, font=f, fill=(0, 0, 0))
        d.text((x, y), l, font=f, fill=cor); y += int(tam * 1.45)
    return cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


# ---------------- a criatura (poses RGBA recortadas da tela verde) ----------------
CRI_DIR = Path(os.environ.get("AH_CRIATURA", "/tmp/claude-0/ah/criatura"))
CRI = {n: cv2.imread(str(CRI_DIR / f"{n}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
       for n in ("frente", "frente2", "cabeca", "agachado", "camera", "janela")}


def por_criatura(fundo, nome, cx, base, altura, escuro=0.55, borrar=0.6, opac=1.0, sombra=True):
    """encaixa a pose na cena: tamanho, tom (o escuro e a cor da própria cena), grão, desfoque e sombra no chão"""
    rgba = CRI[nome]; esc = altura / rgba.shape[0]
    w = max(2, int(rgba.shape[1] * esc)); h = max(2, int(altura))
    r = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_AREA)
    if borrar:
        r = cv2.GaussianBlur(r, (0, 0), borrar)
    x0, y0 = int(cx - w / 2), int(base - h)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return fundo
    out = fundo.copy()
    pedaco = r[ya - y0:yb - y0, xa - x0:xb - x0]
    a = pedaco[..., 3:] * opac
    viz = cv2.blur(fundo, (61, 61))[min(H - 1, max(0, (ya + yb) // 2)), min(W - 1, max(0, (xa + xb) // 2))]
    tinta = viz / max(1e-3, viz.mean())                               # a cor da luz da cena (azulada, esverdeada…)
    lum = pedaco[..., :3] * escuro * max(0.25, min(1.2, viz.mean() * 2.2))
    cria = lum * tinta + rng.normal(0, 0.025, lum.shape[:2] + (1,)).astype(np.float32)
    out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - a) + cria * a
    if sombra:
        sm = np.zeros((H, W), np.float32)
        cv2.ellipse(sm, (int(cx + w * 0.25), int(base - 2)), (int(w * 0.55), max(2, int(h * 0.03))), 0, 0, 360, 0.45 * opac, -1)
        sm = cv2.GaussianBlur(sm, (0, 0), 4)[..., None]
        out = out * (1 - sm * 0.7)
    return out


# ---------------- 1. barras de cor ----------------
def barras():
    cores = [(192, 192, 192), (0, 192, 192), (192, 192, 0), (0, 192, 0), (192, 0, 192), (0, 0, 192), (192, 0, 0)]  # BGR
    im = np.zeros((H, W, 3), np.float32); bw = W / 7
    for i, c in enumerate(cores):
        im[:int(H * 0.67), int(i * bw):int((i + 1) * bw)] = np.array(c) / 255
    sub = [(192, 0, 0), (0, 0, 0), (192, 0, 192), (0, 0, 0), (0, 192, 192), (0, 0, 0), (192, 192, 192)]
    for i, c in enumerate(sub):
        im[int(H * 0.67):int(H * 0.75), int(i * bw):int((i + 1) * bw)] = np.array(c) / 255
    im[int(H * 0.75):] = 0.05; im[int(H * 0.75):, :int(W * 0.18)] = (0.3, 0.13, 0.0); im[int(H * 0.75):, int(W * 0.18):int(W * 0.36)] = 1.0
    return texto_pil(im, ["TV VALE VERDE  ·  CANAL 4"], int(H * 0.80), 24, negrito=True)


BARRAS = barras()

# ---------------- 2. aviso de emergência ----------------
AVISO = ["Se alguém bater três vezes na sua porta", "depois da meia-noite, NÃO ABRA.", "Não responda. Não olhe pela janela.",
         "Ele não pode entrar se você não convidar."]


def emergencia(t, dur):
    im = np.zeros((H, W, 3), np.float32); im[:] = (0.02, 0.02, 0.02)
    pisca = (int(t * 2) % 2 == 0)
    cv2.rectangle(im, (0, 40), (W, 110), (0.0, 0.0, 0.62) if pisca else (0.0, 0.0, 0.45), -1)
    im = texto_pil(im, ["AVISO DE EMERGÊNCIA"], 52, 34, negrito=True)
    im = texto_pil(im, ["DEFESA CIVIL  ·  VALE VERDE  ·  ESTE NÃO É UM TESTE"], 128, 17, cor=(200, 200, 200))
    vis = AVISO[:min(len(AVISO), 1 + int(t / (dur / (len(AVISO) + 0.6))))]
    im = texto_pil(im, vis, 205, 23)
    # faixa rolando embaixo
    faixa = "   ***   PERMANEÇA EM CASA   ***   MANTENHA AS LUZES ACESAS   ***   NÃO ABRA A PORTA   ***   " * 3
    p = Image.fromarray(cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(p)
    d.rectangle([0, H - 70, W, H - 36], fill=(150, 10, 10))
    d.text((W - (t * 90) % (d.textlength(faixa, font=fonte(20)) / 3 + W), H - 66), faixa, font=fonte(20), fill=(255, 240, 240))
    return cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


# ---------------- 3. filme em movimento + figura rastreada ----------------
def ler_trecho(arq, a, b, crop):
    cap = cv2.VideoCapture(str(PD / arq)); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000); out = []
    l, r, tp, bt = crop
    while cap.get(cv2.CAP_PROP_POS_MSEC) < b * 1000:
        ok, f = cap.read()
        if not ok:
            break
        h, w = f.shape[:2]
        out.append(cv2.resize(f[tp:h - bt, l:w - r], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255)
    return out


def rastrear(quadros, ancora_y0, ancora_y1):
    """deslocamento acumulado do CHÃO (faixa de altura onde a figura pisa), por fluxo óptico, quadro a quadro"""
    pos = [np.zeros(2)]; ant = None
    for q in quadros:
        g = cv2.cvtColor((q * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
        if ant is not None:
            m = np.zeros_like(g); m[ancora_y0:ancora_y1] = 255
            p0 = cv2.goodFeaturesToTrack(ant, 300, 0.01, 6, mask=m)
            p1, st, _ = cv2.calcOpticalFlowPyrLK(ant, g, p0, None)
            d = (p1 - p0)[st[:, 0] == 1].reshape(-1, 2)
            pos.append(pos[-1] + (np.median(d, 0) if len(d) > 5 else 0))
        ant = g
    p = np.array(pos)
    return np.column_stack([cv2.GaussianBlur(p[:, 0].reshape(-1, 1), (1, 9), 2).ravel(),
                            cv2.GaussianBlur(p[:, 1].reshape(-1, 1), (1, 9), 2).ravel()])


def figura_viva(fundo, cx, base, altura, inclina=0.0, opac=1.0, borrar=0.4):
    """a figura com a cabeça inclinando (gira a parte de cima em torno do pescoço)"""
    global FIG_A, FIG_T
    a0, t0 = FIG_A, FIG_T
    if inclina:
        h, w = a0.shape; pesc = int(h * 0.17)
        M = cv2.getRotationMatrix2D((w / 2, pesc), inclina, 1.0)
        cab_a = cv2.warpAffine(a0[:pesc + 4], M, (w, pesc + 4)); cab_t = cv2.warpAffine(t0[:pesc + 4], M, (w, pesc + 4))
        a1 = a0.copy(); t1 = t0.copy(); a1[:pesc + 4] = cab_a; t1[:pesc + 4] = cab_t
        FIG_A, FIG_T = a1, t1
    out = por_figura(fundo, cx, base, altura, borrar=borrar, opac=opac)
    FIG_A, FIG_T = a0, t0
    return out


def plano_filme(arq, a, b, crop, exp, fig, chao, cam_z=(1.0, 1.06), neb=True, salto=None, sumir=None, cria="frente",
                salto_cria="cabeca"):
    """fig = (cx, base, altura) no 1º quadro; ela anda com o chão; inclina a cabeça ao longo do plano"""
    qs = ler_trecho(arq, a, b, crop)
    trilha = rastrear(qs, *chao)
    def quadro_em(t, dur):
        i = min(len(qs) - 1, int(t * FILME_FPS)); p = t / dur
        im = noite(qs[i], exp=exp, ceu=0.5) if exp else pb(qs[i], 0.6)
        dx, dy = trilha[i]
        cx, base, alt = fig
        if salto and salto[0] <= p < salto[1]:
            im = por_criatura(im, salto_cria, cx + dx - 190, base + dy + 170, alt * 4.2, borrar=0.4)
        elif not (sumir and p >= sumir):
            resp = 1 + 0.015 * math.sin(t * 1.6)                    # respira
            im = por_criatura(im, cria, cx + dx + 4 * math.sin(t * 0.7), base + dy, alt * resp,
                              escuro=1.05 if cria == "agachado" else 0.55)
        im = camera(im, p, z0=cam_z[0], z1=cam_z[1])
        if neb:
            im = neblina(im, t, chao=0.55, forca=0.26, cor=(0.2, 0.22, 0.26))
        return pelicula(im, 0)
    return quadro_em


# ---------------- 3b. o porão (fotomontagem parada com luz viva) ----------------
WALT = "202522_Walt_Builds_a_Family_Fallout_Shelter.mp4"   # "Walt Builds a Family Fallout Shelter", 1960 (domínio público)
_P = limpar_bordas(quadro(WALT, 762.0), 30, 30, 24, 28)
_g = cv2.cvtColor(_P, cv2.COLOR_BGR2GRAY)[..., None]
PORAO = np.clip((_g + (_P - _g) * 0.55) * 0.82 * np.array([0.78, 0.92, 1.12], np.float32), 0, 1)   # lâmpada amarela, sem sol
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)


def porao(t, dur):
    p = t / dur
    im = PORAO.copy()
    apagada = 0.70 <= p < 0.80
    if p < 0.70:
        im = por_criatura(im, "agachado", 205 + 3 * math.sin(t * 0.6), 470, 170 * (1 + 0.015 * math.sin(t * 1.6)),
                          escuro=0.75, borrar=0.6)
    elif p >= 0.80:   # a luz volta e ele está perto, saindo da sombra dos blocos
        im = por_criatura(im, "agachado", 300, 560, 360, escuro=0.7, borrar=0.4)
    # a lâmpada pendurada balança: a luz vai e vem, as sombras andam
    lx = W * 0.52 + 150 * math.sin(2 * math.pi * t / 3.4); ly = 30
    d2 = (_XX - lx) ** 2 + ((_YY - ly) * 0.8) ** 2
    luz = 0.22 + 1.05 * np.exp(-d2 / (2 * 240 ** 2))
    cint = 1.0 + rng.normal(0, 0.04) + (-0.5 if rng.random() < 0.03 else 0)   # a lâmpada falha de leve
    if apagada:
        luz = luz * 0.0 + 0.05; cint = 1.0
        if 0.745 < p < 0.755:   # um estalo de luz no meio do escuro
            luz = luz + 0.5
    im = im * (luz * cint)[..., None]
    im = camera(im, p, z0=1.0, z1=1.12, cx=(0.5, 0.5), cx1=(0.4, 0.6))
    return pelicula(im, 0)


# ---------------- 4. câmera de segurança ----------------
CASA = pb(limpar_bordas(quadro(MAINE, 820), 4, 4), 0.5)
K_BARRIL = None


def barril(im, k=0.18):
    h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (xx - w / 2) / (w / 2); y = (yy - h / 2) / (h / 2); r2 = x * x + y * y
    f = 1 + k * r2
    return cv2.remap(im, (x / f * (w / 2) + w / 2).astype(np.float32), (y / f * (h / 2) + h / 2).astype(np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)


def seguranca(t, dur):
    passo = int(t * 4) / 4                      # 4 quadros por segundo
    p = passo / dur
    im = CASA.copy()
    if 0.30 <= p < 0.52:
        im = por_criatura(im, "frente", 220, 372, 175, escuro=0.45)
    elif 0.52 <= p < 0.72:
        im = por_criatura(im, "cabeca", 330, 410, 300, escuro=0.5)
    elif 0.72 <= p < 0.86:   # embaixo da câmera, olhando para cima, a mão vindo na lente
        im = por_criatura(im, "camera", 360, 560, 600, escuro=0.7, sombra=False, borrar=0.8)
    im = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) * np.array([0.9, 1.0, 0.9], np.float32)
    im = barril(im)
    im = im + rng.normal(0, 0.045, (H, W, 1)).astype(np.float32)
    seg = 7 + int(passo * 1)
    if p >= 0.86:
        im = np.full((H, W, 3), 0.08, np.float32) + rng.normal(0, 0.03, (H, W, 1)).astype(np.float32)
        im = texto_pil(im, ["SEM SINAL"], H // 2 - 20, 34, negrito=True)
    im = texto_pil(im, [f"CAM 02   12/03/1987   02:14:{seg:02d}"], 22, 20, centro=False)
    im = texto_pil(im, ["QUINTAL"], H - 52, 20, centro=False)
    return im


# ---------------- 5. slides de projetor ----------------
def slide(src, legenda, fig=None):
    im = limpar_bordas(src, 64, 64, 48, 66)
    if fig:
        im = por_criatura(im, "frente", *fig, escuro=0.4, borrar=1.0, sombra=False)
    im = cv2.resize(im, (int(W * 0.78), int(H * 0.72)))
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    im = (g + (im - g) * 0.8) * np.array([0.78, 0.92, 1.12], np.float32)   # Ektachrome envelhecido (puxa p/ magenta)
    tela = np.full((H, W, 3), 0.015, np.float32)
    y0, x0 = (H - im.shape[0]) // 2 - 10, (W - im.shape[1]) // 2
    tela[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = im
    hot = cv2.getGaussianKernel(H, H * 0.4) @ cv2.getGaussianKernel(W, W * 0.45).T
    tela = tela * (0.45 + 0.75 * hot / hot.max())[..., None]
    tela = texto_pil(tela, [legenda], H - 62, 20, cor=(210, 200, 170))
    return tela


SLIDES = [slide(quadro(DIXIE, 106), "VERÃO DE 1958 — A VIAGEM"),
          slide(quadro(DIXIE, 326), "A CASA DO TIO ARTHUR"),
          slide(quadro(DIXIE, 326), "A CASA DO TIO ARTHUR (2)", fig=(560, 318, 70))]


def projetor(t, dur):
    n = len(SLIDES); k = min(n - 1, int(t / (dur / n))); loc = t - k * dur / n
    im = SLIDES[k].copy()
    if loc < 0.25:                                   # troca: a tela apaga e o slide novo "cai"
        im = im * (loc / 0.25) ** 2
        im = cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, (0.25 - loc) * 120]]), (W, H))
    foco = 1.2 + 0.8 * math.sin(t * 1.3)              # o foco respira (calor da lâmpada)
    im = cv2.GaussianBlur(im, (0, 0), foco)
    return im * (1 + 0.04 * math.sin(t * 50)) + rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)


# ---------------- 6. secretária eletrônica ----------------
LUA = pb(limpar_bordas(quadro(MAINE, 834), 4, 4), 0.9)


def secretaria(t, dur, linhas):
    im = camera(LUA, t / dur, z1=1.1, cx1=(0.48, 0.45))
    im = pelicula(im, 0)
    leg = [l for (a, l) in linhas if a <= t][-1:] or []
    im = texto_pil(im, ["[ MENSAGEM GRAVADA — 02:31 ]"], 30, 18, cor=(200, 200, 200))
    if leg:
        im = texto_pil(im, [leg[0]], H - 96, 22, cor=(255, 230, 120))
    return im


# ---------------- linha do tempo ----------------
SEG = [("barras", 5.0), ("t", 0.6), ("emerg", 25.0), ("t", 0.9), ("filmeA", 10.0), ("t", 0.6), ("filmeB", 11.0),
       ("t", 0.8), ("cctv", 15.0), ("t", 0.8), ("slides", 16.5), ("t", 0.8), ("maquina", 28.0), ("t", 1.0),
       ("regra", 8.0), ("flash", 0.14), ("regra2", 3.0), ("barras2", 4.0), ("fim", 3.0)]

FILME_A = porao
FILME_B = plano_filme(DIXIE, 100.0, 106.0, (64, 64, 48, 66), 0.62, fig=(640, 318, 84), chao=(250, 470), cam_z=(1.0, 1.10), cria="frente2",
                      salto=(0.70, 0.70 + 5 / (11 * 30)), sumir=0.86)
MAQ = [(0.0, ""), (1.2, "\"Você ligou para a casa da família Willard...\""), (9.5, "\"Mãe... sou eu.\""),
       (12.5, "\"Tem um homem parado no quintal.\""), (15.0, "\"Olhando pra janela do quarto da Bia.\""),
       (19.5, "\"Ele não mexe, mãe. Ele não mexe...\""), (23.0, "\"Mãe, tão batendo na porta.\""), (25.5, "")]
CONT = {"filmeA": "0:58:09", "filmeB": "1:03:40"}


def render():
    f = 0; t0 = 0.0; marcas = []
    for nome, dur in SEG:
        n = max(1, int(round(dur * FPS))); marcas.append((nome, t0, dur))
        for i in range(n):
            t = i / FPS; p = i / max(1, n - 1); osd = None; rastro = 0.0
            if nome in ("barras", "barras2"):
                im = BARRAS * (1 if nome == "barras" or p < 0.8 else (1 - p) * 5)
            elif nome == "t":
                im = estatica(f) * (0.3 + 0.7 * math.sin(math.pi * p)); rastro = 1.0
            elif nome == "emerg":
                im = emergencia(t, dur)
            elif nome in ("filmeA", "filmeB"):
                im = (FILME_A if nome == "filmeA" else FILME_B)(t, dur)
                osd = ([("PLAY", (28, 46), 0.9)] if t < 2.5 else []) + [("SP  " + CONT[nome], (W - 230, H - 34), 0.75)]
                im = im * min(1, p * 5, (1 - p) * 5 + 0.25)
            elif nome == "cctv":
                im = seguranca(t, dur); rastro = 0.25 if int(t * 4) != int((t - 1 / FPS) * 4) else 0.0
            elif nome == "slides":
                im = projetor(t, dur)
            elif nome == "maquina":
                im = secretaria(t, dur, MAQ); rastro = 0.5 if t > 24.5 else 0.0
            elif nome in ("regra", "regra2"):
                im = np.full((H, W, 3), 0.02, np.float32)
                vis = min(1, p * 2.2) if nome == "regra" else 1
                im = texto_pil(im, ["REGRA Nº 1"], 170, 30, negrito=True, cor=(200, 40, 40))
                txt = "ELE SÓ ENTRA SE VOCÊ ABRIR."
                im = texto_pil(im, [txt[:int(len(txt) * vis)]], 240, 27, negrito=True)
                if nome == "regra2":
                    im = texto_pil(im, ["fim da transmissão"], 330, 18, cor=(150, 150, 150))
            elif nome == "flash":   # 4 quadros escondidos: ele, perto demais
                im = por_criatura(np.full((H, W, 3), 0.22, np.float32), "janela", 360, 860, 860, escuro=0.9, sombra=False, borrar=0.3)
            else:
                im = np.zeros((H, W, 3), np.float32)
            im = vhs(im, f, rastro=rastro, osd=osd)
            cv2.imwrite(str(Q / f"f{f:05d}.png"), (np.clip(im, 0, 1) * 255).astype(np.uint8)); f += 1
        t0 += n / FPS
    return f, marcas


# ---------------- som ----------------
SR = 48000


def ler_wav(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def fx_ffmpeg(x, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-f", "f64le", "-"],
                       input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float64)


SONS = Path(os.environ.get("AH_SONS", "/tmp/claude-0/ah/sons"))   # Lumina SFX (gravações CC0), gerados por remix.mjs


def sfx(nome, dur=None):
    """um som do Lumina; com dur, o loop é repetido até cobrir dur s (com cruzamento curto)"""
    x = ler_wav(SONS / f"{nome}.wav")
    if dur:
        n = int(dur * SR); out = np.zeros(n); c = int(0.05 * SR); i = 0
        while i < n:
            k = min(len(x), n - i); seg = x[:k].copy()
            if i:
                seg[:c] *= np.linspace(0, 1, c)[:len(seg[:c])]
            out[i:i + k] += seg; i += len(x) - c
        x = out
    return x


def batida(sr=SR):
    k = int(0.35 * sr); t = np.arange(k) / sr; r = np.random.default_rng(int(sr)).normal(0, 1, k)
    corpo = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30)
    ataque = np.convolve(r, np.ones(12) / 12, "same") * np.exp(-t * 90)
    return (corpo + ataque * 0.8) * 0.9


def som(total, marcas):
    n = int(total * SR) + SR; t = np.arange(n) / SR; ruido = np.random.default_rng(3).normal(0, 1, n)
    s = np.convolve(ruido, np.ones(8) / 8, "same") * 10 ** (-40 / 20)
    s += (np.sin(2 * np.pi * 60 * t) + 0.4 * np.sin(2 * np.pi * 120 * t)) * 10 ** (-44 / 20)
    def por(x, a, db=0.0):
        i = int(a * SR); j = min(n, i + len(x)); s[i:j] += x[:j - i] * 10 ** (db / 20)
    for nome, a, d in marcas:
        i, j = int(a * SR), int((a + d) * SR); tt = t[:j - i]
        if nome in ("barras", "barras2"):
            por(np.sin(2 * np.pi * 1000 * tt) * 0.5, a, -18)
        elif nome == "t":
            por(ruido[i:j] * np.sin(np.linspace(0, np.pi, j - i)) ** 0.7, a, -20)
        elif nome == "emerg":
            k = int(3.2 * SR); tk = t[:k]
            por((np.sin(2 * np.pi * 853 * tk) + np.sin(2 * np.pi * 960 * tk)) * 0.35, a + 0.2, -14)   # tom de alerta
            v = fx_ffmpeg(ler_wav(VOZ / "eas.wav"), "highpass=f=300,lowpass=f=3400,acrusher=bits=10:mix=0.4,aecho=0.6:0.4:40:0.25,volume=2.2")
            por(v, a + 3.8, -6)
            por(np.sin(2 * np.pi * 43 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 7)), a, -26)
        elif nome == "filmeA":
            por(sfx("projetor", d), a, -26)
            zum = np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.3 + np.sin(2 * np.pi * 240 * tt) * 0.2
            liga = ((tt / d < 0.70) | (tt / d >= 0.80)).astype(float)
            por(zum * liga, a, -36)                                                     # lâmpada zumbindo
            por(sfx("ar-porao", d), a, -20)                                             # o ar parado do porão
            for k in range(int(d / 3.4)):                                               # o fio da lâmpada range a cada balanço
                por(sfx("rangido-lento"), a + k * 3.4 + 0.6, -20)
            por(sfx("escada"), a + d * 0.35, -14)                                       # alguém desce a escada lá em cima?
            por(sfx("interruptor"), a + d * 0.70, -4)                                   # a luz apaga
            por(sfx("interruptor"), a + d * 0.80, -6)                                   # e volta
            k = int(2.0 * SR); tk = t[:k]
            por(np.sin(2 * np.pi * 34 * tk) * np.exp(-tk * 1.6), a + d * 0.80, -7)      # ele está perto
            por(np.convolve(ruido[i:j], np.ones(40) / 40, "same") * np.clip((tt / d - 0.4) * 2, 0, 1), a, -30)   # respiração
        elif nome == "filmeB":
            por(sfx("projetor", d), a, -22)                                             # projetor de 8 mm (gravação)
            por(sfx("grilos", d), a, -28)
            por(np.convolve(ruido[i:j], np.ones(400) / 400, "same") * 6, a, -24)      # vento
            por((np.sin(2 * np.pi * 41 * tt) + 0.7 * np.sin(2 * np.pi * 55 * tt)) * np.clip(tt / d * 1.5, 0, 1), a, -22)
            if nome == "filmeB":
                k = int(1.8 * SR); tk = t[:k]
                por(np.sin(2 * np.pi * 36 * tk) * np.exp(-tk * 2), a + d * 0.70, -8)        # o salto
                por(ruido[:int(0.12 * SR)] * np.exp(-t[:int(0.12 * SR)] * 30), a + d * 0.70, -12)
        elif nome == "cctv":
            por(np.sin(2 * np.pi * 15734 * tt) * 0.2 + ruido[i:j] * 0.05, a, -34)            # chiado de câmera
            for k in range(int(d * 4)):
                por(ruido[:300] * np.exp(-np.arange(300) / 60), a + k / 4, -38)              # tique de quadro
            por(np.sin(2 * np.pi * 50 * tt) * np.clip((tt / d - 0.5) * 3, 0, 1), a, -20)
            por(sfx("grilos", d * 0.86), a, -30)
            for k in range(9):                                                          # passos na neve, cada vez mais perto
                por(sfx("passo-neve"), a + d * (0.40 + k * 0.05), -26 + k * 2.2)
        elif nome == "slides":
            por(np.convolve(ruido[i:j], np.ones(30) / 30, "same") * 3, a, -34)             # ventoinha
            for k in range(3):
                por(sfx("carrossel"), a + k * d / 3, -6)                                   # o carrossel do projetor
            por(np.sin(2 * np.pi * 47 * tt) * np.clip((tt / d - 0.6) * 3, 0, 1), a, -18)
        elif nome == "maquina":
            bip = np.sin(2 * np.pi * 1400 * t[:int(0.6 * SR)]) * 0.5
            por(bip, a + 0.3, -16)
            sec = fx_ffmpeg(ler_wav(VOZ / "secretaria.wav"), "highpass=f=350,lowpass=f=3200,vibrato=f=0.7:d=0.06,acrusher=bits=11:mix=0.3")
            por(sec, a + 1.2, -8)
            por(bip, a + 1.2 + len(sec) / SR + 0.4, -14)
            rec = fx_ffmpeg(ler_wav(VOZ / "recado.wav"), "highpass=f=400,lowpass=f=3000,vibrato=f=0.5:d=0.08,volume=3.5")
            por(rec, a + 9.4, -4)
            por(ruido[i:j] * 0.3, a + 9.0, -30)                                                 # linha de telefone
            for k in range(3):
                por(sfx("batida-porta")[:int(0.28 * SR)], a + 24.2 + k * 0.62, -1)              # três batidas na porta
            por(sfx("fim-fita"), a + d - 0.9, -4)
            por(np.sin(2 * np.pi * 38 * tt) * np.clip((tt - 16) / 8, 0, 1), a, -16)
        elif nome == "regra":
            por(sfx("trovao"), a + 0.5, -14)
        elif nome == "flash":
            por(ruido[:int(0.3 * SR)] * np.exp(-t[:int(0.3 * SR)] * 10), a, -6)
            por(np.sin(2 * np.pi * 32 * t[:SR * 2]) * np.exp(-t[:SR * 2] * 1.5), a, -6)
    s = s[:int(total * SR)]
    fade = int(2.5 * SR); s[-fade:] *= np.linspace(1, 0, fade)
    s = s / max(1e-6, np.abs(s).max()) * 0.7
    est = np.stack([s, np.roll(s, 41)], 1)
    with wave.open(str(Q / "som.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((est * 32767).astype(np.int16).tobytes())


nq, marcas = render()
som(nq / FPS, marcas)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(Q / "f%05d.png"), "-i", str(Q / "som.wav"),
                "-vf", "scale=1440:1080:flags=bicubic,gblur=sigma=0.6,pad=1920:1080:240:0:black,format=yuv420p",
                "-c:v", "libx264", "-crf", "24", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", str(SAIDA)], check=True)
print("ok", SAIDA, f"{nq / FPS:.1f}s")
