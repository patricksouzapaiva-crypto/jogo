"""ARQUIVOS DA CUSTÓDIA #3 · "PRA-047 · OS DE SANGUE FRIO" (roteiro 05/12) — montagem 1920×1080.
Parte 1: as fitas cassete do seu Joel, vigia noturno do Posto Central de Atendimento ao Cidadão de Ipê Branco.
Parte 2: o "Padrão de Atendimento nº 47", o vídeo de treinamento deles (ficha, anatomia, o balcão, as 12 técnicas de
maturação, os sinais, o subsolo, a Ordem de Serviço 00:00). Vozes: vozes_ep03.py → /tmp/claude-0/pra-longo/ep03/vozes/
(a voz que conta vem do EP01). Imagens F01–F24 do usuário. Mesma linguagem do EP02, mais frio. Nunca silêncio.

Uso:
  python3 montar_ep03.py --audio                 → ep03/audio.m4a (+ tempo.txt)
  python3 montar_ep03.py --quadros 12 300 ...    → ep03/q_<t>.jpg (conferência)
  python3 montar_ep03.py --render K N            → previas/custodia_ep03/Custodia_EP03_parte0K.mp4 (já com o áudio)
Mídia fora do git (/tmp/claude-0/pra-longo/)."""
import subprocess, sys, textwrap
from pathlib import Path
import cv2, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont

P = Path("/tmp/claude-0/pra-longo"); E = P / "ep03"; VZ = E / "vozes"; IM = E / "imgs/16x9_LONGO"
FIL = P / "reais/filmes"; FIL2 = P / "reais/filmes2"; DOC = E / "docs"; SONS = P / "reais/sons"
W, H, FPS, SR = 1920, 1080, 30, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
MAQ = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf", t)       # máquina de escrever
SERIF = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", t)
BR, VERM, VERDE, CINZA = (238, 236, 228), (226, 32, 32), (120, 255, 170), (165, 165, 160)

# ================================================================== falas (texto certo do roteiro, para a legenda)
sys.argv_ = sys.argv; sys.argv = ["x"]
_ns = {}; exec(open(Path(__file__).parent / "vozes_ep03.py").read().split("def chamar")[0], _ns); sys.argv = sys.argv_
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
        integ_seg(t, t + d, cartela_integ(["PADRÃO DE ATENDIMENTO", "Nº 47"])); aud(t, "jingle_curto", d)
    elif tipo == "azul": preto(t, t + d); aud(t, "neve", 0.25)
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




# ================================================================== EP03: tratamentos e peças novas
def t_cassete(v):                                  # gravador cassete na guarita: sala de azulejo, saturado de leve
    v = filtro(v, 160, 6200); v = norm(np.tanh(norm(v) * 1.35))
    ir = np.random.default_rng(5).standard_normal(int(0.35 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.35 * SR)) / (0.07 * SR))
    return norm(v + 0.16 * norm(fftconvolve(v, ir)[:len(v)].astype(np.float32)))
def t_cctv(v):                                     # áudio de câmera de segurança: estourado, banda estreita
    v = filtro(v, 380, 3200); return norm(np.tanh(norm(v) * 2.6))
def t_teto(v):                                     # alto-falante de teto num salão grande
    v = filtro(v, 350, 4200); v = norm(np.tanh(norm(v) * 1.4))
    ir = np.random.default_rng(9).standard_normal(int(1.6 * SR)).astype(np.float32) * np.exp(-np.arange(int(1.6 * SR)) / (0.38 * SR))
    return norm(0.5 * v + norm(fftconvolve(v, ir)[:len(v)].astype(np.float32)))
def t_longe(v):
    v = filtro(v, 260, 2600)
    ir = np.random.default_rng(3).standard_normal(int(0.9 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.9 * SR)) / (0.22 * SR))
    return norm(0.45 * v + norm(fftconvolve(v, ir)[:len(v)].astype(np.float32)))
def t_perto(v): return norm(filtro(v, 90, 7200))
def t_vhs(v): v = filtro(v, 120, 7400); return norm(np.tanh(norm(v) * 1.2))


INTER = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/inter/Inter-Bold.ttf", t) if Path("/usr/share/fonts/truetype/inter/Inter-Bold.ttf").exists() else F("Bold", t)
CANETA = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", t)
LETRA = lambda t: ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf", t)
AZUL_M = (34, 52, 78)                              # azul-marinho de repartição


def logo(d, cx, cy, r, cor=AZUL_M):
    """logo inventado: um relógio de ponto com um olho no lugar do mostrador"""
    d.rounded_rectangle((cx - r, cy - r * 1.15, cx + r, cy + r * 1.15), radius=int(r * 0.18), outline=cor, width=max(4, int(r * 0.1)))
    d.ellipse((cx - r * 0.72, cy - r * 0.82, cx + r * 0.72, cy + r * 0.62), outline=cor, width=max(3, int(r * 0.07)))
    d.ellipse((cx - r * 0.55, cy - r * 0.38, cx + r * 0.55, cy + r * 0.18), fill=cor)               # o olho
    d.ellipse((cx - r * 0.07, cy - r * 0.34, cx + r * 0.07, cy + r * 0.14), fill=(225, 228, 230))   # pupila em risco
    d.rectangle((cx - r * 0.5, cy + r * 0.78, cx + r * 0.5, cy + r * 0.9), fill=cor)                # a fenda do cartão


def cartela_integ(linhas, cores=((178, 190, 200), (120, 136, 152)), destaque=None, sub=None):
    """o vídeo de treinamento dos anos 90: cinza-azulado de repartição, frio, sem alegria"""
    a = np.linspace(0, 1, H)[:, None, None]; c0 = np.array(cores[0], np.float32); c1 = np.array(cores[1], np.float32)
    base = (c0 * (1 - a) + c1 * a) * np.ones((H, W, 3), np.float32)
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle((0, H - 120, W, H), fill=AZUL_M); d.text((80, H - 92), "PADRÃO DE ATENDIMENTO Nº 47  ·  USO INTERNO  ·  CASTA 4", font=INTER(38), fill=(214, 220, 226))
    d.line((80, 150, W - 80, 150), fill=AZUL_M, width=3)
    logo(d, 1760, 260, 70)
    y = (H - 120) / 2 - 70 * len(linhas)
    for i, l in enumerate(linhas):
        f = INTER(104 if i == 0 else 62); cor = AZUL_M if i == 0 else (60, 70, 86)
        if destaque and i == destaque[0]: cor = destaque[1]
        w = d.textlength(l, font=f); d.text(((W - w) / 2 + 3, y + 3), l, font=f, fill=(210, 216, 222)); d.text(((W - w) / 2, y), l, font=f, fill=cor)
        y += 145 if i == 0 else 92
    if sub: w = d.textlength(sub, font=INTER(40)); d.text(((W - w) / 2, y + 30), sub, font=INTER(40), fill=(70, 80, 96))
    return np.asarray(im).astype(np.float32)


def integ_seg(t0, t1, arr):
    def fn(t, u): return arr
    vis(t0, t1, fn)


def frio(nome, s=0.7, br=1.0):
    """cor de vídeo de treinamento: dessaturado e puxado pro azul"""
    im = foto(nome); y = im.mean(2, keepdims=True); im = y + (im - y) * s
    return np.clip(im * np.array([0.92, 0.98, 1.08], np.float32) * br, 0, 255)


def caneta(t0, t1, texto, x, y, ang=-3, tam=58, sub=0):
    f = CANETA(tam); w = int(f.getlength(texto)) + 40; h = int(tam * 1.5) + 30
    L = Image.new("L", (w, h), 0); dl = ImageDraw.Draw(L); dl.text((20, 6), texto, font=f, fill=255)
    for k in range(sub): dl.line((20, int(tam * 1.25) + 6 + k * 9, w - 20, int(tam * 1.25) + 2 + k * 9), fill=255, width=4)
    L = L.rotate(ang, expand=True, resample=Image.BICUBIC)
    def fn(d, t, u):
        n = int(min(1, (t - t0) / 0.9) * L.size[0])
        if n <= 0: return
        m = L.crop((0, 0, n, L.size[1])); tinta = Image.new("RGBA", m.size, (235, 40, 36, 255))
        sombra = Image.fromarray((np.clip(cv2.GaussianBlur(np.asarray(m).astype(np.float32), (0, 0), 7) * 2.2, 0, 255) * 0.8).astype(np.uint8))
        d._image.paste(Image.new("RGBA", m.size, (0, 0, 0, 255)), (int(x), int(y)), sombra)
        d._image.paste(tinta, (int(x), int(y)), m)
    ov(t0, t1, fn); aud(t0 + 0.05, "caneta")


def rotulos(t0, t1, itens):
    def fn(d, t, u):
        for (ta, (px, py), (tx, ty), txt) in itens:
            if t < ta: continue
            al = int(255 * min(1, (t - ta) / 0.4)); f = MAQ(30)
            lx = tx + (d.textlength(txt, font=f) + 10 if tx < px else -10)
            d.line((px, py, lx, ty + 18), fill=(70, 45, 30, al), width=3); d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(150, 30, 25, al))
            d.rectangle((tx - 8, ty - 4, tx + d.textlength(txt, font=f) + 8, ty + 40), fill=(222, 205, 168, int(al * 0.85)))
            d.text((tx, ty), txt, font=f, fill=(55, 35, 25, al))
    ov(t0, t1, fn)


CCTV = []                                                  # (t0, t1, rótulo, relógio no início (s), saltos, velocidade)
def cctv(t0, t1, rot, rel, saltos=(), vel=1.0): CCTV.append((t0, t1, rot, rel, tuple(saltos), vel))


