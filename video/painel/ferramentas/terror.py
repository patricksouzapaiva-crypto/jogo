"""terror.py — linguagens visuais e desenho de som de TERROR (04/12; pedido do usuário: "não só usar imagens, fazer um
tratamento de verdade, um aspecto único e uma sensação brutal e aterrorizante" — Skinwalker e Palhaços).
Tudo local e grátis (numpy + OpenCV + scipy). Imagens em float32 BGR 0..1, 1920×1080.

LINGUAGENS (visual)
  trailcam   câmera de caça infravermelha: monocromático verde/cinza, flash estourado no centro, preto esmagado,
             ruído pesado, cadência travada (fotos em rajada), carimbo de data/temperatura
  termica    câmera térmica: luminância → paleta quente, cruz de mira, leitura de temperatura
  vhs        fita VHS gasta: faixa de tracking, cor vazando, ruído de troca de cabeça embaixo, tremor
  caseiro    vídeo caseiro de festa (anos 70/80): cor quente desbotada, data laranja da câmera, leve desfoque
  mudo       filme mudo: sépia, cintilação, riscos, poeira, quadro tremendo, íris
  subliminar quadros de 1–3 frames de outra imagem por cima (o rosto que aparece e some)
SOM (48 kHz mono float)
  vento, grilos (que PARAM), drone grave, batidas na madeira, clique de câmera de caça, uivo/choro distante,
  estalo (stinger), chiado de fita, caixinha de música desafinando, órgão de parque, projetor, batimento, reverb."""
import math
import numpy as np, cv2
from scipy import signal

