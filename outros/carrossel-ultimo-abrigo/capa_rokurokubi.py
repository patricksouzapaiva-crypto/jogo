"""Amostra: páginas 1 e 2 de um carrossel do Último Abrigo no formato dos carrosséis "contínuos" do Instagram
(um elemento atravessa de uma página para a outra; título gigante com inicial cursiva; luzes flutuando).
Personagem recortada da gravura 08 da Rokurokubi com rembg (isnet-general-use).

Uso: python3 capa_rokurokubi.py PASTA_IMAGENS PASTA_SAIDA
Saídas: pagina_01.png, pagina_02.png (1080x1350 cada) e panorama.png (as duas lado a lado)
"""
import sys
from pathlib import Path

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


def recorte(img):
    from rembg import new_session, remove
    o = remove(img.convert("RGB"), session=new_session("isnet-general-use"))
    a = np.asarray(o.split()[-1], np.float32) / 255
    a = np.clip((a - 0.55) / 0.25, 0, 1)                       # limpa o fundo meio transparente
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    o.putalpha(Image.fromarray(a))
    return o


def brilho(tam, cor, raio):
    """uma luz redonda (núcleo forte + halo largo), RGBA"""
    s = tam
    yy, xx = np.mgrid[0:s, 0:s] - s / 2
    d = np.sqrt(xx ** 2 + yy ** 2)
    a = np.exp(-(d / (raio * 0.25)) ** 2) * 1.0 + np.exp(-(d / raio) ** 2) * 0.55
    a = np.clip(a, 0, 1)
    im = np.zeros((s, s, 4), np.uint8)
    im[..., :3] = cor
    im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im)


def somar_luz(base, luz, xy):
    """mistura aditiva (luz de verdade, não tinta)"""
    b = np.asarray(base, np.float32)
    l = np.asarray(luz, np.float32)
    x, y = int(xy[0] - luz.width / 2), int(xy[1] - luz.height / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(base.width, x + luz.width), min(base.height, y + luz.height)
    if x1 <= x0 or y1 <= y0:
        return base
    sub = l[y0 - y:y1 - y, x0 - x:x1 - x]
    b[y0:y1, x0:x1, :3] += sub[..., :3] * (sub[..., 3:4] / 255)
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), base.mode)


