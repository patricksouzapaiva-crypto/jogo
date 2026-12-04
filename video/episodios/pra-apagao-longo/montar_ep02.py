"""ARQUIVOS DA CUSTÓDIA #2 · "PRA-034 · OS QUE SEGURAM" (roteiro aprovado 04/12) — montagem 1920×1080.
Parte 1: as 9 fitas de microcassete da Neide (o acontecimento). Parte 2: o "Protocolo de Convivência nº 34", o vídeo
de integração deles (o estudo da raça: ficha, anatomia, a casca, os 12 erros de disfarce, preferências, conduta).
Vozes: vozes_ep02.py → /tmp/claude-0/pra-longo/ep02/vozes/ (a voz que conta vem do EP01). Imagens E01–E24 do usuário.
Mesma linguagem da v2 do EP01 (fita vazada, interrupções, notas, sons estranhos). Nunca silêncio.

Uso:
  python3 montar_ep02.py --audio                 → ep02/audio.m4a (+ voz_osc.npy, tempo.txt)
  python3 montar_ep02.py --quadros 12 300 ...    → ep02/q_<t>.jpg (conferência)
  python3 montar_ep02.py --render K N            → previas/custodia_ep02/Custodia_EP02_parte0K.mp4 (já com o áudio;
                                                   o disco está curto: as partes saem direto, sem pedaços intermediários)
Mídia fora do git (/tmp/claude-0/pra-longo/)."""
import subprocess, sys, textwrap
from pathlib import Path
import cv2, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont

P = Path("/tmp/claude-0/pra-longo"); E = P / "ep02"; VZ = E / "vozes"; IM = E / "imgs/16x9_LONGO"
FIL = P / "reais/filmes"; FIL2 = P / "reais/filmes2"; DOC = E / "docs"; SONS = P / "reais/sons"
W, H, FPS, SR = 1920, 1080, 30, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
MAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)       # máquina de escrever
SERIF = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", t)
BR, VERM, VERDE, CINZA = (238, 236, 228), (226, 32, 32), (120, 255, 170), (165, 165, 160)

# ================================================================== falas (texto certo do roteiro, para a legenda)
sys.argv_ = sys.argv; sys.argv = ["x"]
_ns = {}; exec(open(Path(__file__).parent / "vozes_ep02.py").read().split("def chamar")[0], _ns); sys.argv = sys.argv_
FALAS = {k: v[2] for k, v in _ns["PAPEIS"].items()}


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
        v = ler((P / "ep01/vozes" if papel == "contagem" else VZ) / f"fala_{papel}_{n:02d}.wav")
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
    elif tipo == "integ":
        integ_seg(t, t + d, cartela_integ(["SEJA BEM-VINDO", "À SUA NOVA CASCA!"])); aud(t, "jingle_curto", d)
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


# ================================================================== EP02: tratamentos e peças novas
def t_micro(v):                                   # microcassete: banda estreita, saturado
    v = filtro(v, 300, 3700); return norm(np.tanh(norm(v) * 1.9))
def t_longe(v):                                   # alguém longe do gravador, numa sala grande
    v = filtro(v, 260, 2600)
    ir = np.random.default_rng(3).standard_normal(int(0.9 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.9 * SR)) / (0.22 * SR))
    return norm(0.45 * v + norm(fftconvolve(v, ir)[:len(v)].astype(np.float32)))
def t_perto(v): return norm(filtro(v, 90, 7200))   # perto demais do microfone
def t_integ(v):                                    # som de VHS de treinamento
    v = filtro(v, 140, 7000); return norm(np.tanh(norm(v) * 1.25))


INTER = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/inter/Inter-Bold.ttf", t) if Path("/usr/share/fonts/truetype/inter/Inter-Bold.ttf").exists() else F("Bold", t)
CANETA = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", t)
P29 = str(P / "imgs/16x9_LONGO/P29_Que_Seguram_16x9.jpg")


# ------------------------------------------------------------------ o vídeo de integração (anos 80): cartelas pastel
def logo(d, cx, cy, r, cor=(40, 90, 120)):
    """logo inventado: uma mão em concha segurando uma esfera"""
    d.ellipse((cx - r * 0.55, cy - r * 1.05, cx + r * 0.55, cy - r * 0.0), fill=cor)
    d.arc((cx - r, cy - r * 0.9, cx + r, cy + r * 0.6), 20, 160, fill=cor, width=max(4, int(r * 0.16)))
    for k in (-0.62, -0.25, 0.12, 0.5):
        d.line((cx + r * k, cy + r * 0.35, cx + r * (k + 0.05), cy - r * 0.1), fill=cor, width=max(3, int(r * 0.12)))


def cartela_integ(linhas, cores=((255, 214, 226), (196, 236, 232)), destaque=None, sub=None):
    """devolve np RGB: fundo em degradê pastel, logo, título grande; parece videocassete de RH"""
    a = np.linspace(0, 1, H)[:, None, None]; c0 = np.array(cores[0], np.float32); c1 = np.array(cores[1], np.float32)
    base = (c0 * (1 - a) + c1 * a) * np.ones((H, W, 3), np.float32)
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle((0, H - 120, W, H), fill=(40, 90, 120)); d.text((80, H - 92), "PROTOCOLO DE CONVIVÊNCIA Nº 34  ·  USO INTERNO  ·  CASTA 2", font=INTER(38), fill=(240, 240, 235))
    logo(d, 1700, 200, 90)
    y = (H - 120) / 2 - 70 * len(linhas)
    for i, l in enumerate(linhas):
        f = INTER(110 if i == 0 else 64); cor = (40, 90, 120) if i == 0 else (90, 70, 110)
        if destaque and i == destaque[0]: cor = destaque[1]
        w = d.textlength(l, font=f); d.text(((W - w) / 2 + 4, y + 4), l, font=f, fill=(255, 255, 255)); d.text(((W - w) / 2, y), l, font=f, fill=cor)
        y += 150 if i == 0 else 95
    if sub: w = d.textlength(sub, font=INTER(40)); d.text(((W - w) / 2, y + 30), sub, font=INTER(40), fill=(120, 110, 130))
    return np.asarray(im).astype(np.float32)


def integ_seg(t0, t1, arr):
    def fn(t, u): return arr
    vis(t0, t1, fn)


def saturado(nome, s=1.45):
    im = foto(nome); y = im.mean(2, keepdims=True); return np.clip(y + (im - y) * s, 0, 255) * 1.06


