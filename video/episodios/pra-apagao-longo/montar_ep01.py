"""ARQUIVOS DA CUSTÓDIA #1 · "4 MINUTOS E 12 SEGUNDOS" (roteiro aprovado 04/12) — montagem 1920×1080.
Sem narrador: vozes de gravação (vozes_ep01.py → /tmp/claude-0/pra-longo/ep01/vozes/fala_*.wav), cartelas digitadas,
documentos (reais tarjados + os nossos), filmes em domínio público (Prelinger), o GIMBAL (Marinha) e as imagens P01–P34.
Nunca silêncio: o chiado da fita e o grave ficam por baixo de tudo.

Uso:
  python3 montar_ep01.py --audio                 → ep01/audio.wav (+ ep01/tempo.txt com a duração)
  python3 montar_ep01.py --quadros 12 300 ...    → ep01/q_<t>.jpg (conferência)
  python3 montar_ep01.py --render K N            → ep01/v_K.mp4 (o pedaço K de N, só vídeo; rodar os N em paralelo)
Mídia fora do git (/tmp/claude-0/pra-longo/)."""
import subprocess, sys, textwrap
from pathlib import Path
import cv2, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont

P = Path("/tmp/claude-0/pra-longo"); E = P / "ep01"; VZ = E / "vozes"; IM = P / "imgs/16x9_LONGO"
FIL = P / "reais/filmes"; FIL2 = P / "reais/filmes2"; DOC = E / "docs"; SONS = P / "reais/sons"
W, H, FPS, SR = 1920, 1080, 30, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
MAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)       # máquina de escrever
SERIF = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", t)
BR, VERM, VERDE, CINZA = (238, 236, 228), (226, 32, 32), (120, 255, 170), (165, 165, 160)

# ================================================================== falas (texto certo do roteiro, para a legenda)
sys.argv_ = sys.argv; sys.argv = ["x"]
_ns = {}; exec(open(Path(__file__).parent / "vozes_ep01.py").read().split("def chamar")[0], _ns); sys.argv = sys.argv_
FALAS = {k: v[2] for k, v in _ns["PAPEIS"].items()}
FALAS["mae"][1] = "Como assim? Só eu... só eu. Manda alguém, pelo amor de Deus."          # tomadas refeitas (04/12)
FALAS["enfermeira"][9] = "O senhor do doze morreu à meia-noite e quatro minutos."


def ler(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def filtro(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v): return 10 ** (v / 20)
def norm(v): return v / (np.abs(v).max() + 1e-9)


# tratamentos de voz: só filtro e saturação (NUNCA mexer no tom)
def t_radio(v): v = filtro(v, 220, 4800); return norm(np.tanh(norm(v) * 1.6) / np.tanh(1.6))
def t_fita(v):
    v = filtro(v, 130, 6800); v = norm(np.tanh(norm(v) * 1.2))
    ir = np.random.default_rng(1).standard_normal(int(0.22 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.22 * SR)) / (0.05 * SR))
    sala = fftconvolve(v, ir)[:len(v)].astype(np.float32); return norm(v + 0.10 * norm(sala))
def t_celular(v): v = filtro(v, 260, 4200); return norm(np.tanh(norm(v) * 1.8))
def t_fone(v): v = filtro(v, 320, 3300); return norm(np.tanh(norm(v) * 2.2))
def t_conta(v): return norm(filtro(v, 60, 3800))


VOZES = {}
def fala(papel, n):
    k = (papel, n)
    if k not in VOZES:
        v = ler(VZ / f"fala_{papel}_{n:02d}.wav")
        a = np.abs(v) > 0.02 * np.abs(v).max(); i0 = max(0, np.argmax(a) - int(0.03 * SR)); i1 = len(v) - np.argmax(a[::-1]) + int(0.12 * SR)
        VOZES[k] = v[i0:i1]
    return VOZES[k]


# ================================================================== a linha do tempo
VIS, OV, AUD, LEG = [], [], [], []        # (t0,t1,fn) visuais / sobreposições / eventos de áudio / legendas
T = 0.0


def vis(t0, t1, fn): VIS.append((t0, t1, fn))
def ov(t0, t1, fn): OV.append((t0, t1, fn))
def aud(t, fn, *a, **k): AUD.append((t, fn, a, k))


def voz(t, papel, n, trat, g=-3, leg=True, quem=None, oscil=False):
    """põe a fala em t; devolve o fim. A legenda é o texto do roteiro, quebrada em pedaços pelo tempo."""
    v = trat(fala(papel, n)); d = len(v) / SR
    aud(t, "voz", v, g, oscil)
    if leg:
        txt = FALAS[papel][n - 1]; partes = [p for p in textwrap.wrap(txt, 62)]
        # junta em blocos de até 2 linhas, tempo proporcional ao tamanho
        blocos = [" ".join(partes[i:i + 2]) for i in range(0, len(partes), 2)]
        tot = sum(len(b) for b in blocos); u = t
        for b in blocos:
            du = d * len(b) / tot; LEG.append((u, u + du + 0.25, b, quem)); u += du
    return t + d


# ------------------------------------------------------------------ imagens
_cache = {}
def foto(nome, brilho=1.0, gama=1.0):
    k = (nome, brilho, gama)
    if k not in _cache:
        im = cv2.cvtColor(cv2.imread(str(IM / nome) if not str(nome).startswith("/") else nome), cv2.COLOR_BGR2RGB).astype(np.float32)
        if im.shape[1] != W: im = cv2.resize(im, (W, int(im.shape[0] * W / im.shape[1])), interpolation=cv2.INTER_AREA)
        _cache[k] = np.clip((im / 255) ** gama * brilho, 0, 1) * 255
    return _cache[k]


def enq(img, cx, cy, z):
    """preenche 1920×1080 com a imagem centrada em (cx,cy) (frações) e zoom z"""
    h, w = img.shape[:2]; s = max(W / w, H / h) * z
    x = cx * w; y = cy * h
    x = np.clip(x, W / 2 / s, w - W / 2 / s); y = np.clip(y, H / 2 / s, h - H / 2 / s)
    M = np.float32([[s, 0, W / 2 - x * s], [0, s, H / 2 - y * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(6, 6, 6))


def img_seg(t0, t1, nome, z=(1.0, 1.08), c0=(0.5, 0.5), c1=None, brilho=1.0, gama=1.0, pb=False):
    c1 = c1 or c0
    def fn(t, u):
        im = foto(nome, brilho, gama); e = u * u * (3 - 2 * u)
        r = enq(im, c0[0] + (c1[0] - c0[0]) * e, c0[1] + (c1[1] - c0[1]) * e, z[0] + (z[1] - z[0]) * e)
        if pb: r = np.repeat(r.mean(2, keepdims=True), 3, 2)
        return r
    vis(t0, t1, fn)


def preto(t0, t1): vis(t0, t1, lambda t, u: np.full((H, W, 3), 5, np.float32))


# ------------------------------------------------------------------ filmes (Prelinger), 12 q/s, 4:3 com tarja preta dos lados
_film = {}
def filme_seg(t0, t1, arq, ss, vel=1.0, z=1.0, cy=0.5):
    d = (t1 - t0) * vel + 0.5; k = (arq, ss, d)
    def carregar():
        if k not in _film:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ss}", "-t", f"{d}", "-i", str(arq), "-vf", "fps=12,scale=400:300,format=gray",
                                  "-f", "rawvideo", "-"], capture_output=True).stdout
            _film[k] = np.frombuffer(raw, np.uint8).reshape(-1, 300, 400)
        return _film[k]
    def fn(t, u):
        fr = carregar(); i = min(len(fr) - 1, int((t - t0) * vel * 12)); g = fr[i].astype(np.float32)
        fl = 1 + 0.06 * np.sin(t * 37) * np.sin(t * 11.3)                         # a luz do projetor tremendo
        g = cv2.resize(g, (int(1440 * z), int(1080 * z)), interpolation=cv2.INTER_CUBIC) * fl
        hh, ww = g.shape; y0 = int((hh - 1080) * cy); x0 = (ww - 1440) // 2
        g = g[y0:y0 + 1080, x0:x0 + 1440]
        out = np.full((H, W, 3), 4, np.float32); dx = int(2 * np.sin(t * 5.1))
        out[:, 240 + dx:1680 + dx] = np.clip(g, 0, 255)[..., None] * np.array([1.0, 0.97, 0.90])
        rr = np.random.default_rng(int(t * 30))
        for _ in range(rr.integers(0, 4)):                                         # poeira
            cv2.circle(out, (int(rr.integers(260, 1660)), int(rr.integers(0, H))), int(rr.integers(1, 4)), (230, 230, 225), -1)
        return out
    vis(t0, t1, fn); return carregar


# ------------------------------------------------------------------ o GIMBAL
_gimb = {}
def gimbal_seg(t0, t1, ss=4.0):
    def fn(t, u):
        if "f" not in _gimb:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t1 - t0 + 1), "-i", str(P / "marinha/M1_gimbal.mp4"),
                                  "-vf", "fps=15,scale=640:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            _gimb["f"] = np.frombuffer(raw, np.uint8).reshape(-1, 480, 640, 3)
        fr = _gimb["f"]; g = fr[min(len(fr) - 1, int((t - t0) * 15))].astype(np.float32)
        g = cv2.resize(g, (1440, 1080), interpolation=cv2.INTER_CUBIC)
        out = np.full((H, W, 3), 4, np.float32); out[:, 240:1680] = g; return out
    vis(t0, t1, fn)


# ------------------------------------------------------------------ papel (documentos)
def papel(w, h, cor=(232, 226, 208), seed=0):
    r = np.random.default_rng(seed); base = np.ones((h, w, 3), np.float32) * np.array(cor, np.float32)
    base += cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 30)[..., None] * 60
    base += r.standard_normal((h, w, 1)).astype(np.float32) * 5
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def mesa(doc, ang=-1.5, escala=1.0):
    """o documento sobre a mesa escura, um pouco torto (np RGB do tamanho da tela grande)"""
    d = doc.rotate(ang, expand=True, fillcolor=(0, 0, 0), resample=Image.BICUBIC)
    a = np.asarray(d).astype(np.float32); m = (a.sum(2) > 0)[..., None].astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] if m.ndim == 3 else m
    fundo = np.full_like(a, 14); fundo[..., 0] += 4
    return (a * m + fundo * (1 - m))


def doc_seg(t0, t1, arr, c0=(0.5, 0.3), c1=(0.5, 0.6), z=(1.0, 1.1)):
    def fn(t, u):
        e = u * u * (3 - 2 * u); h, w = arr.shape[:2]
        s = W / w * (z[0] + (z[1] - z[0]) * e) * 1.05
        cx = (c0[0] + (c1[0] - c0[0]) * e) * w; cy = (c0[1] + (c1[1] - c0[1]) * e) * h
        cx = np.clip(cx, W / 2 / s, w - W / 2 / s) if w * s > W else w / 2
        cy = np.clip(cy, H / 2 / s, h - H / 2 / s) if h * s > H else h / 2
        M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
        return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_AREA, borderValue=(12, 12, 14))
    vis(t0, t1, fn)


def tarja(d, box): d.rectangle(box, fill=(14, 14, 14))