def pescoco(fig, pos, fim):
    """continua o pescoço do recorte: lê as cores na borda direita e desenha o mesmo "tubo" ao longo de uma curva"""
    a = np.asarray(fig, np.float32)

    # a pele do pescoço perto da ponta (parte de cima, à direita): direção e largura pelos próprios pixels
    lum = a[..., :3].mean(2)
    pele = (a[..., 3] > 200) & (lum > 150)
    ys, xs = np.nonzero(pele[: int(fig.height * 0.5)])
    xmax = xs.max()
    sel = xs > xmax - 0.06 * fig.width
    P = np.stack([xs[sel], ys[sel]], 1).astype(float)
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c, full_matrices=False)
    dirc = vt[0] if (vt[0] @ np.array([1.0, -1.0])) > 0 else -vt[0]     # aponta para cima/direita
    nrm = np.array([-dirc[1], dirc[0]])
    # o corte: uma linha perpendicular ao pescoço, um pouco antes da ponta
    proj = (P - c) @ dirc
    corte = c + dirc * (np.percentile(proj, 55))
    perto = np.abs((P - corte) @ dirc) < 3
    # largura: toda a pele, inclusive a parte na sombra (só o cabelo preto fica de fora)
    ys2, xs2 = np.nonzero((a[..., 3] > 200) & (lum > 90))
    Q = np.stack([xs2, ys2], 1).astype(float)
    na_linha = (np.abs((Q - corte) @ dirc) < 2) & (np.abs((Q - corte) @ nrm) < 0.12 * fig.width)
    lado = (Q[na_linha] - corte) @ nrm
    larg = int(lado.max() - lado.min()) + 8
    meio = corte + nrm * (lado.max() + lado.min()) / 2
    pele_cor = np.median(a[P[perto][:, 1].astype(int), P[perto][:, 0].astype(int), :3], axis=0)
    # apaga do recorte o que passa do corte (só a ponta do pescoço e o que estiver além, na parte de cima)
    yy, xx = np.mgrid[0:fig.height, 0:fig.width]
    ao_longo = (xx - meio[0]) * dirc[0] + (yy - meio[1]) * dirc[1]
    zona = (yy < fig.height * 0.5) & (xx > xmax - 0.25 * fig.width)
    a[zona & (ao_longo > 0), 3] = 0
    rampa = zona & (ao_longo > -60) & (ao_longo <= 0)            # a gravura some aos poucos sobre o tubo
    a[rampa, 3] *= np.clip(-ao_longo[rampa] / 60, 0, 1)
    fig_cortada = Image.fromarray(a.astype(np.uint8), "RGBA")
    p0 = np.array(pos, float) + meio - dirc * 70         # começa por baixo da gravura (que some aos poucos)
    p3 = np.array(fim, float)
    p1 = p0 + dirc * 260
    p2 = np.array([1450.0, 640.0])
    pele = pele_cor
    n = 900
    t = np.linspace(0, 1, n)[:, None]
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    tang = np.gradient(pts, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    nor = np.stack([-tang[:, 1], tang[:, 0]], 1)
    # o tubo: pele com volume (claro no meio, escuro nas bordas) e contorno de nanquim
    tinta = np.array([38, 34, 40], float)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 2
    for j in range(0, larg, k):
        u = (j + k / 2) / larg * 2 - 1                  # -1..1 através da largura
        if abs(u) > 0.90:
            cor = tinta
        else:
            v = 0.80 + 0.22 * np.sqrt(max(0.0, 1 - (u / 0.9 + 0.25) ** 2))   # luz vindo de cima
            if u > 0.35:                                   # a faixa de sombra do lado de baixo, como na gravura
                v *= 0.86
            cor = np.clip(pele * v, 0, 255)
        cor = tuple(int(c) for c in cor) + (255,)
        o0, o1 = j - larg / 2, min(larg, j + k + 1) - larg / 2
        for i in range(n - 1):
            d.polygon([tuple(pts[i] + nor[i] * o0), tuple(pts[i + 1] + nor[i + 1] * o0),
                       tuple(pts[i + 1] + nor[i + 1] * o1), tuple(pts[i] + nor[i] * o1)], fill=cor)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    t = np.asarray(im, np.float32)                     # o mesmo grão de papel da gravura
    t[..., :3] *= (1 + np.random.default_rng(3).normal(0, 0.035, t.shape[:2]))[..., None]
    return Image.fromarray(np.clip(t, 0, 255).astype(np.uint8), "RGBA"), fig_cortada


def main(pasta, saida):
    pasta, saida = Path(pasta), Path(saida)
    saida.mkdir(parents=True, exist_ok=True)

    # fundo: a própria cena, desfocada e escurecida (como a floresta desfocada da referência)
    fundo = Image.open(pasta / "05.png").convert("RGB")
    s = max(W / fundo.width, H / fundo.height)
    fundo = fundo.resize((int(fundo.width * s) + 1, int(fundo.height * s) + 1), Image.LANCZOS)
    fundo = fundo.crop((0, (fundo.height - H) // 2, W, (fundo.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(18))
    f = np.asarray(fundo, np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    vin = 1 - 0.55 * (((xx % PW) / PW - 0.5) ** 2 * 2.2 + (yy / H - 0.45) ** 2 * 2.0)
    f = f * 0.55 * np.clip(vin, 0, 1)[..., None] * np.array([0.85, 0.92, 1.08])
    base = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # a página 2 é mais escura (texto)
    p2 = Image.new("RGBA", (PW, H), (8, 10, 16, 170))
    base.alpha_composite(p2, (PW, 0))

    d = ImageDraw.Draw(base)
    # ---- página 1: textos de cima
    fp = ImageFont.truetype(SERIFA, 26)
    t = "@ultimoabrigo  |  Lendas do Japão"
    d.text(((PW - d.textlength(t, font=fp)) / 2, 54), t, font=fp, fill=CREME + (190,))
    fm = ImageFont.truetype(SERIFA, 46)
    a, b, c = "olha essa ", "lenda", " japonesa"
    la, lb, lc = (d.textlength(x, font=fm) for x in (a, b, c))
    x = (PW - la - lb - lc - 24) / 2
    y = 150
    d.text((x, y), a, font=fm, fill=CREME)
    d.rounded_rectangle((x + la - 6, y + 2, x + la + lb + 18, y + 62), radius=30, outline=OURO, width=3)
    d.text((x + la + 6, y), b, font=fm, fill=OURO)
    d.text((x + la + lb + 24, y), c, font=fm, fill=CREME)

    # título gigante, ajustado para caber na página
    tam = 260
    while d.textlength("ROKUROKUBI", font=ImageFont.truetype(ANTON, tam)) > PW - 150:
        tam -= 4
    fa = ImageFont.truetype(ANTON, tam)
    tit = "ROKUROKUBI"
    tx, ty = (PW - d.textlength(tit, font=fa)) / 2, 236
    camada_t = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada_t).text((tx, ty), tit, font=fa, fill=CREME)
    base.alpha_composite(Image.merge("RGBA", [Image.new("L", base.size, 0)] * 3 +
                                     [camada_t.split()[-1].filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 0.7)]))
    base.alpha_composite(camada_t)
    fcur = ImageFont.truetype(SCRIPT, 92)
    t = "a mulher do pescoço"
    d = ImageDraw.Draw(base)
    d.text(((PW - d.textlength(t, font=fcur)) / 2, ty + tam * 1.02), t, font=fcur, fill=OURO, stroke_width=2, stroke_fill=OURO)

    # ---- a personagem: recortada da gravura 08, grande, na frente do título; o pescoço sai para a página 2
    fig = recorte(Image.open(pasta / "08.png"))
    esc = 1.2 * H / fig.height
    fig = fig.resize((int(fig.width * esc), int(fig.height * esc)), Image.LANCZOS)
    fx, fy = -13, 150
    alvo = Image.new("RGBA", base.size, (0, 0, 0, 0))
    tubo, fig = pescoco(fig, (fx, fy), (1830, -260))
    alvo.alpha_composite(tubo)
    alvo.alpha_composite(fig, (fx, fy))
    sombra = Image.merge("RGBA", [Image.new("L", base.size, 0)] * 3 + [alvo.split()[-1].point(lambda v: v * 0.55)])
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)), (18, 26))
    base.alpha_composite(alvo)

    # chama da lamparina acesa + fogos-fátuos (hitodama) flutuando, no lugar das fadas
    flame = (fx + int(fig.width * 0.355), fy + int(fig.height * 0.565))
    base = somar_luz(base, brilho(520, (255, 170, 70), 150), flame)
    for (px, py, r, cor) in [(870, 610, 70, (120, 190, 255)), (130, 820, 46, (140, 200, 255)),
                             (1010, 300, 38, (120, 180, 255)), (1240, 980, 60, (120, 190, 255)),
                             (1990, 240, 50, (140, 200, 255)), (600, 1180, 34, (255, 190, 110))]:
        base = somar_luz(base, brilho(r * 6, cor, r), (px, py))
    for _ in range(90):                                              # poeira de luz
        px, py = rng.uniform(0, W), rng.uniform(0, H)
        base = somar_luz(base, brilho(24, (255, 220, 170), rng.uniform(2, 5)), (px, py))

    d = ImageDraw.Draw(base)
    fpq = ImageFont.truetype(SERIFA, 30)
    d.text((PW - 300, H - 90), "arrasta pro lado  →", font=fpq, fill=CREME)

    # ---- página 2: texto (estilo da referência: frase normal + frase forte em dourado)
    d.rounded_rectangle((PW + PW / 2 - 60, 50, PW + PW / 2 + 60, 90), radius=20, outline=CREME + (120,), width=2)
    t = "02 / 06"
    d.text((PW + (PW - d.textlength(t, font=fp)) / 2, 54), t, font=fp, fill=CREME + (200,))
    f1, f2 = ImageFont.truetype(SERIFA, 50), ImageFont.truetype(SERIFA, 62)
    linhas = [("De dia, ela é a dona", f1, CREME), ("de uma pousada qualquer.", f1, CREME),
              ("De madrugada,", f2, OURO), ("o pescoço sobe.", f2, OURO)]
    y = 820
    for txt, fo, cor in linhas:
        d.text((PW + 110, y), txt, font=fo, fill=cor)
        y += int(fo.size * 1.35)

    # moldura fina arredondada em cada página (como o "cartão" da referência)
    for k in range(2):
        d.rounded_rectangle((k * PW + 22, 22, k * PW + PW - 22, H - 22), radius=34, outline=CREME + (70,), width=2)

    base = base.convert("RGB")
    base.save(saida / "panorama.png", optimize=True)
    base.crop((0, 0, PW, H)).save(saida / "pagina_01.png", optimize=True)
    base.crop((PW, 0, W, H)).save(saida / "pagina_02.png", optimize=True)
    print("ok", saida)


if __name__ == "__main__":
    main(*sys.argv[1:3])