def caneta(t0, t1, texto, x, y, ang=-3, tam=58, sub=0):
    """anotação de C. à caneta vermelha, por cima do vídeo/foto"""
    f = CANETA(tam); w = int(f.getlength(texto)) + 40; h = int(tam * 1.5) + 30
    L = Image.new("L", (w, h), 0); dl = ImageDraw.Draw(L); dl.text((20, 6), texto, font=f, fill=255)
    for k in range(sub): dl.line((20, int(tam * 1.25) + 6 + k * 9, w - 20, int(tam * 1.25) + 2 + k * 9), fill=255, width=4)
    L = L.rotate(ang, expand=True, resample=Image.BICUBIC)
    def fn(d, t, u):
        n = int(min(1, (t - t0) / 0.9) * L.size[0])                        # escrevendo da esquerda pra direita
        if n <= 0: return
        m = L.crop((0, 0, n, L.size[1])); tinta = Image.new("RGBA", m.size, (235, 40, 36, 255))
        sombra = Image.fromarray((np.clip(cv2.GaussianBlur(np.asarray(m).astype(np.float32), (0, 0), 7) * 2.2, 0, 255) * 0.8).astype(np.uint8))
        d._image.paste(Image.new("RGBA", m.size, (0, 0, 0, 255)), (int(x), int(y)), sombra)
        d._image.paste(tinta, (int(x), int(y)), m)
    ov(t0, t1, fn); aud(t0 + 0.05, "caneta")


def rotulos(t0, t1, itens):
    """legendas numeradas da prancha (coordenadas da tela, prancha em z=1): (t_aparece, (px,py), (tx,ty), texto)"""
    def fn(d, t, u):
        for (ta, (px, py), (tx, ty), txt) in itens:
            if t < ta: continue
            al = int(255 * min(1, (t - ta) / 0.4)); f = MAQ(30)
            lx = tx + (d.textlength(txt, font=f) + 10 if tx < px else -10)
            d.line((px, py, lx, ty + 18), fill=(70, 45, 30, al), width=3); d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(150, 30, 25, al))
            d.rectangle((tx - 8, ty - 4, tx + d.textlength(txt, font=f) + 8, ty + 40), fill=(222, 205, 168, int(al * 0.85)))
            d.text((tx, ty), txt, font=f, fill=(55, 35, 25, al))
    ov(t0, t1, fn)


CCTV = []                                                  # (t0, t1, rótulo, relógio no início (s), saltos [(t, +s)])
def cctv(t0, t1, rot, rel, saltos=()): CCTV.append((t0, t1, rot, rel, tuple(saltos)))


def circulo(t0, t1, box, cor=(215, 30, 30)):
    def fn(d, t, u):
        if t - t0 > 0.4: d.ellipse(box, outline=cor + (255,), width=6)
    ov(t0, t1, fn); aud(t0 + 0.4, "caneta")


def dois(a, b, f1, f2, frac=0.5):
    """uma fala longa com duas imagens"""
    m = a + (b - a) * frac; f1(a, m); f2(m, b)


# ================================================================== documentos inventados (PIL)
def form_ficha_rh():
    pap = papel(1500, 1100, (236, 233, 222), 31); d = ImageDraw.Draw(pap); f = MAQ(34)
    d.text((60, 50), "HOSPITAL REGIONAL DE IPÊ BRANCO · RECURSOS HUMANOS", font=MAQ(38), fill=(40, 40, 60))
    d.text((60, 110), "FICHA FUNCIONAL · ENFERMAGEM · PLANTÃO NOTURNO", font=f, fill=(40, 40, 60))
    cr = cv2.cvtColor(cv2.imread(str(IM / "E15_O_cracha_16x9.jpg")), cv2.COLOR_BGR2GRAY)
    cr = cr[60:1020, 640:1280]; cr = cv2.resize(cr, (330, 495))
    pap.paste(Image.fromarray(cr).convert("RGB"), (1100, 200)); d.rectangle((1100, 200, 1430, 695), outline=(60, 60, 60), width=3)
    for i, (k, v) in enumerate((("NOME", "IRENE"), ("SETOR DE ORIGEM", "—"), ("ADMISSÃO", "██/██/20██"), ("REGISTRO", "████████"),
                                ("FALTAS", "0"), ("ATESTADOS", "0"), ("FÉRIAS", "nunca tirou"))):
        y = 200 + i * 78; d.text((60, y), f"{k}:", font=f, fill=(40, 40, 60)); d.text((470, y), v, font=MAQ(36), fill=(30, 30, 90))
        if k == "NOME": tarja(d, (620, y - 2, 1000, y + 42))
    d.text((60, 800), "OBS. DA CHEFIA:", font=f, fill=(40, 40, 60))
    d.text((60, 860), "exemplar. os pacientes dela dormem a noite toda.", font=MAQ(34), fill=(30, 30, 90))
    d.rectangle((60, 960, 560, 1050), outline=(140, 30, 30), width=5); d.text((85, 980), "SEM PENDÊNCIAS", font=MAQ(44), fill=(140, 30, 30))
    return mesa(pap, -1.2)


def form_planta():
    pap = papel(1700, 1200, (214, 226, 236), 37); d = ImageDraw.Draw(pap); f = MAQ(30)
    d.text((60, 40), "HOSPITAL REGIONAL DE IPÊ BRANCO · PLANTA DE CORTE · BLOCO A", font=MAQ(36), fill=(30, 50, 90))
    x0, x1, yb = 300, 1300, 1120
    for i in range(11):
        y = yb - (i + 1) * 88; d.rectangle((x0, y, x1, y + 88), outline=(30, 50, 110), width=3)
        d.text((x1 + 30, y + 26), f"{i + 1:>2}º PAVIMENTO", font=f, fill=(30, 50, 110))
    d.text((x0, yb - 11 * 88 - 60), "COBERTURA", font=f, fill=(30, 50, 110))
    d.text((60, yb - 4), "TÉRREO", font=f, fill=(30, 50, 110))
    d.line((x0 - 60, yb - 11 * 88, x0 - 60, yb), fill=(30, 50, 110), width=2); d.text((40, 520), "11 PAV.", font=f, fill=(30, 50, 110))
    return mesa(pap, 0.8)


def form_ficha_34():
    pap = papel(1400, 1500, (240, 236, 226), 41); d = ImageDraw.Draw(pap); f = MAQ(36)
    d.text((60, 50), "PROTOCOLO DE CONVIVÊNCIA Nº 34", font=MAQ(46), fill=(30, 30, 30)); d.text((60, 115), "34.1 · FICHA", font=f, fill=(30, 30, 30))
    d.line((60, 170, 1340, 170), fill=(60, 60, 60), width=2)
    linhas = [("NOME ENTRE ELES", "OS QUE SEGURAM"), ("CASTA", "2 (abaixo dos Antigos)"), ("FUNÇÃO", "cuidar do corpo do rebanho"),
              ("", "até a hora."), ("ONDE", "hospitais, plantões, UTIs,"), ("", "ambulâncias. de madrugada."),
              ("QUANTOS", "1 PARA CADA ███ FUNCIONÁRIOS"), ("QUANTO VIVEM", "até a casca gastar.")]
    for i, (k, v) in enumerate(linhas):
        y = 220 + i * 90
        if k: d.text((60, y), f"{k}:", font=f, fill=(30, 30, 30))
        d.text((520, y), v, font=f, fill=(20, 20, 80))
    d.text((520, 220 + 6 * 90 + 50), "melhor você não saber.", font=CANETA(54), fill=(200, 30, 30))
    d.text((120, 1120), "os de branco.", font=CANETA(70), fill=(200, 30, 30)); d.line((120, 1210, 560, 1200), fill=(200, 30, 30), width=4)
    tarja(d, (900, 1380, 1340, 1440))
    return mesa(pap, 1.0)


