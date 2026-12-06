"""Gancho animado ~32 s do SNA-E/03 (O Inquilino). Uso: python3 gancho.py <saida.mp4>"""
import os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["INQ_ARGS"] = "|".join([HERE + "/loc", HERE + "/loc2", HERE, HERE + "/out", HERE + "/.."])
sys.path.insert(0, HERE); import misto_lib as M; import misto_ia  # peças da IA substituem M.noite
SAIDA = sys.argv[1]; FPS = 30; T = 32.5; N = int(T * FPS)
rng = np.random.default_rng(1)
SYS = "/usr/share/fonts/truetype/"
SANSB = SYS + "liberation/LiberationSans-Bold.ttf"; SANS = SYS + "liberation/LiberationSans-Regular.ttf"; MONO = SYS + "dejavu/DejaVuSansMono-Bold.ttf"
F = M.fnt
CL = (236, 232, 214)

# ---------- material ----------
def lampejo(p):
    im = Image.open(HERE + f"/ia/{p}.png").convert("L"); w, h = im.size; s = 540 / h if h > w else 720 / w
    im = im.resize((int(w * s), int(h * s)), Image.LANCZOS); c = Image.new("L", (720, 540)); c.paste(im, ((720 - im.size[0]) // 2, (540 - im.size[1]) // 2))
    return M.A(c)[..., None].repeat(3, 2)
LAMP = {"P07": lampejo("P07"), "P04": lampejo("P04")}
print("preparando noites..."); N1 = M.noite(1, grao=False).convert("RGB"); N3 = M.noite(3, grao=False).convert("RGB")
N2 = {}
def n2(k):
    k = round(k, 2)
    if k not in N2: N2[k] = M.noite(2, k=k, grao=False).convert("RGB")
    return N2[k]
FOLHA = {}; FICHA = {}
CONTATO = [M.noite(1), M.noite(1).crop((14, 10, 787, 1024)).rotate(.8), M.noite(2), M.noite(2), M.noite(3), None]

def quarto(img, zoom=1.0, cx=.5, cy=.42):
    """foto do quarto vista pela câmera noturna, 4:3 720x540"""
    img = img.crop((44, 28, 742, 992)); w, h = img.size; cw = w / zoom; ch = cw * 540 / 720
    x0 = (w - cw) * cx; y0 = max(0, min(h - ch, h * cy - ch / 2))
    c = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((720, 540), Image.LANCZOS)
    a = M.A(c) * np.array([.74, .96, 1.0]) * .92 + .02
    return a

def osd(v, linhas):
    d = ImageDraw.Draw(v)
    for (x, y, t, s) in linhas: d.text((x, y), t, font=F(MONO, s), fill=CL)
    return v

def neve(forte=1.0):
    a = rng.random((540, 720)) * forte; a = np.repeat(a[:, :, None], 3, 2)
    return M.I(a * .8)

def selo(img, cx, cy, r, cor):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=cor, width=3); d.ellipse((cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12), outline=cor, width=1)
    txt = "SERVIÇO NACIONAL DE ABRIGOS · 1971 · "; fn = F(SANSB, 9)
    for i, ch in enumerate(txt):
        a = -math.pi / 2 + 2 * math.pi * i / len(txt); x = cx + (r - 7) * math.cos(a); y = cy + (r - 7) * math.sin(a)
        g = Image.new("L", (14, 14)); ImageDraw.Draw(g).text((3, 1), ch, font=fn, fill=255); g = g.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        img.paste(Image.new("RGB", (14, 14), cor), (int(x - 7), int(y - 7)), g)
    e = r * .35; d.ellipse((cx - e, cy - e / 2, cx + e, cy + e / 2), outline=cor, width=2); d.ellipse((cx - e / 3.7, cy - e / 3.7, cx + e / 3.7, cy + e / 3.7), fill=(200, 30, 30))

def boletim(t):
    g = np.zeros((540, 720, 3), np.float32); yy = np.linspace(0, 1, 540)[:, None]
    g[:] = (np.array([18, 32, 92]) / 255) * (1 - .75 * yy)[..., None]; im = M.I(g); d = ImageDraw.Draw(im)
    selo(im, 92, 92, 58, (214, 206, 170))
    d.text((172, 54), "ORIENTAÇÃO SNA-E/03", font=F(SANSB, 30), fill=CL)
    d.text((172, 96), "CONTAGEM DE MORADORES", font=F(MONO, 18), fill=(170, 176, 200))
    L = [(1.4, "1. Conte os moradores uma única vez"), (1.4, "    por noite."), (3.3, "2. Se a contagem der um a mais,"), (3.3, "    não recomece.")]
    for i, (t0, s) in enumerate(L):
        if t >= t0: d.text((60, 196 + i * 42), s, font=F(SANS, 27), fill=CL)
    if t >= 5.2: d.text((180, 440), "O SERVIÇO AGRADECE A SUA COLABORAÇÃO", font=F(SANSB, 16), fill=(214, 206, 170))
    return im

def faixa(base_a, rev_a, yc, alt=150):
    out = base_a.copy(); y0 = int(yc - alt / 2); y1 = int(yc + alt / 2)
    ys = range(max(0, y0), min(540, y1))
    for y in ys:
        sh = int(4 * math.sin(y * .05) + rng.normal(0, 1.4)); out[y] = np.roll(rev_a[y], sh, axis=0) * 1.05 + .03
    for y in (y0, y1):
        if 2 <= y < 538: out[y - 2:y + 3] = np.clip(out[y - 2:y + 3] + .45, 0, 1)
    if len(ys): out[ys.start:ys.stop] += rng.normal(0, .05, (len(ys), 720, 1))
    return out

def tela(v):
    up = v.convert("RGB").resize((1440, 1080), Image.BILINEAR); c = Image.new("RGB", (1920, 1080)); c.paste(up, (240, 0)); return c
def tela_doc(im):  # documentos já são 1440x1080
    c = Image.new("RGB", (1920, 1080)); c.paste(im.convert("RGB"), (240, 0)); return c

def quadro(t):
    if t < 1.0:
        v = M.vhs(neve(1.0 - t * .5), rec=True); return tela(osd(v, [(34, 486, "PLAY ▶", 20)]))
    if t < 7.5:
        tt = t - 1.0; v = M.vhs(boletim(tt), rec=True, forte=1.0)
        if tt < .4:  # entrada com rolagem vertical
            a = M.A(v); a = np.roll(a, int((.4 - tt) * 1200), axis=0); v = M.I(a)
        return tela(v)
    if 10.5 <= t < 10.8 or 13.8 <= t < 14.1:
        fr = int(round((t - (10.5 if t < 10.8 else 13.8)) * FPS)); a = M.A(neve(.9))
        if fr in (4, 5): a = a * .6 + LAMP["P07" if t < 10.8 else "P04"] * .55   # dois quadros, quase não se vê
        return tela(M.vhs(M.I(a), rec=True))
    if t < 10.5:
        tt = t - 7.5; a = quarto(N1, 1.0 + tt * .012)
        return tela(osd(M.vhs(M.I(a), rec=True), [(34, 24, "1ª NOITE", 20), (520, 486, "03:12:07", 20), (34, 486, "PLAY ▶", 20)]))
    if t < 13.8:
        tt = t - 10.8; a = quarto(n2(1.30 + .15 * tt / 3.0), 1.0 + tt * .012)
        return tela(osd(M.vhs(M.I(a), rec=True), [(34, 24, "2ª NOITE", 20), (520, 486, "03:12:07", 20), (34, 486, "PLAY ▶", 20)]))
    if t < 19.5:
        tt = t - 14.1; z = 1.05; u = min(1, tt / 5.0); u = u * u * (3 - 2 * u)
        cy = .80 - (.80 - .15) * u          # a câmera sobe devagar: mãos na cama, mangas, camisa, o canto do teto
        a = quarto(N1, z, cy=cy); b = quarto(N3, z, cy=cy)
        yc = 280 + 70 * math.sin(tt * 1.4) + (40 if tt < .6 else 0) - (200 * (1 - tt / .6) if tt < .6 else 0)
        a = faixa(a, b, yc, 200)
        return tela(osd(M.vhs(M.I(a), rec=True), [(34, 24, "3ª NOITE", 20), (520, 486, "03:12:08", 20), (34, 486, "PLAY ▶", 20)]))
    if t < 22.0:
        tt = t - 19.5; z = 1.07 + tt * .55   # pausa no fotograma, zoom no canto
        cw = 698 / z; ex, ey = M.PUPILA[0] - 44, M.PUPILA[1] - 28; cxp = min(1, max(0, (ex - cw / 2) / (698 - cw)))
        ch = cw * 540 / 720; cyp = max(ch / 2, ey) / 964
        a = quarto(N1, z, cx=cxp, cy=cyp); b = quarto(N3, z, cx=cxp, cy=cyp)
        a = faixa(a, b, 230, 420)
        a = a + rng.normal(0, .03, (540, 1, 1))
        v = M.vhs(M.I(a), rec=True)
        d = ImageDraw.Draw(v); d.text((34, 486), "▮▮ PAUSE", font=F(MONO, 20), fill=CL); d.text((520, 486), "03:12:08", font=F(MONO, 20), fill=CL)
        return tela(v)
    if t < 25.0:
        tt = t - 22.0; p = min(1.0, max(0.0, (tt - .4) / 1.2)); key = round(p, 2) if p < 1 else (1.0 if tt < 1.8 else 1.01)
        if key not in FOLHA: FOLHA[key] = M.folha_contato(CONTATO, prog=min(key, 1.0) if key < 1.01 else 1.0)
        return tela_doc(M.vhs(FOLHA[key], 1440, 1080, .4))
    if t < 28.5:
        tt = t - 25.0; nl = min(11, int(tt / .26)); mais = tt > 3.0; key = (nl, mais)
        if key not in FICHA: FICHA[key] = M.ampliacao(M.noite(3), nl=nl, mais=mais)
        return tela_doc(M.vhs(FICHA[key], 1440, 1080, .45))
    tt = t - 28.5
    im = Image.new("RGB", (720, 540), (4, 4, 6)); d = ImageDraw.Draw(im)
    def centro(y, s, fn, cor):
        w = d.textlength(s, font=fn); d.text(((720 - w) / 2, y), s, font=fn, fill=cor)
    if tt > .3: centro(200, "Se a contagem der um a mais,", F(SANS, 30), CL)
    if tt > 1.4: centro(246, "não recomece.", F(SANS, 30), CL)
    if tt > 2.6: centro(330, "SNA-E/03  ·  O INQUILINO", F(MONO, 16), (190, 60, 60))
    if tt > 3.7: return tela(M.vhs(neve(.6), rec=True))
    return tela(M.vhs(im, rec=True, forte=.7))

if os.environ.get("TESTE"):
    ts = [9.0, 12.5, 14.8, 15.8, 16.8, 17.8, 18.8, 19.4, 20.5, 21.9]
    ims = [quadro(t).resize((640, 360)) for t in ts]; c = Image.new("RGB", (1280, 1800))
    for i, im in enumerate(ims): c.paste(im, ((i % 2) * 640, (i // 2) * 360))
    c.save(HERE + "/teste_gancho.jpg"); sys.exit()
# ---------- som (sem sustos: tudo entra com ataque suave) ----------
SR = 48000; n = int(T * SR); tt = np.arange(n) / SR
def env(t0, t1, a=.05, r=.3):
    e = np.zeros(n); i0, i1 = int(t0 * SR), min(n, int(t1 * SR)); L = i1 - i0
    if L <= 0: return e
    x = np.arange(L) / SR; e[i0:i1] = np.minimum(1, x / max(a, 1e-3)) * np.minimum(1, (t1 - t0 - x) / max(r, 1e-3)); return np.clip(e, 0, 1)
def lp(x, a): 
    y = np.empty_like(x); acc = 0.0
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x)
from scipy.signal import butter, sosfilt
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lo(x, f): return sosfilt(butter(4, f, "lowpass", fs=SR, output="sos"), x)
db = lambda d: 10 ** (d / 20)
w = rng.normal(0, 1, n)
mix = np.zeros(n)
mix += bp(w, 2500, 9000) * db(-40)                                       # chiado da fita, sempre
mix += (np.sin(2 * np.pi * 60 * tt) + .4 * np.sin(2 * np.pi * 180 * tt)) * db(-36) * (1 - env(28.5, 32.5, 1, .1) * .5)  # zumbido da TV
mix += lo(w, 300) * db(-30) * env(7.5, 22.0, 1.0, .8)                    # ar do quarto
for t0, t1 in ((0, .5), (32.1, 32.5)):                                    # mecanismo do toca-fitas
    mix += bp(w, 60, 900) * db(-22) * env(t0, t1, .01, .35)
mix += np.sin(2 * np.pi * (110 * tt)) * db(-34) * env(1.0, 7.5, .8, .5) + np.sin(2 * np.pi * 164.8 * tt) * db(-38) * env(1.0, 7.5, .8, .5)  # órgão do boletim
dr = (np.sin(2 * np.pi * 55 * tt) + .8 * np.sin(2 * np.pi * 55.6 * tt) + .3 * np.sin(2 * np.pi * 82.4 * tt))
sw = np.clip((tt - 7.5) / 12, 0, 1); mix += dr * db(-40) * (1 + sw * 4) * env(7.5, 22.3, 1.5, .6)   # drone crescendo
for t0 in (10.5, 13.8):                                                   # trocas de noite (chiado curto)
    mix += bp(w, 800, 6000) * db(-26) * env(t0, t0 + .3, .015, .12)
wh = np.sin(2 * np.pi * (2900 + 60 * np.sin(2 * np.pi * 3 * tt)) * tt)    # faixa de tracking
mix += wh * db(-44) * env(14.1, 19.5, .4, .3) + bp(w, 3000, 8000) * (rng.random(n) > .9995) * db(-20) * env(14.1, 19.5, .2, .2)
pulse = np.zeros(n)                                                       # pausa: dois pulsos graves, ataque lento
for t0 in (19.9, 20.9):
    pulse += np.sin(2 * np.pi * 42 * tt) * env(t0, t0 + .7, .08, .5)
mix += pulse * db(-20) + dr * db(-34) * env(19.5, 22.0, .2, .4)
mix += bp(w, 1500, 5000) * (0.5 + .5 * np.sin(2 * np.pi * 14 * tt)) * db(-34) * env(22.4, 23.6, .05, .1)   # lápis riscando
for k in range(11):                                                      # datilografia da ficha
    t0 = 25.0 + k * .26 + .02
    if k in (3, 7): continue
    for j in range(4): mix += bp(w, 1200, 5000) * db(-28) * env(t0 + j * .05, t0 + j * .05 + .025, .002, .015)
mix += bp(w, 1800, 4000) * db(-32) * env(28.0, 28.4, .03, .1)              # caneta do "+1"
mix += np.sin(2 * np.pi * 55 * tt) * db(-36) * env(28.5, 32.2, .5, 1.2)     # fim: um tom só, baixo
mix *= db(-3) / np.max(np.abs(mix))
st = np.stack([mix, np.roll(mix, 24)], 1)
with wave.open(SAIDA + ".wav", "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((st * 32767).astype(np.int16).tobytes())

# ---------- vídeo ----------
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                      "-i", SAIDA + ".wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                      "-shortest", "-movflags", "+faststart", SAIDA], stdin=subprocess.PIPE)
for i in range(N):
    p.stdin.write(quadro(i / FPS).tobytes())
    if i % 90 == 0: print(f"{i}/{N}", flush=True)
p.stdin.close(); p.wait(); os.remove(SAIDA + ".wav"); print("ok", SAIDA)
