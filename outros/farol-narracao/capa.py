"""Capas dos vídeos explicativos (farol, falcão) no MESMO estilo deles: quadro do vídeo sem legenda, ornamento dourado
(linha · estrela · linha) e título em Fraunces (creme regular + dourado itálico), com véu escuro suave no alto.

Uso: python3 capa.py QUADRO.png SAIDA_BASE "linha creme" "linha dourada" farol|falcao
  -> SAIDA_BASE_reels_9x16_1080x1920.jpg e SAIDA_BASE_instagram_3x4_1080x1440.jpg
"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = "/tmp/claude-0/outros/farol-narracao/fonte/"
REG, ITA = F + "Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", F + "Fraunces-Italic%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf"
CREME, OURO = (246, 238, 222), (242, 192, 112)
W, H = 1080, 1920


def fonte(arq, tam, peso):
    f = ImageFont.truetype(arq, tam); f.set_variation_by_axes([144, peso, 100, 0]); return f


def ajusta(arq, txt, tam, peso, larg):
    while tam > 40 and fonte(arq, tam, peso).getlength(txt) > larg: tam -= 2
    return fonte(arq, tam, peso)


def ornamento(d, cx, y, k):
    a, g = int(150 * k), int(26 * k)
    d.line((cx - a - g, y, cx - g, y), fill=OURO + (255,), width=max(2, int(3 * k)))
    d.line((cx + g, y, cx + a + g, y), fill=OURO + (255,), width=max(2, int(3 * k)))
    r, s = int(16 * k), int(4 * k)
    d.polygon([(cx, y - r), (cx + s, y - s), (cx + r, y), (cx + s, y + s), (cx, y + r), (cx - s, y + s), (cx - r, y), (cx - s, y - s)], fill=OURO + (255,))


def capa(quadro, saida, l1, l2, orn, alt, y0, ty, k, zoom=1.0, cx=W // 2):
    im = Image.open(quadro).convert("RGBA").resize((int(W * zoom), int(H * zoom)), Image.LANCZOS)
    im = im.crop((im.width - W, 0, im.width, H)).crop((0, y0, W, y0 + alt))   # zoom ancorado à direita: sujeito vai p/ esquerda
    veu = Image.new("L", (1, alt))
    for y in range(alt): veu.putpixel((0, y), int(165 * max(0, 1 - y / (ty + 420 * k)) ** 1.3))
    escuro = Image.new("RGBA", (W, alt), (8, 14, 36, 255)); escuro.putalpha(veu.resize((W, alt)))
    im.alpha_composite(escuro)
    larg = 2 * min(cx, W - cx) - 80
    f1 = ajusta(REG, l1, int(96 * k), 500, larg); f2 = ajusta(ITA, l2, int(110 * k), 560, larg)
    linhas = [(l1, f1, CREME, ty), (l2, f2, OURO, ty + int(122 * k))]
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    for t, f, c, y in linhas: ds.text((cx + 3, y + 6), t, font=f, fill=(5, 10, 30, 200), anchor="mm")
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    if orn: ornamento(d, cx, ty - int(105 * k), k)
    for t, f, c, y in linhas: d.text((cx, y), t, font=f, fill=c, anchor="mm")
    im.convert("RGB").save(saida, quality=93); print("ok", saida, im.size)


# posição do título por vídeo: (ty 9:16, ornamento 9:16, recorte y0 3:4, ty 3:4, ornamento 3:4)
# + (zoom, centro x do título). Título do 9:16 sempre abaixo de y≈300: a grade do perfil corta o alto da capa do Reel.
LAYOUT = {"farol": (330, False, 0, 330, False, 1.0, W // 2),   # o quadro já tem o ornamento do vídeo; farol inteiro
          "falcao": (400, True, 0, 300, True, 1.12, 655),      # falcão vai p/ a esquerda, título à direita dele
          "polvo": (430, True, 230, 215, True, 1.0, W // 2)}      # recorte 3:4 desce para mostrar os braços

if __name__ == "__main__":
    q, base, l1, l2, nome = sys.argv[1:6]
    t9, o9, y34, t34, o34, z, cx = LAYOUT[nome]
    capa(q, base + "_reels_9x16_1080x1920.jpg", l1, l2, o9, 1920, 0, t9, 1.0, z, cx)
    capa(q, base + "_instagram_3x4_1080x1440.jpg", l1, l2, o34, 1440, y34, t34, 1.0, z, cx)
