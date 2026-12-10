"""Três capas do Registros 03 para o "Testar e comparar" do YouTube (mesmas fórmulas do #2, ver CAPAS_COMPILADOS.md):
  A  Amarillo cheio e claro + aviso curto                         — estilo Doc Tops
  B  tríptico Nashville | Amarillo | janela de Vila Maú, texto amarelo       — estilo FabriML
  C  Amarillo + círculo e seta + a pergunta do caso                — estilo Nuke's Top 5
Só quadros reais, nos mesmos tempos e caixas medidos na montagem (previa/montar.py); sem carimbo da câmera,
sem legenda do TikTok e sem logos. Uso: python3 capas_ab.py PASTA_FONTES PASTA_SAIDA"""
import sys, importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

spec = importlib.util.spec_from_file_location("ab02", Path(__file__).resolve().parents[2] / "registros-02" / "publicacao" / "capas_ab.py")
# reaproveita as funções do #2 sem rodar as capas dele
src = spec.loader.get_source("ab02").split("# ------------------------------------------------ A:")[0]
src = src.replace("V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)", "")
g = {"__file__": str(Path(__file__).resolve().parents[2] / "registros-02" / "publicacao" / "capas_ab.py")}
exec(compile(src, "capas_ab02", "exec"), g)
V, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); g["V"] = V
quadro, trata, recorte, circula, seta, contorno = (g[k] for k in ("quadro", "trata", "recorte", "circula", "seta", "contorno"))
W, H, VERM, AMAR, ANTON, SERIF = (g[k] for k in ("W", "H", "VERM", "AMAR", "ANTON", "SERIF"))


def px(caixa, w, h):                       # caixa em % (x, y, w, h) -> px (x0, y0, x1, y1)
    x, y, cw, ch = caixa; return (x * w / 100, y * h / 100, (x + cw) * w / 100, (y + ch) * h / 100)


A_FIG = px((73, 37, 9, 21), 1600, 1194)           # amarillo.mp4 @ 1,0 s (carimbo abaixo de y≈1000)
N_MEN = px((60, 42, 11, 14), 720, 1280)           # nashville.mp4 @ 25,5 s (câmera em y≈435–840)
I_JAN = px((33, 37, 9, 24), 1280, 720)            # igreja.mp4 @ 15,0 s: a mancha clara no vidro da esquerda

ama = trata(quadro("amarillo.mp4", 1.0), 2.0, 0.9)
nas = trata(quadro("nashville.mp4", 25.5), 2.2, 0.85)
igr = trata(quadro("igreja.mp4", 15.0), 1.8, 0.95)

# A: Amarillo cheio + aviso
a, ma, ka = recorte(ama, 900, 585, 840, W, H)                  # y 165–1005: sem a tarja preta de cima e sem o carimbo
a = ImageEnhance.Contrast(a).enhance(1.1); d = ImageDraw.Draw(a)
f = ImageFont.truetype(SERIF, 92); s1, s2 = "Não Olhe ", "Sozinho"; x, y = 50, 575
contorno(d, (x, y), s1, f, (255, 255, 255), 4, False)
contorno(d, (x + d.textlength(s1, font=f), y), s2, f, VERM, 4, False)
a.save(OUT / "Registros03_capa_A_aviso.jpg", quality=93)

# B: tríptico
pw = [392, 480, 392]; gap = 8
p1, m1, k1 = recorte(nas, (N_MEN[0] + N_MEN[2]) / 2 - 40, 640, 400, pw[0], H)
p2, m2, k2 = recorte(ama, (A_FIG[0] + A_FIG[2]) / 2, 600, 760, pw[1], H)
p3, m3, k3 = recorte(igr, 480, 350, 600, pw[2], H)
b = Image.new("RGB", (W, H), VERM); xs = [0, pw[0] + gap, pw[0] + pw[1] + 2 * gap]
for p, x in zip((p1, p2, p3), xs): b.paste(p, (x, 0))
d = ImageDraw.Draw(b)
circula(d, N_MEN, m1, k1, xs[0], larg=9)
circula(d, A_FIG, m2, k2, xs[1], larg=9)
circula(d, I_JAN, m3, k3, xs[2], larg=9)
f = ImageFont.truetype(ANTON, 112); s = "NINGUÉM VIU"; tw = d.textlength(s, font=f)
contorno(d, ((W - tw) / 2, H - 175), s, f, AMAR, 8)
b.save(OUT / "Registros03_capa_B_triptico.jpg", quality=93)

# C: Amarillo + círculo + seta + pergunta
c, mc, kc = recorte(ama, 760, 590, 830, W, H)
c = ImageEnhance.Brightness(c).enhance(1.05); d = ImageDraw.Draw(c)
cx, cy, rx, ry = circula(d, A_FIG, mc, kc, larg=12)
seta(d, cx - rx - 330, cy + 180, cx - rx - 30, cy + 40)
f = ImageFont.truetype(ANTON, 128)
contorno(d, (60, 60), "O QUE", f, (255, 255, 255), 8)
contorno(d, (60, 205), "É ISSO?", f, AMAR, 8)
c.save(OUT / "Registros03_capa_C_seta.jpg", quality=93)
print("ok", OUT)
