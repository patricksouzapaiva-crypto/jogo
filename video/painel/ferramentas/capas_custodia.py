"""Capas dos Shorts da Custódia (analog horror), 04/12. Pedido: "faça as capas".
1080×1920, na mesma marca dos Shorts: JetBrains Mono, branco com a última linha em vermelho, cantos vermelhos de
enquadramento, etiqueta "ARQUIVO PRA-0xx", grão e linhas de varredura. A imagem vem das fotos do usuário
(lote Fitas Vazadas) e do GIMBAL (Marinha dos EUA, domínio público), não de quadros com texto queimado.
Saída (fora do git): previas/pacote_custodia/capas/PRA-0xx_*_capa.jpg
Uso: python3 capas_custodia.py"""
import subprocess
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

IMG = Path("/tmp/claude-0/pra-longo/imgs"); L = IMG / "16x9_LONGO"; V = IMG / "9x16_SHORTS"
GIMBAL = Path("/tmp/claude-0/pra-longo/marinha/M1_gimbal.mp4")
SAI = Path("/home/user/jogo/previas/pacote_custodia/capas")
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
W, H = 1080, 1920
BR, VERM, VERDE = (238, 236, 228), (226, 32, 32), (120, 255, 170)


def cobrir(im, w, h, cx=0.5, cy=0.5):
    """recorta im (BGR) para w×h preenchendo, centrado em (cx, cy)"""
    s = max(w / im.shape[1], h / im.shape[0]); r = cv2.resize(im, (int(im.shape[1] * s + 0.5), int(im.shape[0] * s + 0.5)), interpolation=cv2.INTER_LANCZOS4)
    x = int(min(max(0, cx * r.shape[1] - w / 2), r.shape[1] - w)); y = int(min(max(0, cy * r.shape[0] - h / 2), r.shape[0] - h))
    return r[y:y + h, x:x + w]


def fita(a, seed):
    """grão, varredura, vinheta e escurecer em cima/embaixo para o texto"""
    rng = np.random.default_rng(seed); x = a.astype(np.float32) / 255
    x = x + rng.normal(0, 0.035, x.shape[:2])[..., None]
    x[::3] *= 0.9
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.6 * np.clip(np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) - 0.5, 0, 1)
    g = np.ones(H, np.float32); g[:700] = np.linspace(0.12, 1, 700) ** 0.8; g[1420:] = np.linspace(1, 0.15, 500)
    return Image.fromarray((np.clip(x * v[..., None] * g[:, None, None], 0, 1)[..., ::-1] * 255).astype(np.uint8))


def cantos(d, x0, y0, x1, y1, n=60, e=8):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + sx * n, y)], fill=VERM, width=e); d.line([(x, y), (x, y + sy * n)], fill=VERM, width=e)


def texto(d, linhas, y, tam=104):
    for i, l in enumerate(linhas):
        t = tam
        while d.textlength(l, font=F("ExtraBold", t)) > W - 110: t -= 4
        f = F("ExtraBold", t)
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=VERM if i == len(linhas) - 1 else BR,
               stroke_width=5, stroke_fill=(0, 0, 0))
        y += int(t * 1.18)
    return y


def rodape(d, arq, extra="ARQUIVOS DA CUSTÓDIA"):
    f = F("Bold", 46); d.text(((W - d.textlength(arq, font=f)) / 2, 1650), arq, font=f, fill=VERDE, stroke_width=3, stroke_fill=(0, 0, 0))
    f = F("Regular", 34); d.text(((W - d.textlength(extra, font=f)) / 2, 1720), extra, font=f, fill=BR, stroke_width=2, stroke_fill=(0, 0, 0))
    f = F("Bold", 34); d.text((60, 70), "● REC", font=f, fill=VERM); d.text((W - 60 - d.textlength("00:00:00", font=f), 70), "00:00:00", font=f, fill=BR)


