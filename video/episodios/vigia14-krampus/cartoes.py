"""Ep. 14 Krampus — os cartões da caixa, em código (30/11).
- verso de cada cartão: papel envelhecido de cartão-postal austríaco (Correspondenz-Karte), selo, carimbo do correio, e
  a mensagem à mão EM ALEMÃO (a narração lê em português; a legenda traduz). Letra de criança (Reenie Beanie), que vai
  ficando torta e apertada (Nothing You Could Do, com tremor), a da mãe (Homemade Apple), e o último cartão: papel novo,
  branco, carimbo de 25.12.
- frente: os cartões reais (~1900–1922, domínio público, Wikimedia Commons) sobre a mesa do Vigia, à luz do abajur;
  o cartão 20 com o cesto pintado de preto à mão.
- o panfleto de 1953 "Der Krampus ist ein böser Mann" (reconstituição: o texto original não foi achado).
Saída: /tmp/claude-0/kr/cartoes/*.png (1920×1080). Uso: python3 cartoes.py"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

AQUI = Path(__file__).parent; F = AQUI.parents[1] / "painel" / "fontes"
SAI = Path("/tmp/claude-0/kr/cartoes"); SAI.mkdir(parents=True, exist_ok=True)
W, H = 1920, 1080
CRIANCA, TORTA, MAE, FRAK, SERIF, MAQ = (str(F / n) for n in ("ReenieBeanie.ttf", "NothingYouCouldDo.ttf",
    "HomemadeApple-Regular.ttf", "UnifrakturMaguntia-Book.ttf", "IMFellEnglish-400.ttf", "SpecialElite-Regular.ttf"))
CAND = AQUI / "reais" / "cand"

# (nome, letra, texto em alemão, carimbo, data do carimbo)
VERSOS = [
    ("v01", "crianca", "Er ist heute am Fenster vorbeigegangen. Mama sagt, ich habe es mir eingebildet.", "LIENZ", "28.XI.53"),
    ("v02", "crianca", "Nikolaus war da. Der Andere ist draußen geblieben. Er kam nicht herein, weil Papa es nicht erlaubt hat. "
                       "Aber er hat mich durch das Glas angeschaut.", "LIENZ", "30.XI.53"),
    ("v03", "crianca", "Der Opa sagt, er war schon vor der Kirche da. Und dass man ihn nie beim Namen rufen soll.", "LIENZ", "30.XI.53"),
    ("v05", "crianca", "Er kennt meinen Namen. Gestern haben die Glocken genau unter dem Fenster aufgehört. "
                       "Mama hat in der Küche geweint.", "LIENZ", "1.XII.53"),
    ("v07", "crianca", "Der Hans von unten war heute nicht in der Schule. Seine Mutter sucht ihn im Fluss.", "LIENZ", "2.XII.53"),
    ("v09", "crianca", "Die Lehrerin hat uns das Blatt vorgelesen. Sie sagt, er ist ein verkleideter Mann. Dass es ihn nicht gibt. "
                       "Ich wollte es glauben. Aber ein Mann hat keinen Huf.", "LIENZ", "3.XII.53"),
    ("v12", "crianca", "Heute war der Lauf im Dorf. Papa hat mich mitgenommen. Es waren so viele. Ich habe die Füße gezählt. "
                       "Einer hatte einen echten Huf. Er hat mich erkannt.", "LIENZ", "4.XII.53"),
    ("v16", "torta", "5. Dezember. Mama und Papa sind ins Dorf gegangen. Ich bin bei der Oma geblieben.", "LIENZ", "5.XII.53"),
    ("v17", "torta", "Die Glocken haben um zehn angefangen. Zuerst unten an der Straße.", "LIENZ", "5.XII.53"),
    ("v17b", "torta", "Dann auf dem Weg.", "LIENZ", "5.XII.53"),
    ("v17c", "torta", "Dann am Tor.", "LIENZ", "5.XII.53"),
    ("v18", "torta", "Er steht im Schnee. Nur einer. Er bewegt sich nicht. Oma sagt, es ist der verkleidete Nachbar. "
                     "Man muss nur aufmachen und ihm Schnaps geben, dann geht er.", "LIENZ", "5.XII.53"),
    ("v19", "torta", "Es hat dreimal geklopft.", "LIENZ", "5.XII.53"),
    ("v19b", "torta", "Oma hat gefragt, wer da ist. Niemand hat geantwortet.", "LIENZ", "5.XII.53"),
    ("v20", "mae", "Als wir zurückkamen, stand die Tür offen. Das Haus war eiskalt. Meine Mutter saß in der Küche und "
                   "starrte auf den Boden. Sie erinnert sich an nichts nach dem Klopfen.", "LIENZ", "9.XII.53"),
    ("v20b", "mae", "Peters Bett war leer. Auf dem Teppich, im geschmolzenen Schnee, waren Spuren. Ein Stiefel. Ein Huf. "
                    "Die Polizei sagt, er ist weggelaufen. Er war acht Jahre alt.", "LIENZ", "9.XII.53"),
    ("v21", "mae", "Jedes Jahr, am Fünften, kommt eine Karte mit der Post. Ohne Absender. Immer dasselbe Bild. "
                   "Ich öffne die Tür nicht mehr.", "LIENZ", "5.XII.71"),
    ("v22", "vazio", "", "LIENZ", "5.XII.98"),
    ("v23", "novo", "Ich bin nie groß geworden. Er lässt mich denen schreiben, die die Karten lesen. "
                    "Dieses Jahr kommt er nicht am Fünften. Dieses Jahr geht er nicht nach Tirol. "
                    "Er geht dorthin, wo zu Weihnachten Sommer ist.", "INNSBRUCK", "25.XII.26"),
]


def rng_(s): return np.random.default_rng(abs(hash(s)) % (2 ** 32))


def mesa(seed=1, luz=(0.62, 0.42)):
    """mesa de madeira escura sob o abajur"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    veio = np.sin(y / 9 + 3 * np.sin(x / 300 + y / 140) + r.random() * 6) * 0.5 + 0.5
    ruido = np.asarray(Image.fromarray((r.random((H // 8, W // 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255
    b = 0.55 + 0.25 * veio + 0.2 * ruido
    cor = np.stack([b * 62, b * 36, b * 20], -1)
    d = np.sqrt(((x - W * luz[0]) / W) ** 2 + ((y - H * luz[1]) / H) ** 2)
    cor *= (np.clip(1.25 - d * 2.1, 0.08, 1.15) ** 1.6)[..., None]
    return Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8)).convert("RGBA")


def papel(w, h, seed, velho=1.0):
    r = np.random.default_rng(seed)
    base = np.array([226, 216, 192]) if velho > 0 else np.array([246, 245, 240])
    a = np.ones((h, w, 3)) * base
    n = np.asarray(Image.fromarray((r.random((h // 3, w // 3)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255
    a *= (0.94 + 0.08 * n)[..., None]
    if velho > 0:
        y, x = np.mgrid[0:h, 0:w]; e = np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]) / (0.12 * min(w, h))
        a *= (0.72 + 0.28 * np.clip(e, 0, 1) ** 0.6)[..., None]                     # bordas amareladas/escuras
        for _ in range(int(14 * velho)):                                            # manchas de fungo
            cx, cy, rr = r.integers(0, w), r.integers(0, h), r.integers(4, 26)
            m = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * rr * rr))
            a *= 1 - (0.22 * m)[..., None] * np.array([0.55, 0.7, 0.95])        # mancha só onde está (não tinge o papel todo)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def escrever(img, texto, caixa, letra, seed):
    """letra à mão com quebra de linha, tremor de base e inclinação por palavra"""
    r = rng_(seed + texto[:10]); d = ImageDraw.Draw(img); x0, y0, x1, y1 = caixa
    fonte, tam, cor, trem, incl = {"crianca": (CRIANCA, 62, (40, 44, 70), 3, 2.5), "torta": (TORTA, 44, (25, 25, 40), 7, 7),
                                   "mae": (MAE, 34, (30, 30, 70), 2, 1.0), "novo": (CRIANCA, 60, (20, 20, 25), 3, 2.5)}[letra]
    while True:   # cabe na caixa?
        f = ImageFont.truetype(fonte, tam); linhas, cur = [], ""
        for w in texto.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > (x1 - x0) * 0.97 and cur: linhas.append(cur); cur = w
            else: cur = t
        linhas.append(cur); passo = int(tam * {"mae": 1.7, "torta": 1.45}.get(letra, 1.25))
        if len(linhas) * passo <= (y1 - y0) or tam < 22: break
        tam -= 3
    y = y0
    for k, l in enumerate(linhas):
        x = x0 + r.integers(-4, 8)
        for w in l.split():
            cam = Image.new("RGBA", (int(d.textlength(w, font=f)) + 60, int(tam * 2.2)), (0, 0, 0, 0))
            ImageDraw.Draw(cam).text((20, int(tam * 0.4)), w, font=f, fill=cor + (int(235 - r.integers(0, 40)),))
            ang = r.normal(0, incl) + (0.6 * k if letra == "torta" else 0)
            cam = cam.rotate(ang, resample=Image.BICUBIC, expand=False)
            img.alpha_composite(cam, (int(x - 20), int(y + r.normal(0, trem) - tam * 0.4)))
            x += d.textlength(w + " ", font=f) * (0.92 if letra == "torta" else 1.0)
        y += passo + (r.integers(-4, 6) if letra == "torta" else 0)


def selo(img, xy, seed, novo=False):
    x, y = xy; w, h = 120, 146; s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rectangle((6, 6, w - 6, h - 6), fill=(160, 40, 38, 255) if not novo else (190, 30, 30, 255))
    for i in range(0, w, 10): d.ellipse((i - 4, -4, i + 4, 4), fill=(0, 0, 0, 0)); d.ellipse((i - 4, h - 4, i + 4, h + 4), fill=(0, 0, 0, 0))
    for j in range(0, h, 10): d.ellipse((-4, j - 4, 4, j + 4), fill=(0, 0, 0, 0)); d.ellipse((w - 4, j - 4, w + 4, j + 4), fill=(0, 0, 0, 0))
    d.rectangle((16, 16, w - 16, h - 40), outline=(240, 220, 200, 255), width=2)
    d.text((w / 2, h - 28), "ÖSTERREICH", font=ImageFont.truetype(MAQ, 14), fill=(245, 230, 210, 255), anchor="mm")
    d.text((w / 2, (h - 24) / 2), "1 S", font=ImageFont.truetype(MAQ, 34), fill=(245, 230, 210, 255), anchor="mm")
    img.alpha_composite(s.rotate(rng_(seed).normal(0, 2), expand=True, resample=Image.BICUBIC), (x, y))


def carimbo(img, xy, cidade, data, seed):
    x, y = xy; R = 92; c = Image.new("RGBA", (2 * R + 40, 2 * R + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(c); o = 20
    tinta = (40, 30, 45, 200)
    d.ellipse((o, o, o + 2 * R, o + 2 * R), outline=tinta, width=5); d.ellipse((o + 22, o + 22, o + 2 * R - 22, o + 2 * R - 22), outline=tinta, width=3)
    f = ImageFont.truetype(MAQ, 22)
    for i, ch in enumerate(cidade):     # cidade em arco
        a = math.radians(-70 + 140 * i / max(1, len(cidade) - 1) - 90)
        cc = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); ImageDraw.Draw(cc).text((20, 20), ch, font=f, fill=tinta, anchor="mm")
        cc = cc.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        c.alpha_composite(cc, (int(o + R + (R - 12) * math.cos(a) - 20), int(o + R + (R - 12) * math.sin(a) - 20)))
    d.text((o + R, o + R), data, font=ImageFont.truetype(MAQ, 26), fill=tinta, anchor="mm")
    for k in range(4): d.line((o + 2 * R + 6, o + R - 36 + 24 * k, o + 2 * R + 160, o + R - 36 + 24 * k), fill=tinta, width=4)
    a = np.asarray(c).astype(np.float32); a[..., 3] *= (0.55 + 0.45 * rng_(seed).random(a.shape[:2]))   # tinta falhada
    c = Image.fromarray(a.astype(np.uint8)).rotate(rng_(seed + "r").normal(0, 12), expand=True, resample=Image.BICUBIC)
    img.alpha_composite(c, (x, y))


def verso(nome, letra, texto, cidade, data):
    novo = letra == "novo"; w, h = 1300, 860
    p = papel(w, h, abs(hash(nome)) % 999, velho=0 if novo else 1.0); d = ImageDraw.Draw(p)
    tinta = (90, 60, 50, 255) if not novo else (60, 60, 60, 255)
    d.text((w / 2, 60), "Correspondenz-Karte", font=ImageFont.truetype(FRAK, 54), fill=tinta, anchor="mm")
    d.line((w * 0.56, 120, w * 0.56, h - 50), fill=tinta, width=2)
    for k in range(4): d.line((w * 0.6, 470 + 85 * k, w - 50, 470 + 85 * k), fill=tinta, width=2)
    d.text((w * 0.6, 430), "An", font=ImageFont.truetype(SERIF, 30), fill=tinta)
    selo(p, (w - 175, 110), nome, novo)
    carimbo(p, (w - 360, 60), cidade, data, nome)
    if letra != "vazio": escrever(p, texto, (60, 150, int(w * 0.53), h - 40), letra, nome)
    return p


def na_mesa(card, nome, ang=None, escala=1.0, pos=(0.5, 0.5), luz=(0.55, 0.4)):
    base = mesa(abs(hash(nome)) % 97, luz); r = rng_(nome)
    ang = r.normal(0, 2.5) if ang is None else ang
    alvo = int(H * 0.86 * escala); card = card.copy()
    esc = alvo / max(card.size[1], card.size[0] * 0.75); card = card.resize((int(card.size[0] * esc), int(card.size[1] * esc)), Image.LANCZOS)
    card = card.rotate(ang, expand=True, resample=Image.BICUBIC)
    sombra = Image.new("RGBA", card.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 170), mask=card.split()[3])
    x, y = int(W * pos[0] - card.size[0] / 2), int(H * pos[1] - card.size[1] / 2)
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)), (x + 18, y + 26)); base.alpha_composite(card, (x, y))
    a = np.asarray(base).astype(np.float32)                          # luz do abajur também sobre o cartão
    yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt(((xx - W * luz[0]) / W) ** 2 + ((yy - H * luz[1]) / H) ** 2)
    a[..., :3] *= (np.clip(1.35 - dd * 1.3, 0.3, 1.0) ** 1.1)[..., None] * np.array([1.0, 0.96, 0.88])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGB")


def sem_menino(arq):
    """apaga o menino do cartão 113 (camisa azul, gola branca, pele) — fica o borrão de quem foi tirado dali"""
    import cv2
    im = cv2.imread(str(arq)); h, w = im.shape[:2]; hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = np.zeros((h, w), np.uint8)
    x0, x1, y0, y1 = int(.30 * w), int(.70 * w), int(.48 * h), int(.72 * h); r = hsv[y0:y1, x0:x1]
    mm = (((r[..., 0] > 95) & (r[..., 0] < 130) & (r[..., 1] > 60)) | ((r[..., 1] < 50) & (r[..., 2] > 170)) |
          ((r[..., 0] < 25) & (r[..., 1] > 30) & (r[..., 1] < 150) & (r[..., 2] > 150))).astype(np.uint8) * 255
    m[y0:y1, x0:x1] = cv2.dilate(mm, np.ones((7, 7), np.uint8), iterations=2)
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)).convert("RGBA")


