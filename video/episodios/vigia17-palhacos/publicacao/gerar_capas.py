"""Ep. 17 Palhaços — capas 1280×720 (03/12). Pedido do usuário: fotos mais virais e sinistras.
Regra: nada de rosto limpo de IA — só palhaço desfocado, de longe, em silhueta ou olhos no escuro.
Estilo do canal: Anton branco + vermelho com brilho, pretos esmagados, VHS/câmera de segurança.
A ELE NÃO SE MEXE (imóvel sob a lâmpada)   B ESTÁ AQUI EMBAIXO (olhos no bueiro)
C ELE ESTÁ LÁ FORA (silhueta nas árvores)   D ELES VOLTARAM (câmera, 2016)
E ELE NÃO FOI CONVIDADO (festa)            F ELE ESPERA VOCÊ DORMIR (mural no quarto)
Uso: python3 gerar_capas.py → /tmp/claude-0/pa/capas/ (imagens em /tmp/claude-0/pa/imgs, fora do repo)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).parent; IMG = Path("/tmp/claude-0/pa/imgs"); OUT = Path("/tmp/claude-0/pa/capas"); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(AQUI.parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf"); MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
W, H = 1280, 720; VERM, BR = (230, 20, 28), (255, 248, 236)
rng = np.random.default_rng(17)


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


# A — imóvel sob a lâmpada, na chuva (rosto já desfocado na imagem)
im = abrir("X_palhaco_imovel_lampada.png", cx=0.62, zoom=1.18, luz=1.1)
im = escuro_lado(grade(im, cx=0.72), "esq", 0.8, 0.6)
im = anel_vermelho(im, 862, 360, 95, 225)
salvar(vhs(texto(im, ["ELE NÃO", "SE MEXE."], 60, 150, [BR, VERM], [170, 190])), "A_ele_nao_se_mexe.jpg")

# B — olhos no bueiro (P15): só os olhos acendem no escuro
im = abrir("P15.png", cx=0.62, cy=0.55, zoom=1.35, luz=1.25, cont=1.3)
# olhos originais ~ (945,425) e (1140,410) em 1672×941 → recorte
iw, ih = 1672, 941; cw = iw / 1.35; chh = cw * H / W; x0 = min(max(0, 0.62 * iw - cw / 2), iw - cw); y0 = min(max(0, 0.55 * ih - chh / 2), ih - chh)
pts = [(551, 293), (752, 277)]  # medidos na folha de contato
im = brilho_olhos(grade(im, cx=0.6, vinheta=0.55), pts, r=12, forca=1.2)
salvar(vhs(texto(im, ["ESTÁ AQUI", "EMBAIXO."], 40, 420, [BR, VERM], [120, 140]), 0.12), "B_esta_aqui_embaixo.jpg")

# C — silhueta entre as árvores, ao lado da janela acesa (P18)
im = abrir("P18.png", cx=0.6, zoom=1.12, luz=1.9, cont=1.3)
im = grade(im, cx=0.65, frio=0.12)
im = anel_vermelho(im, 845, 400, 80, 150)
salvar(vhs(texto(im, ["ELE ESTÁ", "LÁ FORA."], 60, 380, [BR, VERM], [140, 165])), "C_ele_esta_la_fora.jpg")

# D — câmera de vigilância, 2016 (palhaço vindo pela rua)
im = abrir("X_palhaco_rua_vazia.png", cx=0.38, cy=0.45, zoom=1.3, luz=1.15)
im = grade(im, cx=0.65); im = anel_vermelho(im, 822, 380, 85, 170)
im = texto(im, ["2016:", "ELES", "VOLTARAM."], 60, 110, [VERM, BR, VERM], [110, 150, 150])
salvar(camera(vhs(im, 0.88, 10)), "D_eles_voltaram.jpg")

# E — festa de aniversário, palhaço desfocado na porta
im = abrir("X_palhaco_desfocado_festa.png", cx=0.55, zoom=1.08, luz=0.95)
im = escuro_lado(grade(im, cx=0.72), "esq", 0.7, 0.5)
im = anel_vermelho(im, 885, 360, 115, 250)
salvar(vhs(texto(im, ["NINGUÉM", "CONVIDOU", "ELE."], 40, 40, [BR, BR, VERM], [120, 120, 150])), "E_ninguem_convidou.jpg")

# F — mural de palhaço sobre a cama vazia (P04)
im = abrir("P04.png", cx=0.55, zoom=1.1, luz=1.0)
im = escuro_lado(grade(im, cx=0.6, frio=0.08), "esq", 0.75, 0.45)
salvar(vhs(texto(im, ["ELE ESPERA", "VOCÊ DORMIR."], 40, 440, [BR, VERM], [120, 130]), 0.3), "F_ele_espera_dormir.jpg")

# folha de contato
fs = sorted(OUT.glob("[A-F]_*.jpg")); fol = Image.new("RGB", (1280, 1080), (0, 0, 0))
for i, f in enumerate(fs): fol.paste(Image.open(f).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
fol.save(OUT / "contato.jpg", quality=88); print("contato", OUT / "contato.jpg")