def form_preferencias():
    pap = papel(1400, 1600, (240, 236, 226), 43); d = ImageDraw.Draw(pap); f = MAQ(36)
    d.text((60, 50), "34.5 · PREFERÊNCIAS (NÃO DEMONSTRAR)", font=MAQ(44), fill=(30, 30, 30)); d.line((60, 115, 1340, 115), fill=(60, 60, 60), width=2)
    itens = ["salas mornas e fechadas", "luz fluorescente", "corredores compridos", "plantão da madrugada",
             "quarto 12 · leito 12 · 12º andar", "relógios de ponteiro (o segundo)", "cheiro de recém-nascido", "música de sala de espera",
             "gente dormindo (olhar da porta)"]
    for i, it in enumerate(itens): d.text((80, 170 + i * 110), f"[ ] {it}", font=f, fill=(20, 20, 80))
    d.text((760, 170 + 6 * 110 + 4), "não pense muito nisso", font=CANETA(46), fill=(200, 30, 30))
    d.text((80, 1220), "a musiquinha do vídeo é a preferida deles.", font=CANETA(52), fill=(200, 30, 30))
    return mesa(pap, -0.9)


def comparacao():
    """o crachá (2020) ao lado da foto de 1974: tarja nos olhos, a mesma pinta"""
    a = foto("E15_O_cracha_16x9.jpg"); b = foto("E08_A_inauguracao_de_1974_16x9.jpg")
    A = cv2.resize(a[120:960, 650:1270], (760, 1030)); B = cv2.resize(b[330:640, 1290:1530], (760, 1030))
    B = np.repeat(B.mean(2, keepdims=True), 3, 2) * np.array([1.0, 0.96, 0.86])
    out = np.full((H, W, 3), 14, np.float32); out[25:1055, 140:900] = A; out[25:1055, 1020:1780] = B
    c = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(c)
    d.rectangle((250, 330, 790, 420), fill=(10, 10, 10)); d.rectangle((1130, 300, 1670, 400), fill=(10, 10, 10))
    for cx, cy in ((600, 560), (1480, 520)):
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(40, 30, 28))
    d.text((150, 1000), "CRACHÁ · 2020", font=F("Bold", 34), fill=(235, 235, 230)); d.text((1030, 1000), "JORNAL · 1974", font=F("Bold", 34), fill=(235, 235, 230))
    return np.asarray(c).astype(np.float32)


def ano_lado(a_nome, b_nome, ra, rb):
    """1974 e 2019 lado a lado, recortes ra/rb = (y0,y1,x0,x1)"""
    a = foto(a_nome); b = foto(b_nome)
    A = cv2.resize(a[ra[0]:ra[1], ra[2]:ra[3]], (900, 1000)); B = cv2.resize(b[rb[0]:rb[1], rb[2]:rb[3]], (900, 1000))
    A = np.repeat(A.mean(2, keepdims=True), 3, 2)
    out = np.full((H, W, 3), 12, np.float32); out[40:1040, 40:940] = A; out[40:1040, 980:1880] = B
    return out


# ================================================================== O ROTEIRO
def T_(x): global T; T = x; return x


def bloco_voz(t, papel_, ns, trat, imagens, gap=1.1, quem=None, g=-3, oscil=False):
    for i, n in enumerate(ns):
        d = len(fala(papel_, n)) / SR; t0 = t; t1 = t + d + gap
        if imagens and imagens[i]: imagens[i](t0, t1)
        voz(t, papel_, n, trat, g=g, quem=quem, oscil=oscil); t = t1
    return t


def IMG(nome, **k): return lambda a, b: img_seg(a, b, nome, **k)
FITA, FLAG, OSC, FALHAS = [], [], [], []
LIG = [-9.0, -8.0]; BABA = (-9.0, -8.0); CEU_FIM = (-9.0, -8.0)
FIL2 = P / "reais/filmes2"


def gravador(t, rot, d):
    """uma fita de microcassete: o clique, o motor, o rótulo e o contador"""
    aud(t, "gravador"); FITA.append((t, t + d, rot))


MARCAS = [(0.0, "A fita")]
# ---------------- 0:00 ABERTURA FRIA
t = interr(0.5, "nota", 8.0, "[nota de quem digitalizou: essa fita chegou dentro de uma caixa de luvas de procedimento. tamanho P. lacrada. não tinha remetente.]")
aud(t, "corte"); aud(t, "monitor", 9.5, -27)
E01 = "E01_O_corredor_as_3h12_16x9.jpg"
img_seg(t, t + 5.6, E01, z=(2.6, 2.7), c0=(0.72, 0.6), c1=(0.71, 0.6), brilho=0.9)
cctv(t, t + 9.6, "CAM 04 · 4º ANDAR · CORREDOR B", 3 * 3600 + 11 * 60 + 57, saltos=[(t + 5.6, 2.0)])
FALHAS.append((t + 5.5, t + 5.85)); aud(t + 5.6, "stinger")
img_seg(t + 5.6, t + 7.3, E01, z=(1.0, 1.04), brilho=1.0)                      # a fita pula: a sombra tem quatro braços
FALHAS.append((t + 7.2, t + 7.6)); aud(t + 7.3, "corte")
img_seg(t + 7.3, t + 9.6, E01, z=(2.7, 2.75), c0=(0.735, 0.6), brilho=0.9); t += 9.6
t = interr(t, "semsinal", 0.9)
aud(t, "boom", -5); preto(t, t + 13.4)
card(t + 0.3, t + 4.3, ["ESTA FITA TEM DUAS PARTES."], tam=62, ult=BR)
card(t + 4.5, t + 8.7, ["A PRIMEIRA FOI GRAVADA", "POR UMA DE NÓS."], tam=60, ult=BR)
card(t + 8.9, t + 13.4, ["A SEGUNDA NÃO FOI", "FEITA PRA GENTE."], tam=64); t += 13.4
subl(t + 0.1, 3, "VOCÊ DORMIU BEM?"); t += 0.6
aud(t, "boom", -4); preto(t, t + 8.5)
def titulo(d, tt, u):
    centro(d, "ARQUIVOS DA CUSTÓDIA", F("ExtraBold", 104), 360, BR)
    if u > 0.12: centro(d, "#2 · PRA-034 · OS QUE SEGURAM", F("Bold", 58), 510, VERM)
    if u > 0.3: centro(d, "QUEM SABE, PESA.", F("Medium", 34), 630, CINZA, False)