def frente(k, nome, preto=None, novo=False, apagar=False):
    im = sem_menino(CAND / f"{k}.jpg") if apagar else Image.open(CAND / f"{k}.jpg").convert("RGBA")
    if preto:   # o cesto pintado à mão com tinta preta
        m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); r = rng_(nome)
        x0, y0, x1, y1 = [int(v * s) for v, s in zip(preto, im.size * 2)]
        for _ in range(260):
            cx, cy = r.integers(x0, x1), r.integers(y0, y1); rr = r.integers(8, 30)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(2)); preta = Image.new("RGBA", im.size, (12, 10, 10, 255))
        im = Image.composite(preta, im, m)
    if not novo:
        a = np.asarray(im).astype(np.float32); a[..., :3] = a[..., :3] * 0.9 + np.array([20, 14, 0])
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return na_mesa(im, nome)


def panfleto():
    w, h = 900, 1240; p = papel(w, h, 53, velho=0.7); d = ImageDraw.Draw(p); tinta = (30, 26, 24, 255)
    d.text((w / 2, 150), "Der Krampus", font=ImageFont.truetype(FRAK, 110), fill=tinta, anchor="mm")
    d.text((w / 2, 270), "ist ein böser Mann", font=ImageFont.truetype(FRAK, 84), fill=tinta, anchor="mm")
    d.line((120, 340, w - 120, 340), fill=tinta, width=3)
    corpo = ("Liebe Eltern! Die Gestalt des Krampus kann bei Kindern tiefe Angst auslösen. Erzählen Sie Ihren Kindern, "
             "dass der Krampus nur ein verkleideter Mann ist. Niemand wird ein Kind in einen Korb stecken. "
             "Niemand wird ein Kind mitnehmen.")
    f = ImageFont.truetype(SERIF, 38); y = 400; cur = ""
    for wd in corpo.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) > w - 220: d.text((110, y), cur, font=f, fill=tinta); y += 56; cur = wd
        else: cur = t
    d.text((110, y), cur, font=f, fill=tinta)
    d.text((w / 2, h - 110), "Wien · 1953", font=ImageFont.truetype(SERIF, 36), fill=tinta, anchor="mm")
    return na_mesa(p, "panfleto", ang=-3, escala=1.0)


