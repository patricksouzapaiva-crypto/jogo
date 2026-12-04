"""Capas dos trailers de estreia e dos Shorts de chamada (04/12, pedido: "crie as capas de todos esses novos").
Para cada episódio: capa 16:9 (1280×720, o trailer se for postado solto) e capa 9:16 (1080×1920, o Short).
O quadro vem do próprio trailer (o melhor susto), escurecido nas bordas; texto curto em Anton (a última linha em
vermelho) e o selo da data. Saída (fora do git): previas/pacote_trailers/capas/<ep>_capa_16x9.jpg e <ep>_capa_short.jpg
Uso: python3 capas_trailers.py"""
import subprocess
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTES = Path(__file__).parents[1] / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
PREV = Path("/home/user/jogo/previas"); SAI = PREV / "pacote_trailers" / "capas"
BR, VERM = (240, 236, 228), (215, 20, 22)

# ep: (vídeo, segundo do quadro 16:9, segundo do quadro do Short, centro x do recorte vertical, texto 16:9, data, texto do Short)
EPS = {
    "junji": ("junji_trailer_16x9.mp4", 47.0, 21.0, 0.5, ["ELA", "NÃO MORRE."], "15/12 · 18H",
              ["SE ACHAR UM BURACO", "COM O SEU FORMATO,", "NÃO ENTRE."]),
    "sorria": ("sorria_trailer_16x9.mp4", 38.5, 47.5, 0.5, ["NÃO SORRIA", "DE VOLTA."], "18/12 · 18H",
               ["SE ALGUÉM SORRIR PRA", "VOCÊ SEM MOTIVO,", "NÃO SORRIA DE VOLTA."]),
    "krampus": ("krampus_trailer_16x9.mp4", 24.5, 24.5, 0.5, ["NÃO OLHE", "PELA JANELA."], "25/12 · 18H",
                ["SE CHEGAR UM CARTÃO", "DE NATAL SEM REMETENTE,", "NÃO ABRA A PORTA."]),
    "palhacos": ("palhacos_trailer_16x9.mp4", 9.0, 22.5, 0.62, ["ELE ESTÁ", "SORRINDO?"], "29/12 · 18H",
                 ["SE AS CANECAS DO NATAL", "COMEÇAREM A SORRIR,", "SAIA DA COZINHA."]),
    "skinwalker": ("skinwalker_trailer_16x9.mp4", 20.98, 20.98, 0.42, ["NÃO DIGA", "O NOME."], "01/01 · 18H",
                   ["SE A CÂMERA DE CAÇA", "DISPARAR SOZINHA,", "NÃO OLHE A FOTO."]),
}


def quadro(video, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(PREV / video), "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(__import__("io").BytesIO(raw)).convert("RGB")


def realce(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip((a - 0.5) * 1.15 + 0.5 + 0.03, 0, 1)                     # um pouco mais de contraste e luz
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    v = 1 - 0.55 * np.clip(np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) - 0.45, 0, 1)
    return Image.fromarray((a * v[..., None] * 255).astype(np.uint8))


def escrever(d, linhas, y, tam, larg, W, contorno):
    for i, l in enumerate(linhas):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > larg: t -= 4
        f = ImageFont.truetype(ANTON, t); x = (W - d.textlength(l, font=f)) / 2
        d.text((x, y), l, font=f, fill=VERM if i == len(linhas) - 1 else BR, stroke_width=contorno, stroke_fill=(0, 0, 0))
        y += int(t * 1.1)
    return y


def selo(d, s, cx, y, tam, W=None):
    f = ImageFont.truetype(ANTON, tam); w = d.textlength(s, font=f); x = cx - w / 2; p = tam * 0.25
    d.rectangle([x - p * 1.6, y - p * 0.4, x + w + p * 1.6, y + tam * 1.25 + p * 0.2], fill=VERM)
    d.text((x, y), s, font=f, fill=(255, 255, 255))


def capa16(ep, nome):
    video, t, _, _, txt, data, _ = ep
    im = realce(quadro(video, t).resize((1280, 720), Image.LANCZOS)); d = ImageDraw.Draw(im)
    g = Image.new("L", (1280, 720), 0); ImageDraw.Draw(g).rectangle([0, 470, 1280, 720], fill=200)
    im.paste((0, 0, 0), mask=g.filter(ImageFilter.GaussianBlur(60)))
    y = escrever(d, txt, 455 - 120 * (len(txt) - 1), 120, 1180, 1280, 6)
    selo(d, "ESTREIA " + data, 640, 640, 42)
    im.save(SAI / f"{nome}_capa_16x9.jpg", quality=92)


def capa_short(ep, nome):
    video, _, t, cx, _, data, gancho = ep
    q = quadro(video, t); w, h = q.size; cw = h * 9 / 16; x = min(max(0, cx * w - cw / 2), w - cw)
    im = realce(q.crop((int(x), 0, int(x + cw), h)).resize((1080, 1920), Image.LANCZOS)); d = ImageDraw.Draw(im)
    g = Image.new("L", (1080, 1920), 0); gd = ImageDraw.Draw(g)
    gd.rectangle([0, 0, 1080, 620], fill=210); gd.rectangle([0, 1450, 1080, 1920], fill=210)
    im.paste((0, 0, 0), mask=g.filter(ImageFilter.GaussianBlur(80)))
    escrever(d, gancho, 230, 96, 1000, 1080, 7)
    f = ImageFont.truetype(ANTON, 60); s = "EPISÓDIO COMPLETO"; d.text(((1080 - d.textlength(s, font=f)) / 2, 1500), s, font=f, fill=BR,
                                                                     stroke_width=5, stroke_fill=(0, 0, 0))
    selo(d, data, 540, 1600, 120)
    im.save(SAI / f"{nome}_capa_short.jpg", quality=92)


def kaidan():
    """capa do Short 1 do Kaidan (Okiku): a gravura do poço"""
    q = Image.open("/tmp/claude-0/kaidan/drive/k33_nevoa_do_poco.png").convert("RGB"); w, h = q.size; cw = h * 9 / 16
    x = (w - cw) * 0.45; im = realce(q.crop((int(x), 0, int(x + cw), h)).resize((1080, 1920), Image.LANCZOS)); d = ImageDraw.Draw(im)
    g = Image.new("L", (1080, 1920), 0); ImageDraw.Draw(g).rectangle([0, 0, 1080, 560], fill=200)
    im.paste((0, 0, 0), mask=g.filter(ImageFilter.GaussianBlur(80)))
    escrever(d, ["ELA CONTA", "ATÉ NOVE."], 220, 150, 1000, 1080, 8)
    im.save(SAI / "kaidan_short1_capa.jpg", quality=92)


if __name__ == "__main__":
    SAI.mkdir(parents=True, exist_ok=True)
    for n, ep in EPS.items(): capa16(ep, n); capa_short(ep, n); print("ok", n)
    kaidan(); print("ok kaidan")