W, H, FPS, SR = 1920, 1080, 24, 48000
RNG = np.random.default_rng(1996)
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_R = np.sqrt(((_XX - W / 2) / (W / 2)) ** 2 + ((_YY - H / 2) / (H / 2)) ** 2)
GRAOS = [RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
FONTE_MONO = cv2.FONT_HERSHEY_SIMPLEX


# ------------------------------------------------------------------ base
def carregar(arq, larg=2200):
    im = cv2.imread(str(arq)).astype(np.float32) / 255
    h, w = im.shape[:2]; e = max(larg / w, larg * H / W / h)
    return cv2.resize(im, (int(w * e), int(h * e)), interpolation=cv2.INTER_AREA)


def suave(p): p = min(1.0, max(0.0, p)); return 0.5 - 0.5 * math.cos(math.pi * p)


def camera(im, p, z0=1.0, z1=1.08, c0=(0.5, 0.5), c1=None, treme=0.0, t=0.0):
    """empurrão lento (Ken Burns) + tremor de mão opcional"""
    c1 = c1 or c0; q = suave(p); z = z0 + (z1 - z0) * q
    cx = c0[0] + (c1[0] - c0[0]) * q; cy = c0[1] + (c1[1] - c0[1]) * q
    if treme:
        cx += treme * 0.004 * (math.sin(t * 1.7) + 0.6 * math.sin(t * 4.3 + 1)); cy += treme * 0.004 * math.sin(t * 2.3 + 2)
    h, w = im.shape[:2]; cw = min(w, h * W / H) / z; ch = cw * H / W
    x0 = min(max(0, cx * w - cw / 2), w - cw); y0 = min(max(0, cy * h - ch / 2), h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grao(im, f, forca=0.06):
    g = cv2.resize(GRAOS[f % 8], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return im + g * forca


def vinheta(im, forca=0.6, raio=0.35):
    return im * (1 - forca * np.clip(_R - raio, 0, 1.2) ** 1.4)[..., None]


def lum(im): return cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_BGR2GRAY)


def texto(im, s, x, y, escala=1.0, cor=(1, 1, 1), esp=2, sombra=True):
    """putText do OpenCV 5 só aceita 8 bits: desenha numa máscara e compõe no quadro float (in-place)"""
    for dx, dy, c, e in (((2, 2, (0, 0, 0), esp + 3),) if sombra else ()) + ((0, 0, cor, esp),):
        m = np.zeros(im.shape[:2], np.uint8)
        cv2.putText(m, s, (x + dx, y + dy), FONTE_MONO, escala, 255, e, cv2.LINE_AA)
        a = (m.astype(np.float32) / 255)[..., None]; im[:] = im * (1 - a) + np.float32(c) * a
    return im


# ------------------------------------------------------------------ linguagens
def trailcam(im, f, t, tom="verde", flash=1.0, carimbo=None, temp="38F", cam="CAM 03"):
    """câmera de caça IR. carimbo = 'MM/DD/AAAA HH:MM:SS' (o relógio avança com t)"""
    l = lum(im); l = np.clip((l - 0.06) / 0.94, 0, 1) ** 1.15
    l = l * (1 + 0.55 * flash * np.clip(1 - _R * 1.1, 0, 1) ** 2)          # flash estourado no centro
    l = l * (1 - 0.75 * np.clip(_R - 0.45, 0, 1))                          # queda nas bordas
    l = np.clip(l + cv2.resize(GRAOS[f % 8], (W, H), interpolation=cv2.INTER_NEAREST) * 0.07, 0, 1)
    if tom == "verde": out = np.dstack([l * 0.72, l * 1.0, l * 0.70])
    elif tom == "cinza": out = np.dstack([l, l, l * 0.97])
    else: out = np.dstack([l * 0.78, l * 0.95, l * 1.05])                  # sépia (BGR)
    out = np.ascontiguousarray(out)
    if carimbo:
        cv2.rectangle(out, (0, H - 56), (W, H), (0, 0, 0), -1)
        texto(out, f"{cam}   {temp}   {carimbo}", 26, H - 18, 1.05, (1, 1, 1), 2, False)
        cv2.circle(out, (W - 60, H - 30), 10, (0.1, 0.1, 0.9), -1)
    return out


def termica(im, f, t, alvo=None, leitura="98.6F"):
    l = lum(im); l = cv2.GaussianBlur(l, (0, 0), 3)
    if alvo is not None: l = np.clip(l + alvo, 0, 1)
    q = (np.round(l * 22) / 22 * 255).astype(np.uint8)
    out = cv2.applyColorMap(q, cv2.COLORMAP_INFERNO).astype(np.float32) / 255
    out = grao(out, f, 0.035)
    c = (W // 2, H // 2); col = (1, 1, 1)
    cv2.line(out, (c[0] - 60, c[1]), (c[0] - 15, c[1]), col, 2); cv2.line(out, (c[0] + 15, c[1]), (c[0] + 60, c[1]), col, 2)
    cv2.line(out, (c[0], c[1] - 60), (c[0], c[1] - 15), col, 2); cv2.line(out, (c[0], c[1] + 15), (c[0], c[1] + 60), col, 2)
    texto(out, leitura, c[0] + 70, c[1] - 20, 1.0); texto(out, "FLIR  IR  1996", 30, 50, 0.9); texto(out, "REC", W - 140, 50, 0.9, (0.2, 0.2, 1))
    return out


def vhs(im, f, t, forca=1.0, tracking=None):
    out = im.copy()
    b, g, r = cv2.split(out); d = int(4 * forca)
    out = cv2.merge([np.roll(b, -d, 1), g, np.roll(r, d, 1)])
    out = cv2.GaussianBlur(out, (0, 0), 0.6 + 0.6 * forca)
    out[::2] *= 1 - 0.06 * forca
    y = int((t * 90 + 400) % (H + 300)) - 150 if tracking is None else tracking
    if 0 < y < H - 30:
        faixa = out[y:y + 26].copy(); out[y:y + 26] = np.roll(faixa, int(30 * forca), 1) * 1.15 + 0.05 * forca
    hs = out[H - 22:]; out[H - 22:] = np.roll(hs, int(18 * forca * math.sin(f)), 1) * 0.8 + RNG.random((22, W, 1)).astype(np.float32) * 0.25 * forca
    return grao(out, f, 0.04 * forca)


def caseiro(im, f, t, data="DEC 22 1978", hora=None):
    out = im * np.float32([0.78, 0.95, 1.12]) + np.float32([0.04, 0.02, 0.0])   # quente, desbotado
    out = 0.12 + out * 0.82
    out = vhs(out, f, t, 0.7)
    s = data if hora is None else f"{data}  {hora}"
    texto(out, s, W - 520, H - 70, 1.5, (0.2, 0.6, 1.0), 3)
    texto(out, "PLAY >", 60, 80, 1.3, (0.9, 0.9, 0.9), 3)
    return out


def mudo(im, f, t, forca=1.0):
    l = lum(im); l = np.clip((l - 0.05) * 1.2, 0, 1)
    out = np.dstack([l * 0.72, l * 0.88, l * 1.02])
    out = out * (0.86 + 0.14 * RNG.random())                                    # cintilação
    dx, dy = RNG.normal(0, 2.0 * forca, 2)                                       # quadro tremendo
    out = cv2.warpAffine(out, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    for _ in range(RNG.integers(0, 3)):                                          # riscos
        x = int(RNG.integers(0, W)); cv2.line(out, (x, 0), (x + int(RNG.integers(-20, 20)), H), (0.85, 0.85, 0.85) if RNG.random() < 0.5 else (0.1, 0.1, 0.1), 1)
    for _ in range(RNG.integers(2, 9)):                                          # poeira
        cv2.circle(out, (int(RNG.integers(0, W)), int(RNG.integers(0, H))), int(RNG.integers(1, 5)), (0.05, 0.05, 0.05) if RNG.random() < 0.7 else (0.9, 0.9, 0.9), -1)
    out = vinheta(out, 0.9, 0.3)
    return grao(out, f, 0.07)


def iris(im, p):
    """íris de filme mudo fechando (p 0→1)"""
    r = (1 - p) * 1.3; m = np.clip((r - _R) * 12, 0, 1)[..., None]; return im * m


def flash_branco(im, p): return im + (1 - im) * p


def tremor(im, forca=6):
    dx, dy = RNG.normal(0, forca, 2); return cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)


def olhos_brilhando(im, pts, raio=7, forca=1.0, cor=(0.75, 0.95, 1.0)):
    l = np.zeros((H, W), np.float32)
    for x, y in pts: cv2.circle(l, (int(x), int(y)), raio, 1.0, -1, cv2.LINE_AA)
    l = cv2.GaussianBlur(l, (0, 0), raio * 0.6) + cv2.GaussianBlur(l, (0, 0), raio * 3) * 0.6
    return im + l[..., None] * np.float32(cor) * forca


# ------------------------------------------------------------------ som
def seg(d): return np.zeros(int(d * SR), np.float32)


def ruido_rosa(n, seed=None):
    r = np.random.default_rng(seed); w = r.normal(0, 1, n)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]; a = [1, -2.494956002, 2.017265875, -0.522189400]
    return (signal.lfilter(b, a, w) * 6).astype(np.float32)


def passa(x, lo=None, hi=None, ordem=4):
    if lo and hi: sos = signal.butter(ordem, [lo, hi], "band", fs=SR, output="sos")
    elif lo: sos = signal.butter(ordem, lo, "high", fs=SR, output="sos")
    else: sos = signal.butter(ordem, hi, "low", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def env(n, a=0.01, r=0.3):
    e = np.ones(n, np.float32); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def reverb(x, dur=2.5, mix=0.35, seed=3):
    n = int(dur * SR); ir = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-np.linspace(0, 7, n))
    ir = passa(ir.astype(np.float32), hi=6000); ir /= np.abs(ir).sum() ** 0.5 * 40
    y = signal.fftconvolve(x, ir)[: len(x)].astype(np.float32)
    return x * (1 - mix) + y * mix * 6


def vento(d, forca=1.0, seed=1):
    n = int(d * SR); x = ruido_rosa(n, seed); t = np.arange(n) / SR
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t + seed) * np.sin(2 * np.pi * 0.023 * t)
    a = passa(x, 200, 900) * lfo; b = passa(x, 1200, 2600) * lfo ** 3 * 0.35
    return (a + b) * 0.25 * forca


def grilos(d, para_em=None, densidade=1.0, seed=2):
    """coro de grilos; se para_em, TODOS param de repente (o sinal de que tem algo ali)"""
    n = int(d * SR); out = np.zeros(n, np.float32); r = np.random.default_rng(seed); t = np.arange(int(0.05 * SR)) / SR
    for k in range(int(9 * densidade)):
        fr = r.uniform(4200, 5200); per = r.uniform(0.45, 0.9); x0 = r.uniform(0, per); gan = r.uniform(0.2, 1.0)
        pul = np.sin(2 * np.pi * fr * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * t)) * np.hanning(len(t))
        s = x0
        while s < d:
            for j in range(3):
                i = int((s + j * 0.06) * SR)
                if i + len(t) < n: out[i:i + len(t)] += pul * gan
            s += per * r.uniform(0.9, 1.1)
    out *= 0.05
    if para_em is not None:
        i = int(para_em * SR); out[i:] = 0; out[max(0, i - 200):i] *= np.linspace(1, 0, min(i, 200))
    return out