ov(t, t + 8.5, titulo); t += 8.5
aud(t, "boom", -6); preto(t, t + 9.6)
card(t + 0.4, t + 4.6, ["ELES CUIDAM DE VOCÊ."], tam=64, ult=BR)
card(t + 4.8, t + 9.6, ["COM MUITO CUIDADO."], tam=70, cor=VERM, ult=VERM); t += 9.8
t = interr(t, "semsinal", 1.2)

# ---------------- PARTE 1 · O DIÁRIO DA NEIDE
MARCAS.append((t, "Parte 1 · O diário da Neide"))
aud(t, "corte"); aud(t, "monitor", 30, -30)
img_seg(t, t + 7.5, "E02_A_copa_e_o_gravador_16x9.jpg", z=(1.0, 1.1), brilho=0.85)
card(t + 0.3, t + 7.3, ["PARTE 1 · O DIÁRIO DA NEIDE", "TÉCNICA DE ENFERMAGEM · PLANTÃO NOTURNO"], tam=54, y=780, fundo=False, ult=VERDE); t += 7.5
img_seg(t, t + 6.5, "E02_A_copa_e_o_gravador_16x9.jpg", z=(1.25, 1.35), c0=(0.47, 0.42), brilho=0.7)
card(t + 0.3, t + 6.3, ["9 fitas de microcassete.", "Gravadas nos 9 plantões depois do apagão."], tam=50, y=820, fundo=False, ult=BR); t += 6.8

def fita(t, n, rot_extra=""):
    card(t + 0.2, t + 2.6, [f"FITA {n}"], tam=46, y=150, fundo=False, ult=BR, peso="Bold", vel=24, erro=False)
    gravador(t, f"MICROCASSETE · FITA {n} · LADO A", 0)
    return t + 0.7

def fecha_fita(t0, t): FITA[-1] = (t0, t, FITA[-1][2])

# FITA 1
t0 = t; t = fita(t, 1)
t = bloco_voz(t, "neide_a", [1], t_micro, [IMG("E03_O_leito_12_16x9.jpg", z=(1.0, 1.12), c0=(0.35, 0.6), brilho=0.8)], gap=0.8)
img_seg(t, t + 5.0, "E03_O_leito_12_16x9.jpg", z=(1.3, 1.4), c0=(0.3, 0.62), brilho=0.55)
card(t + 0.3, t + 4.8, ["LEITO 12.", "ALTA EM 4 DIAS."], tam=60, y=760, fundo=False); t += 5.2; fecha_fita(t0, t)
# FITA 2
t0 = t; t = fita(t, 2)
t = bloco_voz(t, "neide_a", [2], t_micro, [lambda a, b: dois(a, b, IMG("E02_A_copa_e_o_gravador_16x9.jpg", z=(1.1, 1.2), brilho=0.7),
                                                             IMG("E22_A_cabeca_inclinada_16x9.jpg", z=(1.0, 1.08), brilho=0.8), 0.45)], gap=0.4)
img_seg(t, t + 3.6, "E22_A_cabeca_inclinada_16x9.jpg", z=(1.1, 1.25), c0=(0.47, 0.55), brilho=0.6)
voz(t + 0.6, "irene", 1, t_longe, g=-15, leg=True, quem="AO FUNDO"); t += 3.8; fecha_fita(t0, t)
# FITA 3 (e a fita rebobina sozinha)
t0 = t; t = fita(t, 3); t3 = t
t = bloco_voz(t, "neide_a", [3], t_micro, [IMG("E04_A_mao_16x9.jpg", z=(1.0, 1.15), c0=(0.6, 0.45))], gap=0.3)
card(t, t + 4.2, ["TEMPERATURA DA MÃO:", "A MESMA DO AMBIENTE."], tam=56, ult=BR); img_seg(t, t + 4.2, "E04_A_mao_16x9.jpg", z=(1.2, 1.25), c0=(0.7, 0.4), brilho=0.5); t += 4.4
fecha_fita(t0, t)
t = interr(t, "rew", 1.5)
t0 = t; gravador(t, "MICROCASSETE · FITA 3 · LADO A", 0)
img_seg(t, t + 12.5, "E04_A_mao_16x9.jpg", z=(1.3, 1.6), c0=(0.68, 0.42), brilho=0.65)
tv = voz(t + 0.3, "neide_a", 3, t_micro, leg=True)
voz(t + 1.2, "contagem", 1, t_conta, g=-15, leg=False); subl(t + 5.5, 2, "3 · 1 · 2")
card(tv + 0.2, tv + 3.0, ["Ouviu?"], tam=58, ult=BR, fundo=False, y=860, erro=False); t = tv + 3.2; fecha_fita(t0, t)
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
# FITA 4
t0 = t; t = fita(t, 4)
t = bloco_voz(t, "neide_a", [4], t_micro, [IMG("E22_A_cabeca_inclinada_16x9.jpg", z=(1.0, 1.35), c0=(0.44, 0.55), brilho=0.9)], gap=0.6)
cctv(t0 + 0.7, t, "CAM 02 · 4º ANDAR · LEITOS 10-14", 2 * 3600 + 47 * 60 + 10)
fecha_fita(t0, t)
# FITA 5
MARCAS.append((t, "Fita 5 · A foto de 1974"))
t0 = t; t = fita(t, 5)
RH_I = None
def RH(a, b):
    global RH_I; doc_seg(a, b, None, c0=(0.5, 0.25), c1=(0.6, 0.5), z=(1.0, 1.15)); RH_I = len(VIS) - 1
COMP = comparacao()
t = bloco_voz(t, "neide_a", [5], t_micro, [lambda a, b: dois(a, b, RH, lambda a2, b2: vis(a2, b2, lambda tt, u: COMP), 0.42)], gap=0.8)
circulo(t - 7.5, t + 0.5, (560, 520, 640, 600)); circulo(t - 6.6, t + 0.5, (1440, 480, 1520, 560))
fecha_fita(t0, t)
t = interr(t, "semsinal", 1.0)
# FITA 6
t0 = t; t = fita(t, 6)
t = bloco_voz(t, "neide_a", [6], t_micro, [lambda a, b: dois(a, b, IMG("E05_O_botao_sem_numero_16x9.jpg", z=(1.0, 1.4), c0=(0.5, 0.5)),
                                                             IMG("E06_O_andar_que_nao_existe_16x9.jpg", z=(1.0, 1.2), c0=(0.48, 0.5), brilho=0.9), 0.3)], gap=0.4)