def circulo(t0, t1, box, cor=(215, 30, 30)):
    def fn(d, t, u):
        if t - t0 > 0.4: d.ellipse(box, outline=cor + (255,), width=6)
    ov(t0, t1, fn); aud(t0 + 0.4, "caneta")


def dois(a, b, f1, f2, frac=0.5):
    m = a + (b - a) * frac; f1(a, m); f2(m, b)


# ------------------------------------------------------------------ o painel de senhas (LED vermelho)
LED = lambda t: ImageFont.truetype(MONO + "ExtraBold.ttf", t)
PAINEL = []                                                # (t0, t1, senha, guichê, grande?)
def painel(t0, t1, senha, guiche, grande=False):
    PAINEL.append((t0, t1, senha, guiche, grande)); aud(t0, "plim")


def desenha_painel(d, t):
    for (a, b, s, g, grande) in PAINEL:
        if not (a <= t < b): continue
        pisca = (t - a) < 1.6 and int((t - a) * 4) % 2 == 1
        if grande:
            d.rectangle((160, 230, W - 160, 850), fill=(8, 6, 6, 255), outline=(60, 60, 60, 255), width=10)
            d.text((240, 270), "SENHA", font=INTER(60), fill=(140, 140, 135, 255)); d.text((1140, 270), "GUICHÊ", font=INTER(60), fill=(140, 140, 135, 255))
            if not pisca:
                for (x, txt) in ((230, s), (1130, g)):
                    d.text((x, 380), txt, font=LED(330), fill=(255, 40, 30, 255), stroke_width=2, stroke_fill=(120, 0, 0, 255))
        else:
            x0, y0 = W - 700, 170
            d.rectangle((x0, y0, x0 + 600, y0 + 170), fill=(8, 6, 6, 235), outline=(70, 70, 70, 255), width=5)
            d.text((x0 + 28, y0 + 14), "SENHA", font=INTER(28), fill=(150, 150, 145, 255)); d.text((x0 + 350, y0 + 14), "GUICHÊ", font=INTER(28), fill=(150, 150, 145, 255))
            if not pisca:
                d.text((x0 + 24, y0 + 48), s, font=LED(100), fill=(255, 45, 32, 255)); d.text((x0 + 360, y0 + 48), g, font=LED(100), fill=(255, 45, 32, 255))


# ================================================================== documentos inventados (PIL)
def carimbo_redondo(d, cx, cy, r, linhas, cor=(40, 60, 140), w=5):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=cor, width=w); d.ellipse((cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), outline=cor, width=2)
    for i, l in enumerate(linhas):
        f = MAQ(int(r * (0.34 if i == 1 else 0.2))); tw = d.textlength(l, font=f)
        d.text((cx - tw / 2, cy - r * 0.42 + i * r * 0.32), l, font=f, fill=cor)


def form_ficha_joel():
    pap = papel(1500, 950, (231, 220, 186), 51); d = ImageDraw.Draw(pap); f = MAQ(34)
    d.text((60, 40), "POSTO CENTRAL DE ATENDIMENTO AO CIDADÃO · IPÊ BRANCO", font=MAQ(36), fill=(40, 40, 60))
    d.text((60, 95), "ARQUIVO -3 · FICHA DO CIDADÃO · Nº 0.047.312", font=f, fill=(40, 40, 60))
    d.line((60, 150, 1440, 150), fill=(150, 60, 60), width=3)
    linhas = [("NOME", None), ("ENDEREÇO", None), ("VÍNCULO", "VIGIA NOTURNO · 23 ANOS"),
              ("TEMPO DE ESPERA ACUMULADO", "4.212 H"), ("TEMPERATURA", "ALTA · MADURO")]
    for i, (k, v) in enumerate(linhas):
        y = 200 + i * 105; d.text((60, y), f"{k}:", font=f, fill=(40, 40, 60))
        x = 640 if len(k) > 20 else 400
        if v is None: tarja(d, (x, y - 4, x + 560, y + 44))
        else: d.text((x, y), v, font=MAQ(40), fill=(30, 30, 100) if i < 4 else (150, 25, 25))
    carimbo_redondo(d, 1230, 760, 140, ["CASTA 4", "CONFERIDO", "BALCÃO 12"], cor=(150, 30, 30))
    d.text((60, 790), "encaminhar após o expediente.", font=LETRA(40), fill=(40, 40, 110))
    return mesa(pap, -1.6)


def form_ficha_47():
    pap = papel(1400, 1650, (236, 236, 230), 53); d = ImageDraw.Draw(pap); f = MAQ(36)
    d.text((60, 50), "PADRÃO DE ATENDIMENTO Nº 47", font=MAQ(46), fill=(30, 30, 30)); d.text((60, 115), "47.1 · FICHA", font=f, fill=(30, 30, 30))
    d.line((60, 170, 1340, 170), fill=(60, 60, 60), width=2)
    linhas = [("NOME ENTRE ELES", "OS DE SANGUE FRIO"), ("CASTA", "4"), ("FUNÇÃO", "manter a rotina do rebanho:"),
              ("", "o horário, a fila, o carimbo."), ("ONDE", "atrás de todo balcão."), ("MORADIA", "embaixo. arquivo morto, subsolo."),
              ("QUANTOS", "1 POR BALCÃO"), ("QUANTO VIVEM", "trocam de pele a cada 7 anos."), ("", "sem fim previsto."),
              ("ALIMENTO", "CALOR HUMANO DISPONÍVEL:"), ("", "irritação, impaciência, raiva.")]
    for i, (k, v) in enumerate(linhas):
        y = 220 + i * 86
        if k: d.text((60, y), f"{k}:", font=f, fill=(30, 30, 30))
        d.text((520, y), v, font=f, fill=(20, 20, 80))
    y = 220 + 6 * 86; d.line((570, y + 44, 640, y + 44), fill=(200, 30, 30), width=4)
    d.text((780, y - 4), "\"os do balcão\"", font=CANETA(48), fill=(200, 30, 30))
    d.text((60, 220 + 11 * 86 + 30), "não é um em cada balcão. é um POR balcão. o balcão é dele.", font=CANETA(44), fill=(200, 30, 30))
    d.text((90, 1440), "SANGUE FRIO COME SANGUE QUENTE.", font=CANETA(72), fill=(200, 30, 30)); d.line((90, 1535, 1290, 1525), fill=(200, 30, 30), width=5)
    return mesa(pap, 0.9)


def form_planta_salao():
    pap = papel(1800, 1150, (214, 226, 236), 57); d = ImageDraw.Draw(pap); f = MAQ(30); az = (30, 50, 110)
    d.text((60, 36), "47.3 · O BALCÃO · PLANTA DO SALÃO (MODELO)", font=MAQ(40), fill=az)
    d.rectangle((120, 130, 1680, 1080), outline=az, width=4)
    d.rectangle((160, 170, 1640, 300), outline=az, width=3); d.text((180, 180), "ÁREA INTERNA (VOCÊ)", font=f, fill=az)
    for i in range(12):
        x = 180 + i * 120; d.rectangle((x, 300, x + 100, 330), fill=az); d.text((x + 30, 340), f"{i + 1:02d}", font=MAQ(24), fill=az)
    d.text((1300, 380), "VIDRO", font=f, fill=az)
    for r in range(5):
        for c in range(10):
            x = 300 + c * 115; y = 500 + r * 95; d.rectangle((x, y, x + 70, y + 50), outline=az, width=2)
    d.text((300, 980), "CADEIRAS DO REBANHO · ALTURA 38 cm · SEM ENCOSTO ALTO", font=f, fill=az)
    d.ellipse((860, 1015, 940, 1075), outline=az, width=4); d.text((960, 1028), "RELÓGIO (ATRÁS DO CIDADÃO)", font=f, fill=az)
    d.line((900, 1010, 900, 470), fill=(170, 40, 40), width=3); d.polygon(((900, 455), (888, 480), (912, 480)), fill=(170, 40, 40))
    d.text((920, 420), "só você vê o tempo", font=f, fill=(170, 40, 40))
    d.rectangle((1420, 140, 1640, 160), fill=(170, 40, 40)); d.text((1340, 100), "PAINEL DE SENHAS (\"PLIM\")", font=f, fill=(170, 40, 40))
    d.text((140, 1090), "AR-COND. 17 °C", font=f, fill=az); d.text((1340, 1090), "SAÍDA: \"VOLTE AMANHÃ\"", font=f, fill=az)
    d.text((1150, 610), "o balcão é mais alto", font=CANETA(44), fill=(200, 30, 30)); d.text((1150, 665), "que você. sempre.", font=CANETA(44), fill=(200, 30, 30))
    return mesa(pap, 0.6)


def form_os():
    """a Ordem de Serviço 00:00, sem os carimbos (eles batem por cima, um por um)"""
    pap = papel(1500, 1000, (238, 236, 228), 61); d = ImageDraw.Draw(pap); f = MAQ(38)
    d.text((60, 50), "ORDEM DE SERVIÇO Nº 00:00", font=MAQ(54), fill=(25, 25, 25)); d.line((60, 125, 1440, 125), fill=(60, 60, 60), width=3)
    for i, l in enumerate(["SOLICITANTE: A SAFRA", "EXECUTANTE: CASTA 4 (TODOS OS BALCÕES)", "SERVIÇO: DESLIGAR",
                           "ABRANGÊNCIA: TODAS AS REGIÕES", "DURAÇÃO: 4'12\"", "AUTORIZAÇÃO DO CONSELHO: NÃO CONSTA"]):
        d.text((70, 170 + i * 78), l, font=f, fill=(20, 20, 70) if i != 5 else (150, 20, 20))
    d.text((70, 170 + 6 * 78 + 20), "STATUS:", font=f, fill=(20, 20, 70))
    d.line((900, 900, 1380, 880), fill=(30, 30, 30), width=3); d.text((960, 905), "████████", font=MAQ(30), fill=(30, 30, 30))
    a = np.asarray(pap).astype(np.float32); out = np.full((H, W, 3), 14, np.float32)
    out[40:1040, 210:1710] = a; return out


