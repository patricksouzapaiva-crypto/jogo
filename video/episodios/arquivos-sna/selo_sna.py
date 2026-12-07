"""Selo do Serviço Nacional de Abrigos (v2, cara de órgão federal dos anos 70): anel verde com o nome e
"República Federativa do Brasil", losango amarelo, esfera azul com faixa branca (lema) e o Cruzeiro do Sul,
e o olho de pupila vermelha no centro. selo(r, mono=None) devolve RGBA 2r×2r; mono=(r,g,b) = carimbo de uma cor.
Uso direto: python3 selo_sna.py saida.png"""
import math, sys
from PIL import Image, ImageDraw, ImageFont

F = "/usr/share/fonts/truetype/"
VERDE, AMARELO, AZUL, BRANCO, VERM = (24, 104, 66), (236, 196, 40), (28, 52, 122), (240, 236, 220), (196, 30, 30)
LEMA = "LEMBRAR É PROTEGER"

def _fonte(s, negrito=True):
    return ImageFont.truetype(F + ("liberation/LiberationSans-Bold.ttf" if negrito else "liberation/LiberationSans-Regular.ttf"), max(6, int(s)))

def _arco(im, cx, cy, rr, txt, fn, cor, centro_ang, embaixo=False, passo=None):
    """escreve txt em arco; em cima lê-se no sentido horário, embaixo anti-horário (fica de pé)."""
    d = ImageDraw.Draw(im); larg = [d.textlength(c, font=fn) for c in txt]; tot = sum(larg) * 1.08
    ang_tot = tot / rr; a = centro_ang + (ang_tot / 2 if embaixo else -ang_tot / 2)
    for c, w in zip(txt, larg):
        da = w * 1.08 / rr; meio = a + (-da / 2 if embaixo else da / 2)
        x, y = cx + rr * math.cos(meio), cy + rr * math.sin(meio)
        s = int(fn.size * 1.6); g = Image.new("L", (s, s)); ImageDraw.Draw(g).text((s / 2, s / 2), c, font=fn, fill=255, anchor="mm")
        rot = -math.degrees(meio) - 90 if not embaixo else -math.degrees(meio) + 90
        g = g.rotate(rot, resample=Image.BICUBIC)
        im.paste(Image.new("RGBA", (s, s), cor + (255,)), (int(x - s / 2), int(y - s / 2)), g)
        a = a - da if embaixo else a + da

def _estrela(d, x, y, r, cor):
    p = [(x + (r if k % 2 == 0 else r * .42) * math.cos(-math.pi / 2 + k * math.pi / 5),
          y + (r if k % 2 == 0 else r * .42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(p, fill=cor)

def selo(r, mono=None):
    S = 4; R = r * S; im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R
    cv, ca, cz, cb, cr = (mono,) * 5 if mono else (VERDE, AMARELO, AZUL, BRANCO, VERM)
    fundo_anel = (0, 0, 0, 0) if mono else cv + (255,)
    # anel externo
    d.ellipse((0, 0, 2 * R, 2 * R), fill=fundo_anel, outline=(cb if not mono else cv) + (255,), width=int(R * .025))
    d.ellipse((R * .06, R * .06, 2 * R - R * .06, 2 * R - R * .06), outline=(ca if not mono else cv) + (255,), width=int(R * .012))
    ri = R * .74  # círculo interno
    d.ellipse((c - ri, c - ri, c + ri, c + ri), outline=(ca if not mono else cv) + (255,), width=int(R * .014))
    txt_cor = BRANCO if not mono else mono
    fn = _fonte(R * .105)
    _arco(im, c, c, R * .86, "SERVIÇO NACIONAL DE ABRIGOS", fn, txt_cor, -math.pi / 2)
    _arco(im, c, c, R * .86, "REPÚBLICA FEDERATIVA DO BRASIL", _fonte(R * .082), txt_cor, math.pi / 2, embaixo=True)
    for lado in (-1, 1):  # estrelinhas que separam os dois textos
        a = math.pi * (0 if lado > 0 else 1); _estrela(d, c + R * .86 * math.cos(a), c + R * .86 * math.sin(a), R * .045, (ca if not mono else mono) + (255,))
    # losango amarelo
    lz = ri * .97
    if mono: d.polygon([(c, c - lz), (c + lz, c), (c, c + lz), (c - lz, c)], outline=mono + (255,), width=int(R * .016))
    else: d.polygon([(c, c - lz), (c + lz, c), (c, c + lz), (c - lz, c)], fill=ca + (255,))
    # esfera azul
    re_ = ri * .62
    if mono: d.ellipse((c - re_, c - re_, c + re_, c + re_), outline=mono + (255,), width=int(R * .016))
    else: d.ellipse((c - re_, c - re_, c + re_, c + re_), fill=cz + (255,))
    # faixa do lema (arco branco atravessando a esfera, como na bandeira) — desenhada recortada na esfera
    faixa = Image.new("L", im.size, 0); fd = ImageDraw.Draw(faixa)
    rc = re_ * 2.3; fy = c + re_ * .2 + rc  # centro do arco abaixo
    fd.ellipse((c - rc, fy - rc - re_ * .16, c + rc, fy + rc - re_ * .16), fill=255)
    fd.ellipse((c - rc, fy - rc + re_ * .1, c + rc, fy + rc + re_ * .1), fill=0)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((c - re_, c - re_, c + re_, c + re_), fill=255)
    faixa = Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(faixa), __import__("numpy").asarray(m)))
    im.paste(Image.new("RGBA", im.size, (cb if not mono else mono) + (255,)), (0, 0), faixa)
    _arco(im, c, fy, rc - re_ * .03, LEMA, _fonte(re_ * .1), cv if not mono else (235, 228, 205), -math.pi / 2)
    # o olho (acima da faixa)
    ox, oy, ow = c, c - re_ * .3, re_ * .62
    olho = [(ox - ow + 2 * ow * k / 40, oy - ow * .55 * math.sin(math.pi * k / 40)) for k in range(41)] + \
           [(ox + ow - 2 * ow * k / 40, oy + ow * .55 * math.sin(math.pi * k / 40)) for k in range(41)]
    d.polygon(olho, fill=(cb if not mono else (0, 0, 0, 0)) + ((255,) if not mono else ()), outline=(cb if not mono else mono) + (255,), width=int(R * .012))
    pr = ow * .36; d.ellipse((ox - pr, oy - pr, ox + pr, oy + pr), fill=(cr if not mono else mono) + (255,))
    d.ellipse((ox - pr * .38, oy - pr * .38, ox + pr * .38, oy + pr * .38), fill=(20, 12, 12, 255) if not mono else (0, 0, 0, 0))
    # Cruzeiro do Sul (embaixo da faixa)
    for dx, dy, s in [(0, .42, .07), (0, .78, .08), (-.2, .6, .06), (.2, .58, .065), (.09, .66, .04)]:
        _estrela(d, c + dx * re_, c + dy * re_, s * re_, (cb if not mono else mono) + (255,))
    return im.resize((2 * r, 2 * r), Image.LANCZOS)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "selo_sna.png"
    a = selo(400); b = selo(400, mono=(150, 40, 40))
    c = Image.new("RGB", (1700, 860), (18, 32, 92)); c.paste(a, (20, 30), a)
    p = Image.new("RGB", (850, 860), (222, 212, 184)); p.paste(b, (25, 30), b); c.paste(p, (850, 0)); c.save(out)