aud(t - 0.2, "elevador")
img_seg(t, t + 6.0, "E03_O_leito_12_16x9.jpg", z=(1.15, 1.25), c0=(0.3, 0.58), brilho=0.45)
voz(t + 1.0, "amadeu", 1, t_longe, g=-11, quem="SEU AMADEU, AO FUNDO"); FLAG.append((t + 5.2, 3, P29)); t += 6.2
fecha_fita(t0, t)
PLANTA_I = None
doc_seg(t, t + 8.0, None, c0=(0.5, 0.3), c1=(0.5, 0.6), z=(1.0, 1.08)); PLANTA_I = len(VIS) - 1; aud(t, "papel")
card(t + 0.6, t + 4.4, ["O PRÉDIO TEM 12 ANDARES."], tam=60, ult=BR)
card(t + 4.6, t + 8.0, ["A PLANTA TEM 11."], tam=68, cor=VERM, ult=VERM); t += 8.2
t = interr(t, "integ", 3.2)                                                    # um pedaço do vídeo de treinamento, gravado por cima
t = interr(t, "semsinal", 0.6)
# FITA 7
t0 = t; t = fita(t, 7)
t = bloco_voz(t, "neide_a", [7], t_micro, [IMG("E03_O_leito_12_16x9.jpg", z=(1.6, 2.1), c0=(0.68, 0.45), brilho=0.7)], gap=1.0)
fecha_fita(t0, t)
# FITA 8 (sussurrando, no depósito)
t0 = t; t = fita(t, 8)
img_seg(t, t + 30, "E07_O_deposito_de_roupa_16x9.jpg", z=(1.0, 1.2), c0=(0.45, 0.6), brilho=0.7)
t = voz(t + 0.2, "neide_b", 1, t_micro, g=-1) + 0.4
aud(t, "respiracao"); t += 4.2
t = voz(t, "neide_b", 2, t_micro, g=-1) + 1.0
VIS[-1] = (VIS[-1][0], t, VIS[-1][2]); fecha_fita(t0, t)
# FITA 9
MARCAS.append((t, "Fita 9"))
t0 = t; t = fita(t, 9)
img_seg(t, t + 22, "E02_A_copa_e_o_gravador_16x9.jpg", z=(1.4, 1.7), c0=(0.45, 0.4), brilho=0.32, gama=1.2)
aud(t, "sala", 21.0); aud(t + 1.2, "passos", 6)
voz(t + 8.2, "irene", 2, t_perto, g=-3, quem="?")
aud(t + 12.2, "cantarola", 7.0); subl(t + 15.5, 2, "QUANTO VOCÊ PESA?")
t += 20.5; aud(t, "gravador"); t += 0.8; fecha_fita(t0, t)
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
t = interr(t, "nota", 12.5, "[nota: eu procurei a neide. ela existe. ela ainda trabalha no plantão da noite. ela não lembra de ter gravado nada. disse que nunca teve gravador. ela foi muito simpática. me perguntou se eu tinha dormido bem.]")
t = interr(t, "rew", 1.3)

# ---------------- PARTE 2 · PRA-034 · O PROTOCOLO
MARCAS.append((t, "Parte 2 · O Protocolo nº 34"))
aud(t, "boom", -4); preto(t, t + 10.0)
card(t + 0.3, t + 4.8, ["O QUE VEM AGORA", "ESTAVA NO 12º ANDAR."], tam=62, ult=BR)
card(t + 5.0, t + 10.0, ["C. TRADUZIU COMO DEU.", "ALGUNS NÚMEROS NÃO TÊM PALAVRA."], tam=56, ult=BR); t += 10.2
JING0 = t
aud(t, "corte")
integ_seg(t, t + 7.5, cartela_integ(["PROTOCOLO DE", "CONVIVÊNCIA Nº 34", "INTEGRAÇÃO · PLANTÃO NOTURNO"], sub="USO INTERNO · CASTA 2")); t += 7.5
vis(t, t + 16, lambda tt, u: enq(saturado("E23_O_video_de_integracao_16x9.jpg"), 0.5, 0.5, 1.0 + 0.1 * u))
t = voz(t + 0.6, "narradora_a", 1, t_integ, g=-2) + 1.2
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])

def capitulo(t, titulo, sub=None, cores=((255, 226, 200), (210, 230, 250))):
    integ_seg(t, t + 3.0, cartela_integ([titulo] + ([sub] if sub else []), cores=cores)); aud(t, "plim"); return t + 3.0

# 34.1 FICHA
t = capitulo(t, "34.1 · FICHA")
F34_I = None; doc_seg(t, t + 13.0, None, c0=(0.5, 0.18), c1=(0.5, 0.8), z=(0.95, 1.05)); F34_I = len(VIS) - 1; aud(t, "papel"); t += 13.0
# 34.2 ANATOMIA
MARCAS.append((t, "34.2 · Anatomia"))
t = capitulo(t, "34.2 · CONHEÇA", "O SEU CORPO!", cores=((200, 240, 210), (250, 240, 200)))
E10 = "E10_A_prancha_de_anatomia_16x9.jpg"
t = bloco_voz(t, "narradora_a", [2], t_integ, [IMG("E11_A_prancha_de_lado_16x9.jpg", z=(1.0, 1.1))], gap=0.8)
a10 = t
t = bloco_voz(t, "narradora_a", [3], t_integ, [lambda a, b: vis(a, b, lambda tt, u: foto(E10))], gap=0.6)
t = bloco_voz(t, "narradora_a", [4], t_integ, [IMG("E12_A_mao_estudo_16x9.jpg", z=(1.0, 1.12))], gap=0.6)
t = bloco_voz(t, "narradora_a", [5], t_integ, [IMG("E04_A_mao_16x9.jpg", z=(1.1, 1.2), c0=(0.65, 0.4))], gap=0.6)
t = bloco_voz(t, "narradora_a", [6], t_integ, [IMG("E13_O_olho_estudo_16x9.jpg", z=(1.0, 1.15))], gap=0.6)
b7 = t
t = bloco_voz(t, "narradora_a", [7, 8], t_integ, [lambda a, b: vis(a, b, lambda tt, u: foto(E10))] * 2, gap=0.8)
ROT = [(0.0, (960, 1040), (1240, 780), "1 · ALTURA REAL: 2,10 m A 2,40 m"),
       (0.8, (1015, 300), (1240, 250), "2 · QUATRO BRAÇOS (O 2º PAR DOBRADO)"),
       (99, (690, 600), (120, 640), "3 · MÃOS DE SEIS ARTICULAÇÕES"),
       (99, (1090, 360), (1240, 420), "4 · PELE NA TEMPERATURA DA SALA"),
       (99, (935, 40), (1240, 60), "5 · DUAS PÁLPEBRAS"),
       (0.0, (965, 410), (120, 400), "6 · SEM ESTÔMAGO"),
       (99, (960, 250), (120, 210), "7 · \"BALANÇA\" (SEM TRADUÇÃO)")]
rotulos(a10, a10 + 12, [(a10 + 0.5 + r[0], r[1], r[2], r[3]) for r in ROT[:2]])
rotulos(b7, t, [(b7 + 0.3 + (i * 0.7), r[1], r[2], r[3]) for i, r in enumerate(ROT)][:6] +
        [(b7 + len(fala("narradora_a", 7)) / SR + 1.2, ROT[6][1], ROT[6][2], ROT[6][3])])