def form_livro():
    """o livro de ocorrência do vigia, dos últimos 2 meses: uma frase por noite"""
    pap = papel(1500, 1250, (236, 234, 222), 63); d = ImageDraw.Draw(pap)
    d.text((60, 40), "LIVRO DE OCORRÊNCIAS · VIGILÂNCIA NOTURNA · POSTO CENTRAL", font=MAQ(34), fill=(40, 40, 60))
    for i in range(22):
        y = 120 + i * 50; d.line((60, y + 44, 1440, y + 44), fill=(150, 170, 200), width=2)
        d.text((70, y + 4), f"{(i % 30) + 1:02d}/██", font=LETRA(32), fill=(40, 40, 110))
        d.text((300, y + 2), "nada a relatar.", font=LETRA(36), fill=(30, 30, 100))
    d.line((250, 110, 250, 1230), fill=(200, 120, 120), width=2)
    return mesa(pap, -0.8)


# ------------------------------------------------------------------ câmera térmica e luz negra (em código, sobre as fotos)
_term = {}
def termica():
    if "a" not in _term:
        im = foto("F16_O_salao_para_a_camera_termica_16x9.jpg"); g = im.mean(2) / 255
        r, gg, b = im[..., 0], im[..., 1], im[..., 2]
        verde = np.clip((gg - np.maximum(r, b)) / 40, 0, 1)                  # cadeira verde = fria
        pessoa = np.clip(1 - verde, 0, 1) * np.clip((0.75 - g) * 2.2, 0, 1)    # escuro e não verde = gente
        yy_ = np.arange(H)[:, None] / H
        calor = 0.28 + 0.12 * g + 0.6 * cv2.GaussianBlur(pessoa * (yy_ > 0.36), (0, 0), 6)
        calor[:int(0.36 * H)] = 0.26 + 0.1 * g[:int(0.36 * H)]                 # parede e balcão: frios
        # atrás do vidro do 7º guichê: uma figura mais fria que a parede
        fig = np.zeros((H, W), np.float32)
        cv2.ellipse(fig, (1090, 250), (26, 34), 0, 0, 360, 1, -1); cv2.ellipse(fig, (1090, 330), (48, 60), 0, 0, 360, 1, -1)
        calor = calor - 0.22 * cv2.GaussianBlur(fig, (0, 0), 5)
        calor = cv2.GaussianBlur(np.clip(calor, 0, 1), (0, 0), 2.5)
        _term["a"] = cv2.applyColorMap((calor * 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1].astype(np.float32)
    return _term["a"]


def termica_seg(t0, t1):
    def fn(t, u):
        r = enq(termica(), 0.55, 0.32, 1.0 + 0.5 * u * u * (3 - 2 * u))
        c = Image.fromarray(r.astype(np.uint8)); d = ImageDraw.Draw(c)
        d.text((60, 110), "TERM · 17.0 °C", font=F("Bold", 34), fill=(235, 235, 235)); d.text((W - 380, 110), "■ 15° ■■■ 37°", font=F("Bold", 30), fill=(235, 235, 235))
        return np.asarray(c).astype(np.float32)
    vis(t0, t1, fn)


_uv = {}
def escama_seg(t0, t1, z=(1.0, 1.12), c0=(0.5, 0.6)):
    """F05: no balcão, na luz roxa, a marca de um antebraço em escamas"""
    if "a" not in _uv:
        yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
        a_, b_ = (xx_ - 980) * np.cos(0.32) + (yy_ - 700) * np.sin(0.32), -(xx_ - 980) * np.sin(0.32) + (yy_ - 700) * np.cos(0.32)
        braco = np.clip(1 - (a_ / 520) ** 2 - (b_ / (95 + 0.06 * a_)) ** 2, 0, 1) ** 0.6
        esc = np.abs(np.sin(xx_ / 9.0 + np.sin(yy_ / 7.0))) * np.abs(np.sin(yy_ / 9.0 - np.sin(xx_ / 8.0)))
        esc = np.clip(1 - esc * 2.2, 0, 1) * braco * np.clip(1.2 - yy_ / H * 0.3, 0, 1)
        _uv["a"] = cv2.GaussianBlur(esc, (0, 0), 1.2)[..., None] * np.array([170, 90, 255], np.float32)
    def fn(t, u):
        e = u * u * (3 - 2 * u); base = foto("F05_A_escama_na_luz_roxa_16x9.jpg") + _uv["a"] * (0.55 + 0.1 * np.sin(t * 7))
        return enq(base, c0[0], c0[1], z[0] + (z[1] - z[0]) * e)
    vis(t0, t1, fn)


# ================================================================== O ROTEIRO
def T_(x): global T; T = x; return x


def bloco_voz(t, papel_, ns, trat, imagens, gap=1.1, quem=None, g=-3):
    for i, n in enumerate(ns):
        d = len(fala(papel_, n)) / SR; t0 = t; t1 = t + d + gap
        if imagens and imagens[i]: imagens[i](t0, t1)
        voz(t, papel_, n, trat, g=g, quem=quem); t = t1
    return t


def IMG(nome, **k): return lambda a, b: img_seg(a, b, nome, **k)
def FRIO(nome, z=(1.0, 1.1), c=(0.5, 0.5), s=0.7, br=1.0): return lambda a, b: vis(a, b, lambda tt, u: enq(frio(nome, s, br), c[0], c[1], z[0] + (z[1] - z[0]) * u))
FITA, FLAG, OSC, FALHAS, CORTES_VOZ = [], [], [], [], []
LIG = [-9.0, -8.0]
FL = lambda n: next(str(x.name) for x in IM.glob(f"F{n:02d}_*"))


def gravador(t, rot, d):
    aud(t, "gravador"); FITA.append((t, t + d, rot))


MARCAS = [(0.0, "A fita")]
# ---------------- 0:00 ABERTURA FRIA
t = interr(0.5, "nota", 12.0, "[nota de quem digitalizou: essa fita veio numa caixa de arquivo morto. papelão, tampa amarrada com barbante. dentro, só a fita e uma senha de papel: 047. a caixa estava morna.]")
aud(t, "corte"); aud(t, "ar", 13.0)
F01 = FL(1)
img_seg(t, t + 3.2, F01, z=(1.0, 1.02), brilho=0.95)
cctv(t, t + 10.8, "CAM 01 · SALÃO DE ATENDIMENTO", 3 * 3600 + 11 * 60 + 56.8)
painel(t + 3.2, t + 10.8, "047", "12")
voz(t + 3.9, "painel", 1, t_teto, g=-9, quem="PAINEL")
img_seg(t + 3.2, t + 10.0, F01, z=(1.0, 2.3), c0=(0.5, 0.5), c1=(0.56, 0.24), brilho=0.95)
subl(t + 8.9, 2, "ELES VIRARAM", som=False)
FALHAS.append((t + 9.8, t + 10.3)); aud(t + 10.0, "stinger")
img_seg(t + 10.0, t + 10.8, FL(24), z=(1.0, 1.0), brilho=0.22, gama=1.3); t += 10.8      # a fita pula: o salão está vazio e escuro
t = interr(t, "semsinal", 0.9)
aud(t, "boom", -5); preto(t, t + 17.4)
card(t + 0.3, t + 4.0, ["ESTA FITA TEM DUAS PARTES."], tam=62, ult=BR)
card(t + 4.2, t + 11.6, ["A PRIMEIRA É DE UM VIGIA.", "ELE GRAVAVA EM FITA PORQUE", "O SISTEMA APAGAVA O LIVRO."], tam=58, ult=BR)
card(t + 11.8, t + 17.4, ["A SEGUNDA É", "O TREINAMENTO DELES."], tam=66); t += 17.4
subl(t + 0.1, 3, "QUANTO TEMPO VOCÊ ESPEROU HOJE?"); t += 0.6
aud(t, "boom", -4); preto(t, t + 8.5)
def titulo(d, tt, u):
    centro(d, "ARQUIVOS DA CUSTÓDIA", F("ExtraBold", 104), 360, BR)
    if u > 0.12: centro(d, "#3 · PRA-047 · OS DE SANGUE FRIO", F("Bold", 56), 510, VERM)
    if u > 0.3: centro(d, "QUEM SABE, PESA.", F("Medium", 34), 630, CINZA, False)
ov(t, t + 8.5, titulo); t += 8.5
aud(t, "boom", -6); preto(t, t + 8.6)
card(t + 0.4, t + 4.2, ["ELES NÃO TÊM PRESSA."], tam=66, ult=BR)
card(t + 4.4, t + 8.6, ["VOCÊ TEM."], tam=84, cor=VERM, ult=VERM); t += 8.8
t = interr(t, "semsinal", 1.2)

# ---------------- PARTE 1 · A GUARITA
MARCAS.append((t, "Parte 1 · A guarita"))
F02 = FL(2)
AR0 = t
aud(t, "corte")
img_seg(t, t + 8.0, F02, z=(1.0, 1.08), brilho=0.85)
card(t + 0.3, t + 7.8, ["PARTE 1 · A GUARITA", "SEU JOEL · VIGIA NOTURNO · POSTO CENTRAL"], tam=50, y=790, fundo=False, ult=VERDE); t += 8.0
img_seg(t, t + 7.6, F02, z=(1.5, 1.65), c0=(0.47, 0.62), brilho=0.7)
card(t + 0.3, t + 7.4, ["Fitas cassete. Uma por noite,", "nas noites depois do apagão."], tam=50, y=800, fundo=False, ult=BR); t += 7.9

def fita(t, n):
    card(t + 0.2, t + 2.6, [f"NOITE {n}"], tam=46, y=150, fundo=False, ult=BR, peso="Bold", vel=24, erro=False)
    gravador(t, f"CASSETE · NOITE {n}", 0)
    return t + 0.7

def fecha_fita(t0, t): FITA[-1] = (t0, t, FITA[-1][2])

# NOITE 1
t0 = t; t = fita(t, 1)
t = bloco_voz(t, "joel_a", [1], t_cassete, [lambda a, b: dois(a, b, IMG(FL(24), z=(1.0, 1.1), brilho=0.7), IMG(F02, z=(1.1, 1.2), c0=(0.55, 0.45), brilho=0.75), 0.55)], gap=0.8)
img_seg(t, t + 4.6, FL(24), z=(1.2, 1.3), c0=(0.5, 0.35), brilho=0.55)
card(t + 0.3, t + 4.4, ["O POSTO FECHA ÀS 17H."], tam=60, y=800, fundo=False); t += 4.8; fecha_fita(t0, t)
# NOITE 2
MARCAS.append((t, "Noite 2 · O guichê 12"))
t0 = t; t = fita(t, 2); F04 = FL(4)
a2 = t
t = bloco_voz(t, "joel_a", [2], t_cassete, [IMG(F04, z=(1.0, 1.25), c0=(0.5, 0.45), c1=(0.72, 0.42), brilho=0.9)], gap=0.5)
cctv(a2, t, "CAM 03 · GUICHÊS 07-12", 15 * 3600 + 42 * 60 + 8)
fecha_fita(t0, t)
img_seg(t, t + 9.6, F04, z=(1.7, 1.8), c0=(0.76, 0.42), brilho=0.95)
cctv(t, t + 9.6, "CAM 03 · GUICHÊ 12 · ÁUDIO", 15 * 3600 + 43 * 60 + 31)
FALHAS.append((t + 0.3, t + 0.7))
tc = voz(t + 0.4, "cidadao", 1, t_cctv, g=-2, quem="CÂMERA 03")
voz(tc + 1.6, "celia", 1, t_cctv, g=-9, quem="DONA CÉLIA"); t += 9.6
t0 = t; gravador(t, "CASSETE · NOITE 2", 0)
t = bloco_voz(t + 0.3, "joel_a", [3], t_cassete, [IMG(FL(22), z=(1.0, 1.1), c0=(0.45, 0.45), brilho=0.7)], gap=0.6); fecha_fita(t0, t)
t = interr(t, "rew", 1.6)
img_seg(t, t + 8.2, F04, z=(1.9, 2.1), c0=(0.77, 0.42), brilho=0.8)
cctv(t, t + 8.2, "CAM 03 · GUICHÊ 12 · ÁUDIO", 15 * 3600 + 43 * 60 + 31)
tc = voz(t + 0.3, "cidadao", 1, t_cctv, g=-4, quem="CÂMERA 03")
aud(t + 0.5, "respiro", -9)                                                 # por baixo do grito: alguém respirando fundo
card(tc + 0.8, t + 8.2, ["Ouviu?", "Embaixo do grito."], tam=52, ult=BR, fundo=False, y=830, erro=False); t += 8.4
# NOITE 3
MARCAS.append((t, "Noite 3 · Dona Célia"))
t0 = t; t = fita(t, 3); F03 = FL(3)
a3 = t
t = bloco_voz(t, "joel_a", [4], t_cassete, [IMG(F03, z=(1.0, 1.15), c0=(0.5, 0.5), brilho=0.85)], gap=0.6)
cctv(a3, t + 8.0, "CAM 03 · GUICHÊ 12", 2 * 3600 + 4 * 60 + 11, vel=1.75)
fecha_fita(t0, t)
img_seg(t, t + 8.0, F03, z=(2.4, 2.6), c0=(0.6, 0.27), brilho=0.9)
card(t + 0.4, t + 7.8, ["NO RELÓGIO DA PAREDE: 41 MINUTOS.", "NO DA CÂMERA: 1 HORA E 12."], tam=50, y=800, fundo=False); t += 8.2
# NOITE 4
MARCAS.append((t, "Noite 4 · A luz roxa"))
t0 = t; t = fita(t, 4)
t = bloco_voz(t, "joel_a", [5], t_cassete, [lambda a, b: dois(a, b, IMG(F03, z=(1.3, 1.4), c0=(0.48, 0.62), brilho=0.6), lambda a2_, b2_: escama_seg(a2_, b2_), 0.42)], gap=0.4)
fecha_fita(t0, t); aud(t, "obturador")
escama_seg(t, t + 5.0, z=(1.25, 1.45), c0=(0.5, 0.65)); t += 5.0
t = interr(t, "semsinal", 1.6); aud(t - 1.1, "plim_longe")
# NOITE 5
MARCAS.append((t, "Noite 5 · Senha 047"))
t0 = t; t = fita(t, 5)
a5 = t
t = bloco_voz(t, "joel_a", [6], t_cassete, [IMG(F01, z=(1.0, 1.1), brilho=0.7)], gap=0.4)
cctv(a5, t, "CAM 01 · SALÃO DE ATENDIMENTO", 3 * 3600 + 12 * 60 + 2)
painel(a5 + 6.5, t, "047", "12")
a6 = t
t = bloco_voz(t, "joel_a", [7], t_cassete, [IMG(FL(6), z=(1.0, 1.04), brilho=0.9)], gap=1.4)
cctv(a6, t, "CAM 01 · SALÃO DE ATENDIMENTO", 3 * 3600 + 12 * 60 + 40)
CIRC6 = (1305, 380, 1480, 555); circulo(a6 + 1.0, t, CIRC6)
fecha_fita(t0, t)
t = interr(t, "porcima", 4.6, FIL / "Usingthe1947.mp4", 600.0, "[gravado por cima: um filme de banco, 1947. a fila anda.]")
# NOITE 6
MARCAS.append((t, "Noite 6 · O arquivo morto"))
t0 = t; t = fita(t, 6)
t = bloco_voz(t, "joel_b", [1], t_cassete, [lambda a, b: dois(a, b, IMG(FL(7), z=(1.0, 1.25), c0=(0.45, 0.6), brilho=0.8), IMG(FL(8), z=(1.0, 1.15), c0=(0.55, 0.5)), 0.5)], gap=0.8, g=0)
fecha_fita(t0, t)
FLAG.append((t - 0.4, 3, FL(11)))
# NOITE 7
MARCAS.append((t, "Noite 7 · As fichas"))
t0 = t; t = fita(t, 7)
FJ_I = None
def FJ(a, b):
    global FJ_I; doc_seg(a, b, None, c0=(0.5, 0.25), c1=(0.55, 0.6), z=(1.0, 1.12)); FJ_I = len(VIS) - 1
t = bloco_voz(t, "joel_a", [8], t_cassete, [lambda a, b: dois(a, b, IMG(FL(9), z=(1.0, 1.2), c0=(0.4, 0.5)), FJ, 0.42)], gap=1.6)
fecha_fita(t0, t)
t = interr(t, "semsinal", 0.8)
# NOITE 8
MARCAS.append((t, "Noite 8 · O vidro"))
t0 = t; t = fita(t, 8)
t = bloco_voz(t, "joel_b", [2], t_cassete, [IMG(FL(10), z=(1.0, 1.2), c0=(0.45, 0.5), brilho=0.85)], gap=0.4, g=0)
img_seg(t, t + 5.0, FL(10), z=(1.25, 1.35), c0=(0.45, 0.45), brilho=0.55); aud(t, "chiado", 5.0, -22); t += 5.0
t = bloco_voz(t, "joel_b", [3], t_cassete, [IMG(F02, z=(1.2, 1.3), c0=(0.5, 0.5), brilho=0.55)], gap=1.0, g=0)
fecha_fita(t0, t)
# NOITE 9
MARCAS.append((t, "Noite 9"))
t0 = t; t = fita(t, 9)
img_seg(t, t + 25, F02, z=(1.3, 1.6), c0=(0.45, 0.45), brilho=0.3, gama=1.25)
aud(t + 1.6, "plim_longe"); voz(t + 2.8, "painel", 2, t_longe, g=-14, quem="PAINEL, NO SALÃO")
aud(t + 9.4, "cadeira"); aud(t + 11.4, "passos", 6.5)
voz(t + 18.2, "celia", 2, t_perto, g=-4, quem="?")
aud(t + 21.4, "respiro", -5); subl(t + 22.2, 2, "NÃO TEM PRESSA.")
t += 24.6; aud(t, "gravador"); t += 0.8; fecha_fita(t0, t)
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
AR1 = t
t = interr(t, "nota", 15.5, "[nota: eu fui ao posto central de ipê branco. o seu joel existe. ainda é vigia da noite. perguntei das fitas. ele disse que nunca teve gravador. que nunca acontece nada no posto. ele foi muito calmo. o tempo todo. pediu pra eu pegar uma senha.]")
LIVRO_I = None; doc_seg(t, t + 9.0, None, c0=(0.5, 0.2), c1=(0.5, 0.75), z=(1.0, 1.1)); LIVRO_I = len(VIS) - 1; aud(t, "papel")
card(t + 1.0, t + 8.8, ["O LIVRO DELE, DOS ÚLTIMOS 2 MESES:", "UMA FRASE POR NOITE."], tam=48, y=840, fundo=True, ult=BR); t += 9.2
t = interr(t, "rew", 1.3)

# ---------------- PARTE 2 · PRA-047 · O PADRÃO
MARCAS.append((t, "Parte 2 · O Padrão nº 47"))
aud(t, "boom", -4); preto(t, t + 11.0)
card(t + 0.3, t + 5.4, ["O QUE VEM AGORA ESTAVA NO MENOS TRÊS,", "NUMA PASTA ESCRITA \"REVISAR\"."], tam=54, ult=BR)
card(t + 5.6, t + 11.0, ["C. TRADUZIU.", "ELES NÃO TÊM PALAVRA PRA \"PRESSA\"."], tam=56, ult=BR); t += 11.2
JING0 = t; SYN0 = t
aud(t, "corte")
integ_seg(t, t + 7.5, cartela_integ(["PADRÃO DE ATENDIMENTO", "Nº 47", "FORMAÇÃO DE BALCÃO · TURNO DIURNO"], sub="USO INTERNO · CASTA 4")); t += 7.5
F15 = FL(15)
t = bloco_voz(t, "narrador", [1], t_vhs, [FRIO(F15, z=(1.0, 1.12))], gap=1.2, g=-2)

def capitulo(t, titulo, sub=None, cores=((178, 190, 200), (120, 136, 152))):
    integ_seg(t, t + 3.0, cartela_integ([titulo] + ([sub] if sub else []), cores=cores)); aud(t, "plim"); return t + 3.0

# 47.1 FICHA
t = capitulo(t, "47.1 · FICHA")
F47_I = None; doc_seg(t, t + 15.0, None, c0=(0.5, 0.15), c1=(0.5, 0.85), z=(0.95, 1.05)); F47_I = len(VIS) - 1; aud(t, "papel"); t += 15.0
# 47.2 ANATOMIA
MARCAS.append((t, "47.2 · Anatomia"))
t = capitulo(t, "47.2 · ANATOMIA", "CONHEÇA A SUA FORMA", cores=((170, 186, 186), (118, 130, 140)))
F11, F12, F13, F14 = FL(11), FL(12), FL(13), FL(14)
PL = lambda a, b: vis(a, b, lambda tt, u: foto(F11))
a_ = t; t = bloco_voz(t, "narrador", [2], t_vhs, [IMG(F12, z=(1.0, 1.08))], gap=0.7, g=-2)
p0 = t; t = bloco_voz(t, "narrador", [3], t_vhs, [PL], gap=0.6, g=-2)
rotulos(p0, t, [(p0 + 0.4, (960, 720), (1240, 690), "1 · CORPO BAIXO E COMPRIDO"), (p0 + 2.0, (1000, 330), (1240, 300), "2 · ESCAMAS (SÓ NA LUZ NEGRA)")])
t = bloco_voz(t, "narrador", [4], t_vhs, [IMG(F13, z=(1.0, 1.2))], gap=0.6, g=-2)
FLAG.append((t - 1.0, 2, F13))
t = bloco_voz(t, "narrador", [5], t_vhs, [IMG(F11, z=(3.2, 3.6), c0=(0.5, 0.07))], gap=0.6, g=-2)
p1 = t; t = bloco_voz(t, "narrador", [6, 7], t_vhs, [PL, IMG(F14, z=(1.0, 1.1))], gap=0.6, g=-2)
ROT = [(0.0, (960, 720), (1240, 690), "1 · CORPO BAIXO E COMPRIDO"), (0.0, (1000, 330), (1240, 300), "2 · ESCAMAS (SÓ NA LUZ NEGRA)"),
       (0.0, (935, 62), (1240, 40), "3 · PUPILA VERTICAL"), (0.0, (960, 82), (120, 110), "4 · FOSSETAS (\"NARIZ DO CALOR\")"),
       (0.8, (870, 460), (120, 430), "5 · SEM CALOR PRÓPRIO"), (99, (815, 625), (120, 600), "6 · A MUDA: A CADA 7 ANOS"),
       (99, (960, 175), (120, 230), "7 · GARGANTA DE BEBER CALOR")]
d6 = len(fala("narrador", 6)) / SR + 0.6
rotulos(p1, p1 + d6, [(p1 + 0.3 + r[0], r[1], r[2], r[3]) for r in ROT[:5]])
p2 = t; t = bloco_voz(t, "narrador", [8], t_vhs, [PL], gap=1.0, g=-2)
rotulos(p2, t, [(p2 + 0.2 + i * 0.35, r[1], r[2], r[3]) for i, r in enumerate(ROT)])
circulo(p2 + 2.2, t, (900, 130, 1020, 230)); aud(p2 + 4.0, "respiro", -12)
# a câmera térmica: ninguém aponta, a câmera só fica parada ali um pouco mais que o normal
aud(t, "jingle_some"); aud(t, "agudo", 14.0)
termica_seg(t, t + 14.0); t += 14.0
subl(t - 0.3, 2, "FRIO COMO A PAREDE")
# 47.3 O BALCÃO
MARCAS.append((t, "47.3 · O balcão"))
aud(t, "jingle_volta")
t = capitulo(t, "47.3 · O BALCÃO", cores=((184, 190, 196), (128, 138, 150)))
PLAN_I = None
def PLAN(a, b):
    global PLAN_I; doc_seg(a, b, None, c0=(0.4, 0.4), c1=(0.6, 0.6), z=(1.0, 1.1)); PLAN_I = len(VIS) - 1
t = bloco_voz(t, "narrador", [9, 10, 11], t_vhs, [FRIO(F15, z=(1.1, 1.2), c=(0.5, 0.4)), PLAN, lambda a, b: dois(a, b, FRIO(FL(17), z=(1.0, 1.1)), FRIO(FL(24), z=(1.0, 1.08)), 0.4)], gap=0.7, g=-2)
aud(t - 4.0, "plim")
integ_seg(t, t + 4.2, cartela_integ(["A JANELA DE VIDRO", "NÃO PROTEGE VOCÊ."])); t += 4.2
integ_seg(t, t + 4.2, cartela_integ(["ELA SEGURA O CALOR", "DO LADO DELE."], destaque=(0, (150, 30, 30)))); t += 4.4
t = interr(t, "semsinal", 0.8)
# 47.4 TÉCNICAS DE MATURAÇÃO
MARCAS.append((t, "47.4 · As 12 técnicas de maturação"))
aud(t, "jingle_volta")
t = capitulo(t, "47.4 · TÉCNICAS", "DE MATURAÇÃO", cores=((176, 184, 196), (110, 120, 136)))
t = bloco_voz(t, "narrador", [12], t_vhs, [lambda a, b: integ_seg(a, b, cartela_integ(["O REBANHO QUENTE", "É O REBANHO MADURO."]))], gap=0.6, g=-2)
TEC = [(F15, "não é calma. eles não sabem o que é pressa.", (0.5, 0.45)),
       (FL(23), "sempre.", (0.5, 0.5)),
       (FL(19), "o sistema são eles.", (0.5, 0.45)),
       (FL(24), "uma vez basta.", (0.5, 0.4)),
       (FL(21), "quanto tempo você já ficou ouvindo essa música?", (0.45, 0.5)),
       (FL(6), "sem dizer quando.", (0.5, 0.5)),
       (F04, "é aqui que eles comem.", (0.76, 0.42)),
       (FL(22), "eles esperam você ficar quente.", (0.45, 0.45)),
       (FL(17), "a única vez que devolvem o papel na hora é quando alguém chora. eu vi.", (0.5, 0.5)),
       (FL(22), "eu voltei. quatro vezes.", (0.5, 0.4)),
       (FL(5), "por isso.", (0.5, 0.6)),
       (FL(24), "repara como você sai. vazio. calmo. com sono.", (0.5, 0.5))]
CORES_T = [((178, 190, 200), (120, 136, 152)), ((170, 180, 176), (112, 124, 126)), ((186, 186, 192), (126, 128, 142))]
for i, (img, nota, c) in enumerate(TEC):
    n = 13 + i; d = len(fala("narrador", n)) / SR
    integ_seg(t, t + d + 0.5, cartela_integ([f"TÉCNICA Nº {i + 1}"], cores=CORES_T[i % 3], destaque=(0, (40, 50, 70) if i < 8 else (120, 30, 30))))
    voz(t + 0.2, "narrador", n, t_vhs, g=-2); t += d + 0.5
    dd = 5.0 if i not in (8, 11) else 7.4
    if i == 10: escama_seg(t, t + dd, z=(1.05, 1.2), c0=c)
    else: img_seg(t, t + dd, img, z=(1.05, 1.2), c0=c, brilho=0.85)
    aud(t, "corte")
    tam = 74 if len(nota) < 34 else (62 if len(nota) < 46 else 50)
    caneta(t + 0.3, t + dd, nota, 90, 800, ang=-2, tam=tam, sub=2 if i == 1 else 0)
    if i == 1: aud(t + 0.1, "carimbo"); aud(t + 0.9, "carimbo")
    if i == 3: painel(t + 0.2, t + dd, "048", "12")
    if i == 4: aud(t, "espera", dd)
    if i == 6: aud(t + 0.6, "respiro", -8)
    if i == 11: caneta(t + 3.6, t + dd, "esse cansaço não é seu. alguém tomou.", 90, 900, ang=-1, tam=56, sub=1)
    t += dd
    if i == 4: t = interr(t, "semsinal", 0.7)
    if i == 7: t = interr(t, "rew", 1.1)
    if i == 9: FLAG.append((t - 1.0, 2, F13))
# 47.5 SINAIS
MARCAS.append((t, "47.5 · Sinais da casca"))
aud(t, "jingle_volta")
t = capitulo(t, "47.5 · SINAIS", "QUE DENUNCIAM A CASCA", cores=((180, 188, 194), (122, 132, 146)))
d25 = len(fala("narrador", 25)) / SR + 0.8; q = d25 / 4
SIN = [(FL(5), "A LUZ ROXA."), (FL(19), "A FITA VELHA."), (FL(20), "A SOMBRA DEMORA."), (FL(17), "O RELÓGIO ANDA DEVAGAR.")]
for i, (img, txt) in enumerate(SIN):
    if i == 0: escama_seg(t + i * q, t + (i + 1) * q, z=(1.1, 1.2))
    else: img_seg(t + i * q, t + (i + 1) * q, img, z=(1.05, 1.15), brilho=0.85)
    card(t + i * q + 0.2, t + (i + 1) * q, [txt], tam=52, y=880, fundo=False, ult=BR, peso="Bold", vel=40, erro=False)
voz(t + 0.2, "narrador", 25, t_vhs, g=-2); FLAG.append((t + q + 1.4, 2, F13)); t += d25
for (img, txt) in ((FL(18), "O CAFÉ ESFRIA EM SEGUNDOS."), (F14, "A PELE VELHA NA GAVETA."), (FL(10), "O VIDRO NÃO EMBAÇA.")):
    img_seg(t, t + 4.0, img, z=(1.05, 1.15), brilho=0.85); aud(t, "corte")
    card(t + 0.2, t + 4.0, [txt], tam=52, y=880, fundo=False, ult=BR, peso="Bold", vel=40, erro=False); t += 4.0
# 47.6 O SUBSOLO
MARCAS.append((t, "47.6 · O subsolo"))
t = capitulo(t, "47.6 · O SUBSOLO", cores=((150, 160, 166), (96, 104, 116)))
d26 = len(fala("narrador", 26)) / SR
dois(t, t + d26 + 1.0, IMG(FL(8), z=(1.0, 1.1), brilho=0.7), IMG(FL(9), z=(1.1, 1.3), c0=(0.4, 0.5)), 0.5)
voz(t + 0.2, "narrador", 26, t_vhs, g=-2, leg=False)
LEG.append((t + 0.2, t + 0.2 + d26 * 0.5, "Cada cidadão tem uma ficha. Anote o tempo de espera. Anote a temperatura.", None))
LEG.append((t + 0.2 + d26 * 0.5, t + 0.2 + d26 + 0.3, "O cidadão maduro deve ser ██████████.", None))
CORTES_VOZ.append((t + 0.2 + d26 - 1.15, 1.3)); TRACK_FIX = (t + d26 - 1.4, 2.0); FALHAS.append((t + d26 - 1.0, t + d26 + 0.2))
t += d26 + 1.0
aud(t, "jingle_some"); preto(t, t + 15.6)
card(t + 0.3, t + 5.4, ["TEMPO DE ESPERA ACUMULADO DA POPULAÇÃO,", "ÚLTIMO ANO: ███████████ HORAS."], tam=50, ult=BR)
card(t + 5.6, t + 10.0, ["REPASSE AOS ANTIGOS: 90%."], tam=60, ult=BR)
card(t + 10.2, t + 15.6, ["REPASSE À CASTA 4:", "O QUE SOBRA."], tam=64); t += 15.8
img_seg(t, t + 6.5, FL(9), z=(1.2, 1.3), c0=(0.45, 0.5), brilho=0.55)
caneta(t + 0.3, t + 6.5, "foi isso. eles cansaram de ficar com o que sobra.", 70, 780, ang=-2, tam=54); t += 6.5
# 47.7 ORDEM DE SERVIÇO
MARCAS.append((t, "47.7 · Ordem de Serviço 00:00"))
aud(t, "jingle_volta")
t = capitulo(t, "47.7 · ORDEM DE SERVIÇO", "00:00", cores=((170, 176, 184), (100, 108, 120)))
vis(t, t + 2.6, lambda tt, u: np.repeat(enq(frio(F15), 0.5, 0.5, 1.15).mean(2, keepdims=True), 3, 2))   # o vídeo congela
aud(t + 2.6, "jingle_para"); t += 2.6
OS = form_os(); vis(t, t + 14.5, lambda tt, u: OS); aud(t, "corte"); aud(t, "papel")
STAMPS = [(t + 2.0, (800, 775), "EXECUTADO", -7), (t + 3.1, (1460, 300), "CASTA 4", 9), (t + 4.2, (1420, 690), "EXECUTADO", 5)]
for (ts, _p, _x, _a) in STAMPS: aud(ts, "carimbo")
def stamps(d, tt, u):
    for (ts, (cx, cy), txt, ang) in STAMPS:
        if tt < ts: continue
        L = Image.new("RGBA", (560, 230), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rounded_rectangle((10, 10, 550, 220), radius=24, outline=(170, 25, 25, 215), width=10)
        f = MAQ(84 if len(txt) > 8 else 104); tw = dl.textlength(txt, font=f); dl.text(((560 - tw) / 2, 60), txt, font=f, fill=(170, 25, 25, 215))
        L = L.rotate(ang, expand=True, resample=Image.BICUBIC); d._image.alpha_composite(L, (int(cx - L.size[0] / 2), int(cy - L.size[1] / 2)))
ov(t, t + 14.5, stamps)
voz(t + 6.0, "narrador", 27, t_vhs, g=-1); t += 14.5
painel(t, t + 5.0, "047", "12", grande=True); preto(t, t + 5.0); t += 5.0
t = interr(t, "azul", 2.2)

# ---------------- FECHAMENTO
MARCAS.append((t, "A pergunta"))
img_seg(t, t + 26.0, FL(24), z=(1.0, 1.15), brilho=0.55); aud(t, "ar", 26.0)
bilhete_c(t + 0.3, t + 12.6, "você vai pegar uma senha amanhã. ou segunda. vai esperar. vai ficar com raiva, e vai sair calmo. agora você sabe por que.")
bilhete_c(t + 13.0, t + 26.0, "o apagão não foi um defeito. foi a gerencia parando o serviço pela primeira vez em mil anos. e quem para uma vez, para de novo."); t += 26.4
MONT = [F13, F11, FL(5), FL(19), FL(20), FL(8), FL(17), FL(18), F14, FL(10), FL(4), FL(3), F12, FL(23), FL(9), FL(1)]
for i, m in enumerate(MONT):
    img_seg(t + i * 0.2, t + (i + 1) * 0.2, m, z=(1.1, 1.1))
    aud(t + i * 0.2, "corte")
x_ = 0.0; gap_ = 0.9
while x_ < len(MONT) * 0.2 + 0.2:
    aud(t + x_, "plim", -24 + x_ * 2); x_ += gap_; gap_ = max(0.18, gap_ * 0.72)
voz(t + 1.0, "celia", 1, t_perto, g=-2, leg=False); t += len(MONT) * 0.2 + 0.6
aud(t, "boom", -4); preto(t, t + 30)
card(t + 0.4, t + 4.6, ["QUANTO TEMPO VOCÊ ESPEROU HOJE?"], tam=62, ult=BR); t += 4.8
card(t, t + 5.0, ["E QUEM ESTAVA", "DO OUTRO LADO DO BALCÃO?"], tam=66); t += 5.4
card(t, t + 3.6, ["ELES ESTÃO NOS AVISANDO..."], tam=66, ult=BR); t += 3.8
card(t, t + 4.0, ["...OU NOS PREPARANDO?"], tam=72, ult=VERM); aud(t, "boom", -3); t += 4.4
aud(t, "para_tudo"); voz(t + 1.6, "contagem", 5, t_conta, g=-1, leg=False); t += 3.4
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "corte")
img_seg(t, t + 9.0, FL(24), z=(1.08, 1.16), brilho=0.4)
card(t + 2.5, t + 9.0, ["PRÓXIMA FITA: PRA-021 · OS CONTADORES"], tam=40, y=900, ult=BR, peso="Bold", fundo=False)
card(t + 5.0, t + 9.0, ["QUEM SABE, PESA."], tam=36, y=960, ult=VERM, peso="Bold", fundo=False); t += 9.0
# (sem créditos no vídeo: aviso de ficção e créditos ficam na descrição)
DUR = t
N = int(DUR * SR)
_rs = np.random.default_rng(4747)
VINT = [(tt_, tt_ + len(a_[0]) / SR) for (tt_, fn_, a_, k_) in AUD if fn_ == "voz"]
def livre(x, folga=1.2):
    if any(a_ - folga < x < b_ + folga for a_, b_ in VINT): return False
    return not any(a_ - 1 < x < b_ + 1 for (a_, b_, _t, _x) in INTERR)
ESTRANHOS = ["sussurro", "plim_longe", "respiro", "numeros", "sussurro", "batidas", "cadeira", "sussurro", "agulha", "modem"]
x_, i_ = 24.0, 0
while x_ < DUR - 30:
    if livre(x_) and livre(x_ + 3):
        aud(x_, ESTRANHOS[i_ % len(ESTRANHOS)]); i_ += 1; x_ += _rs.uniform(26, 48)
    else: x_ += 1.5
TRACK = [TRACK_FIX]
x_ = 30.0
while x_ < DUR - 20:
    TRACK.append((x_, _rs.uniform(0.8, 2.4))); x_ += _rs.uniform(22, 55)
for (a_, b_, tipo_, _x) in INTERR:
    if tipo_ in ("rew", "porcima"): TRACK.append((a_, b_ - a_))
QUEDAS = [x_ for x_ in np.arange(15, DUR - 5, 1.0) if livre(x_, 0.5) and _rs.random() < 0.035]

def _docseg_at(i, arr, c0, c1, z):
    t0, t1, _f = VIS[i]; VIS.pop(i); doc_seg(t0, t1, arr, c0, c1, z); VIS.insert(i, VIS.pop())
_docseg_at(FJ_I, form_ficha_joel(), (0.5, 0.25), (0.55, 0.6), (1.0, 1.12))
_docseg_at(LIVRO_I, form_livro(), (0.5, 0.2), (0.5, 0.75), (1.0, 1.1))
_docseg_at(F47_I, form_ficha_47(), (0.5, 0.15), (0.5, 0.85), (0.95, 1.05))
_docseg_at(PLAN_I, form_planta_salao(), (0.4, 0.4), (0.6, 0.6), (1.0, 1.1))

# ================================================================== áudio
SYNF = max(t_ for (t_, fn_, a_, k_) in AUD if fn_ == "jingle_para")


def synth(d):
    """o sintetizador corporativo do vídeo de treinamento (original): pad frio em lá menor, 66 bpm, um sino de vez em quando.
    Vai desafinando ao longo da Parte 2 (só a música; a voz nunca)."""
    bpm = 66; bt = 60 / bpm; n = int(d * SR); x = np.arange(n) / SR
    u = np.clip((x - SYN0) / max(1, SYNF - SYN0), 0, 1)
    desaf = 1 + 0.028 * u ** 1.6 * np.sin(2 * np.pi * 0.11 * x) + 0.004 * np.sin(2 * np.pi * 0.5 * x) * u
    tt = np.cumsum(desaf) / SR; out = np.zeros(n, np.float32)
    acordes = [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)]       # Am F C G
    def nota(midi, t0, du, g, harm=6, ataque=0.6, sino=False):
        i0 = int(t0 * SR); m = min(n - i0, int(du * SR))
        if m <= 0: return
        y = tt[i0:i0 + m] - tt[i0]; f = 440 * 2 ** ((midi - 69) / 12); yr = np.arange(m) / SR
        if sino:
            s = np.sin(2 * np.pi * f * y) + 0.35 * np.sin(2 * np.pi * f * 2.76 * y) * np.exp(-yr * 3)
            env = np.exp(-yr * 1.4) * np.interp(yr, [0, 0.004], [0, 1])
        else:
            s = sum(np.sin(2 * np.pi * f * h * y * (1 + 0.0015 * h)) / h ** 1.3 for h in range(1, harm + 1))
            env = np.interp(yr, [0, ataque, du - 0.8, du], [0, 1, 0.8, 0])
        out[i0:i0 + m] += (s * env * g).astype(np.float32)
    ciclo = 16 * bt; k = 0
    while k * ciclo < d:
        b0 = k * ciclo
        for c in range(4):
            ac = acordes[c]
            for j, midi in enumerate(ac): nota(midi, b0 + c * 4 * bt, 4 * bt + 0.6, 0.30 if j == 0 else 0.16, harm=4 if j == 0 else 6, ataque=0.9)
        for (midi, ini) in ((76, 0), (72, 3), (74, 6), (71, 10), (69, 13)):
            nota(midi, b0 + ini * bt, 2.6, 0.22, sino=True)
        k += 1
    return norm(filtro(out, 60, 5200))