def main():
    for nome, letra, texto, cid, data in VERSOS:
        na_mesa(verso(nome, letra, texto, cid, data), nome, escala=1.0).save(SAI / f"{nome}.png")
    # (135 = propaganda de guerra contra os sérvios, 1915; 172 = charge política: fora)
    for k, nome in (("000", "f01"), ("094", "f02"), ("178", "f05"), ("179", "f05b"), ("155", "f09"),
                    ("111", "f12"), ("174", "f16"), ("184", "f17")):
        frente(k, nome).save(SAI / f"{nome}.png")
    frente("113", "f20", preto=(0.30, 0.48, 0.74, 0.90)).save(SAI / "f20.png")   # o cesto com o menino, coberto de preto
    frente("113", "f23", novo=True, apagar=True).save(SAI / "f23.png")           # o mesmo cartão: o menino sumiu do cesto
    panfleto().save(SAI / "panfleto.png")
    print("ok", len(list(SAI.glob("*.png"))))


if __name__ == "__main__" and len(__import__("sys").argv) == 1:
    main()


# ---------------- 30/11: versos FOTOGRÁFICOS (imagens do usuário, pedido C20–C26) + letra à mão por cima ----------------
DRIVE = AQUI / "drive"
FOTO_VERSO = {"v01": "d37", "v02": "d39", "v03": "d44", "v05": "d42", "v07": "d44", "v09": "d39", "v12": "d37", "v16": "d42",
              "v17": "d44", "v17b": "d44", "v17c": "d42", "v18": "d37", "v19": "d39", "v19b": "d42", "v20": "d44",
              "v20b": "d39", "v21": "d37", "v22": "d36", "v23": "d34"}