def apagao():
    q = cv2.imread(str(V / "P05_O_ceu_faltando_9x16.jpg")).astype(np.float32) / 255
    q = np.clip(q * 3.2, 0, 1) ** 0.75                                  # acende as estrelas: o buraco preto aparece
    q = cv2.dilate(q, np.ones((2, 2), np.uint8))                         # estrelas um pouco maiores (a capa é vista pequena)
    im = fita(cobrir((q * 255).astype(np.uint8), W, H, 0.5, 0.5), 1); d = ImageDraw.Draw(im)
    cantos(d, 140, 640, 880, 1360)
    texto(d, ["TEM UM PEDAÇO", "DO CÉU", "FALTANDO."], 230); rodape(d, "PRA-013 · O APAGÃO")
    return im


def gimbal():
    c = cv2.VideoCapture(str(GIMBAL)); c.set(cv2.CAP_PROP_POS_MSEC, 12000); ok, q = c.read()
    h, w = q.shape[:2]; z = q[int(h * 0.30):int(h * 0.70), int(w * 0.5 - h * 0.2 * 9 / 16):int(w * 0.5 + h * 0.2 * 9 / 16)]
    im = fita(cobrir(cv2.GaussianBlur(z, (0, 0), 1.2), W, H), 2); d = ImageDraw.Draw(im)
    cantos(d, 300, 700, 780, 1250)
    texto(d, ["ESSE VÍDEO", "É REAL.", "ELE ESTÁ CONTANDO."], 210); rodape(d, "PRA-014 · GIMBAL", "Marinha dos EUA, 2015 · domínio público")
    return im


def posse():
    """as três posses lado a lado, em tiras verticais centradas na cadeira do meio"""
    tela = np.zeros((H, W, 3), np.uint8); y0, lw, gap = 600, 330, 30; x0 = (W - 3 * lw - 2 * gap) // 2
    anos = [("1912", "P16_A_foto_de_posse_1912_16x9.jpg"), ("1958", "P17_A_foto_de_posse_1958_16x9.jpg"), ("2019", "P18_A_foto_de_posse_2019_16x9.jpg")]
    for i, (ano, f) in enumerate(anos):
        q = cv2.imread(str(L / f))[230:1060, 760:1120]; q = cv2.resize(q, (lw, int(lw * q.shape[0] / q.shape[1])), interpolation=cv2.INTER_AREA)
        x = x0 + i * (lw + gap); tela[y0:y0 + q.shape[0], x:x + lw] = q; hq = q.shape[0]
    im = fita(tela, 3); d = ImageDraw.Draw(im); f = F("ExtraBold", 60)
    for i, (ano, _) in enumerate(anos):
        x = x0 + i * (lw + gap); cantos(d, x + 50, y0 + hq * 0.12, x + lw - 50, y0 + hq * 0.98, n=30, e=6)
        d.text((x + (lw - d.textlength(ano, font=f)) / 2, y0 + hq + 20), ano, font=f, fill=VERM if i == 2 else BR)
    texto(d, ["107 ANOS.", "A MESMA", "CADEIRA."], 160, 110); rodape(d, "PRA-015 · FOTOS DE POSSE")
    return im


def foto():
    """a figura sentada de perto (o recorte fechado do Short)"""
    q = cv2.imread(str(L / "P16_A_foto_de_posse_1912_16x9.jpg"))[0:1080, 690:1230]
    im = fita(cobrir(q, W, H, 0.5, 0.0), 4); d = ImageDraw.Draw(im)
    cantos(d, 250, 700, 830, 1440)
    texto(d, ["ELE NUNCA", "SAIU DA", "FOTO."], 200, 120); rodape(d, "PRA-013 · 1912 · 1958 · 2019")
    return im


if __name__ == "__main__":
    SAI.mkdir(parents=True, exist_ok=True)
    for n, fn in (("PRA-013_O_Apagao", apagao), ("PRA-014_Gimbal", gimbal), ("PRA-015_Fotos_de_Posse", posse), ("PRA-013_foto", foto)):
        fn().save(SAI / f"{n}_capa.jpg", quality=92); print("ok", n)
