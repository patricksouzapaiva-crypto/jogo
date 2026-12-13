"""Amostra: páginas 1 e 2 de um carrossel do Último Abrigo no formato dos carrosséis "contínuos" do Instagram
(um elemento atravessa de uma página para a outra; título gigante; luzes flutuando), com versão animada:
fogos-fátuos (hitodama) flutuando e pulsando, poeira de luz subindo, a chama da lamparina tremendo e o
"arrastar" da página 1 para a 2, como na gravação de referência.

Personagem recortada da gravura 08 da Rokurokubi com rembg (isnet-general-use); o pescoço continua por código
a partir do pescoço da gravura (mesma direção, largura, cor, sombra, contorno e grão).

Uso: python3 capa_rokurokubi.py PASTA_IMAGENS PASTA_SAIDA [--video]
Saídas: pagina_01.png, pagina_02.png, panorama.png e, com --video, carrossel_animado.mp4 (1080x1350)
"""
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
F = RAIZ / "video" / "painel" / "fontes"
ANTON = str(F / "Anton-400-latin.ttf")
SCRIPT = str(F / "LaBelleAurore.ttf")
SERIFA = str(F / "ShipporiMincho-800.ttf")
PW, PH = 1080, 1350
W, H = 2 * PW, PH
OURO = (236, 186, 72)
CREME = (246, 238, 222)
rng = np.random.default_rng(7)


# ------------------------------------------------------------------ recorte
def recorte(img):
    from rembg import new_session, remove
    img = img.convert("RGB")
    o = remove(img, session=new_session("isnet-general-use"))
    a = np.asarray(o.split()[-1], np.float32) / 255
    a = np.clip((a - 0.55) / 0.25, 0, 1)                       # limpa o fundo meio transparente
    # a lamparina: o rembg leva o papel (translúcido) e deixa só a armação → preenche o contorno da armação
    h, w = a.shape
    zona = np.zeros_like(a, bool)
    zona[int(h * 0.55):, :int(w * 0.48)] = True
    pts = np.argwhere((a > 0.5) & zona)[:, ::-1].astype(np.int32)
    if len(pts) > 50:
        casca = cv2.convexHull(pts)
        m = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(m, casca, 1)
        a = np.maximum(a, m.astype(np.float32))
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    rgba = np.dstack([np.asarray(img), (a * 255).astype(np.uint8)])
    return Image.fromarray(rgba, "RGBA")