def drone(d, f0=41.0, forca=1.0, sobe=0.0):
    n = int(d * SR); t = np.arange(n) / SR; fr = f0 * (1 + sobe * t / d)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + 0.7 * np.sin(ph * 1.498 + 0.3) + 0.5 * np.sin(ph * 2.01) + 0.25 * np.sin(ph * 3.03)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    x += passa(ruido_rosa(n, 9), hi=180) * 0.8
    return (x * 0.09 * forca * env(n, 2.0, 1.5)).astype(np.float32)


def batida_madeira(n_batidas=3, intervalo=0.55, forca=1.0):
    out = seg(n_batidas * intervalo + 1.0)
    for k in range(n_batidas):
        i = int(k * intervalo * SR); m = int(0.35 * SR); t = np.arange(m) / SR
        b = (np.sin(2 * np.pi * 95 * t) * 1.0 + np.sin(2 * np.pi * 180 * t) * 0.5) * np.exp(-t * 28)
        b += passa(RNG.normal(0, 1, m).astype(np.float32), 300, 2500) * np.exp(-t * 60) * 0.6
        out[i:i + m] += b * forca * 0.6
    return reverb(out, 1.2, 0.3)


def clique_camera(forca=1.0):
    """disparo de câmera de caça: tique mecânico + chiado do flash carregando"""
    m = int(0.6 * SR); t = np.arange(m) / SR; out = np.zeros(m, np.float32)
    k = passa(RNG.normal(0, 1, 600).astype(np.float32), 1500, 9000) * np.exp(-np.arange(600) / 60)
    out[:600] += k * 0.9; out[2400:3000] += k * 0.5
    wh = np.sin(2 * np.pi * np.cumsum(3000 + 6000 * t) / SR) * np.exp(-t * 4) * 0.04
    return (out + wh) * forca