def verso_foto(nome, letra, texto):
    base = Image.open(DRIVE / f"{FOTO_VERSO[nome]}.png").convert("RGB").resize((W, int(941 * W / 1672)), Image.LANCZOS)
    base = base.crop((0, 0, W, H)) if base.size[1] >= H else ImageOps.pad(base, (W, H), color=(0, 0, 0))
    e = W / 1672; x0, y0, x1, y1 = 182 * e, 78 * e, 1488 * e, 863 * e; cw = x1 - x0
    tinta = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if letra != "vazio":
        escrever(tinta, texto, (int(x0 + 0.06 * cw), int(y0 + 0.14 * (y1 - y0)), int(x0 + 0.46 * cw), int(y1 - 0.06 * (y1 - y0))), letra, nome)
    t = np.asarray(tinta.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    b = np.asarray(base).astype(np.float32) / 255
    al = t[..., 3:] * (0.88 if letra != "novo" else 0.97)
    out = b * (1 - al) + b * t[..., :3] * al                   # multiplica: a tinta entra no papel (textura aparece)
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def main_fotos():
    for nome, letra, texto, cid, data in VERSOS:
        verso_foto(nome, letra, texto).save(SAI / f"{nome}.png")
    print("ok versos fotográficos")


if __name__ == "__main__" and len(__import__("sys").argv) > 1 and __import__("sys").argv[1] == "fotos":
    main_fotos()