def pescoco(fig, pos, p2, p3):
    """continua o pescoço da gravura: o tubo começa DENTRO do pescoço (aparecendo aos poucos), na mesma
    direção e largura, e segue pela curva até p3. Devolve a camada (RGBA do tamanho do panorama)."""
    a = np.asarray(fig, np.float32)
    lum = a[..., :3].mean(2)
    pele = (a[..., 3] > 200) & (lum > 90)
    pele[int(fig.height * 0.5):] = False
    ys, xs = np.nonzero(pele)
    xmax = xs.max()
    sel = (xs > xmax - 0.09 * fig.width) & (xs < xmax - 0.035 * fig.width)   # um trecho antes da ponta
    P = np.stack([xs[sel], ys[sel]], 1).astype(float)
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c, full_matrices=False)
    dirc = vt[0] if vt[0][1] < 0 else -vt[0]                    # aponta para cima (a saída do pescoço)
    nrm = np.array([-dirc[1], dirc[0]])
    TODOS = np.stack([xs, ys], 1).astype(float)
    na_linha = (np.abs((TODOS - c) @ dirc) < 1.5) & (np.abs((TODOS - c) @ nrm) < 0.15 * fig.width)
    lado = (TODOS[na_linha] - c) @ nrm
    larg = int(lado.max() - lado.min()) + 6
    meio = c + nrm * (lado.max() + lado.min()) / 2
    viz = TODOS[na_linha].astype(int)
    pele_cor = np.median(a[viz[:, 1], viz[:, 0], :3], axis=0)
    lsel = lum[viz[:, 1], viz[:, 0]]
    lado_sombra = 1 if lsel[lado > np.median(lado)].mean() < lsel[lado <= np.median(lado)].mean() else -1
    # corta a gravura nessa linha (com borda suave): o resto do pescoço passa a ser o tubo
    yy_, xx_ = np.mgrid[0:fig.height, 0:fig.width]
    ao_longo = (xx_ - meio[0]) * dirc[0] + (yy_ - meio[1]) * dirc[1]
    zona = (yy_ < fig.height * 0.5) & (xx_ > xmax - 0.3 * fig.width) & (np.abs((xx_ - meio[0]) * nrm[0] + (yy_ - meio[1]) * nrm[1]) < larg)
    corte = np.where(zona, np.clip(-ao_longo / 25, 0, 1), 1)
    a = a.copy()
    a[..., 3] *= corte
    fig_cortada = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    p0 = np.array(pos, float) + meio - dirc * 50
    p1 = p0 + dirc * 260
    n = 1000
    t = np.linspace(0, 1, n)[:, None]
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * np.array(p2, float) + t ** 3 * np.array(p3, float)
    tang = np.gradient(pts, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    nor = np.stack([-tang[:, 1], tang[:, 0]], 1)
    if nor[0] @ nrm < 0:
        nor = -nor
    tinta = np.array([38, 34, 40], float)
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    k = 2
    for j in range(0, larg, k):
        u = (j + k / 2) / larg * 2 - 1
        if abs(u) > 0.91:
            cor = tinta
        else:
            v = 0.82 + 0.20 * math.sqrt(max(0.0, 1 - (u / 0.9) ** 2))
            if u * lado_sombra > 0.40:                           # a faixa de sombra do mesmo lado da gravura
                v *= 0.86
            cor = np.clip(pele_cor * v, 0, 255)
        cor = tuple(int(x) for x in cor) + (255,)
        o0, o1 = j - larg / 2, min(larg, j + k + 1) - larg / 2
        for i in range(n - 1):
            d.polygon([tuple(pts[i] + nor[i] * o0), tuple(pts[i + 1] + nor[i + 1] * o0),
                       tuple(pts[i + 1] + nor[i + 1] * o1), tuple(pts[i] + nor[i] * o1)], fill=cor)
    cam = cam.filter(ImageFilter.GaussianBlur(0.6))
    q = np.asarray(cam, np.float32).copy()
    q[..., :3] *= (1 + np.random.default_rng(3).normal(0, 0.035, q.shape[:2]))[..., None]   # grão de papel
    # aparece aos poucos nos primeiros 70 px (por cima do pescoço da gravura): sem degrau
    dist = np.full((H, W), 1e9, np.float32)
    ini = pts[:90]
    yy, xx = np.mgrid[0:H, 0:W]
    x0, x1 = int(ini[:, 0].min() - larg), int(ini[:, 0].max() + larg)
    y0, y1 = int(ini[:, 1].min() - larg), int(ini[:, 1].max() + larg)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    sub = np.stack([xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]], -1).astype(np.float32)
    s = (sub - p0) @ dirc                                       # distância ao longo do pescoço desde p0
    rampa = np.clip(s / 45, 0, 1)
    q[y0:y1, x0:x1, 3] *= rampa
    return Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA"), fig_cortada


# ------------------------------------------------------------------ luzes
def brilho(tam, cor, raio):
    yy, xx = np.mgrid[0:tam, 0:tam] - tam / 2
    d = np.sqrt(xx ** 2 + yy ** 2)
    a = np.clip(np.exp(-(d / (raio * 0.25)) ** 2) + np.exp(-(d / raio) ** 2) * 0.55, 0, 1)
    return np.dstack([np.ones((tam, tam, 3)) * np.array(cor) / 255, a]).astype(np.float32)


def somar(base, luz, xy, g=1.0):
    """mistura aditiva no array float (0..1)"""
    h, w = luz.shape[:2]
    x, y = int(xy[0] - w / 2), int(xy[1] - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(base.shape[1], x + w), min(base.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = luz[y0 - y:y1 - y, x0 - x:x1 - x]
    base[y0:y1, x0:x1] += s[..., :3] * s[..., 3:4] * g


HITO = [  # (x, y, raio, cor, fase)  fogos-fátuos
    (870, 610, 70, (120, 190, 255), 0.0), (130, 820, 46, (140, 200, 255), 1.7), (1010, 300, 38, (120, 180, 255), 3.1),
    (1240, 980, 60, (120, 190, 255), 4.2), (1990, 240, 50, (140, 200, 255), 2.4), (1700, 700, 40, (150, 205, 255), 5.0),
]
POEIRA = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(8, 26), rng.uniform(0, 6.3))
          for _ in range(110)]
