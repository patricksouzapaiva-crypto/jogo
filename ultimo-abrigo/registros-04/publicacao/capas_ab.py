"""Três capas do Registros 04 para o "Testar e comparar" do YouTube (mesmas fórmulas do #2/#3):
  A  quintal cheio (a figura clara agachada na borda do mato) + aviso curto
  B  díptico quintal | Tennessee (a mulher perto da placa), texto amarelo
  C  quintal + círculo e seta + "OLHA AS PERNAS"
Só quadros reais das fontes realçadas (melhorar.py), nos tempos e caixas medidos com grade de 5 % em 20/12; o recorte
deixa de fora a legenda do TikTok. Uso: python3 capas_ab.py PASTA_FONTES_M PASTA_SAIDA"""
import sys, importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

R02 = Path(__file__).resolve().parents[2] / "registros-02" / "publicacao" / "capas_ab.py"
src = importlib.util.spec_from_file_location("ab02", R02).loader.get_source("ab02").split("# ------------------------------------------------ A:")[0]
src = src.replace("V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)", "")
g = {"__file__": str(R02)}; exec(compile(src, "capas_ab02", "exec"), g)
V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); g["V"] = V
quadro, trata, recorte, circula, seta, contorno = (g[k] for k in ("quadro", "trata", "recorte", "circula", "seta", "contorno"))
W, H, VERM, AMAR, ANTON, SERIF = (g[k] for k in ("W", "H", "VERM", "AMAR", "ANTON", "SERIF"))


def px(caixa, w, h):
    x, y, cw, ch = caixa; return (x * w / 100, y * h / 100, (x + cw) * w / 100, (y + ch) * h / 100)


Q_FIG = px((57, 13, 16, 15), 720, 1280)          # quintal.mp4 @ 8,0 s (legenda do TikTok só abaixo de y≈70 %)
T_MUL = px((36, 47, 7, 9), 720, 1280)            # tennessee.mp4 @ 11,0 s: a mulher clara antes da placa

qui = trata(quadro("quintal.mp4", 8.0), 1.3, 0.95)
ten = trata(quadro("tennessee.mp4", 11.0), 1.4, 0.9)

# A
a, ma, ka = recorte(qui, 360, 255, 405, W, H)
a = ImageEnhance.Contrast(a).enhance(1.1); d = ImageDraw.Draw(a)
f = ImageFont.truetype(SERIF, 92); s1, s2 = "Pesado ", "Demais"; x, y = 50, 575
contorno(d, (x, y), s1, f, (255, 255, 255), 4, False)
contorno(d, (x + d.textlength(s1, font=f), y), s2, f, VERM, 4, False)
a.save(OUT / "Registros04_capa_A_aviso.jpg", quality=93)

# B
pw = [636, 636]; gap = 8
p1, m1, k1 = recorte(qui, (Q_FIG[0] + Q_FIG[2]) / 2 - 60, 250, 380, pw[0], H)
p2, m2, k2 = recorte(ten, (T_MUL[0] + T_MUL[2]) / 2 + 40, 640, 330, pw[1], H)
b = Image.new("RGB", (W, H), VERM); xs = [0, pw[0] + gap]
for p, x in zip((p1, p2), xs): b.paste(p, (x, 0))
d = ImageDraw.Draw(b)
circula(d, Q_FIG, m1, k1, xs[0], larg=9)
circula(d, T_MUL, m2, k2, xs[1], larg=9)
f = ImageFont.truetype(ANTON, 112); s = "GRAVADOS DE VERDADE"
while d.textlength(s, font=f) > W - 60: f = ImageFont.truetype(ANTON, f.size - 4)
contorno(d, ((W - d.textlength(s, font=f)) / 2, H - 175), s, f, AMAR, 8)
b.save(OUT / "Registros04_capa_B_diptico.jpg", quality=93)

# C
c, mc, kc = recorte(qui, 330, 265, 390, W, H)
c = ImageEnhance.Brightness(c).enhance(1.05); d = ImageDraw.Draw(c)
cx, cy, rx, ry = circula(d, Q_FIG, mc, kc, larg=12)
seta(d, cx - rx - 330, cy + 200, cx - rx - 30, cy + 40)
f = ImageFont.truetype(ANTON, 128)
contorno(d, (60, 380), "OLHA AS", f, (255, 255, 255), 8)
contorno(d, (60, 525), "PERNAS", f, AMAR, 8)
c.save(OUT / "Registros04_capa_C_seta.jpg", quality=93)
print("ok", OUT)