def uivo(d=3.5, f0=520, humano=0.6, seed=4):
    """uivo que soa errado: começa de bicho e termina quase voz de gente (formantes de vogal)"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed)
    curva = f0 * (1 + 0.35 * np.sin(np.pi * t / d)) * (1 - 0.25 * t / d)
    fr = curva * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = sum(np.sin(ph * k) / k ** 1.3 for k in range(1, 9))
    voz = passa(x.astype(np.float32), 600, 1200) * humano + passa(x.astype(np.float32), 2300, 3100) * humano * 0.5
    x = x * (1 - humano) * 0.6 + voz
    x += passa(r.normal(0, 1, n).astype(np.float32), 1500, 5000) * 0.05
    return reverb((x * env(n, 0.4, 1.2) * 0.12).astype(np.float32), 3.0, 0.55)


def stinger(forca=1.0):
    """estalo de susto: pancada grave + cluster dissonante que corta"""
    d = 2.5; n = int(d * SR); t = np.arange(n) / SR
    bum = np.sin(2 * np.pi * 48 * t * (1 - 0.3 * t)) * np.exp(-t * 3) * 1.2
    cl = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate([311, 329.6, 349, 466, 493.9, 987])) / 6
    cl = cl * np.exp(-t * 1.4) * 0.6
    met = passa(RNG.normal(0, 1, n).astype(np.float32), 2000, 8000) * np.exp(-t * 9) * 0.4
    return reverb(((bum + cl + met) * forca * 0.5).astype(np.float32), 2.5, 0.4)


def subida(d=4.0, forca=1.0):
    """tensão que sobe (cordas raspadas sintéticas) até cortar seco"""
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * (f * (1 + 0.6 * t / d)) * t + i) for i, f in enumerate([220, 233, 247, 262, 277])) / 5
    x = x * (t / d) ** 2 + passa(ruido_rosa(n, 5), 2000, 7000) * (t / d) ** 3 * 0.5
    return (x * 0.25 * forca).astype(np.float32)


def chiado_fita(d, forca=1.0):
    n = int(d * SR); x = passa(RNG.normal(0, 1, n).astype(np.float32), 3000, 12000) * 0.02
    x += np.sin(2 * np.pi * 15734 * np.arange(n) / SR).astype(np.float32) * 0.003      # apito de TV de tubo
    return x * forca


def batimento(d, bpm=58, forca=1.0):
    out = seg(d); per = 60 / bpm; m = int(0.25 * SR); t = np.arange(m) / SR
    b = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 22)
    s = 0.0
    while s < d - 0.6:
        for off, g in ((0, 1.0), (0.28, 0.7)):
            i = int((s + off) * SR); out[i:i + m] += b * g
        s += per
    return out * 0.5 * forca


NOTAS = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def nota(s):
    nome, oit = s[:-1], int(s[-1]); return 440 * 2 ** ((NOTAS[nome] + 12 * (oit - 4) - 9) / 12)


VALSA = ["E5", "D#5", "E5", "B4", "G4", "B4", "E5", "F#5", "G5", "F#5", "E5", "B4", "C5", "B4", "A4", "G4",
         "E5", "D#5", "E5", "B4", "G4", "B4", "A4", "G4", "F#4", "G4", "E4", "-", "E4", "-", "-", "-"]


def caixinha(d, bpm=150, desafina=0.0, desacelera=0.0, para_em=None, melodia=VALSA, forca=1.0):
    """caixinha de música (sinos) tocando a valsa em menor; desafina e desacelera como corda acabando"""
    out = seg(d + 2); s = 0.0; i = 0
    while s < d:
        p = s / d; nt = melodia[i % len(melodia)]; i += 1
        dur = 60 / bpm * (1 + desacelera * p ** 2 * 2.5)
        if para_em is not None and s > para_em: break
        if nt != "-":
            fr = nota(nt) * (1 + desafina * p * RNG.uniform(-0.03, 0.03)) * (1 - desacelera * 0.06 * p ** 2)
            m = int(1.6 * SR); t = np.arange(m) / SR
            tom = (np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * fr * 2.76 * t) * np.exp(-t * 6) + 0.2 * np.sin(2 * np.pi * fr * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * 3.2)
            k = int(s * SR); out[k:k + m] += tom.astype(np.float32) * 0.12
        s += dur
    return reverb(out[: int(d * SR)] * forca, 2.0, 0.35)


def orgao_parque(d, bpm=140, desafina=0.0, forca=1.0, melodia=VALSA):
    """calliope / órgão de parque, com fita esticando (wow) — a alegria que dá errado"""
    out = seg(d + 1); s = 0.0; i = 0; n = int(d * SR)
    while s < d:
        nt = melodia[i % len(melodia)]; i += 1; dur = 60 / bpm
        if nt != "-":
            fr = nota(nt) / 2; m = int(dur * 0.95 * SR); t = np.arange(m) / SR
            x = sum(np.sign(np.sin(2 * np.pi * fr * k * t)) / k ** 1.6 for k in (1, 2, 3)) * (1 + 0.15 * np.sin(2 * np.pi * 6 * t))
            k0 = int(s * SR); out[k0:k0 + m] += (x * env(m, 0.01, 0.05) * 0.05).astype(np.float32)
        s += dur
    out = out[:n]
    if desafina:   # wow & flutter: reamostra com velocidade oscilando
        t = np.arange(n) / SR; vel = 1 + desafina * (0.02 * np.sin(2 * np.pi * 0.4 * t) + 0.006 * np.sin(2 * np.pi * 7 * t))
        pos = np.cumsum(vel); pos = pos / pos[-1] * (n - 1); out = np.interp(pos, np.arange(n), out).astype(np.float32)
    return reverb(passa(out, hi=5000) * forca, 1.5, 0.3)


def projetor(d, forca=1.0):
    out = seg(d); m = int(0.012 * SR); k = passa(RNG.normal(0, 1, m).astype(np.float32), 800, 4000) * np.hanning(m)
    s = 0.0
    while s < d - 0.02:
        i = int(s * SR); out[i:i + m] += k * 0.15; s += 1 / 18
    t = np.arange(len(out)) / SR; out += (np.sin(2 * np.pi * 60 * t) * 0.01).astype(np.float32)
    return out * forca


def misturar(total, faixas):
    """faixas: [(inicio_s, sinal, ganho)] → mono normalizado"""
    out = seg(total)
    for t0, x, g in faixas:
        i = int(t0 * SR); x = x[: max(0, len(out) - i)]; out[i:i + len(x)] += x * g
    pk = np.abs(out).max() or 1; return (out / pk * 0.89).astype(np.float32)


def salvar_wav(arq, x):
    from scipy.io import wavfile
    wavfile.write(str(arq), SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))


# ------------------------------------------------------------------ render
class Render:
    """recebe quadros float BGR e manda pro ffmpeg"""
    def __init__(self, arq, wav=None):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if wav: cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(arq)]
        import subprocess; self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def quadro(self, im): self.p.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())

    def fechar(self): self.p.stdin.close(); self.p.wait()


def cctv(im, f, t, carimbo="CAM 2", fps_cam=8, cor=(0.85, 1.0, 0.9)):
    """câmera de segurança barata: cinza esverdeado, baixa resolução, quadros travados (8 fps), carimbo"""
    l = lum(im); l = cv2.resize(cv2.resize(l, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR)
    out = np.dstack([l * cor[0], l * cor[1], l * cor[2]]) * 1.1
    out = grao(out, int(t * fps_cam), 0.07)                     # o grão também trava na cadência da câmera
    texto(out, carimbo, 40, 60, 1.1, (0.95, 0.95, 0.95), 2)
    texto(out, "REC", W - 140, 60, 1.1, (0.2, 0.2, 1.0), 2)
    return vinheta(out, 0.5)


def respiracao(d, ciclo=3.2, forca=1.0, seed=7):
    """alguém respirando perto do microfone: ruído filtrado com envelope de inspiração/expiração"""
    n = int(d * SR); r = passa(ruido_rosa(n, seed), 300, 2500); t = np.arange(n) / SR
    fase = (t % ciclo) / ciclo
    e = np.where(fase < 0.4, np.sin(np.pi * fase / 0.4) * 0.6, np.where(fase < 0.9, np.sin(np.pi * (fase - 0.4) / 0.5), 0))
    return (r * e * 0.35 * forca).astype(np.float32)


def chuva(d, forca=1.0, seed=8):
    n = int(d * SR); return (passa(ruido_rosa(n, seed), 900, 9000) * 0.25 * forca).astype(np.float32)


# ------------------------------------------------------------------ o susto do flash (Skinwalker v2, 04/12)
def quase(im, borrao=7, nivel=0.13):
    """o escuro em que QUASE dá pra ver: forma borrada, contraste esmagado"""
    return np.clip(cv2.GaussianBlur(im, (0, 0), borrao) * nivel, 0, 1)


def arrasto(im, px=40, ang=0.0):
    """borrão de movimento (ela passou rápido): núcleo de linha na direção ang (graus)"""
    k = np.zeros((px, px), np.float32); k[px // 2, :] = 1
    k = cv2.warpAffine(k, cv2.getRotationMatrix2D((px / 2, px / 2), ang, 1), (px, px)); k /= k.sum()
    return cv2.filter2D(im, -1, k)


def revela(im, k, borrao=4.0, px=50, ang=0.0):
    """os 3 quadros do flash: estouro branco → ela (borrada, arrastada, estourada) → ela mais fraca"""
    if k <= 0: return flash_branco(im * 1.6, 0.75)
    b = arrasto(cv2.GaussianBlur(im, (0, 0), borrao), px, ang)
    luz = 1 + 0.8 * np.clip(1 - _R * 1.2, 0, 1)[..., None] ** 2
    return np.clip(b * luz * (1.35 if k == 1 else 0.7), 0, 1)


def pos_imagem(im, dt, dur=0.5, forca=0.10):
    """o que fica no olho depois do flash: sombra borrada e fraca que some"""
    if dt > dur: return np.zeros_like(im)
    l = cv2.GaussianBlur(lum(im), (0, 0), 22) * forca * (1 - dt / dur) ** 2
    return np.dstack([l * 0.8, l, l * 0.85])


def carga_flash(d=0.7, forca=1.0):
    """o apito agudo do flash carregando antes do disparo"""
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(2500 + 5500 * (t / d) ** 1.5) / SR) * (t / d) * 0.035 * forca).astype(np.float32)


def passos_rapidos(n=7, passo=0.085, forca=1.0, some=True):
    """algo correndo de quatro, rápido demais, indo embora"""
    out = seg(n * passo + 1.0)
    for i in range(n):
        m = int(0.12 * SR); t = np.arange(m) / SR; g = (1 - i / n) if some else 1
        b = passa(RNG.normal(0, 1, m).astype(np.float32), 80, 900) * np.exp(-t * 45) + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 35) * 0.6
        k = int(i * passo * (1 + RNG.uniform(-0.15, 0.15)) * SR); out[k:k + m] += b * g * 0.5 * forca
    return reverb(out, 1.0, 0.25)


# ------------------------------------------------------------------ o estranho dos palhaços (v2, 04/12)
def so_vermelho(im, forca=1.0, doente=0.6):
    """tudo dessatura e adoece (verde-amarelado); só o vermelho fica vivo: nariz, boca, balão, roupa"""
    hsv = cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_BGR2HSV)
    hue = hsv[..., 0]; d = np.minimum(np.abs(hue - 0), np.abs(hue - 360)); verm = np.clip(1 - (d - 12) / 18, 0, 1) * np.clip(hsv[..., 1] * 2.5 - 0.3, 0, 1)
    l = lum(im)[..., None]; cinza = l * np.float32([0.80, 0.95, 0.92]) * (1 - doente * 0.1) + np.float32([0.0, 0.02, 0.02]) * doente
    viva = im * np.float32([0.85, 0.85, 1.15])
    m = verm[..., None] * forca + (1 - forca) * 0.0
    return cinza * (1 - m) + viva * m if forca else im


def sorriso(im, c, r, k):
    """o sorriso que cresce: estica a boca para os lados e puxa os cantos pra cima (c, r em fração da imagem)"""
    h, w = im.shape[:2]; cx, cy = c[0] * w, c[1] * h; rx, ry = r[0] * w, r[1] * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (xx - cx) / rx, (yy - cy) / ry; q = np.clip(1 - (dx ** 2 + dy ** 2), 0, 1) ** 1.5
    mx = cx + (xx - cx) / (1 + k * q)                                    # amostra mais perto do centro = boca mais larga
    my = yy + k * 0.55 * ry * np.clip(np.abs(dx), 0, 1.2) ** 2 * q * 1.6 # cantos sobem
    return cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def inclina(im, c, raio, ang):
    """a cabeça que inclina devagar demais (rotação local com borda suave)"""
    h, w = im.shape[:2]; cx, cy = c[0] * w, c[1] * h
    rot = cv2.warpAffine(im, cv2.getRotationMatrix2D((cx, cy), ang, 1.0), (w, h), borderMode=cv2.BORDER_REFLECT)
    m = np.zeros((h, w), np.float32); cv2.circle(m, (int(cx), int(cy)), int(raio * w), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), raio * w * 0.35)[..., None]; return im * (1 - m) + rot * m


def colar(im, peca, c, alt, alpha, borrao=3.0, tom=(0.8, 0.85, 0.9), modo="claro"):
    """um rosto/figura escondido no escuro do cenário: colado fraco, borrado, sem cor (c, alt em fração da imagem)"""
    h, w = im.shape[:2]; ph = int(alt * h); pw = int(peca.shape[1] * ph / peca.shape[0])
    p = cv2.GaussianBlur(cv2.resize(peca, (pw, ph), interpolation=cv2.INTER_AREA), (0, 0), borrao)
    p = lum(p)[..., None] * np.float32(tom)
    x0, y0 = int(c[0] * w - pw / 2), int(c[1] * h - ph / 2); x1, y1 = max(0, x0), max(0, y0)
    x2, y2 = min(w, x0 + pw), min(h, y0 + ph)
    mm = np.zeros((ph, pw), np.float32); cv2.ellipse(mm, (pw // 2, ph // 2), (int(pw * 0.36), int(ph * 0.38)), 0, 0, 360, 1.0, -1)
    mm = cv2.GaussianBlur(mm, (0, 0), min(pw, ph) * 0.12)[..., None]
    out = im.copy(); reg = out[y1:y2, x1:x2]; pp = p[y1 - y0:y2 - y0, x1 - x0:x2 - x0]; mk = mm[y1 - y0:y2 - y0, x1 - x0:x2 - x0] * alpha
    mix = np.maximum(reg, pp) if modo == "claro" else (np.minimum(reg, pp * 0.55) if modo == "escuro" else pp)
    out[y1:y2, x1:x2] = reg * (1 - mk) + mix * mk; return out


def gagueja(tl, falhas):
    """a imagem engasga: em cada (t, volta, vezes) o tempo volta 'volta' segundos 'vezes' vezes (o som segue)"""
    for t0, volta, vezes in falhas:
        if t0 <= tl < t0 + volta * vezes: return t0 - volta + (tl - t0) % volta
        if tl >= t0 + volta * vezes: continue
    return tl


def riscar(x, t, trecho=0.18, vezes=3):
    """disco/fita riscado: repete um trecho de 'trecho' s 'vezes' vezes a partir de t (empurra o resto)"""
    i = int(t * SR); n = int(trecho * SR); pedaco = x[i:i + n].copy(); rep = np.concatenate([pedaco] * vezes)
    return np.concatenate([x[:i], rep, x[i + n:]])[: len(x)].astype(np.float32)


def buzina(d=1.4, forca=1.0):
    """buzina de palhaço (fon-fon) lenta e grave demais, como fita esticada"""
    n = int(d * SR); t = np.arange(n) / SR; f = 260 * (1 - 0.35 * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2) * 0.3
    x = passa(x.astype(np.float32), 150, 2200) * env(n, 0.05, 0.4) * (1 + 0.3 * np.sin(2 * np.pi * 5 * t))
    return reverb((x * 0.18 * forca).astype(np.float32), 2.0, 0.4)


def revela_longo(im, tq, dur=0.42, borrao=3.0, ang=0.0, anda=(0.0, 0.0)):
    """flash v3 (usuário: 3 quadros era rápido demais): 1 quadro de estouro, depois ELA visível ~dur s enquanto a luz
    do flash cai; ela se mexe durante (anda = deslocamento total em px) e o borrão de movimento cresce: dá tempo de
    assustar, não dá tempo de entender."""
    if tq < 1 / FPS: return flash_branco(im * 1.6, 0.8)
    p = min(1.0, tq / dur)
    M = np.float32([[1, 0, anda[0] * p], [0, 1, anda[1] * p]])
    b = cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), borrao), M, (W, H), borderMode=cv2.BORDER_REFLECT)
    b = arrasto(b, int(8 + 70 * p ** 1.5), ang)
    luz = (1 + 0.9 * np.clip(1 - _R * 1.2, 0, 1)[..., None] ** 2) * (1.5 * (1 - p) ** 1.3 + 0.12)
    return np.clip(b * luz, 0, 1)