def doc_real(nome, tarjas=(), circulos=(), crop=None):
    im = Image.open(nome).convert("RGB")
    d = ImageDraw.Draw(im)                                   # tarjas e círculos em coordenadas da página inteira, ANTES do recorte
    for b in tarjas: tarja(d, b)
    for b in circulos: d.ellipse(b, outline=(205, 30, 30), width=max(6, im.width // 300))
    if crop: im = im.crop(crop)
    a = np.asarray(im).astype(np.float32) * np.array([1.0, 0.97, 0.88]) * 0.92 + np.array([10, 8, 2])   # papel velho
    return np.clip(a, 0, 255)


# ------------------------------------------------------------------ texto
def centro(d, txt, f, y, cor, sombra=True, x=None):
    w = d.textlength(txt, font=f); x = (W - w) / 2 if x is None else x
    if sombra: d.text((x, y), txt, font=f, fill=(0, 0, 0, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    d.text((x, y), txt, font=f, fill=tuple(cor) + (255,))


VEL = 30.0
_rc = np.random.default_rng(99)
TECLAS_ERRO = "asdfghjklqwertyuiopzxcvbnm"
def card(t0, t1, linhas, tam=60, y=None, ult=VERM, cor=BR, vel=VEL, peso="ExtraBold", fundo=True, erro=None):
    """cartela digitada à mão por quem montou a fita: ritmo irregular; às vezes erra e apaga (erro=None: sorteia)"""
    linhas = list(linhas)
    if erro is None: erro = _rc.random() < 0.3
    estados = []; atual = [""] * len(linhas); tt = t0
    for i, l in enumerate(linhas):
        pe = int(_rc.integers(2, len(l) - 2)) if (erro and i == len(linhas) - 1 and len(l) > 6) else -1
        for j, c in enumerate(l):
            if j == pe:
                for _ in range(int(_rc.integers(1, 3))):
                    atual[i] += TECLAS_ERRO[int(_rc.integers(0, 26))]; estados.append((tt, list(atual))); aud(tt, "tecla"); tt += 1.3 / vel
                tt += 0.45
                while len(atual[i]) > j:
                    atual[i] = atual[i][:-1]; estados.append((tt, list(atual))); aud(tt, "tecla"); tt += 2.2 / vel
                tt += 0.15
            atual[i] += c; estados.append((tt, list(atual)))
            if c != " ": aud(tt, "tecla")
            tt += (0.7 + 0.8 * _rc.random()) / vel + (0.25 if c in ".,?" else 0)
    tempos = np.array([e[0] for e in estados]); fim = estados[-1][0]
    alt = int(tam * 1.3); y = (H - alt * len(linhas)) / 2 - 20 if y is None else y
    fonte = F(peso, tam)
    def fn(d, t, u):
        if fundo: d.rectangle((0, 0, W, H), fill=(0, 0, 0, 120))
        k = int(np.searchsorted(tempos, t, side="right")) - 1
        txt = estados[k][1] if k >= 0 else [""] * len(linhas)
        jx = int(2.5 * np.sin(t * 13.7)); jy = int(2 * np.sin(t * 9.1 + 1))
        cur = max([i for i, l in enumerate(txt) if l] or [0])
        for i, l in enumerate(txt):
            c = ult if (ult and i == len(linhas) - 1 and len(linhas) > 1) else cor
            if len(linhas) == 1 and ult and ult != VERM: c = ult
            x = (W - d.textlength(linhas[i], font=fonte)) / 2 + jx
            mostra = l + ("█" if i == cur and (t < fim or int(t * 2.2) % 2 == 0) else "")
            centro(d, mostra, fonte, y + i * alt + jy, c, x=x)
    ov(t0, t1, fn)


def card_quebra(t0, t1, texto, larg=40, **k): card(t0, t1, textwrap.wrap(texto, larg), **k)


def bilhete_c(t0, t1, texto, larg=44, tam=40, x0=None, vel=18.0):
    """bilhete de C.: tira de papel, máquina de escrever, minúsculas, digitado com o tique da máquina"""
    linhas = textwrap.wrap(texto, larg); n = 0
    for l in linhas:
        for c in l:
            if c != " ": aud(t0 + 0.3 + n / vel, "maquina")
            n += 1
        aud(t0 + 0.3 + n / vel, "retorno"); n += 4
    f = MAQ(tam); lw = int(max(f.getlength(l) for l in linhas)) + 120; lh = int(tam * 1.35) * len(linhas) + 100
    pap = papel(lw, lh, (226, 219, 198), seed=len(texto)); dp = ImageDraw.Draw(pap)
    dp.text((40, 18), "C.", font=MAQ(24), fill=(120, 30, 30))
    def fn(d, t, u):
        nonlocal pap
        x = (W - lw) / 2 if x0 is None else x0; y = (H - lh) / 2 - 40
        im = pap.copy(); di = ImageDraw.Draw(im); tot = int((t - t0 - 0.3) * vel)
        for i, l in enumerate(linhas):
            if tot <= 0: break
            di.text((60, 50 + i * int(tam * 1.35)), l[:tot], font=f, fill=(28, 24, 22)); tot -= len(l) + 4
        a = min(1, (t - t0) / 0.25) * min(1, (t1 - t) / 0.3)
        d._image.paste(Image.blend(Image.new("RGB", im.size, (0, 0, 0)), im, a).convert("RGBA"), (int(x), int(y)))
    ov(t0, t1, fn)


# ------------------------------------------------------------------ a fita é improvisada: emendas, gravado por cima, rebobina
INTERR, SUBL = [], []
def interr(t, tipo, d, *a):
    """tipo: semsinal (chuvisco) · rew (rebobinando o que passou) · porcima (a fita foi gravada por cima: filme velho com o som dele)
    · nota (quem digitalizou a fita escreveu por cima, na tela azul)"""
    INTERR.append((t, t + d, tipo, a)); aud(t - 0.35, "fita_para"); aud(t, "corte")
    if tipo == "semsinal": aud(t, "neve", d)
    elif tipo == "rew": aud(t, "rebobina", d)
    elif tipo == "porcima":
        filme_seg(t, t + d, a[0], a[1]); aud(t, "som_filme", d, a[0], a[1])
        if len(a) > 2: LEG.append((t + 0.2, t + d, a[2], None))
    elif tipo == "nota":
        preto(t, t + d); aud(t, "neve", 0.25)
        card(t + 0.5, t + d, textwrap.wrap(a[0], 44), tam=40, ult=None, cor=(236, 236, 236), peso="Medium", fundo=False, vel=34, erro=True)
    return t + d


def subl(t, n, txt, som=True):
    """frase que aparece por n quadros (quase não dá pra ler)"""
    SUBL.append((t, n, txt))
    if som: aud(t, "stinger")


def em_interr(t):
    for (a, b, tipo, x) in INTERR:
        if a <= t < b: return tipo, a, b
    return None, 0, 0


# ------------------------------------------------------------------ HUD da fita (sempre)
def hud(d, t):
    tipo, a, b = em_interr(t)
    if tipo == "semsinal":
        if int(t * 2) % 2 == 0: d.text((60, 46), "CH 03", font=F("Bold", 44), fill=(120, 255, 120, 255))
        return
    if tipo == "rew": d.text((60, 46), "◀◀ REW", font=F("Bold", 40), fill=(235, 235, 230, 255))
    elif int(t * 1.25) % 2 == 0: d.text((60, 46), "▶ PLAY", font=F("Bold", 34), fill=(235, 235, 230, 220))
    s = t + 12 + 41.0 * sum(1 for (a_, b_, _t, _x) in INTERR if a_ <= t)               # a fita foi cortada: o contador pula
    for (a_, d_) in TRACK:
        if a_ <= t < a_ + d_ and int(a_) % 2 == 0:
            n = int(5 * (t - a_) / d_) + 1; d.text((60, H - 150), "TRACKING " + "▮" * n + "▯" * (5 - n), font=F("Bold", 36), fill=(235, 235, 230, 230))
    d.text((W - 330, 46), f"SP  {int(s // 3600):01d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}", font=F("Medium", 34), fill=(235, 235, 230, 200))


def legenda(d, t):
    for (a, b, txt, quem) in LEG:
        if a <= t < b:
            f = F("Bold", 44); txt2 = (f"{quem}: " if quem else "") + txt
            ls = textwrap.wrap(txt2, 58); y = H - 70 - 60 * len(ls)
            for i, l in enumerate(ls):
                w = d.textlength(l, font=f)
                d.rectangle(((W - w) / 2 - 18, y + i * 60 - 8, (W + w) / 2 + 18, y + i * 60 + 54), fill=(0, 0, 0, 175))
                d.text(((W - w) / 2, y + i * 60), l, font=f, fill=(245, 243, 235, 255))


# ================================================================== documentos inventados (PIL)
def form_prancheta():
    pap = papel(1500, 1060, (236, 232, 220), 7); d = ImageDraw.Draw(pap); f = MAQ(34)
    d.text((60, 50), "HOSPITAL REGIONAL DE IPÊ BRANCO · 4º ANDAR", font=MAQ(38), fill=(40, 40, 60))
    d.text((60, 110), "FICHA DE ACOMPANHAMENTO NOTURNO", font=f, fill=(40, 40, 60))
    for i, (k, v) in enumerate((("QUARTO", "12"), ("PACIENTE", ""), ("MEDICAÇÃO", "—"), ("HORA", "00:04"), ("RESPONSÁVEL", ""))):
        y = 200 + i * 80; d.text((60, y), f"{k}:", font=f, fill=(40, 40, 60)); d.line((330, y + 40, 1400, y + 40), fill=(120, 120, 140), width=2)
        if v: d.text((360, y - 4), v, font=MAQ(38), fill=(30, 30, 90))
        if k in ("PACIENTE", "RESPONSÁVEL"): tarja(d, (350, y - 2, 900 if k == "PACIENTE" else 760, y + 42))
    d.text((60, 640), "OBS:", font=f, fill=(40, 40, 60))
    d.text((330, 600), "21,4", font=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", 260), fill=(30, 40, 120))
    return mesa(pap, 2.0)


def form_boletim():
    pap = papel(1500, 1900, (238, 236, 228), 11); d = ImageDraw.Draw(pap); f = MAQ(34)
    d.text((300, 60), "SECRETARIA DE SEGURANÇA PÚBLICA", font=MAQ(40), fill=(30, 30, 30))
    d.text((390, 115), "DELEGACIA DE IPÊ BRANCO", font=MAQ(40), fill=(30, 30, 30))
    d.text((470, 220), "BOLETIM DE OCORRÊNCIA", font=MAQ(48), fill=(20, 20, 20)); d.text((560, 285), "Nº 0012/██", font=f, fill=(20, 20, 20))
    linhas = [("DATA", "12/██/20██"), ("HORA DO FATO", "00:02:47"), ("NATUREZA", "averiguação de rotina"), ("LOCAL", "████████████, Ipê Branco"),
              ("COMUNICANTE", "██████████████"), ("ATENDIMENTO", "central 190, gravação nº ████")]
    for i, (k, v) in enumerate(linhas):
        y = 420 + i * 90; d.text((80, y), f"{k}:", font=f, fill=(20, 20, 20)); d.text((520, y), v, font=f, fill=(20, 20, 70))
    d.text((80, 1000), "HISTÓRICO:", font=f, fill=(20, 20, 20))
    for i, l in enumerate(textwrap.wrap("Comunicante relata pessoa estranha no quarto do filho menor. Feita a verificação por telefone. "
                                        "Resultado: contagem concluída. 1 (uma) acordada. Nada mais.", 60)):
        d.text((80, 1070 + i * 58), l, font=f, fill=(20, 20, 70))
    d.text((80, 1500), "RESULTADO: contagem concluída. 1 (uma) acordada.", font=MAQ(38), fill=(150, 20, 20))
    tarja(d, (700, 1700, 1300, 1760)); d.text((820, 1770), "autoridade policial", font=MAQ(28), fill=(60, 60, 60))
    d.rectangle((1080, 230, 1400, 360), outline=(120, 40, 160), width=5); d.text((1105, 270), "ARQUIVADO", font=MAQ(48), fill=(120, 40, 160))
    return mesa(pap, -1.4)


def form_extrato():
    pap = papel(1300, 1900, (240, 240, 236), 13); d = ImageDraw.Draw(pap); f = MAQ(34)
    tarja(d, (60, 60, 520, 120)); d.text((560, 70), "· EXTRATO DE CONTA", font=MAQ(40), fill=(30, 30, 30))
    d.text((60, 160), "AG 0012   CONTA ███████-█   TITULAR ████████████", font=f, fill=(30, 30, 30))
    d.line((60, 230, 1240, 230), fill=(80, 80, 80), width=2)
    d.text((60, 250), "DATA        HISTÓRICO            VALOR", font=f, fill=(30, 30, 30))
    datas = ["03/01", "17/02", "09/03", "21/04", "12/05", "30/06", "14/07", "02/08", "19/09", "12/10", "05/11", "12/12"]
    for i, dt in enumerate(datas):
        d.text((60, 320 + i * 100), f"{dt}/20██  SAQUE 03:12           R$ 0,00", font=f, fill=(30, 30, 30))
    d.text((60, 1560), "SALDO: ████████", font=f, fill=(30, 30, 30))
    return mesa(pap, 1.0)


def form_organograma():
    pap = papel(2000, 1500, (236, 232, 220), 17); d = ImageDraw.Draw(pap); f = MAQ(40)
    tarja(d, (700, 80, 1300, 260)); d.ellipse((945, 130, 1055, 200), outline=(230, 225, 210), width=6); d.ellipse((985, 150, 1015, 180), fill=(230, 225, 210))
    pal = ["CONTAR", "SEGURAR", "MANTER", "ACALMAR", "GUARDAR"]
    for i, p in enumerate(pal):
        x = 80 + i * 380; d.line((1000, 260, x + 160, 560), fill=(40, 40, 40), width=3)
        d.rectangle((x, 560, x + 320, 760), outline=(40, 40, 40), width=4); tarja(d, (x + 20, 580, x + 300, 640))
        d.text((x + 160 - f.getlength(p) / 2, 680), p, font=f, fill=(30, 30, 30))
        for j in range(2):
            d.line((x + 160, 760, x + 80 + j * 160, 900), fill=(40, 40, 40), width=2)
            tarja(d, (x + 20 + j * 160, 900, x + 140 + j * 160, 1000))
    d.text((820, 1150), "A NOITE", font=MAQ(56), fill=(30, 30, 30)); tarja(d, (500, 1260, 1500, 1330))
    d.text((60, 1400), "ORGANOGRAMA · CÓPIA 12/12 · NÃO REPRODUZIR", font=MAQ(30), fill=(90, 40, 40))
    return mesa(pap, -0.8)


def form_anexo():
    pap = papel(1400, 1500, (232, 226, 205), 19); d = ImageDraw.Draw(pap); f = SERIF(44)
    d.text((80, 60), "ANEXO — PESAGENS NO MOMENTO DA MORTE", font=SERIF(52), fill=(30, 26, 22))
    d.text((80, 130), "(cópia datilografada; original desaparecido)", font=SERIF(34), fill=(70, 60, 50))
    d.text((80, 230), "CASO      DIAGNÓSTICO            PERDA", font=MAQ(40), fill=(30, 26, 22)); d.line((80, 290, 1320, 290), fill=(60, 50, 40), width=2)
    linhas = [("I", "tuberculose", "21,4 g"), ("II", "tuberculose", "14,2 g"), ("III", "tuberculose", "42,5 g"),
              ("IV", "diabetes", "— (inválido)"), ("V", "tuberculose", "11,3 g"), ("VI", "tuberculose", "— (inválido)")]
    for i, (a, b, c) in enumerate(linhas):
        d.text((80, 330 + i * 110), f"{a:<9} {b:<22} {c}", font=MAQ(40), fill=(30, 26, 22))
    d.ellipse((835, 300, 1060, 400), outline=(200, 30, 30), width=7)
    d.text((80, 1080), "nota à mão, na margem:", font=SERIF(34), fill=(70, 60, 50))
    d.text((80, 1140), "quem sabe, pesa.", font=ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", 72), fill=(160, 25, 25))
    return mesa(pap, 1.5)


PRANCH = form_prancheta()


# ================================================================== O ROTEIRO
def T_(x): global T; T = x; return x


def bloco_voz(t, papel_, ns, trat, imagens, gap=1.1, quem=None, g=-3, oscil=False):
    """várias falas seguidas; imagens[i] = função (t0,t1) que põe o visual da fala i"""
    for i, n in enumerate(ns):
        d = len(fala(papel_, n)) / SR; t0 = t; t1 = t + d + gap
        if imagens and imagens[i]: imagens[i](t0, t1)
        voz(t, papel_, n, trat, g=g, quem=quem, oscil=oscil); t = t1
    return t


# ---------------- 0:00 ABERTURA FRIA
preto(0, 15.5); aud(0.6, "alerta", 2.6)
card(3.4, 8.2, ["ESTA FITA FOI GRAVADA EM 12/██/20██,", "ENTRE 00:00:00 E 00:04:12."], tam=54, ult=BR)
card(8.4, 11.6, ["NÃO EXISTE OUTRA CÓPIA DIGITAL."], tam=58, ult=VERM)
card(11.8, 16.6, ["SE VOCÊ ESTÁ VENDO ISTO,", "ALGUÉM DOS OUVINTES CONFIOU EM VOCÊ."], tam=54)
t = 16.8; aud(t, "corte"); aud(t, "boom", -6)
CEU = "P05_O_ceu_faltando_16x9.jpg"
img_seg(t, t + 40, CEU, z=(1.0, 1.16), c0=(0.55, 0.45), brilho=7.5, gama=0.85)
card(t + 0.6, t + 6.4, ["ESSA FOTO FOI TIRADA", "NA NOITE DO APAGÃO."], tam=64, y=120, fundo=False)
aud(t, "chiado", 40, -27)
t = voz(t + 7.2, "operador", 1, t_radio, oscil=True) + 1.8
t = voz(t, "operador", 2, t_radio, oscil=True) + 0.8
card(t, t + 5.0, ["Tem um pedaço do céu faltando."], tam=58, ult=BR, y=880, fundo=False, peso="Bold"); t += 5.4
subl(t + 0.45, 2, "VOCÊ JÁ FOI CONTADO", som=False); aud(t, "buraco", 1.1); t += 1.1                       # o chiado corta (o grave continua: nunca silêncio)
aud(t, "estatica", 0.3, -8)
voz(t + 0.4, "contagem", 1, t_conta, g=-17, leg=False); t += 5.8
vis_fim_ceu = t
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "boom", -2); aud(t, "corte")
preto(t, t + 8.5)
def titulo(d, tt, u):
    centro(d, "ARQUIVOS DA CUSTÓDIA", F("ExtraBold", 104), 380, BR)
    if u > 0.12: centro(d, "#1 · 4 MINUTOS E 12 SEGUNDOS", F("Bold", 58), 530, VERM)
    if u > 0.3: centro(d, "QUEM SABE, PESA.", F("Medium", 34), 650, CINZA, False)
    centro(d, "Obra de ficção.", F("Medium", 26), 1000, (130, 130, 128), False)
ov(t, t + 8.5, titulo); t += 8.5
aud(t, "boom", -6); preto(t, t + 9.4)
card(t + 0.4, t + 4.6, ["ISTO NÃO É SOBRE DISCOS VOADORES."], tam=58, ult=BR)
card(t + 4.8, t + 9.4, ["É SOBRE QUEM CUIDA DE VOCÊ."], tam=64, cor=VERM, ult=VERM); t += 9.6
t = interr(t, "semsinal", 1.4)

# ---------------- 1:10 ARQUIVO PRA-013 · A ESTAÇÃO
aud(t, "corte")
img_seg(t, t + 6.5, "P02_A_estacao_PRA_013_16x9.jpg", z=(1.05, 1.15))
card(t + 0.3, t + 6.3, ["ARQUIVO PRA-013", "ESTAÇÃO DE ONDAS CURTAS · IPÊ BRANCO"], tam=56, y=760, fundo=False, ult=VERDE); t += 6.5
filme_seg(t, t + 6.0, FIL / "Survival1951.mp4", 393.5)                       # o relógio chegando à meia-noite
card(t + 0.4, t + 5.8, ["Às 00:00, a região inteira apagou."], tam=56, y=860, fundo=False, ult=BR, peso="Bold"); t += 6.0
aud(t, "apagao")
img_seg(t, t + 6.0, "P01_A_cidade_apagada_16x9.jpg", z=(1.0, 1.06), brilho=1.6)
card(t + 0.3, t + 5.8, ["Hospital, ruas, telefones, celulares.", "Todo aparelho digital parou."], tam=52, y=820, fundo=False); t += 6.0
c86 = doc_real(DOC / "c86-02.jpg", tarjas=[(520, 1050, 965, 1190)])
doc_seg(t, t + 7.0, mesa(Image.fromarray(c86.astype(np.uint8)), 1.2), c0=(0.5, 0.18), c1=(0.5, 0.55), z=(1.25, 1.4))
card(t + 0.5, t + 6.8, ["REGISTRO REAL · CONTROLE DE TRÁFEGO AÉREO, 1986", "\"foram observados vários plotes no RADAR\""], tam=38, y=930, ult=CINZA, peso="Bold"); t += 7.0
img_seg(t, t + 7.0, "P27_O_receptor_16x9.jpg", z=(1.0, 1.1), c0=(0.5, 0.5))
card(t + 0.3, t + 6.8, ["O receptor de fita da estação era de 1974.", "Ele continuou gravando."], tam=52, y=830, fundo=False); t += 7.4
OSC = []                                                                    # janelas do osciloscópio
def osc_seg(t0, t1, rot="PRA-013 / REGISTRO 02"): OSC.append((t0, t1, rot))
t0 = t; img_seg(t, t + 30, "P03_O_operador_16x9.jpg", z=(1.0, 1.12), brilho=0.8)
aud(t, "chiado", 30, -24)
t = voz(t + 0.8, "operador", 3, t_radio, oscil=True) + 1.6
filme_seg(t - 0.4, t + 11.5, FIL2 / "Independ1951.mp4", 1041.0)          # a mesa de uma estação de rádio (1951)
t = voz(t, "operador", 4, t_radio, oscil=True) + 0.9
osc_seg(t0, t)
aud(t, "chave"); aud(t + 0.6, "chave"); t += 1.4
img_seg(t, t + 4.0, "P03_O_operador_16x9.jpg", z=(1.25, 1.3), brilho=0.55)
FALHAS = [(t + 0.2, t + 1.8)]
t = voz(t + 0.5, "operador", 5, t_radio, g=-9, oscil=True) + 2.0
osc_seg(t - 3.5, t)
aud(t, "estatica", 0.4, -6)
img_seg(t, t + 7.0, "P02_A_estacao_PRA_013_16x9.jpg", z=(1.15, 1.0), brilho=0.8)
card(t + 0.3, t + 6.8, ["Durante 4 minutos e 12 segundos,", "alguém usou a PRA-013 para transmitir."], tam=52, y=800, fundo=False); t += 7.0
img_seg(t, t + 6.5, "P34_Mesa_dos_Ouvintes_16x9.jpg", z=(1.0, 1.08))
card(t + 0.3, t + 6.3, ["Quem tinha um rádio velho e um gravador de fita,", "gravou."], tam=50, y=820, fundo=False); t += 6.5
img_seg(t, t + 7.0, "P26_As_fitas_16x9.jpg", z=(1.0, 1.1))
card(t + 0.3, t + 6.8, ["Eles se chamam OS OUVINTES.", "Esta é uma das fitas."], tam=56, y=800, fundo=False); t += 7.4
t = interr(t, "nota", 8.5, "[nota de quem digitalizou: a fita original tem um pedaço emendado com durex aqui. alguém cortou. não sei o que tinha no pedaço que falta.]")
t = interr(t, "rew", 1.6)

# ---------------- 2:40 OS 4 MINUTOS
aud(t, "boom", -4); preto(t, t + 7.0)
card(t + 0.3, t + 7.0, ["O QUE AS PESSOAS VIRAM NO ESCURO."], tam=66, y=440, ult=BR)
card(t + 2.6, t + 7.0, ["Relatos recolhidos pelos Ouvintes nas semanas seguintes."], tam=36, y=560, ult=CINZA, peso="Medium", fundo=False); t += 7.4
# RELATO 1: A ENFERMEIRA
img_seg(t, t + 6.0, "P10_O_plantao_16x9.jpg", z=(1.0, 1.06))
card(t + 0.3, t + 5.8, ["RELATO 1 · A ENFERMEIRA", "HOSPITAL REGIONAL DE IPÊ BRANCO · 4º ANDAR"], tam=50, y=820, fundo=False, ult=VERDE); t += 6.0
FITA = []                                                                   # janelas do contador do gravador
q12 = "P33_Quarto_12_16x9.jpg"
def IMG(nome, **k): return lambda a, b: img_seg(a, b, nome, **k)
def FIL_(arq, ss, **k): return lambda a, b: filme_seg(a, b, arq, ss, **k)
def ESC(a, b): preto(a, b)
def PRANCHETA(a, b): doc_seg(a, b, PRANCH, c0=(0.5, 0.45), c1=(0.5, 0.5), z=(1.0, 1.15))
t0 = t; aud(t, "fita", 1)
t = bloco_voz(t + 0.6, "enfermeira", range(1, 13), t_fita, [
    IMG("P10_O_plantao_16x9.jpg", z=(1.08, 1.16), brilho=0.7),
    FIL_(FIL2 / "mental_hospital.mp4", 700.0),
    IMG("P21_A_luz_no_fim_do_corredor_16x9.jpg", z=(1.0, 1.1), brilho=0.45),
    IMG(q12, z=(1.0, 1.12), c0=(0.5, 0.45), brilho=0.38, gama=1.2),
    IMG(q12, z=(1.15, 1.35), c0=(0.5, 0.35), brilho=0.32, gama=1.25),
    IMG(q12, z=(1.4, 1.75), c0=(0.51, 0.38), c1=(0.505, 0.38), brilho=0.4, gama=1.2),
    IMG("P09_A_ala_que_nao_esta_na_planta_16x9.jpg", z=(1.0, 1.08), brilho=0.55),
    ESC,
    IMG(q12, z=(1.0, 1.05), c0=(0.5, 0.45), brilho=1.15),
    FIL_(FIL2 / "ArmyNurs1945.mp4", 366.0),
    IMG("P20_O_quarto_as_3h12_16x9.jpg", z=(1.0, 1.1), brilho=0.8),
    PRANCHETA], gap=1.15)
FITA.append((t0, t, "FITA 07 · LADO A · DEPOIMENTO")); subl(t - 33.0, 2, "NÃO ACENDA A LUZ")
FLAG = [(t + 13.5, 3, "P29_Que_Seguram_16x9.jpg")]                         # o vulto no vidro: 3 quadros
img_seg(t, t + 18.6, "P10_O_plantao_16x9.jpg", z=(1.1, 1.2), brilho=0.35)
card(t + 0.2, t + 4.4, ["A enfermeira gravou isto 3 dias depois do apagão."], tam=46, ult=BR, peso="Bold")
card(t + 4.6, t + 9.0, ["No 5º dia, ela não tinha mais registro", "no conselho de enfermagem."], tam=46, ult=BR, peso="Bold")
card(t + 9.2, t + 13.4, ["Nem conta no banco. Nem CPF."], tam=50, ult=BR, peso="Bold")
card(t + 13.6, t + 18.6, ["Ela continua viva.", "Só não existe."], tam=60); t += 19.0
t = interr(t, "semsinal", 1.1)
t = interr(t, "porcima", 4.4, FIL2 / "Townandt1950.mp4", 41.3, "Minha cidade é um lar, no sentido mais agradável da palavra.")
t = interr(t, "semsinal", 0.7)

# RELATO 2: O MOTORISTA
aud(t, "corte")
img_seg(t, t + 6.0, "P04_A_rua_no_escuro_16x9.jpg", z=(1.0, 1.06), brilho=1.2)
card(t + 0.3, t + 5.8, ["RELATO 2 · O MOTORISTA", "LINHA 12 · ÚLTIMO HORÁRIO"], tam=52, y=820, fundo=False, ult=VERDE); t += 6.0
q32 = "P32_Onibus_linha_12_16x9.jpg"
t0 = t
t = bloco_voz(t + 0.5, "motorista", range(1, 10), t_celular, [
    FIL_(FIL2 / "BusDrive1946.mp4", 552.0),
    FIL_(FIL2 / "BusDrive1946.mp4", 227.5),
    IMG(q32, z=(1.0, 1.15), c0=(0.55, 0.5), brilho=1.5),
    IMG(q32, z=(1.6, 2.1), c0=(0.56, 0.47), brilho=1.7),
    IMG(q32, z=(2.1, 2.4), c0=(0.565, 0.47), brilho=1.8),
    FIL_(FIL2 / "BusDrive1946.mp4", 288.0),
    FIL_(FIL2 / "BusDrive1946.mp4", 349.0),
    FIL_(FIL2 / "BusDrive1946.mp4", 431.0),
    IMG(q32, z=(1.0, 1.5), c0=(0.56, 0.47), brilho=1.3)], gap=1.1)
FITA.append((t0, t, "ÁUDIO DE CELULAR · 00:41"))
t += 0.6
t = interr(t, "rew", 1.3)
t = interr(t, "nota", 8.0, "[nota: a gravação do 190 abaixo foi mandada por alguém de dentro da central. a pessoa parou de responder no dia seguinte.]")

# RELATO 3: A LIGAÇÃO PARA O 190
aud(t, "corte")
filme_seg(t, t + 6.0, FIL2 / "Operator1949.mp4", 18.0)
card(t + 0.3, t + 5.8, ["RELATO 3 · LIGAÇÃO PARA O 190", "GRAVAÇÃO DA CENTRAL · 00:02:47"], tam=52, y=820, fundo=False, ult=VERDE); t += 6.2
LIG = [t]
preto(t, t + 60)
aud(t, "linha", 1)
t = voz(t + 0.4, "mae", 1, t_fone, quem="MÃE", oscil=True) + 0.9
t = voz(t, "atendente", 1, t_fone, quem="190", oscil=True) + 0.8
t = voz(t, "mae", 2, t_fone, quem="MÃE", oscil=True) + 1.0
t = voz(t, "atendente", 2, t_fone, quem="190", oscil=True) + 2.0
t = voz(t, "atendente", 3, t_fone, quem="190", g=-5, oscil=True) + 0.5
aud(t, "desliga"); aud(t + 0.15, "ocupado", 3.2)
voz(t + 3.5, "contagem", 2, t_conta, g=-12, leg=False)
subl(t + 2.1, 3, "1 ACORDADA"); LIG.append(t + 3.4); VIS[-1] = (VIS[-1][0], t + 3.4, VIS[-1][2]); t += 3.4
FLAG.append((t + 0.9, 5, "P31_Baba_eletronica_16x9.jpg"))
preto(t, t + 3.0); t += 3.0
# o boletim
img_seg(t, t + 4.5, "P31_Baba_eletronica_16x9.jpg", z=(1.0, 1.08), c0=(0.55, 0.55))
BABA = (t, t + 4.5); aud(t, "estatica", 0.3, -9); t += 4.5
aud(t, "papel")
doc_seg(t, t + 9.0, None); BOL_I = len(VIS) - 1; t += 9.0
img_seg(t, t + 6.0, "P31_Baba_eletronica_16x9.jpg", z=(1.08, 1.12), brilho=0.4)
card(t + 0.2, t + 5.8, ["O boletim existe.", "A ligação não existe no sistema."], tam=56); t += 6.0
filme_seg(t, t + 7.5, FIL2 / "Sleepfor1950.mp4", 224.0)
card(t + 0.3, t + 7.3, ["O menino está bem. Ele dorme muito, agora.", "Doze horas por noite."], tam=50, y=840, fundo=False); t += 7.8
aud(t - 2.5, "batidas"); t = interr(t, "semsinal", 2.0)

# ---------------- 6:30 O QUE ELES SÃO
aud(t, "boom", -4); preto(t, t + 5.5)
card(t + 0.3, t + 5.5, ["JUNTO COM A TRANSMISSÃO,", "OS OUVINTES GRAVARAM UMA LISTA."], tam=58, ult=BR); t += 5.8
c77 = doc_real(DOC / "c77-01.jpg")
doc_seg(t, t + 6.0, mesa(Image.fromarray(c77.astype(np.uint8)), -1.0), c0=(0.5, 0.2), c1=(0.5, 0.35), z=(1.15, 1.3))
card(t + 0.4, t + 5.8, ["ARQUIVO PRA-014 · OS CONTADORES"], tam=60, y=880, ult=VERM); t += 6.2
aud(t, "corte"); g0 = t
gimbal_seg(t, t + 26.0)
aud(t, "bloop_grave", 26, -20)
card(t + 0.5, t + 5.0, ["Esse vídeo é real. Foi liberado em 2020."], tam=46, y=930, fundo=False, ult=BR, peso="Bold")
card(t + 0.5, t + 5.0, ["MARINHA DOS EUA, 2015 · DOMÍNIO PÚBLICO"], tam=28, y=1000, fundo=False, ult=CINZA, peso="Medium")
bilhete_c(t + 5.4, t + 14.6, "vocês acham que ele voa. ele não voa. ele conta. vocês são 8.000.000.000 e ele sabe onde está cada um.")
bilhete_c(t + 15.0, t + 23.6, "eles liberaram esse vídeo de propósito. junto com mil vídeos falsos. pra quando o verdadeiro aparecer, ninguém acreditar.")
voz(t + 21.5, "contagem", 3, t_conta, g=-10, leg=False); subl(t + 24.6, 2, "8.000.000.000"); t += 26.0
# o cadastro
filme_seg(t, t + 5.0, FIL / "Usingthe1947.mp4", 196.0)
card(t + 0.3, t + 4.8, ["O CADASTRO"], tam=60, y=900, fundo=False, ult=VERM); t += 5.0
img_seg(t, t + 4.5, "P06_O_corredor_do_banco_16x9.jpg", z=(1.0, 1.15), brilho=1.1); t += 4.5
doc_seg(t, t + 8.0, None, c0=(0.5, 0.3), c1=(0.5, 0.6), z=(1.1, 1.25)); EXT_I = len(VIS) - 1; aud(t, "impressora", 3.0); t += 8.0
img_seg(t, t + 9.5, "P07_O_caixa_eletronico_16x9.jpg", z=(1.0, 1.1), brilho=0.7)
bilhete_c(t + 0.3, t + 9.3, "o dinheiro é de vocês. a CONTAGEM é nossa."); t += 9.5
filme_seg(t, t + 11.5, FIL / "Usingthe1947.mp4", 492.0)
bilhete_c(t + 0.3, t + 11.3, "toda conta, todo documento, todo número que vocês recebem quando nascem. é a marca. o que é contado é nosso."); t += 11.8
# a fazenda
aud(t, "papel"); aud(t, "tremor", 34, -22)
doc_seg(t, t + 8.0, None, c0=(0.5, 0.2), c1=(0.5, 0.55), z=(1.0, 1.12)); ORG_I = len(VIS) - 1; t += 8.0
filme_seg(t, t + 4.0, FIL / "Survival1951.mp4", 236.0)
bilhete_c(t + 0.2, t + 8.0, "os hospitais cuidam de vocês. os bancos guardam o que é de vocês. a polícia protege vocês.", x0=None); t += 4.0
filme_seg(t, t + 4.0, FIL2 / "ArmyNurs1945.mp4", 567.0); t += 4.0
filme_seg(t, t + 4.5, FIL / "DuckandC1951.mp4", 287.0)
bilhete_c(t + 0.2, t + 4.4, "tudo isso é verdade."); aud(t, "sirene", 4.5, -20); t += 4.5
filme_seg(t, t + 4.0, FIL / "DuckandC1951.mp4", 513.0); t += 4.0
CONG = (t + 2.5, t + 10.0)                                                  # o quadro parado das crianças em fila
filme_seg(t, t + 10.0, FIL / "DuckandC1951.mp4", 249.0)
bilhete_c(t + 0.5, t + 9.8, "é exatamente assim que se cuida de um rebanho."); t += 10.4
t = interr(t, "porcima", 6.2, FIL / "DuckandC1951.mp4", 27.0, "Ele fez o que todos nós precisamos aprender. Você, e você, e você, e você, e você...")                # a musiquinha de 1951 entra no meio (gravado por cima)
aud(t, "boom", -3); preto(t, t + 18.0); aud(t + 0.2, "batidas")
card(t + 0.4, t + 4.4, ["HOSPITAL. BANCO. POLÍCIA. CARTÓRIO."], tam=56, ult=BR)
card(t + 4.6, t + 9.0, ["NADA DISSO FOI FEITO", "PARA PROTEGER VOCÊ."], tam=60, ult=BR)
card(t + 9.2, t + 13.4, ["FOI FEITO PARA CONTAR VOCÊ."], tam=62, cor=VERM, ult=VERM)
card(t + 13.6, t + 18.0, ["GADO CONTADO", "NÃO FOGE."], tam=72); subl(t + 17.6, 2, "REBANHO"); t += 18.2
# a balança (o relatório REAL de 1907)
aud(t, "boom", -5); aud(t, "papel")
p1 = doc_real(P / "reais/docs/1907/p247.jpg", tarjas=[(350, 2166, 1100, 2222), (515, 2230, 935, 2284)], crop=(0, 1600, 1290, 2800))
doc_seg(t, t + 8.0, mesa(Image.fromarray(p1.astype(np.uint8)), 0.8), c0=(0.5, 0.3), c1=(0.5, 0.55), z=(1.0, 1.08))
card(t + 0.4, t + 7.8, ["Em 1907, um médico de Massachusetts", "pesou pacientes no momento da morte."], tam=46, y=890, ult=BR, peso="Bold"); t += 8.0
p2 = doc_real(P / "reais/docs/1907/p248.jpg", circulos=[(1270, 830, 2430, 1080)], crop=(1250, 400, 2534, 1500))
doc_seg(t, t + 9.0, mesa(Image.fromarray(p2.astype(np.uint8)), -0.6), c0=(0.5, 0.35), c1=(0.5, 0.45), z=(1.0, 1.25))
card(t + 0.4, t + 8.8, ["Eles ficavam mais leves.", "E o peso mudava de pessoa pra pessoa."], tam=46, y=890, ult=BR, peso="Bold")
card(t + 0.4, t + 8.8, ["AMERICAN MEDICINE, ABRIL DE 1907 · DOCUMENTO REAL"], tam=26, y=40, ult=CINZA, peso="Medium", fundo=False); t += 9.0
doc_seg(t, t + 8.0, None, c0=(0.5, 0.3), c1=(0.5, 0.62), z=(1.1, 1.25)); ANX_I = len(VIS) - 1; aud(t, "papel"); t += 8.0
img_seg(t, t + 9.0, "P22_A_balanca_16x9.jpg", z=(1.0, 1.1), brilho=0.8)
bilhete_c(t + 0.3, t + 8.8, "vocês chamaram de alma. nós chamamos de safra."); t += 9.0
preto(t, t + 7.0); aud(t, "boom", -3)
bilhete_c(t + 0.3, t + 6.8, "vocês não morrem. vocês são colhidos.", tam=52, vel=12); t += 7.0
preto(t, t + 11.0)
card(t + 0.3, t + 3.6, ["21 GRAMAS POR PESSOA."], tam=62, ult=BR)
card(t + 3.8, t + 7.0, ["8 BILHÕES DE PESSOAS."], tam=62, ult=BR)
card(t + 7.2, t + 11.0, ["FAÇA A CONTA."], tam=80, cor=VERM, ult=VERM); subl(t + 10.6, 4, "171.200 TONELADAS POR SAFRA"); t += 11.2
doc_seg(t, t + 1.2, None, z=(1.3, 1.3)); VIS[-1] = (t, t + 1.2, lambda tt, u: VIS_PRANCH(tt, u)); aud(t, "estatica", 0.25, -6); t += 1.4

# ---------------- 9:00 PRA-015 · AS FOTOS DE POSSE
preto(t, t + 5.0); aud(t, "corte")
card(t + 0.3, t + 5.0, ["ARQUIVO PRA-015 · AS FOTOS DE POSSE"], tam=60, ult=VERM); t += 5.2
CXP, CYP = 945 / 1920, 600 / 1080
for ano, arq in (("1912", "P16_A_foto_de_posse_1912_16x9.jpg"), ("1958", "P17_A_foto_de_posse_1958_16x9.jpg"), ("2019", "P18_A_foto_de_posse_2019_16x9.jpg")):
    img_seg(t, t + 3.6, arq, z=(1.0, 1.06), pb=(ano != "2019")); aud(t, "obturador")
    card(t + 0.2, t + 3.4, [ano], tam=110, y=860, fundo=False, ult=BR, vel=12); t += 3.6
img_seg(t, t + 7.0, "P16_A_foto_de_posse_1912_16x9.jpg", z=(1.4, 2.2), c0=(CXP, CYP), pb=True)
card(t + 0.3, t + 6.8, ["Mesma cadeira.", "Cento e sete anos."], tam=64, y=820, fundo=False); t += 7.0
doc78 = Image.open(P / "t3/doc77-03.png").convert("RGB"); dd = ImageDraw.Draw(doc78)
dd.rectangle((395, 660, 880, 752), fill=(12, 12, 12)); dd.rectangle((130, 285, 330, 300), fill=(255, 255, 255))
anexo = Image.fromarray(foto("P16_A_foto_de_posse_1912_16x9.jpg").astype(np.uint8)).convert("L").convert("RGB").resize((420, 236)).rotate(-4, expand=True, fillcolor=(240, 238, 230))
doc78.paste(anexo, (450, 820)); dd.rectangle((560, 805, 580, 870), outline=(120, 120, 125), width=4)
d78 = doc_real.__wrapped__(doc78) if hasattr(doc_real, "__wrapped__") else None
a78 = np.clip(np.asarray(doc78).astype(np.float32) * np.array([1.0, 0.97, 0.88]) * 0.92 + 8, 0, 255)
aud(t, "papel")
doc_seg(t, t + 9.0, mesa(Image.fromarray(a78.astype(np.uint8)), -1.2), c0=(0.5, 0.25), c1=(0.5, 0.65), z=(1.0, 1.15))
card(t + 0.4, t + 8.8, ["OFÍCIO CONFIDENCIAL, 1978 · ARQUIVO NACIONAL · DOCUMENTO REAL, NOMES TARJADOS"], tam=26, y=40, ult=CINZA, peso="Medium", fundo=False)
bilhete_c(t + 1.0, t + 8.8, "os antigos se alimentam da safra. por isso não envelhecem."); t += 9.0
img_seg(t, t + 8.0, "P18_A_foto_de_posse_2019_16x9.jpg", z=(1.8, 2.6), c0=(CXP, CYP))
FLAG.append((t + 4.0, 4, "P28_Contador_16x9.jpg"))
card(t + 1.0, t + 7.8, ["Pela primeira vez,", "ele está envelhecendo."], tam=62, y=820, fundo=False); aud(t, "agudo", 7.5); t += 8.0
img_seg(t, t + 21.0, "P19_A_sala_do_Conselho_16x9.jpg", z=(1.0, 1.15), brilho=0.55)
bilhete_c(t + 0.3, t + 8.8, "a safra está ficando leve. vocês não acreditam em mais nada. nós fizemos vocês não acreditarem em nada.")
bilhete_c(t + 9.2, t + 20.8, "toda teoria absurda que vocês já ouviram, fomos nós que espalhamos. as que culpavam gente, também. enquanto vocês brigavam entre vocês, ninguém olhava pra cima.", larg=48, tam=36); t += 21.4
t = interr(t, "rew", 1.2)
t = interr(t, "nota", 8.0, "[nota: os bilhetes de C. chegaram pelo correio, sem remetente. o carimbo do correio é de uma agência que fechou em 1974.]")

# ---------------- 10:50 QUEM VAZOU
aud(t, "boom", -5); preto(t, t + 5.5)
card(t + 0.3, t + 5.5, ["OS OUVINTES TENTARAM DESCOBRIR", "QUEM ASSINA \"C.\""], tam=60, ult=BR); t += 5.8
ERROS = [("fiquei 12 minutos sem piscar pra escrever isto", "ninguém conta piscadas"),
         ("tenho 4.012 anos de idade, que é pouco", "4.012?"),
         ("o tempo aqui anda pra frente. ainda estranho.", "\"aqui\"?")]
img_seg(t, t + 17.0, "P25_Os_papeis_16x9.jpg", z=(1.0, 1.1), brilho=0.45)
for i, (txt, nota) in enumerate(ERROS):
    a = t + i * 5.6
    def fn(d, tt, u, txt=txt, nota=nota, a=a, i=i):
        y = 230 + i * 230; f = MAQ(44); w = f.getlength(txt) + 80
        d.rectangle(((W - w) / 2, y, (W + w) / 2, y + 90), fill=(226, 219, 198, 255))
        d.text(((W - w) / 2 + 40, y + 20), txt, font=f, fill=(28, 24, 22, 255))
        if tt - a > 1.6:
            d.ellipse(((W - w) / 2 - 20, y - 18, (W + w) / 2 + 20, y + 108), outline=(215, 30, 30, 255), width=6)
        if tt - a > 2.4: d.text(((W + w) / 2 - d.textlength(nota, font=F("Bold", 34)), y + 112), nota, font=F("Bold", 34), fill=(225, 45, 45, 255))
    ov(a, t + 17.0, fn); aud(a + 0.2, "papel"); aud(a + 1.6, "caneta")
t += 17.0
preto(t, t + 4.5); card(t + 0.3, t + 4.5, ["Ele não é um de nós."], tam=72, ult=VERM); aud(t, "boom", -4); t += 4.8
img_seg(t, t + 27.0, "P34_Mesa_dos_Ouvintes_16x9.jpg", z=(1.2, 1.35), brilho=0.4)
bilhete_c(t + 0.3, t + 27.0, "nem todos nós concordamos com o conselho. o apagão não foi uma falha. foi um golpe. nós desligamos. nós transmitimos. por quatro minutos e doze segundos, vocês viram a fazenda. quem sabe, pesa.", larg=40, tam=42, vel=9); t += 27.4
aud(t, "corte")
img_seg(t, t + 30, "P02_A_estacao_PRA_013_16x9.jpg", z=(1.0, 1.2), brilho=1.0)
aud(t, "chiado", 30, -25); t0 = t
t = voz(t + 1.0, "operador", 6, t_radio, oscil=True) + 1.2
FLAG.append((t - 0.6, 9, "P30_Parecido_16x9.jpg"))
t = voz(t, "operador", 7, t_radio, oscil=True) + 1.0
t = voz(t, "operador", 8, t_radio, oscil=True) + 1.4
t = voz(t, "operador", 9, t_radio, oscil=True) + 1.2
osc_seg(t0, t, "PRA-013 / REGISTRO 31 / ÚLTIMO")
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "corte"); preto(t, t + 6.5)
card(t + 0.6, t + 6.5, ["Este vídeo tem um aviso", "dizendo que é ficção."], tam=66, ult=VERM); t += 6.8
t = interr(t, "semsinal", 1.6)
preto(t, t + 9.4); aud(t, "boom", -4)
card(t + 0.4, t + 4.6, ["ELES NÃO ESTÃO CHEGANDO."], tam=62, ult=BR)
card(t + 4.8, t + 9.4, ["ELES NUNCA FORAM EMBORA."], tam=66, cor=VERM, ult=VERM); t += 9.6

# ---------------- 12:20 ARQUIVO PRA-101, o fim
preto(t, t + 60); aud(t, "chiado", 60, -24); aud(t, "bloop_grave", 50, -17)
fim_c = voz(t + 1.0, "contagem", 4, t_conta, g=-6, leg=False)
aud(fim_c + 0.3, "contagem_perto", 12.0)
card(t + 3.0, t + 9.0, ["OS OUVINTES SÃO", "12.000 PESSOAS COM UMA FITA."], tam=58, ult=BR)
card(t + 9.2, t + 14.5, ["A PARTIR DE AGORA,", "SÃO 12.001."], tam=64)
card(t + 14.8, t + 19.0, ["ESTE É O ARQUIVO PRA-101."], tam=62, ult=BR)
card(t + 19.2, t + 22.6, ["Agora você sabe."], tam=66, ult=BR)
card(t + 22.8, t + 26.6, ["Agora você pesa mais."], tam=72, ult=VERM)
t += 27.0; aud(t, "para_tudo")
voz(t + 2.0, "contagem", 5, t_conta, g=-1, leg=False); t += 3.6
card(t, t + 3.4, ["ELES ESTÃO NOS AVISANDO..."], tam=66, ult=BR); t += 3.6
card(t, t + 3.8, ["...OU NOS PREPARANDO?"], tam=72, ult=VERM); aud(t, "boom", -3); t += 4.2
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "corte"); CEU_FIM = (t, t + 9.0)
img_seg(t, t + 9.0, CEU, z=(1.05, 1.12), c0=(0.55, 0.45), brilho=7.5, gama=0.85)
card(t + 2.5, t + 9.0, ["PRÓXIMA FITA: PRA-034 · OS QUE SEGURAM"], tam=40, y=900, ult=BR, peso="Bold", fundo=False)
card(t + 5.0, t + 9.0, ["QUEM SABE, PESA."], tam=36, y=960, ult=VERM, peso="Bold", fundo=False); t += 9.0
preto(t, t + 6.5)
def creditos(d, tt, u):
    centro(d, "Obra de ficção. Pessoas, lugares e instituições do relato são inventados.", F("Medium", 32), 380, BR, False)
    centro(d, "Imagens reais em domínio público: Marinha dos EUA (GIMBAL), Arquivo Nacional", F("Medium", 28), 470, CINZA, False)
    centro(d, "(nomes tarjados), American Medicine (1907), Prelinger Archives / Internet Archive.", F("Medium", 28), 515, CINZA, False)
    centro(d, "Som: NOAA/PMEL (domínio público).", F("Medium", 28), 560, CINZA, False)
    centro(d, "ARQUIVOS DA CUSTÓDIA", F("Bold", 40), 680, VERM, False)
ov(t, t + 6.5, creditos); t += 6.5
DUR = t
N = int(DUR * SR)
_rs = np.random.default_rng(1313)
VINT = [(tt_, tt_ + len(a_[0]) / SR) for (tt_, fn_, a_, k_) in AUD if fn_ == "voz"]
def livre(x, folga=1.2):
    if any(a_ - folga < x < b_ + folga for a_, b_ in VINT): return False
    if LIG[0] - 2 < x < LIG[1] + 2: return False
    return not any(a_ - 1 < x < b_ + 1 for (a_, b_, _t, _x) in INTERR)
ESTRANHOS = ["sussurro", "numeros", "respiracao", "modem", "sussurro", "batidas", "numeros", "sussurro", "agulha"]
x_, i_ = 24.0, 0
while x_ < DUR - 30:
    if livre(x_) and livre(x_ + 3):
        aud(x_, ESTRANHOS[i_ % len(ESTRANHOS)]); i_ += 1; x_ += _rs.uniform(26, 48)
    else: x_ += 1.5
TRACK = []
x_ = 30.0
while x_ < DUR - 20:
    TRACK.append((x_, _rs.uniform(0.8, 2.4))); x_ += _rs.uniform(22, 55)
for (a_, b_, tipo_, _x) in INTERR:
    if tipo_ in ("rew", "porcima"): TRACK.append((a_, b_ - a_))
QUEDAS = [x_ for x_ in np.arange(15, DUR - 5, 1.0) if livre(x_, 0.5) and _rs.random() < 0.035]   # falhas de áudio

VIS[BOL_I] = (VIS[BOL_I][0], VIS[BOL_I][1], None); _ = None
def _docseg_at(i, arr, c0, c1, z):
    t0, t1, _f = VIS[i]; VIS.pop(i); doc_seg(t0, t1, arr, c0, c1, z); VIS.insert(i, VIS.pop())
_docseg_at(BOL_I, form_boletim(), (0.5, 0.2), (0.5, 0.75), (0.8, 0.9))
_docseg_at(EXT_I, form_extrato(), (0.5, 0.15), (0.5, 0.6), (0.7, 0.8))
_docseg_at(ORG_I, form_organograma(), (0.5, 0.2), (0.5, 0.55), (1.0, 1.12))
_docseg_at(ANX_I, form_anexo(), (0.5, 0.25), (0.5, 0.6), (0.85, 0.95))
def VIS_PRANCH(tt, u):
    h, w = PRANCH.shape[:2]; s = W / w * 1.5; M = np.float32([[s, 0, W / 2 - 0.42 * w * s], [0, s, H / 2 - 0.68 * h * s]])
    return cv2.warpAffine(PRANCH, M, (W, H), borderValue=(12, 12, 14))

# o céu: a mancha sem estrelas (para crescer no fim)
_ceu = foto(CEU, 7.5, 0.85)
_lum = cv2.GaussianBlur(cv2.dilate(_ceu.mean(2), np.ones((9, 9))), (0, 0), 25)
_buraco = (_lum < np.percentile(_lum[:850], 18)).astype(np.float32); _buraco[880:] = 0
_maior = cv2.GaussianBlur(cv2.dilate(_buraco, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (170, 120))), (0, 0), 14)

# ================================================================== áudio
def montar_audio():
    rng = np.random.default_rng(7)
    mix = np.zeros(N, np.float32); VOZ = np.zeros(N, np.float32)
    def put(x, t, g=1.0, alvo=None):
        alvo = mix if alvo is None else alvo; i = int(t * SR); j = min(N, i + len(x))
        if j > i: alvo[i:j] += x[:j - i] * g
    def ruido(d, lo, hi): return filtro(rng.standard_normal(int(d * SR)).astype(np.float32), lo, hi)
    def clique(t, g=-6, d=0.012):
        n = int(d * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (0.002 * SR))
        put(norm(filtro(np.pad(c, (0, 2000)), 900, 9000)), t, db(g))
    def boom(t, g=-4):
        n = int(2.4 * SR); tt = np.arange(n) / SR; fr = 32 + 46 * np.exp(-tt * 3)
        s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 1.5) + ruido(2.4, 30, 400) / 3 * np.exp(-tt * 9); put(norm(s), t, db(g))
    def estatica(t, d=0.3, g=-10):
        s = ruido(d, 500, 9000) * np.exp(-np.arange(int(d * SR)) / (d * SR / 2.5)); put(norm(s), t, db(g))
    # a cama de sempre: o chiado da fita e o grave (nunca silêncio)
    tt = np.arange(N) / SR
    ph = np.cumsum(1 + 0.007 * np.sin(2 * np.pi * 0.37 * tt) + 0.003 * np.sin(2 * np.pi * 3.3 * tt)) / SR      # a fita oscila (wow/flutter, só no grave)
    dr = np.sin(2 * np.pi * 41.2 * ph) + 0.7 * np.sin(2 * np.pi * 41.9 * ph) + 0.5 * np.sin(2 * np.pi * 82.4 * ph)
    put(norm(sum(np.sin(2 * np.pi * 60 * h * tt) / h ** 1.5 for h in (1, 2, 3, 5))).astype(np.float32), 0, db(-43))   # zumbido da rede
    dr = dr.astype(np.float32) + filtro(rng.standard_normal(N).astype(np.float32), 50, 240) * 2.0
    put(norm(dr) * (0.75 + 0.25 * np.sin(2 * np.pi * tt / 47)).astype(np.float32), 0, db(-26))
    hiss = filtro(rng.standard_normal(N).astype(np.float32), 900, 7500); hiss = norm(hiss)
    cortes = np.ones(N, np.float32)
    for (t, fn, a, k) in AUD:
        if fn == "buraco": i = int(t * SR); cortes[i:i + int(a[0] * SR)] = 0.0
    put(hiss * cortes, 0, db(-36))
    for (t, fn, a, k) in sorted(AUD, key=lambda e: e[0]):
        if fn == "voz":
            v, g, osc = a; put(v, t, db(g))
            if osc: put(v, t, 1.0, VOZ)
        elif fn == "tecla": clique(t, -25 + rng.uniform(-3, 2), 0.006)
        elif fn == "maquina":
            clique(t, -15 + rng.uniform(-2, 2), 0.01); clique(t + 0.012, -24, 0.02)
        elif fn == "retorno":
            d = 0.35; s = ruido(d, 800, 5000) * np.linspace(1, 0.2, int(d * SR)); put(norm(s), t, db(-24)); clique(t + d, -12, 0.02)
            put(np.sin(2 * np.pi * 2400 * np.arange(int(0.25 * SR)) / SR).astype(np.float32) * np.exp(-np.arange(int(0.25 * SR)) / (0.05 * SR)), t + d, db(-28))
        elif fn == "boom": boom(t, a[0])
        elif fn == "corte": estatica(t, 0.18, -11); clique(t, -10)
        elif fn == "estatica": estatica(t, a[0], a[1])
        elif fn == "chiado":
            d, g = a; s = norm(ruido(d, 400, 5200)); s += (rng.random(len(s)) < 0.0015).astype(np.float32) * rng.standard_normal(len(s)).astype(np.float32) * 3
            s = norm(filtro(s, 300, 6000)) * np.interp(np.arange(len(s)) / SR, [0, .4, d - .5, d], [0, 1, 1, 0]).astype(np.float32); put(s, t, db(g))
        elif fn == "alerta":                       # parecido com alerta de TV, mas próprio e desafinado (não é o tom oficial)
            d = a[0]; x = np.arange(int(d * SR)) / SR
            s = (np.sin(2 * np.pi * 707 * x) + np.sin(2 * np.pi * 1043 * x + 0.3 * np.sin(2 * np.pi * 0.7 * x))) * 0.5
            put(norm(np.tanh(s * 1.5)) * np.interp(x, [0, .05, d - .1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-13))
        elif fn == "apagao":
            x = np.arange(int(1.2 * SR)) / SR
            hum = sum(np.sin(2 * np.pi * 60 * k_ * x) / k_ ** 1.2 for k_ in range(1, 9)); put(norm(hum).astype(np.float32) * np.exp(-x * 4).astype(np.float32), t - 1.0, db(-17))
            clique(t, -2, 0.03); boom(t, -6)
        elif fn == "chave": clique(t, -4, 0.02); clique(t + 0.03, -12, 0.01)
        elif fn == "fita":
            d = 1.2; put(norm(np.sin(2 * np.pi * 50 * np.arange(int(d * SR)) / SR) * 0.3 + ruido(d, 700, 3000)), t, db(-24)); clique(t, -6, 0.03)
        elif fn == "linha":
            x = np.arange(int(0.6 * SR)) / SR; put(norm(np.sin(2 * np.pi * 425 * x)).astype(np.float32) * 0.5, t - 0.2, db(-26)); clique(t + 0.35, -10)
        elif fn == "desliga": clique(t, -3, 0.03); estatica(t, 0.1, -12)
        elif fn == "ocupado":
            d = a[0]; x = np.arange(int(d * SR)) / SR; s = np.sin(2 * np.pi * 425 * x) * ((x % 0.5) < 0.25)
            put(filtro(s.astype(np.float32), 300, 3400) * np.interp(x, [0, d - 0.4, d], [1, 1, 0]).astype(np.float32), t, db(-17))
        elif fn == "papel": s = ruido(0.6, 1500, 9000) * np.exp(-np.arange(int(0.6 * SR)) / (0.15 * SR)); put(norm(s), t, db(-15))
        elif fn == "caneta":
            s = ruido(0.9, 2000, 8000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(int(0.9 * SR)) / SR)); put(norm(s), t, db(-25))
        elif fn == "impressora":
            d = a[0]; x = np.arange(int(d * SR)) / SR; s = ruido(d, 400, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * x)))
            put(norm(s), t, db(-24))
        elif fn == "obturador":
            clique(t, -6, 0.02); clique(t + 0.05, -12, 0.01); x = np.arange(int(0.9 * SR)) / SR
            put((np.sin(2 * np.pi * np.cumsum(2500 + 4500 * x / 0.9) / SR) * np.exp(-x * 3)).astype(np.float32), t + 0.08, db(-32))
        elif fn == "agudo":
            d = a[0]; x = np.arange(int(d * SR)) / SR; put((np.sin(2 * np.pi * 6900 * x) * np.interp(x, [0, 1, d - .3, d], [0, 1, 1, 0])).astype(np.float32), t, db(-40))
        elif fn == "sirene":
            d, g = a; x = np.arange(int(d * SR)) / SR; f0 = 450 + 250 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * x))
            put(filtro((np.sin(2 * np.pi * np.cumsum(f0) / SR)).astype(np.float32), 300, 2500) * np.interp(x, [0, 1, d - 1, d], [0, 1, 1, 0]).astype(np.float32), t, db(g))
        elif fn in ("bloop_grave", "tremor"):
            d, g = a; src = ler(SONS / ("bloop.wav" if fn == "bloop_grave" else "HarmonicTremor2006_215_09_20UsedOnBloopWebsite.wav"))
            src = np.tile(src, int(np.ceil(d * SR / len(src))))[:int(d * SR)]
            put(norm(filtro(src, 25, 900)) * np.interp(np.arange(int(d * SR)) / SR, [0, 2, d - 2, d], [0, 1, 1, 0]).astype(np.float32), t, db(g))
        elif fn == "contagem_perto":                # o eco da contagem ao contrário, chegando perto
            v = t_conta(fala("contagem", 4))[::-1]; d = a[0]; s = np.tile(v, int(np.ceil(d * SR / len(v))))[:int(d * SR)]
            put(s * np.interp(np.arange(len(s)) / SR, [0, d], [0.05, 1]).astype(np.float32), t, db(-20))
        elif fn == "neve":
            d = a[0]; put(norm(ruido(d, 200, 11000)) * np.interp(np.arange(int(d * SR)) / SR, [0, .03, d - .05, d], [0, 1, 1, 0]).astype(np.float32), t, db(-15))
        elif fn == "fita_para":
            x = np.arange(int(0.35 * SR)) / SR; f0 = 120 * (1 - x / 0.35) + 15
            put((np.sin(2 * np.pi * np.cumsum(f0) / SR) * (1 - x / 0.35)).astype(np.float32), t, db(-18))
        elif fn == "rebobina":
            d = a[0]; x = np.arange(int(d * SR)) / SR; f0 = 2600 + 1600 * np.sin(2 * np.pi * 7 * x) + 900 * x
            s = np.sin(2 * np.pi * np.cumsum(f0) / SR) * 0.5 + ruido(d, 1500, 9000) * 0.6
            put(norm(s.astype(np.float32)) * np.interp(x, [0, .05, d - .05, d], [0, 1, 1, 0]).astype(np.float32), t, db(-17))
        elif fn == "som_filme":
            d, arq, ss = a
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(d), "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
            s = np.frombuffer(raw, np.float32).copy()
            if len(s): put(norm(np.tanh(norm(filtro(s, 180, 5000)) * 1.5)), t, db(-9))
        elif fn == "stinger":
            estatica(t, 0.22, -5); x = np.arange(int(0.25 * SR)) / SR
            put((np.sin(2 * np.pi * 2970 * x) * np.exp(-x * 9)).astype(np.float32), t, db(-16)); boom(t, -9)
        elif fn == "sussurro":                      # vozes ao contrário, longe, ninguém sabe de quem
            src = [("contagem", 4), ("contagem", 1), ("operador", 4), ("enfermeira", 6)][int(t) % 4]
            v = filtro(fala(*src)[::-1], 450, 2600); v = norm(v) * (0.6 + 0.4 * np.sin(2 * np.pi * 6.5 * np.arange(len(v)) / SR)).astype(np.float32)
            v = v[:int(4.5 * SR)] * np.interp(np.arange(min(len(v), int(4.5 * SR))) / SR, [0, 1.2, 3.3, 4.5], [0, 1, 1, 0]).astype(np.float32)
            put(v, t, db(-23))
        elif fn == "numeros":                       # sinal de intervalo de estação de números (original, desafinado)
            notas = [523.0, 622.0, 587.0, 466.0, 523.0, 311.0]
            for j, fq in enumerate(notas):
                x = np.arange(int(0.42 * SR)) / SR; s = (np.sin(2 * np.pi * fq * 1.013 * x) + 0.3 * np.sin(2 * np.pi * fq * 2.02 * x)) * np.exp(-x * 5)
                put(norm(filtro(s.astype(np.float32), 300, 3500)), t + j * 0.45, db(-24))
        elif fn == "respiracao":
            for j in range(3):
                d = 1.3; x = np.arange(int(d * SR)) / SR; put(norm(ruido(d, 300, 2200)) * np.sin(np.pi * x / d).astype(np.float32) ** 2, t + j * 1.6, db(-27))
        elif fn == "modem":
            d = 0.9; x = np.arange(int(d * SR)) / SR; f0 = 1200 + 900 * np.sign(np.sin(2 * np.pi * 11 * x)) + 600 * np.sin(2 * np.pi * 3 * x)
            put(filtro((np.sin(2 * np.pi * np.cumsum(f0) / SR)).astype(np.float32), 300, 3400) * np.interp(x, [0, .05, d - .1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-25))
        elif fn == "agulha":                        # um apito agudo que cresce e some
            d = 3.0; x = np.arange(int(d * SR)) / SR
            put((np.sin(2 * np.pi * 7400 * x) * np.interp(x, [0, 2.6, 3.0], [0, 1, 0])).astype(np.float32), t, db(-34))
        elif fn == "batidas":                       # alguém batendo, longe
            for j, dt in enumerate((0, 0.42, 0.84, 2.3)):
                n = int(0.25 * SR); x = np.arange(n) / SR
                s = (np.sin(2 * np.pi * 70 * x) * 1.0 + ruido(0.25, 80, 900) * 0.6) * np.exp(-x * 28)
                put(norm(s.astype(np.float32)), t + dt, db(-11 if j < 3 else -15))
        elif fn == "para_tudo":
            i = int(t * SR); mix[i:] *= 0.0; clique(t, -8, 0.02)
            # o grave volta baixo logo depois (nunca silêncio total)
            put(norm(dr[i:]) * np.interp(np.arange(N - i) / SR, [0, 1.0, 2.0], [0, 0, 1]).astype(np.float32), t, db(-30))
            put(hiss[i:] * np.interp(np.arange(N - i) / SR, [0, 0.6, 1.5], [0, 0, 1]).astype(np.float32), t, db(-38))
    for q in QUEDAS:                                # a fita falha um instante
        i = int(q * SR); j = i + int(rng.uniform(0.06, 0.16) * SR); mix[i:j] *= 0.12; clique(q, -14, 0.008); clique(q + (j - i) / SR, -16, 0.008)
    pico = np.abs(mix).max(); mix = mix / pico * 0.93
    sf.write(str(E / "audio.wav"), mix, SR)
    np.save(E / "voz_osc.npy", (VOZ / (np.abs(VOZ).max() + 1e-9)).astype(np.float16))
    (E / "tempo.txt").write_text(f"{DUR:.3f}\n"); print(f"áudio: {DUR:.1f} s ({DUR / 60:.1f} min)")


# ================================================================== quadro
YYf, XXf = np.mgrid[0:H, 0:W].astype(np.float32)
NEVE = [np.random.default_rng(100 + i).random((H // 3, W // 3)).astype(np.float32) for i in range(10)]


def base_vis(t):
    for (a, b, fn) in reversed(VIS):
        if a <= t < b and fn is not None: return fn(t, (t - a) / max(1e-6, b - a))
    return np.full((H, W, 3), 5, np.float32)


def vhs(img, t, k, falha, rr):
    """o vídeo virou fita VHS e foi copiado de novo: resolução baixa, a cor vaza, linhas tremem, ruído de troca de cabeça embaixo"""
    img = cv2.resize(cv2.resize(img, (880, 660), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR)
    Y = img @ np.array([0.299, 0.587, 0.114], np.float32)
    cr = cv2.blur(img - Y[..., None], (31, 3)); cr = np.roll(cr, 7, axis=1)
    img = Y[..., None] + cr * 0.8                                                   # cor vazando, meio desbotada
    img = 13 + img * np.array([0.93, 0.95, 0.88], np.float32) * (1 + 0.035 * np.sin(t * 23) * np.sin(t * 3.7))
    # linhas tremendo
    on = cv2.GaussianBlur(rr.normal(0, 1, (H, 1)).astype(np.float32), (1, 0), sigmaX=0, sigmaY=6).ravel() * 9 + np.sin(YYf[:, 0] / 37 + t * 2) * 0.8
    tr_ = 0.0
    for (a, d_) in TRACK:
        if a <= t < a + d_: tr_ = max(tr_, np.sin(np.pi * (t - a) / d_))
    if tr_ > 0:                                                                     # tracking ruim: uma faixa rolando
        yc = int((H + 200) * ((t * 0.6) % 1)) - 100; faixa = np.exp(-((YYf[:, 0] - yc) / 45) ** 2)
        on += faixa * rr.normal(0, 60, H).astype(np.float32) * tr_
    on[-22:] += 38 + rr.normal(0, 8, 22)                                            # troca de cabeça
    img = cv2.remap(img, XXf + on[:, None], YYf, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img[-22:] = img[-22:] * 0.6 + rr.normal(120, 60, (22, W, 1)).astype(np.float32) * 0.4
    if tr_ > 0:
        yc = int((H + 200) * ((t * 0.6) % 1)) - 100
        for _ in range(int(40 * tr_)):
            y = int(np.clip(yc + rr.normal(0, 30), 0, H - 3)); x = int(rr.integers(0, W - 300)); img[y:y + 2, x:x + int(rr.integers(40, 300))] = 235
    for _ in range(int(rr.integers(0, 4))):                                         # dropouts (pontos sem fita)
        y = int(rr.integers(0, H - 2)); x = int(rr.integers(0, W - 200)); img[y:y + 2, x:x + int(rr.integers(15, 160))] = 225
    g = cv2.resize(GRAO[k % 8], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    img = img * LINHAS * VIN + g * 9.0
    if falha > 0:
        for _ in range(int(3 + 6 * falha)):
            y = rr.integers(0, H - 60); hh = rr.integers(8, 60); dx = int(rr.integers(-90, 90) * falha)
            img[y:y + hh] = np.roll(img[y:y + hh], dx, axis=1)
        img[..., 0] = np.roll(img[..., 0], int(14 * falha), axis=1); img[..., 2] = np.roll(img[..., 2], -int(14 * falha), axis=1)
    return img


GRAO = [np.random.default_rng(i).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for i in range(8)]
LINHAS = (1 - 0.09 * ((np.arange(H) % 4) < 2)).astype(np.float32)[:, None, None]
yy, xx = np.mgrid[0:H, 0:W]
VIN = (1 - 0.5 * np.clip(((xx - W / 2) / W) ** 2 * 2.0 + ((yy - H / 2) / H) ** 2 * 1.8, 0, 1)).astype(np.float32)[..., None]
VOZO = None


def quadro(k):
    global VOZO
    t = k / FPS; img = np.full((H, W, 3), 5, np.float32); rr = np.random.default_rng(k)
    img = base_vis(t)
    tipo, ia, ib = em_interr(t)
    if tipo == "semsinal":                                                    # chuvisco
        n = cv2.resize(NEVE[k % 10], (W, H), interpolation=cv2.INTER_NEAREST) * 230
        img = np.repeat((n * (0.75 + 0.25 * np.sin(YYf / 3 + t * 40)))[..., None], 3, 2)
    elif tipo == "rew":                                                       # rebobinando: o que já passou, de trás pra frente
        ref = ia
        while any(abs(b_ - ref) < 1e-6 for (a_, b_, _t, _x) in INTERR): ref = [a_ for (a_, b_, _t, _x) in INTERR if abs(b_ - ref) < 1e-6][0]
        img = base_vis(max(0.0, ref - 0.5 - 7.0 * (t - ia)))
        for j in range(3):
            yc = int(((t * 1.7 + j / 3) % 1) * H); img[max(0, yc - 30):yc + 30] = np.roll(img[max(0, yc - 30):yc + 30], 120, axis=1) * 0.5 + 90
    elif tipo == "nota":
        img = np.full((H, W, 3), (18, 28, 140), np.float32)                   # a tela azul do videocassete
    if CEU_FIM[0] <= t < CEU_FIM[1]:                                          # o buraco maior no fim
        u = (t - CEU_FIM[0]) / (CEU_FIM[1] - CEU_FIM[0]); m = _maior * min(1, u * 1.4)
        z = 1.05 + 0.07 * u * u * (3 - 2 * u); M = np.float32([[z, 0, W / 2 - 0.55 * W * z], [0, z, H / 2 - 0.45 * H * z]])
        img = img * (1 - cv2.warpAffine(m, M, (W, H))[..., None] * 0.97)
    for (a, n, txt) in SUBL:                                                  # a frase de poucos quadros
        if a <= t < a + n / FPS:
            img = np.full((H, W, 3), 3, np.float32); ft = F("ExtraBold", 96 if len(txt) < 16 else 66)
            c = Image.fromarray(img.astype(np.uint8)); dc = ImageDraw.Draw(c); centro(dc, txt, ft, H / 2 - 60, VERM if rr.random() < .5 else BR, False)
            img = np.asarray(c).astype(np.float32)
    for (a, n, nome) in FLAG:                                                 # o flagra: poucos quadros
        if a <= t < a + n / FPS:
            img = enq(foto(nome, 0.9), 0.5, 0.45, 1.05) * (0.7 + 0.3 * rr.random())
    # osciloscópio
    for (a, b, rot) in OSC + [(LIG[0], LIG[1], "CENTRAL 190 / GRAVAÇÃO 00:02:47")]:
        if a <= t < b:
            if VOZO is None: VOZO = np.load(E / "voz_osc.npy").astype(np.float32)
            i = int(t * SR); jan = VOZO[max(0, i - 2000): i + 2000]
            if len(jan) < 4000: jan = np.pad(jan, (0, 4000 - len(jan)))
            y = jan[::10][:400] * 2.6 + rr.normal(0, 0.01, 400)
            base = 0.62 if rot.startswith("CENTRAL") else 0.5
            pts = np.stack([np.linspace(160, W - 160, 400), H * base - np.clip(y, -1, 1) * 200], 1).astype(np.int32)
            cam = np.zeros((H, W), np.float32); cv2.polylines(cam, [pts], False, 1.0, 6, cv2.LINE_AA)
            glow = cv2.GaussianBlur(cam, (0, 0), 12)
            dim = 0.45 if not rot.startswith("CENTRAL") else 1.0
            img = img * (dim if not rot.startswith("CENTRAL") else 1.0)
            for c, f_ in enumerate((0.45, 1.0, 0.65)): img[..., c] += (glow * 110 + cam * 200) * f_
            break
    # tratamento de fita
    falha = 0.0
    for (a, b, fn) in VIS:
        if 0 <= t - a < 0.18: falha = max(falha, 1 - (t - a) / 0.18)
    for (a, b) in FALHAS:
        if a <= t < b: falha = max(falha, 0.6 + 0.4 * rr.random())
    if tipo in ("semsinal", "rew"): falha = max(falha, 0.5)
    # camadas de texto
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for (a, b, fn) in OV:
        if a <= t < b: fn(d, t, (t - a) / max(1e-6, b - a))
    for (a, b, rot) in OSC:
        if a <= t < b:
            d.text((160, 200), "ÁUDIO RECUPERADO", font=F("Bold", 40), fill=VERDE + (255,)); d.text((160, 252), rot, font=F("Medium", 30), fill=(170, 190, 175, 255))
    if LIG[0] <= t < LIG[1]:
        d.text((160, 160), "CENTRAL 190 · LIGAÇÃO RECEBIDA", font=F("Bold", 40), fill=VERDE + (255,))
        s = 2 * 60 + 47 + (t - LIG[0]); d.text((160, 215), f"00:{int(s // 60):02d}:{int(s % 60):02d}", font=F("Bold", 64), fill=(235, 235, 230, 255))
    for (a, b, rot) in FITA:
        if a <= t < b:
            s = t - a; d.text((W - 640, 100), f"● {rot}", font=F("Medium", 26), fill=(230, 80, 80, 230))
            d.text((W - 640, 138), f"CONTADOR {int(s * 3.1) % 10000:04d}", font=F("Medium", 26), fill=(220, 220, 215, 220))
    if BABA[0] <= t < BABA[1]: d.text((W - 360, H - 120), "00:02:47", font=F("Bold", 54), fill=(235, 235, 235, 255)); d.text((80, 60), "CAM 1  IR", font=F("Bold", 40), fill=(235, 235, 235, 255))
    hud(d, t)
    a = np.asarray(cam).astype(np.float32); al = a[..., 3:4] / 255
    img = img * (1 - al) + a[..., :3] * al
    img = vhs(img, t, k, falha, rr)                                           # o texto também está gravado na fita
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam); legenda(d, t)   # a legenda fica limpa
    a = np.asarray(cam).astype(np.float32); al = a[..., 3:4] / 255
    img = img * (1 - al) + a[..., :3] * al
    return np.clip(img, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    if "--audio" in sys.argv: montar_audio()
    elif "--quadros" in sys.argv:
        for x in sys.argv[sys.argv.index("--quadros") + 1:]:
            cv2.imwrite(str(E / f"q_{x}.jpg"), cv2.cvtColor(quadro(int(float(x) * FPS)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 80])
    elif "--render" in sys.argv:
        i = sys.argv.index("--render"); K, NP = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        nq = int(DUR * FPS); a, b = nq * K // NP, nq * (K + 1) // NP
        out = E / f"v_{K}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p", "-g", "60", str(out)], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(quadro(k).tobytes())
            if (k - a) % 600 == 0: print(f"[{K}] {k - a}/{b - a}", flush=True)
        p.stdin.close(); p.wait(); print(f"[{K}] pronto {a}-{b}", flush=True)
    else:
        print(f"duração {DUR:.1f} s = {DUR / 60:.2f} min")