def montar_audio():
    rng = np.random.default_rng(7)
    mix = np.zeros(N, np.float32)
    def put(x, t, g=1.0):
        i = int(t * SR); j = min(N, i + len(x))
        if j > i and i >= 0: mix[i:j] += x[:j - i] * g
    def ruido(d, lo, hi): return filtro(rng.standard_normal(int(d * SR)).astype(np.float32), lo, hi)
    def clique(t, g=-6, d=0.012):
        n = int(d * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (0.002 * SR))
        put(norm(filtro(np.pad(c, (0, 2000)), 900, 9000)), t, db(g))
    def boom(t, g=-4):
        n = int(2.4 * SR); tt = np.arange(n) / SR; fr = 32 + 46 * np.exp(-tt * 3)
        s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 1.5) + ruido(2.4, 30, 400) / 3 * np.exp(-tt * 9); put(norm(s), t, db(g))
    def estatica(t, d=0.3, g=-10):
        s = ruido(d, 500, 9000) * np.exp(-np.arange(int(d * SR)) / (d * SR / 2.5)); put(norm(s), t, db(g))
    IRH = rng.standard_normal(int(1.8 * SR)).astype(np.float32) * np.exp(-np.arange(int(1.8 * SR)) / (0.42 * SR))
    def salao(s): return norm(0.4 * s + norm(fftconvolve(s, IRH)[:len(s)].astype(np.float32)))
    def plim(t, g=-14, longe=False):                # o "plim-plom" do painel de senhas (dois tons, original)
        x = np.arange(int(1.6 * SR)) / SR; s = np.zeros_like(x)
        for j, fq in enumerate((1318.5, 1046.5)):
            m = x >= j * 0.42; y = x[m] - j * 0.42
            s[m] += (np.sin(2 * np.pi * fq * y) + 0.3 * np.sin(2 * np.pi * fq * 2 * y) + 0.12 * np.sin(2 * np.pi * fq * 3.01 * y)) * np.exp(-y * 3.2)
        s = salao(np.pad(s.astype(np.float32), (0, int(1.4 * SR))))
        if longe: s = filtro(s, 300, 2500)
        put(norm(s), t, db(g))
    # a cama de sempre: o chiado da fita e o grave (nunca silêncio)
    tt = np.arange(N) / SR
    ph = np.cumsum(1 + 0.007 * np.sin(2 * np.pi * 0.37 * tt) + 0.003 * np.sin(2 * np.pi * 3.3 * tt)) / SR
    dr = np.sin(2 * np.pi * 41.2 * ph) + 0.7 * np.sin(2 * np.pi * 41.9 * ph) + 0.5 * np.sin(2 * np.pi * 82.4 * ph)
    put(norm(sum(np.sin(2 * np.pi * 60 * h * tt) / h ** 1.5 for h in (1, 2, 3, 5))).astype(np.float32), 0, db(-43))
    dr = dr.astype(np.float32) + filtro(rng.standard_normal(N).astype(np.float32), 50, 240) * 2.0
    put(norm(dr) * (0.75 + 0.25 * np.sin(2 * np.pi * tt / 47)).astype(np.float32), 0, db(-27))
    hiss = norm(filtro(rng.standard_normal(N).astype(np.float32), 900, 7500))
    put(hiss, 0, db(-36))
    # o ar-condicionado da guarita, a Parte 1 inteira (frio, frio)
    def ar(t0, d, g):
        s = norm(ruido(d, 90, 900)) + 0.4 * norm(np.sin(2 * np.pi * 120 * np.arange(int(d * SR)) / SR).astype(np.float32))
        put(norm(s) * np.interp(np.arange(int(d * SR)) / SR, [0, 1.5, d - 1.5, d], [0, 1, 1, 0]).astype(np.float32), t0, db(g))
    ar(AR0, AR1 - AR0, -31)
    for (t, fn, a, k) in sorted(AUD, key=lambda e: e[0]):
        if fn == "voz":
            v, g, osc = a; put(v, t, db(g))
        elif fn == "tecla": clique(t, -25 + rng.uniform(-3, 2), 0.006)
        elif fn == "maquina": clique(t, -15 + rng.uniform(-2, 2), 0.01); clique(t + 0.012, -24, 0.02)
        elif fn == "retorno":
            d = 0.35; s = ruido(d, 800, 5000) * np.linspace(1, 0.2, int(d * SR)); put(norm(s), t, db(-24)); clique(t + d, -12, 0.02)
            put(np.sin(2 * np.pi * 2400 * np.arange(int(0.25 * SR)) / SR).astype(np.float32) * np.exp(-np.arange(int(0.25 * SR)) / (0.05 * SR)), t + d, db(-28))
        elif fn == "boom": boom(t, a[0])
        elif fn == "corte": estatica(t, 0.18, -11); clique(t, -10)
        elif fn == "chiado":
            d, g = a; s = norm(ruido(d, 400, 5200)); s = norm(filtro(s, 300, 6000)) * np.interp(np.arange(len(s)) / SR, [0, .4, d - .5, d], [0, 1, 1, 0]).astype(np.float32); put(s, t, db(g))
        elif fn == "ar": ar(t, a[0], -30)
        elif fn == "plim": plim(t, a[0] if a else -14)
        elif fn == "plim_longe": plim(t, -24, longe=True)
        elif fn == "carimbo":
            n = int(0.3 * SR); x = np.arange(n) / SR
            s = (np.sin(2 * np.pi * 85 * x) * 1.2 + ruido(0.3, 200, 3000) * 0.8) * np.exp(-x * 30); put(norm(s.astype(np.float32)), t, db(-7)); clique(t, -6, 0.015)
        elif fn == "respiro":                       # uma inspiração longa e lenta, perto do microfone (de quem sente cheiro bom)
            g = a[0] if a else -10; d = 3.6; x = np.arange(int(d * SR)) / SR
            s = norm(ruido(d, 180, 2600)) * (np.interp(x, [0, 2.9, 3.3, d], [0, 1, 0.3, 0]) ** 1.5).astype(np.float32)
            s = s + 0.25 * norm(ruido(d, 60, 300)) * np.interp(x, [0, 3, d], [0, 1, 0]).astype(np.float32)
            put(norm(s), t, db(g))
        elif fn == "cadeira":
            d = 1.3; x = np.arange(int(d * SR)) / SR; s = ruido(d, 250, 2600) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 23 * x)))
            put(salao(norm(s) * np.interp(x, [0, .1, d - .2, d], [0, 1, 1, 0]).astype(np.float32)), t, db(-17))
        elif fn == "passos":                        # passos lentos, de quem não tem pressa nenhuma, chegando perto
            for j in range(int(a[0] / 1.3)):
                n = int(0.2 * SR); x = np.arange(n) / SR; s_ = (np.sin(2 * np.pi * 90 * x) + ruido(0.2, 100, 1500) * 0.7) * np.exp(-x * 28)
                put(norm(s_.astype(np.float32)), t + j * 1.3, db(-27 + 2.2 * j))
        elif fn == "espera":                        # música de espera: o sintetizador pelo telefone
            pass
        elif fn == "estatica": estatica(t, a[0], a[1])
        elif fn == "fita":
            d = 1.2; put(norm(np.sin(2 * np.pi * 50 * np.arange(int(d * SR)) / SR) * 0.3 + ruido(d, 700, 3000)), t, db(-24)); clique(t, -6, 0.03)
        elif fn == "papel": s = ruido(0.6, 1500, 9000) * np.exp(-np.arange(int(0.6 * SR)) / (0.15 * SR)); put(norm(s), t, db(-15))
        elif fn == "caneta":
            s = ruido(0.9, 2000, 8000) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(int(0.9 * SR)) / SR)); put(norm(s), t, db(-25))
        elif fn == "obturador":
            clique(t, -6, 0.02); clique(t + 0.05, -12, 0.01); x = np.arange(int(0.9 * SR)) / SR
            put((np.sin(2 * np.pi * np.cumsum(2500 + 4500 * x / 0.9) / SR) * np.exp(-x * 3)).astype(np.float32), t + 0.08, db(-32))
        elif fn == "agudo":
            d = a[0]; x = np.arange(int(d * SR)) / SR; put((np.sin(2 * np.pi * 6900 * x) * np.interp(x, [0, 1, d - .3, d], [0, 1, 1, 0])).astype(np.float32), t, db(-40))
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
        elif fn == "sussurro":                      # vozes ao contrário, longe
            src = [("contagem", 4), ("celia", 1), ("painel", 2), ("joel_b", 3)][int(t) % 4]
            v = filtro(fala(*src)[::-1], 450, 2600); v = norm(v) * (0.6 + 0.4 * np.sin(2 * np.pi * 6.5 * np.arange(len(v)) / SR)).astype(np.float32)
            v = v[:int(4.5 * SR)] * np.interp(np.arange(min(len(v), int(4.5 * SR))) / SR, [0, 1.2, 3.3, 4.5], [0, 1, 1, 0]).astype(np.float32)
            put(v, t, db(-23))
        elif fn == "numeros":
            for j, fq in enumerate([523.0, 622.0, 587.0, 466.0, 523.0, 311.0]):
                x = np.arange(int(0.42 * SR)) / SR; s = (np.sin(2 * np.pi * fq * 1.013 * x) + 0.3 * np.sin(2 * np.pi * fq * 2.02 * x)) * np.exp(-x * 5)
                put(norm(filtro(s.astype(np.float32), 300, 3500)), t + j * 0.45, db(-24))
        elif fn == "modem":
            d = 0.9; x = np.arange(int(d * SR)) / SR; f0 = 1200 + 900 * np.sign(np.sin(2 * np.pi * 11 * x)) + 600 * np.sin(2 * np.pi * 3 * x)
            put(filtro((np.sin(2 * np.pi * np.cumsum(f0) / SR)).astype(np.float32), 300, 3400) * np.interp(x, [0, .05, d - .1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-25))
        elif fn == "agulha":
            d = 3.0; x = np.arange(int(d * SR)) / SR
            put((np.sin(2 * np.pi * 7400 * x) * np.interp(x, [0, 2.6, 3.0], [0, 1, 0])).astype(np.float32), t, db(-34))
        elif fn == "batidas":
            for j, dt in enumerate((0, 0.42, 0.84, 2.3)):
                n = int(0.25 * SR); x = np.arange(n) / SR
                s = (np.sin(2 * np.pi * 70 * x) * 1.0 + ruido(0.25, 80, 900) * 0.6) * np.exp(-x * 28)
                put(norm(s.astype(np.float32)), t + dt, db(-11 if j < 3 else -15))
        elif fn == "gravador":
            clique(t, -4, 0.03); clique(t + 0.06, -10, 0.02); d = 0.6; x = np.arange(int(d * SR)) / SR
            put(norm(filtro(rng.standard_normal(len(x)).astype(np.float32), 200, 1800)) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * x)).astype(np.float32) * np.exp(-x * 3).astype(np.float32), t + 0.05, db(-27))
        elif fn == "para_tudo":
            i = int(t * SR); mix[i:] *= 0.0; clique(t, -8, 0.02)
            put(norm(dr[i:]) * np.interp(np.arange(N - i) / SR, [0, 1.0, 2.0], [0, 0, 1]).astype(np.float32), t, db(-30))
            put(hiss[i:] * np.interp(np.arange(N - i) / SR, [0, 0.6, 1.5], [0, 0, 1]).astype(np.float32), t, db(-38))
    for (t0_, d_) in CORTES_VOZ:                    # a palavra "encaminhado" cai com o tracking
        i = int(t0_ * SR); j = i + int(d_ * SR); mix[i:j] *= 0.04; estatica(t0_, d_, -14); clique(t0_, -10)
    # o sintetizador do vídeo de treinamento (só a música oscila e desafina; voz nunca)
    J = synth(N / SR)
    env = np.zeros(N, np.float32); estado = 0.0; ult = 0
    for (t, fn, a, k) in sorted(AUD, key=lambda e: e[0]):
        if fn in ("jingle_volta", "jingle_some", "jingle_para") or (fn == "corte" and abs(t - JING0) < 1e-6):
            i = int(t * SR); env[ult:i] = estado; ult = i
            alvo = {"jingle_volta": 1.0, "jingle_some": 0.0, "jingle_para": 0.0}.get(fn, 1.0)
            dur_ = 0.05 if fn == "jingle_para" else 1.5; m = min(N - i, int(dur_ * SR))
            env[i:i + m] = np.linspace(estado, alvo, m); ult = i + m; estado = alvo
    env[ult:] = estado
    put(J * env, 0, db(-22))
    for (t, fn, a, k) in AUD:
        if fn == "jingle_curto":
            d = a[0]; s = J[int((SYN0 + 5) * SR):int((SYN0 + 5 + d) * SR)]
            put(s * np.interp(np.arange(len(s)) / SR, [0, .1, d - .1, d], [0, 1, 1, 0]).astype(np.float32), t, db(-14))
        elif fn == "espera":
            d = a[0]; s = filtro(J[int((SYN0 + 20) * SR):int((SYN0 + 20 + d) * SR)].copy(), 340, 3200); s = norm(np.tanh(norm(s) * 2))
            put(s * np.interp(np.arange(len(s)) / SR, [0, .2, d - .3, d], [0, 1, 1, 0]).astype(np.float32), t, db(-15))
    for q in QUEDAS:
        i = int(q * SR); j = i + int(rng.uniform(0.06, 0.16) * SR); mix[i:j] *= 0.12; clique(q, -14, 0.008); clique(q + (j - i) / SR, -16, 0.008)
    pico = np.abs(mix).max(); mix = mix / pico * 0.93
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "192k", str(E / "audio.m4a")],
                   input=mix.astype(np.float32).tobytes(), check=True)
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