circulo(b7 + len(fala("narradora_a", 7)) / SR + 1.6, t, (890, 190, 1030, 320))
# o raio-x: ninguém aponta, a câmera só fica parada um pouco mais que o normal
aud(t, "jingle_some"); aud(t, "agudo", 14.0)
img_seg(t, t + 14.0, "E14_O_raio_x_16x9.jpg", z=(1.0, 1.12), c0=(0.5, 0.45)); t += 14.0
subl(t - 0.3, 2, "QUATRO")
# 34.3 A CASCA
MARCAS.append((t, "34.3 · A casca"))
aud(t, "jingle_volta")
t = capitulo(t, "34.3 · A SUA CASCA", cores=((230, 214, 255), (255, 236, 210)))
t = bloco_voz(t, "narradora_a", [9], t_integ, [IMG("E17_O_espelho_as_3h12_16x9.jpg", z=(1.0, 1.3), c0=(0.48, 0.35))], gap=0.6)
img_seg(t, t + 7.0, "E16_O_olho_verde_16x9.jpg", z=(1.0, 1.7), c0=(0.49, 0.37)); aud(t, "obturador")
card(t + 0.6, t + 6.8, ["NO FLASH, O OLHO DELES", "BRILHA VERDE. NÃO VERMELHO."], tam=50, y=820, fundo=False, ult=VERM); t += 7.2
t = bloco_voz(t, "narradora_a", [10], t_integ, [lambda a, b: dois(a, b, IMG("E18_O_bebe_16x9.jpg", z=(1.0, 1.1)), IMG("E19_O_cachorro_16x9.jpg", z=(1.0, 1.1)), 0.5)], gap=0.8)
vis(t, t + 7.5, lambda tt, u: ano_lado("E08_A_inauguracao_de_1974_16x9.jpg", "E09_A_foto_de_grupo_de_2019_16x9.jpg", (300, 860, 1220, 1720), (160, 980, 780, 1240)))
circulo(t + 0.5, t + 7.5, (360, 360, 520, 520)); circulo(t + 1.2, t + 7.5, (1360, 260, 1520, 420))
card(t + 1.5, t + 7.3, ["MESMO LUGAR.", "45 ANOS DEPOIS."], tam=56, y=860, fundo=False, ult=BR); t += 7.8
t = interr(t, "semsinal", 0.8)
# 34.4 OS ERROS
MARCAS.append((t, "34.4 · Os 12 erros de disfarce"))
aud(t, "jingle_volta")
t = capitulo(t, "34.4 · ERROS DE", "DISFARCE A CORRIGIR", cores=((255, 240, 190), (255, 210, 220)))
t = bloco_voz(t, "narradora_a", [11], t_integ, [lambda a, b: integ_seg(a, b, cartela_integ(["VAMOS", "CORRIGIR JUNTOS!"]))], gap=0.4)
ERROS = [("E13_O_olho_estudo_16x9.jpg", "eles piscam DEPOIS de você.", (0.5, 0.5)),
         ("E24_A_sala_de_espera_vazia_16x9.jpg", "boceje perto de um. ele demora a imitar.", (0.5, 0.5)),
         ("E03_O_leito_12_16x9.jpg", "eles perguntam: \"quanto você tá pesando?\"", (0.4, 0.55)),
         ("E06_O_andar_que_nao_existe_16x9.jpg", "a pergunta preferida deles.", (0.5, 0.5)),
         ("E02_A_copa_e_o_gravador_16x9.jpg", "nunca comem na sua frente. só água morna.", (0.5, 0.5)),
         ("E20_A_fila_16x9.jpg", "gostam de ficar atrás. olhando a sua nuca.", (0.45, 0.4)),
         ("E22_A_cabeca_inclinada_16x9.jpg", "a cabeça vai de lado. e fica.", (0.44, 0.5)),
         ("E21_Os_relogios_16x9.jpg", "perto deles, relógio para em 3h12.", (0.5, 0.5)),
         ("E04_A_mao_16x9.jpg", "cheiro de luva nova e álcool. até na rua.", (0.6, 0.45)),
         (E01, "às vezes contam baixinho: azulejos, gente, respirações.", (0.7, 0.55)),
         ("E09_A_foto_de_grupo_de_2019_16x9.jpg", "a pessoa mais gentil que você já conheceu.", (0.5, 0.45)),
         ("E18_O_bebe_16x9.jpg", "bebê chora sem motivo quando um deles chega.", (0.5, 0.5))]
CORES_E = [((255, 214, 226), (196, 236, 232)), ((255, 240, 190), (210, 230, 250)), ((200, 240, 210), (255, 226, 200))]
for i, (img, nota, c) in enumerate(ERROS):
    n = 12 + i; d = len(fala("narradora_a", n)) / SR
    integ_seg(t, t + d + 0.5, cartela_integ([f"ERRO Nº {i + 1}"], cores=CORES_E[i % 3], destaque=(0, (200, 40, 70))))
    voz(t + 0.2, "narradora_a", n, t_integ, g=-2); t += d + 0.5
    dd = 4.8 if i != 10 else 7.0
    img_seg(t, t + dd, img, z=(1.05, 1.2), c0=c, brilho=0.85); aud(t, "corte")
    caneta(t + 0.3, t + dd, nota, 90, 800, ang=-2, tam=74 if len(nota) < 34 else (62 if len(nota) < 46 else 54), sub=3 if i == 10 else 0)
    if i in (2, 3): subl(t + dd - 0.6, 2, "VOCÊ DORMIU BEM?" if i == 3 else "QUANTO VOCÊ PESA?", som=False)
    t += dd
    if i == 5: t = interr(t, "semsinal", 0.7)
    if i == 8: t = interr(t, "rew", 1.1)
    if i == 10: FLAG.append((t - 1.2, 3, P29))
# 34.5 PREFERÊNCIAS
MARCAS.append((t, "34.5 · Preferências"))
aud(t, "jingle_volta")
t = capitulo(t, "34.5 · PREFERÊNCIAS", cores=((210, 230, 250), (255, 214, 226)))
PREF_I = None; doc_seg(t, t + 14.0, None, c0=(0.5, 0.15), c1=(0.5, 0.85), z=(0.95, 1.05)); PREF_I = len(VIS) - 1; aud(t, "papel"); t += 14.0
# 34.6 CONDUTA
t = capitulo(t, "34.6 · CONDUTA", "COM O REBANHO", cores=((196, 236, 232), (255, 240, 190)))
c6 = t
t = bloco_voz(t, "narradora_a", [24], t_integ, [lambda a, b: vis(a, b, lambda tt, u: enq(saturado("E23_O_video_de_integracao_16x9.jpg", 1.7), 0.55, 0.5, 1.1 + 0.25 * u))], gap=0.8)
FALHAS.append((c6 + 3.0, c6 + 3.5)); FALHAS.append((c6 + 7.4, c6 + 7.9))
aud(t, "jingle_para"); preto(t, t + 9.4)
card(t + 0.4, t + 5.4, ["ELES SÃO OS MELHORES PROFISSIONAIS", "QUE VOCÊ VAI CONHECER."], tam=54, ult=BR)
card(t + 5.6, t + 9.4, ["É POR ISSO."], tam=84, cor=VERM, ult=VERM); t += 9.6
# 34.7 SE FOR RECONHECIDO
MARCAS.append((t, "34.7 · Se for reconhecido"))
img_seg(t, t + 17.0, "E23_O_video_de_integracao_16x9.jpg", z=(1.3, 1.3), c0=(0.62, 0.5), brilho=0.55, pb=True)
card(t + 0.3, t + 3.4, ["34.7 · SE FOR RECONHECIDO"], tam=48, y=120, fundo=False, ult=BR, peso="Bold")
t7 = voz(t + 1.2, "narradora_b", 1, t_integ, g=-1)
aud(t7 + 0.4, "jingle_reverso", 6.0); FALHAS.append((t7 + 0.4, t7 + 6.4)); t = t7 + 6.6
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
t = interr(t, "semsinal", 1.4)