_cache = {}


def luzes(arr, t, chama_xy):
    """as luzes no tempo t (s): tudo se move devagar e em laço (t pode ir de 0 a 8)"""
    def luz(cor, r):
        k = (cor, int(r * 2))
        if k not in _cache:
            _cache[k] = brilho(int(r * 6) | 1, cor, r)
        return _cache[k]
    fl = 1 + 0.12 * math.sin(t * 13.1) + 0.08 * math.sin(t * 7.3 + 1) + 0.05 * math.sin(t * 23.7)
    somar(arr, luz((255, 170, 70), 150), chama_xy, 0.95 * fl)
    for x, y, r, cor, f in HITO:
        dx = 28 * math.sin(t * 0.55 + f) + 10 * math.sin(t * 1.3 + 2 * f)
        dy = 22 * math.sin(t * 0.42 + 1.7 * f) - 6 * t
        pul = 0.75 + 0.25 * math.sin(t * 1.9 + f)
        somar(arr, luz(cor, r), (x + dx, y + dy), pul)
    for x, y, r, v, f in POEIRA:
        yy = (y - v * t) % H
        xx = x + 8 * math.sin(t * 0.8 + f)
        pis = 0.5 + 0.5 * math.sin(t * 2.6 + f)
        somar(arr, luz((255, 220, 170), r), (xx, yy), pis)