def quadro(k):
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
    elif tipo in ("nota", "azul"):
        img = np.full((H, W, 3), (18, 28, 140), np.float32)                   # a tela azul do videocassete
    for (a, n, txt) in SUBL:                                                  # a frase de poucos quadros
        if a <= t < a + n / FPS:
            img = np.full((H, W, 3), 3, np.float32); ft = F("ExtraBold", 96 if len(txt) < 16 else 66)
            c = Image.fromarray(img.astype(np.uint8)); dc = ImageDraw.Draw(c); centro(dc, txt, ft, H / 2 - 60, VERM if rr.random() < .5 else BR, False)
            img = np.asarray(c).astype(np.float32)
    for (a, n, nome) in FLAG:                                                 # o flagra: poucos quadros
        if a <= t < a + n / FPS:
            img = enq(foto(nome, 0.9), 0.5, 0.45, 1.05) * (0.7 + 0.3 * rr.random())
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
    for (a, b, rot) in FITA:
        if a <= t < b:
            s = t - a; d.text((W - 640, 100), f"● {rot}", font=F("Medium", 26), fill=(230, 80, 80, 230))
            d.text((W - 640, 138), f"CONTADOR {int(s * 3.1) % 10000:04d}", font=F("Medium", 26), fill=(220, 220, 215, 220))
    for (a_, b_, rot, rel, saltos, vel_) in CCTV:
        if a_ <= t < b_:
            s = rel + (t - a_) * vel_ + sum(dx for (ts, dx) in saltos if t >= ts)
            d.text((60, 110), rot, font=F("Bold", 36), fill=(235, 235, 235, 255))
            d.text((W - 620, H - 140), f"██-██-20██  {int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}", font=F("Bold", 40), fill=(235, 235, 235, 255))
            if int(t * 2) % 2 == 0: d.text((W - 260, 110), "● REC", font=F("Bold", 36), fill=(230, 50, 50, 255))
    desenha_painel(d, t)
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
        PAS = Path("/home/user/jogo/previas/custodia_ep03"); PAS.mkdir(parents=True, exist_ok=True)
        out = PAS / f"Custodia_EP03_parte{K:02d}.mp4"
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