# ---------------- FECHAMENTO
MARCAS.append((t, "A pergunta"))
img_seg(t, t + 24.0, "E24_A_sala_de_espera_vazia_16x9.jpg", z=(1.0, 1.15), brilho=0.55); aud(t, "monitor", 24, -30)
bilhete_c(t + 0.3, t + 11.6, "agora você vai olhar. amanhã. na fila, no plantão, na sala de espera. vai olhar as mãos. vai contar as piscadas.")
bilhete_c(t + 12.0, t + 24.0, "eu não sei se isso te protege ou se te deixa pronto. eu não sei mais de que lado eu escrevo isso."); t += 24.4
MONT = ["E16_O_olho_verde_16x9.jpg", "E22_A_cabeca_inclinada_16x9.jpg", "E14_O_raio_x_16x9.jpg", "E20_A_fila_16x9.jpg", "E17_O_espelho_as_3h12_16x9.jpg",
        "E10_A_prancha_de_anatomia_16x9.jpg", "E09_A_foto_de_grupo_de_2019_16x9.jpg", "E21_Os_relogios_16x9.jpg", E01, "E18_O_bebe_16x9.jpg",
        "E03_O_leito_12_16x9.jpg", "E06_O_andar_que_nao_existe_16x9.jpg"]
for i, m in enumerate(MONT):
    img_seg(t + i * 0.2, t + (i + 1) * 0.2, m, z=(1.1, 1.1)); aud(t + i * 0.2, "corte")
voz(t + 0.4, "irene", 1, t_perto, g=-2, leg=False); t += len(MONT) * 0.2 + 0.4
aud(t, "boom", -4); preto(t, t + 30)
card(t + 0.4, t + 8.4, ["QUANDO FOI A ÚLTIMA VEZ", "QUE ALGUÉM TE PERGUNTOU", "SE VOCÊ DORMIU BEM?"], tam=62); t += 8.8
card(t, t + 3.6, ["ELES ESTÃO NOS AVISANDO..."], tam=66, ult=BR); t += 3.8
card(t, t + 4.0, ["...OU NOS PREPARANDO?"], tam=72, ult=VERM); aud(t, "boom", -3); t += 4.4
aud(t, "para_tudo"); voz(t + 1.6, "contagem", 5, t_conta, g=-1, leg=False); t += 3.4
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "corte")
img_seg(t, t + 9.0, "E24_A_sala_de_espera_vazia_16x9.jpg", z=(1.08, 1.16), brilho=0.4)
card(t + 2.5, t + 9.0, ["PRÓXIMA FITA: PRA-047 · OS DE SANGUE FRIO"], tam=40, y=900, ult=BR, peso="Bold", fundo=False)
card(t + 5.0, t + 9.0, ["QUEM SABE, PESA."], tam=36, y=960, ult=VERM, peso="Bold", fundo=False); t += 9.0
# (sem créditos no vídeo: aviso de ficção e créditos ficam na descrição)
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

def _docseg_at(i, arr, c0, c1, z):
    t0, t1, _f = VIS[i]; VIS.pop(i); doc_seg(t0, t1, arr, c0, c1, z); VIS.insert(i, VIS.pop())
_docseg_at(RH_I, form_ficha_rh(), (0.5, 0.25), (0.62, 0.55), (1.0, 1.15))
_docseg_at(PLANTA_I, form_planta(), (0.5, 0.3), (0.5, 0.6), (1.0, 1.08))
_docseg_at(F34_I, form_ficha_34(), (0.5, 0.18), (0.5, 0.8), (0.95, 1.05))
_docseg_at(PREF_I, form_preferencias(), (0.5, 0.15), (0.5, 0.85), (0.95, 1.05))

# ================================================================== áudio
MELODIA = [(72, 0, 1), (76, 1, 1), (79, 2, 1), (81, 3, 1), (79, 4, 2), (76, 6, 1), (77, 7, 1), (76, 8, 1), (74, 9, 1), (72, 10, 2),
           (74, 12, 1), (76, 13, 1), (77, 14, 1), (79, 15, 1), (76, 16, 2), (74, 18, 2), (72, 20, 4)]     # (nota MIDI, início, duração) em tempos