# ------------------------------------------------------------------ montagem
def montar(pasta):
    fundo = Image.open(pasta / "05.png").convert("RGB")
    s = max(W / fundo.width, H / fundo.height)
    fundo = fundo.resize((int(fundo.width * s) + 1, int(fundo.height * s) + 1), Image.LANCZOS)
    fundo = fundo.crop((0, (fundo.height - H) // 2, W, (fundo.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(18))
    f = np.asarray(fundo, np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    vin = 1 - 0.55 * (((xx % PW) / PW - 0.5) ** 2 * 2.2 + (yy / H - 0.45) ** 2 * 2.0)
    f = f * 0.55 * np.clip(vin, 0, 1)[..., None] * np.array([0.85, 0.92, 1.08])
    base = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    base.alpha_composite(Image.new("RGBA", (PW, H), (8, 10, 16, 170)), (PW, 0))

    d = ImageDraw.Draw(base)
    fp = ImageFont.truetype(SERIFA, 26)
    t = "@ultimoabrigo  |  Lendas do Japão"
    d.text(((PW - d.textlength(t, font=fp)) / 2, 54), t, font=fp, fill=CREME + (190,))
    fm = ImageFont.truetype(SERIFA, 46)
    a_, b_, c_ = "olha essa ", "lenda", " japonesa"
    la, lb, lc = (d.textlength(x, font=fm) for x in (a_, b_, c_))
    x = (PW - la - lb - lc - 24) / 2
    y = 140
    d.text((x, y), a_, font=fm, fill=CREME)
    d.rounded_rectangle((x + la - 6, y + 2, x + la + lb + 18, y + 62), radius=30, outline=OURO, width=3)
    d.text((x + la + 6, y), b_, font=fm, fill=OURO)
    d.text((x + la + lb + 24, y), c_, font=fm, fill=CREME)

    tam = 260
    while d.textlength("ROKUROKUBI", font=ImageFont.truetype(ANTON, tam)) > PW - 150:
        tam -= 4
    fa = ImageFont.truetype(ANTON, tam)
    tx, ty = (PW - d.textlength("ROKUROKUBI", font=fa)) / 2, 216
    camada_t = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada_t).text((tx, ty), "ROKUROKUBI", font=fa, fill=CREME)
    base.alpha_composite(Image.merge("RGBA", [Image.new("L", base.size, 0)] * 3 +
                                     [camada_t.split()[-1].filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 0.7)]))
    base.alpha_composite(camada_t)
    fcur = ImageFont.truetype(SCRIPT, 92)
    t = "a mulher do pescoço"
    d = ImageDraw.Draw(base)
    d.text(((PW - d.textlength(t, font=fcur)) / 2, ty + tam * 1.02), t, font=fcur, fill=OURO, stroke_width=2, stroke_fill=OURO)

    # a personagem e o pescoço que atravessa para a página 2
    fig = recorte(Image.open(pasta / "08.png"))
    esc = 1.2 * H / fig.height
    fig = fig.resize((int(fig.width * esc), int(fig.height * esc)), Image.LANCZOS)
    fx, fy = -13, 205
    alvo = Image.new("RGBA", base.size, (0, 0, 0, 0))
    tubo, fig_c = pescoco(fig, (fx, fy), (1330, 470), (1830, -260))
    alvo.alpha_composite(fig_c, (fx, fy))
    alvo.alpha_composite(tubo)
    sombra = Image.merge("RGBA", [Image.new("L", base.size, 0)] * 3 + [alvo.split()[-1].point(lambda v: v * 0.55)])
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)), (18, 26))
    base.alpha_composite(alvo)
    chama = (fx + int(fig.width * 0.355), fy + int(fig.height * 0.565))

    d = ImageDraw.Draw(base)
    d.text((PW - 300, H - 90), "arrasta pro lado  →", font=ImageFont.truetype(SERIFA, 30), fill=CREME)
    d.rounded_rectangle((PW + PW / 2 - 60, 50, PW + PW / 2 + 60, 90), radius=20, outline=CREME + (120,), width=2)
    t = "02 / 06"
    d.text((PW + (PW - d.textlength(t, font=fp)) / 2, 54), t, font=fp, fill=CREME + (200,))
    f1, f2 = ImageFont.truetype(SERIFA, 50), ImageFont.truetype(SERIFA, 62)
    y = 820
    for txt, fo, cor in [("De dia, ela é a dona", f1, CREME), ("de uma pousada qualquer.", f1, CREME),
                         ("De madrugada,", f2, OURO), ("o pescoço sobe.", f2, OURO)]:
        d.text((PW + 110, y), txt, font=fo, fill=cor)
        y += int(fo.size * 1.35)
    for k in range(2):
        d.rounded_rectangle((k * PW + 22, 22, k * PW + PW - 22, H - 22), radius=34, outline=CREME + (70,), width=2)
    return np.asarray(base.convert("RGB"), np.float32) / 255, chama


def main(pasta, saida, video=False):
    pasta, saida = Path(pasta), Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    base, chama = montar(pasta)
    arr = base.copy()
    luzes(arr, 2.0, chama)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    img.save(saida / "panorama.png", optimize=True)
    img.crop((0, 0, PW, H)).save(saida / "pagina_01.png", optimize=True)
    img.crop((PW, 0, W, H)).save(saida / "pagina_02.png", optimize=True)
    print("ok imagens", saida)
    if not video:
        return

    # vídeo: a capa viva por 4,5 s, o arrastar (com o dedo: começa devagar, solta, assenta) e a página 2 viva
    FPS, DUR = 30, 9.0
    ARR0, ARR1 = 4.5, 5.25
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{PW}x{PH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(saida / "carrossel_animado.mp4")],
                          stdin=subprocess.PIPE)
    for q in range(int(DUR * FPS)):
        t = q / FPS
        u = min(1.0, max(0.0, (t - ARR0) / (ARR1 - ARR0)))
        u = 1 - (1 - u) ** 3 if u > 0 else 0.0                    # sai rápido e assenta devagar (como no Instagram)
        x = int(round(u * PW))
        x0, x1 = max(0, x - 40), min(W, x + PW + 40)
        quadro = base[:, x0:x1].copy()
        sub = np.zeros_like(base)
        sub[:, x0:x1] = quadro
        luzes(sub, t, chama)
        tela = sub[:, x:x + PW]
        pr.stdin.write((np.clip(tela, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close()
    pr.wait()
    print("ok vídeo", saida / "carrossel_animado.mp4")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--video" in sys.argv)
