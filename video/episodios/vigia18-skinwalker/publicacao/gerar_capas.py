"""Ep. 18 Skinwalker — capas 1280×720 (04/12). Pedido: o mais sinistro possível, máximo de clique.
Fórmula: a criatura olhando DIRETO pra câmera + frase de ordem/alerta curta + câmera de caça/flash (parece foto real).
A NÃO ABRA A JANELA   B NÃO PARE O CARRO   C ISSO NÃO É UM COIOTE
D ESTÁ NO TELHADO     E AS BALAS NÃO PEGARAM   F ELE SABE SEU NOME
Uso: python3 gerar_capas.py → /tmp/claude-0/sk/capas/ (imagens em /tmp/claude-0/sk/imgs, fora do repo)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; IMG = Path("/tmp/claude-0/sk/imgs"); OUT = Path("/tmp/claude-0/sk/capas"); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf"); MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR = (230, 20, 28), (255, 248, 236)
rng = np.random.default_rng(18)


def abrir(arq, cx=0.5, cy=0.5, zoom=1.0, luz=1.0, cont=1.15):
    img = Image.open(IMG / arq).convert("RGB"); iw, ih = img.size
    cw = min(iw, ih * W / H) / zoom; ch = cw * H / W
    x0 = min(max(0, cx * iw - cw / 2), iw - cw); y0 = min(max(0, cy * ih - ch / 2), ih - ch)
    img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    return ImageEnhance.Contrast(ImageEnhance.Brightness(img).enhance(luz)).enhance(cont)


def grade(img, preto=0.05, vinheta=0.45, cx=0.6, frio=0.0):
    a = np.asarray(img).astype(np.float32) / 255
    a = np.clip((a - preto) / (1 - preto), 0, 1) * 255
    if frio: a[..., 2] *= 1 + frio; a[..., 0] *= 1 - frio / 2
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - vinheta * np.clip((((xx - W * cx) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.25, 0, 1)
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))


def escuro_lado(img, lado="esq", forca=0.85, ate=0.55):
    a = np.asarray(img).astype(np.float32); x = np.linspace(0, 1, W)[None, :, None]
    g = np.clip(1 - x / ate, 0, 1) if lado == "esq" else np.clip((x - (1 - ate)) / ate, 0, 1)
    return Image.fromarray(np.clip(a * (1 - forca * g ** 1.3), 0, 255).astype(np.uint8))


def vhs(img, faixa_y=0.8, ruido=8):
    a = np.asarray(img).astype(np.float32); a[::3] *= 0.87; a += rng.normal(0, ruido, (H, W, 1))
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); r, g, b = out.split()
    out = Image.merge("RGB", (ImageChops.offset(r, 3, 0), g, ImageChops.offset(b, -3, 0)))
    y = int(H * faixa_y); f = out.crop((0, y, W, y + 10)); out.paste(ImageChops.offset(f, 22, 0), (0, y))
    return out


def brilho_olhos(img, pts, r=9, forca=0.9, cor=(255, 225, 150)):
    a = np.asarray(img).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    for x, y in pts:
        g = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)))[..., None]; a = a + g * forca * np.array(cor)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def anel_vermelho(img, x, y, rx, ry):
    """círculo vermelho à mão, estilo 'olha ali' dos vídeos virais"""
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for k in range(3):
        d.ellipse((x - rx - k * 3, y - ry + k * 2, x + rx + k * 2, y + ry - k), outline=VERM + (255,), width=6)
    out = img.convert("RGBA"); out.alpha_composite(cam.filter(ImageFilter.GaussianBlur(0.8))); return out.convert("RGB")


def camera(img, canto="CAM 02", data="31/10/2016  03:17:44"):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONO, 28)
    d.ellipse((40, 40, 62, 62), fill=(230, 20, 20)); d.text((74, 34), "REC", font=f, fill=(255, 255, 255))
    d.text((40, H - 64), data, font=f, fill=(255, 255, 255)); d.text((W - 190, 34), canto, font=f, fill=(255, 255, 255))
    return img


def texto(img, linhas, x, y, cores, tam):
    base = img.convert("RGBA"); cam = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); yy = y
    for l, c, t in zip(linhas, cores, tam):
        f = ImageFont.truetype(ANTON, t); d.text((x, yy), l, font=f, fill=c + (255,), stroke_width=7, stroke_fill=(8, 4, 4, 255)); yy += int(t * 1.02)
    a = np.asarray(cam).astype(np.float32); vm = (a[..., 0] > 150) & (a[..., 1] < 90)
    gl = np.zeros_like(a); gl[vm] = [255, 30, 30, 255]; gl = Image.fromarray(gl.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 230), mask=cam.split()[3])
    base.alpha_composite(ImageChops.offset(sombra.filter(ImageFilter.GaussianBlur(10)), 8, 10))
    base.alpha_composite(gl); base.alpha_composite(gl); base.alpha_composite(cam)
    return base.convert("RGB")


def salvar(img, nome):
    p = OUT / nome; img.convert("RGB").save(p, quality=92); print("ok", p, round(p.stat().st_size / 1e6, 2), "MB")


def trilha(img, data, cam="TRAIL CAM 03", temp="38°F"):
    """carimbo de câmera de caça (parece foto real vazada)"""
    d = ImageDraw.Draw(img); f = ImageFont.truetype(MONO, 26)
    d.rectangle((0, H - 46, W, H), fill=(0, 0, 0)); d.text((20, H - 40), f"{cam}   {temp}   {data}", font=f, fill=(255, 255, 255))
    return img


def olhar(img, pts, r=7, forca=0.7):  # reflexo de flash nos olhos
    return brilho_olhos(img, pts, r=r, forca=forca, cor=(255, 240, 200))


# A — rosto colado no vidro da cozinha
im = abrir("X_rosto_criatura_janela.png", cx=0.62, zoom=1.12, luz=1.05)
im = escuro_lado(grade(im, cx=0.75), "esq", 0.9, 0.62)
salvar(vhs(texto(im, ["NÃO ABRA", "A JANELA."], 40, 170, [BR, VERM], [150, 165]), 0.93), "A_nao_abra_a_janela.jpg")

# B — na frente do carro, nos faróis
im = abrir("X_criatura_frente_carro.png", cx=0.52, zoom=1.1, luz=1.1)
im = grade(im, cx=0.5, vinheta=0.55)
salvar(trilha(vhs(texto(im, ["NÃO PARE", "O CARRO."], 760, 30, [BR, VERM], [120, 135]), 0.6), "UTAH  US-40   02:47 AM", "DASHCAM", "41°F"), "B_nao_pare_o_carro.jpg")

# C — coiote em pé atrás da cerca
im = abrir("X_coiote_ereto.png", cx=0.5, cy=0.5, zoom=1.0, luz=1.15)
im = escuro_lado(grade(im, cx=0.68), "esq", 0.85, 0.5)
im = anel_vermelho(im, 810, 360, 170, 330)
salvar(trilha(vhs(texto(im, ["ISSO NÃO É", "UM COIOTE."], 40, 200, [BR, VERM], [130, 150]), 0.8), "10/14/1996  03:12:09"), "C_isso_nao_e_um_coiote.jpg")

# D — agachado no telhado
im = abrir("X_criatura_telhado.png", cx=0.42, cy=0.55, zoom=1.15, luz=1.05)
im = grade(im, cx=0.55, vinheta=0.5)
salvar(vhs(texto(im, ["ESTÁ NO", "TELHADO."], 30, 12, [BR, VERM], [105, 120]), 0.95), "D_esta_no_telhado.jpg")

# E — o lobo gigante encarando o rancheiro com o rifle
im = abrir("X_lobo_gigante_curral.png", cx=0.5, zoom=1.0, luz=1.05)
im = escuro_lado(grade(im, cx=0.65), "dir", 0.0, 0.3)
salvar(trilha(vhs(texto(im, ["AS BALAS", "NÃO PEGARAM."], 30, 15, [BR, VERM], [105, 115]), 0.9), "UINTAH BASIN  1994"), "E_as_balas_nao_pegaram.jpg")

# F — close na janela, olho no olho
im = abrir("X_criatura_palida_janela.png", cx=0.62, zoom=1.0, luz=1.0)
im = escuro_lado(grade(im, cx=0.75), "esq", 0.9, 0.55)
salvar(vhs(texto(im, ["ELE SABE", "SEU NOME."], 40, 200, [BR, VERM], [150, 165]), 0.93), "F_ele_sabe_seu_nome.jpg")

fs = sorted(OUT.glob("[A-F]_*.jpg")); fol = Image.new("RGB", (1280, 1080), (0, 0, 0))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT / "contato.jpg", quality=88); print("contato", OUT / "contato.jpg")