def jingle(d):
    """musiquinha de vídeo institucional dos anos 80 (original): piano elétrico FM, baixo, melodia; 112 bpm, Dó maior"""
    bpm = 112; bt = 60 / bpm; n = int(d * SR); x = np.arange(n) / SR
    w = 1 + 0.004 * np.sin(2 * np.pi * 0.6 * x) + 0.002 * np.sin(2 * np.pi * 5 * x)               # a fita oscila
    tt = np.cumsum(w) / SR; out = np.zeros(n, np.float32)
    acordes = [(48, 52, 55, 60), (45, 48, 52, 57), (41, 45, 48, 53), (43, 47, 50, 55)]           # C Am F G
    ciclo = 24 * bt
    def nota(midi, t0, du, g, idx=1.2, dec=3.0):
        i0 = int(t0 * SR); m = min(n - i0, int(du * SR))
        if m <= 0: return
        y = tt[i0:i0 + m] - tt[i0]; f = 440 * 2 ** ((midi - 69) / 12)
        env = np.exp(-y * dec) * np.interp(y, [0, 0.005, du - 0.03, du], [0, 1, 1, 0])
        out[i0:i0 + m] += (np.sin(2 * np.pi * f * y + idx * np.exp(-y * 6) * np.sin(2 * np.pi * f * 2 * y)) * env * g).astype(np.float32)
    k = 0
    while k * ciclo < d:
        b0 = k * ciclo
        for c in range(6):
            ac = acordes[c % 4]
            for j in range(4):                                                                   # piano em colcheias
                for midi in ac[1:]: nota(midi + 12, b0 + c * 4 * bt + j * bt, bt * 0.9, 0.16, dec=4)
            nota(ac[0] - 12, b0 + c * 4 * bt, bt * 1.8, 0.5, idx=0.3, dec=1.5); nota(ac[0] - 12, b0 + c * 4 * bt + 2 * bt, bt * 1.8, 0.45, idx=0.3, dec=1.5)
        for (midi, ini, du) in MELODIA: nota(midi + 12, b0 + ini * bt, du * bt * 0.95, 0.32, idx=2.0, dec=1.2)
        k += 1
    return norm(filtro(out, 80, 9000))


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
            src = [("contagem", 4), ("contagem", 1), ("irene", 1), ("neide_a", 7)][int(t) % 4]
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
    # a musiquinha do vídeo de integração: alegre, de RH, gravada em fita (só a música oscila; voz nunca)
    J = jingle(N / SR)
    env = np.zeros(N, np.float32); estado = 0.0; ult = 0
    for (t, fn, a, k) in sorted(AUD, key=lambda e: e[0]):
        if fn in ("jingle_volta", "jingle_some", "jingle_para") or (fn == "corte" and abs(t - JING0) < 1e-6):
            i = int(t * SR); env[ult:i] = estado; ult = i
            alvo = {"jingle_volta": 1.0, "jingle_some": 0.0, "jingle_para": 0.0}.get(fn, 1.0)
            dur_ = 0.05 if fn == "jingle_para" else 1.5; m = min(N - i, int(dur_ * SR))
            env[i:i + m] = np.linspace(estado, alvo, m); ult = i + m; estado = alvo
    env[ult:] = estado
    for (t, fn, a, k) in AUD:                                                  # mais alta nas cartelas de capítulo
        if fn == "plim": i = int(t * SR); env[i:i + int(3 * SR)] *= 2.2
    put(J * env, 0, db(-21))
    for (t, fn, a, k) in sorted(AUD, key=lambda e: e[0]):
        if fn == "jingle_curto":
            d = a[0]; s = J[int(5 * SR):int((5 + d) * SR)]; put(s * np.interp(np.arange(len(s)) / SR, [0, .1, d - .1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-13))
        elif fn == "jingle_reverso":
            d = a[0]; s = filtro(J[int(20 * SR):int((20 + d) * SR)][::-1].copy(), 100, 2500)
            put(norm(s) * np.interp(np.arange(len(s)) / SR, [0, .3, d - 1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-15))
        elif fn == "gravador":
            clique(t, -4, 0.03); clique(t + 0.06, -10, 0.02); d = 0.6; x = np.arange(int(d * SR)) / SR
            put(norm(filtro(rng.standard_normal(len(x)).astype(np.float32), 200, 1800)) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * x)).astype(np.float32) * np.exp(-x * 3).astype(np.float32), t + 0.05, db(-27))
        elif fn == "sala":
            d = a[0]; put(norm(ruido(d, 60, 700)) * np.interp(np.arange(int(d * SR)) / SR, [0, 1, d - 1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-26))
        elif fn == "passos":
            for j in range(int(a[0] / 0.9)):
                n = int(0.18 * SR); x = np.arange(n) / SR; s_ = (np.sin(2 * np.pi * 95 * x) + ruido(0.18, 100, 1500) * 0.7) * np.exp(-x * 30)
                put(norm(s_.astype(np.float32)), t + j * 0.9, db(-22 + 1.2 * j))
        elif fn == "elevador":
            for j, fq in enumerate((660.0, 523.0)):
                x = np.arange(int(1.4 * SR)) / SR; put((np.sin(2 * np.pi * fq * x) * np.exp(-x * 2.5)).astype(np.float32), t + j * 0.45, db(-22))
        elif fn == "monitor":
            d, g = a
            for j in range(int(d / 1.05)):
                x = np.arange(int(0.11 * SR)) / SR; put((np.sin(2 * np.pi * 960 * x) * np.interp(x, [0, .01, .1, .11], [0, 1, 1, 0])).astype(np.float32), t + j * 1.05, db(g))
        elif fn == "plim":
            for j, fq in enumerate((1568.0, 2093.0, 2637.0)):
                x = np.arange(int(1.2 * SR)) / SR; put((np.sin(2 * np.pi * fq * x) * np.exp(-x * 4)).astype(np.float32), t + j * 0.09, db(-19))
        elif fn == "cantarola":                     # alguém cantarola a musiquinha, baixinho, perto do gravador
            d = a[0]; mel = MELODIA; x = np.arange(int(d * SR)) / SR; f0 = np.zeros_like(x)
            for j, (nota, ini, du) in enumerate(mel):
                m = (x >= ini * 1.35) & (x < (ini + du) * 1.35); f0[m] = 440 * 2 ** ((nota - 69 - 12) / 12)
            f0 = cv2.GaussianBlur(f0.reshape(1, -1), (1, 0), sigmaX=200).ravel() * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * x))
            amp = (f0 > 50).astype(np.float32); amp = np.convolve(amp, np.ones(2000) / 2000, "same")
            s_ = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR) / h ** 1.6 for h in (1, 2, 3, 4)) * amp + ruido(d, 400, 3000) * 0.08 * amp
            put(t_micro(s_.astype(np.float32)), t, db(-19))
    for q in QUEDAS:                                # a fita falha um instante
        i = int(q * SR); j = i + int(rng.uniform(0.06, 0.16) * SR); mix[i:j] *= 0.12; clique(q, -14, 0.008); clique(q + (j - i) / SR, -16, 0.008)
    pico = np.abs(mix).max(); mix = mix / pico * 0.93
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "192k", str(E / "audio.m4a")],
                       input=mix.astype(np.float32).tobytes(), check=True)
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
    for (a_, b_, rot, rel, saltos) in CCTV:
        if a_ <= t < b_:
            s = rel + (t - a_) + sum(dx for (ts, dx) in saltos if t >= ts)
            d.text((60, 110), rot, font=F("Bold", 36), fill=(235, 235, 235, 255))
            d.text((W - 620, H - 140), f"12-██-20██  {int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}", font=F("Bold", 40), fill=(235, 235, 235, 255))
            if int(t * 2) % 2 == 0: d.text((W - 260, 110), "● REC", font=F("Bold", 36), fill=(230, 50, 50, 255))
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
        PAS = Path("/home/user/jogo/previas/custodia_ep02"); PAS.mkdir(parents=True, exist_ok=True)
        out = PAS / f"Custodia_EP02_parte{K:02d}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-ss", f"{a / FPS:.4f}", "-t", f"{(b - a) / FPS:.4f}", "-i", str(E / "audio.m4a"), "-map", "0:v", "-map", "1:a",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "26", "-maxrate", "5M", "-bufsize", "10M", "-pix_fmt", "yuv420p", "-g", "60",
                              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(quadro(k).tobytes())
            if (k - a) % 600 == 0: print(f"[{K}] {k - a}/{b - a}", flush=True)
        p.stdin.close(); p.wait(); print(f"[{K}] pronto {a}-{b}", flush=True)
    else:
        print(f"duração {DUR:.1f} s = {DUR / 60:.2f} min")
        for (x, n) in MARCAS: print(f"{int(x // 60):02d}:{int(x % 60):02d} {n}")
