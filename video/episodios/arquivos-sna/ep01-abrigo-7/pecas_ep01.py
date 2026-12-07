"""Peças gráficas da Fita 01 (1440x1080, 4:3): cartela de abertura, cartelas de troca de fita, fichas de
ocorrência, cartão da regra (A15), ficha da próxima fita (A16) e os quebra-galhos das imagens que faltam.
Saída: previas/arquivos_sna/ep01/img/"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAIZ = Path(__file__).resolve().parents[4]; IMG = RAIZ / "previas/arquivos_sna/ep01/img"
F = "/usr/share/fonts/truetype/"
def f(n, s): return ImageFont.truetype(F + n, s)
SANSB = "liberation/LiberationSans-Bold.ttf"; SANS = "liberation/LiberationSans-Regular.ttf"
MONO = "dejavu/DejaVuSansMono-Bold.ttf"; COUR = "liberation/LiberationMono-Regular.ttf"; COURB = "liberation/LiberationMono-Bold.ttf"
W, H = 1440, 1080
rng = np.random.default_rng(11)
CREME = (214, 206, 170); BRANCO = (236, 232, 214)

def centro(d, y, t, fn, cor, w=W):
    d.text(((w - d.textlength(t, font=fn)) / 2, y), t, font=fn, fill=cor)

import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import selo_sna
def selo(im, cx, cy, r, cor=None):
    s = selo_sna.selo(r, mono=cor); im.paste(s, (cx - r, cy - r), s)

def fundo_azul():
    g = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H)[:, None]
    g[:] = (np.array([18, 32, 92]) / 255) * (1 - .75 * yy)[..., None]; return Image.fromarray(np.uint8(g * 255))

def papel(w, h, base=(222, 212, 184)):
    a = np.ones((h, w, 3), np.float32) * np.array(base) / 255
    a *= (1 - .08 * rng.random((h, w, 1))); a -= .06 * np.asarray(Image.fromarray(np.uint8(rng.random((h // 8, w // 8)) * 255)).resize((w, h), Image.BICUBIC))[..., None] / 255
    return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255))

def carimbo(im, x, y, texto, cor=(150, 40, 40), ang=-8, tam=34):
    fn = f(SANSB, tam); w = int(ImageDraw.Draw(im).textlength(texto, font=fn)) + 30
    g = Image.new("L", (w, tam + 24)); d = ImageDraw.Draw(g); d.rectangle((2, 2, w - 3, tam + 21), outline=200, width=4)
    d.text((15, 8), texto, font=fn, fill=200)
    g = Image.fromarray(np.uint8(np.asarray(g) * (rng.random(g.size[::-1]) > .25))).rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(Image.new("RGB", g.size, cor), (x, y), g)

def salvar(im, nome): im.convert("RGB").save(IMG / f"{nome}.png")

# ── cartela de abertura ───────────────────────────────────────────────────────────────────────────
im = fundo_azul(); selo(im, W // 2, 320, 230); d = ImageDraw.Draw(im)
centro(d, 600, "ARQUIVOS DO SNA", f(SANSB, 78), BRANCO)
centro(d, 700, "FITA 01  ·  ABRIGO 7", f(MONO, 44), (170, 176, 200))
centro(d, 830, "MATERIAL DE DISTRIBUIÇÃO PÚBLICA", f(SANSB, 34), CREME)
centro(d, 885, "ASSISTA ATÉ O FIM", f(SANSB, 34), CREME)
salvar(im, "C_abertura")

# ── cartelas de troca de fita (preto + texto de máquina) ───────────────────────────────────────────
for nome, linhas in [("C_rolo", ["GRAVAÇÃO DA GUARITA 4", "ABRIGO 7 · SERRA DO RONCADOR · MT", "14/03/1985 · 22:30 → 05:58", "ROLO 1/1 · CANAL DE RÁDIO + MESA DE SOM"]),
                     ("C_k7", ["FITA K7 Nº 3 · EQUIPE DE RECUPERAÇÃO", "ABRIGO 7 · NÍVEL 1 → NÍVEL 4", "14/04/1986"])]:
    im = Image.new("RGB", (W, H), (8, 8, 10)); d = ImageDraw.Draw(im)
    for i, t in enumerate(linhas): centro(d, 380 + i * 80, t, f(MONO, 48 if i == 0 else 36), BRANCO if i == 0 else (170, 176, 200))
    salvar(im, nome)

# ── fichas de ocorrência (ato 1): papel datilografado, carimbo do olho ─────────────────────────────
FICHAS = [("0114", "PISADEIRA", "MG · SP · GO", "NÃO DORMIR DE BARRIGA CHEIA."),
          ("0207", "CAPELOBO", "MA · PA", "PEDIR LICENÇA AO ENTRAR NA MATA."),
          ("0031", "IPUPIARA", "LITORAL SP", "NÃO PESCAR NA LUA CHEIA."),
          ("0388", "ENCOURADOS", "RO · MT", "NÃO RESPONDER A CHAMADO NA ESTRADA.")]
for k, (num, nome, reg, regra) in enumerate(FICHAS):
    im = Image.new("RGB", (W, H), (30, 28, 26)); p = papel(1180, 800); d = ImageDraw.Draw(p)
    d.text((60, 50), "SERVIÇO NACIONAL DE ABRIGOS", font=f(COURB, 34), fill=(40, 36, 32))
    d.text((60, 95), "FICHA DE OCORRÊNCIA", font=f(COUR, 30), fill=(40, 36, 32))
    d.line((60, 145, 1120, 145), fill=(60, 55, 50), width=3)
    for i, (a, b) in enumerate([("Nº", num), ("DENOMINAÇÃO", nome), ("REGIÃO DE ORIGEM", reg), ("REGRA CONHECIDA", regra),
                                ("PROCEDIMENTO", "GRAVAÇÃO LOCAL · VER ANEXO"), ("SITUAÇÃO", "ABRIGO 7")]):
        d.text((60, 190 + i * 88), f"{a}:", font=f(COURB, 30), fill=(40, 36, 32)); d.text((430, 190 + i * 88), b, font=f(COUR, 32), fill=(30, 28, 40))
    s = selo_sna.selo(140, mono=(130, 40, 40)); a = np.asarray(s.split()[3]) * (rng.random((280, 280)) > .3) * .85
    p.paste(s.convert("RGB"), (860, 500), Image.fromarray(np.uint8(a)).rotate(12))
    p = p.rotate(rng.uniform(-2.5, 2.5), expand=True, fillcolor=(30, 28, 26)); im.paste(p, ((W - p.width) // 2, (H - p.height) // 2))
    salvar(im, f"F{k + 1}")

# ── A15: cartão preto com a regra · A16: ficha da próxima fita ────────────────────────────────────
im = Image.new("RGB", (W, H), (6, 6, 8)); d = ImageDraw.Draw(im)
centro(d, 360, "A REGRA DESTA FITA", f(MONO, 40), (150, 150, 160))
centro(d, 480, "SE OUVIR UMA HISTÓRIA SENDO CONTADA SOZINHA,", f(SANSB, 46), BRANCO)
centro(d, 560, "NÃO DESLIGUE.", f(SANSB, 64), BRANCO)
salvar(im, "A15")
im = Image.new("RGB", (W, H), (30, 28, 26)); p = papel(1000, 600, (230, 222, 196)); d = ImageDraw.Draw(p)
for y in range(150, 600, 52): d.line((0, y, 1000, y), fill=(150, 170, 200), width=2)
d.line((0, 110, 1000, 110), fill=(190, 80, 80), width=3)
d.text((50, 40), "ARQUIVOS DO SNA · ÍNDICE", font=f(COURB, 34), fill=(40, 36, 32))
d.text((50, 170), "FITA 02 — ENCOURADOS", font=f(COURB, 50), fill=(30, 28, 40))
d.text((50, 260), "BR-364 · RONDÔNIA · 1986", font=f(COUR, 36), fill=(30, 28, 40))
d.text((50, 330), "DISTRIBUIÇÃO PÚBLICA", font=f(COUR, 36), fill=(30, 28, 40))
carimbo(p, 560, 420, "PRÓXIMA", (150, 40, 40))
p = p.rotate(1.5, expand=True, fillcolor=(30, 28, 26)); im.paste(p, ((W - p.width) // 2, (H - p.height) // 2)); salvar(im, "A16")

# ── quebra-galhos das imagens que ainda não chegaram ──────────────────────────────────────────────
def pendente(nome, txt):
    if (IMG / f"{nome}.png").exists(): return
    im = Image.new("RGB", (W, H), (20, 20, 22)); d = ImageDraw.Draw(im)
    centro(d, 470, f"[{nome} — imagem pendente]", f(MONO, 44), (200, 200, 200)); centro(d, 560, txt, f(SANS, 32), (150, 150, 150))
    salvar(im, nome)
pendente("A14", "fita de rolo na sacola de evidência"); pendente("A18", "jornal de 1977 · cidade alagada à noite")
pendente("A19", "mapa dos anos 50 com círculos e um canto rasgado"); pendente("A17", "a cadeira virada para a porta · mesa de som ligada")
if not (IMG / "A16b.png").exists():  # corredor do nível três: o A06 espelhado e mais escuro serve por enquanto
    a = Image.open(IMG / "A06.png").transpose(Image.FLIP_LEFT_RIGHT); a = Image.fromarray(np.uint8(np.asarray(a).astype(float) * .75)); a.save(IMG / "A16b_tmp.png")
print("ok")
