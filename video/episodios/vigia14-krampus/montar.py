"""Ep. 14 Krampus — montagem do rascunho (30/11).
Cada frase da narração (voz.py → /tmp/claude-0/kr/voz_final.json) puxa um plano: as fotos do usuário (drive/dNN.png,
pedidos K e C), os versos fotográficos com a letra à mão (cartoes.py fotos), fotos reais do Commons (reais/cand), clipes
do Pixabay (videos/). Câmera lenta em cada plano (aproxima/desliza), grão de filme, vinheta, neve por cima nas cenas de
fora, a luz do abajur respirando nas cenas da mesa. Fusão de 0,8 s entre planos; corte seco só nos sustos.
Som: voz + trilha (Noite Feliz do avesso, abaixa sob a voz) + efeitos (sinos, batidas) + papel virando nos versos.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som]  → /tmp/claude-0/kr/Krampus_rascunho1.mp4"""
import json, math, re, subprocess, sys, unicodedata
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; KR = Path("/tmp/claude-0/kr")
DRV, CAND, VID, CART = AQUI / "drive", AQUI / "reais" / "cand", AQUI / "videos", KR / "cartoes"
AVATAR = AQUI.parents[1] / "painel" / "avatares" / "vigia_hd"; ABRIGO = AQUI.parents[1] / "painel" / "cenarios" / "abrigo_16x9.png"
FONTE = str(AQUI.parents[1] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H, FPS = 1920, 1080, 24
FUSAO = 0.8
M = json.load(open(KR / "marcas.json"))
sys.path.insert(0, str(AQUI.parent / "creepypasta01-smile-dog"))
from legendas import expandir                                    # "2013" → "dois mil e treze" (como no roteiro)
WS = []
for w, a_, b_, sec_ in json.load(open(KR / "voz_final.json")):
    WS += [(x, aa, bb, sec_) for x, aa, bb in expandir([(w, a_, b_)])]
rng = np.random.default_rng(14)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def achar(sec, frase, n=1):
    """início (s) da frase dentro da seção. A fala reconhecida difere do roteiro ("pras", números), então compara por
    semelhança: a janela de palavras mais parecida (a n-ésima, se a frase se repete)."""
    import difflib
    alvo = [norm(x) for x in frase.split()]; ws = [w for w in WS if w[3] == sec]; L = len(alvo)
    notas = []
    for i in range(len(ws)):
        jan = [norm(w[0]) for w in ws[i:i + L + 1]]
        r = max(difflib.SequenceMatcher(None, alvo, jan[:L + d]).ratio() for d in (-1, 0, 1) if L + d > 0)
        r += 0.15 * (jan[:1] == alvo[:1])
        notas.append((r, i))
    bons = sorted([x for x in notas if x[0] >= 0.62], key=lambda x: x[1])
    picos = [x for k, x in enumerate(bons) if not any(abs(x[1] - y[1]) < L and y[0] > x[0] for y in bons)]
    if len(picos) < n: raise KeyError(f"{sec}: '{frase}' não achada (melhor {max(notas)[0]:.2f})")
    if n == 1: return ws[max(notas)[1]][1]                      # a janela MAIS parecida (não a primeira que passa)
    return ws[picos[n - 1][1]][1]


# ---------------- imagem ----------------
_cache = {}


def carregar(arq, larg=2112):
    if arq not in _cache:
        im = cv2.imread(str(arq), cv2.IMREAD_COLOR)
        if im is None: raise FileNotFoundError(arq)
        h, w = im.shape[:2]; e = max(larg / w, larg * H / W / h)
        im = cv2.resize(im, (int(w * e + 0.5), int(h * e + 0.5)), interpolation=cv2.INTER_LANCZOS4 if e > 1 else cv2.INTER_AREA)
        _cache[arq] = im.astype(np.float32) / 255
    return _cache[arq]


def suave(p): p = min(1, max(0, p)); return 0.5 - 0.5 * math.cos(math.pi * p)


def kb(im, p, z0, z1, c0, c1):
    """Ken Burns: zoom z e centro c (frações da imagem) interpolados"""
    h, w = im.shape[:2]; z = z0 + (z1 - z0) * p; cx = c0[0] + (c1[0] - c0[0]) * p; cy = c0[1] + (c1[1] - c0[1]) * p
    esc = max(W / w, H / h) * z
    M_ = np.float32([[esc, 0, W / 2 - esc * cx * w], [0, esc, H / 2 - esc * cy * h]])
    return cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VINHETA = (1 - 0.55 * np.clip(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2 - 0.2, 0, 1))[..., None]
GRAO = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]


def grade(im, tipo):
    if tipo == "frio": im = im * np.float32([1.12, 0.98, 0.86]) * 0.92                        # BGR: puxa pro azul
    elif tipo == "quente": im = im * np.float32([0.82, 0.95, 1.08])
    elif tipo == "noite": im = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR) * 0.35 + im * 0.65; im = im * np.float32([1.15, 0.95, 0.8]) * 0.8
    return im


NEVE = rng.random((700, 4)).astype(np.float32)   # x, fase, tamanho, velocidade


def neve(im, t, forca=1.0):
    cam = np.zeros((H, W), np.float32)
    for x, fa, ta, ve in NEVE[: int(700 * forca)]:
        y = ((t * (40 + 90 * ve) + fa * H * 1.3) % (H * 1.15)) - 40
        xx = (x * W + 30 * math.sin(t * 0.7 + fa * 9)) % W
        r = 1 + 3 * ta ** 2
        cv2.circle(cam, (int(xx), int(y)), int(r), float(0.35 + 0.5 * ta), -1, lineType=cv2.LINE_AA)
    cam = cv2.GaussianBlur(cam, (0, 0), 1.2)
    return im + cam[..., None] * 0.55 * (1 - im)


def acabamento(im, f, abajur=False, t=0.0):
    if abajur: im = im * (0.93 + 0.05 * math.sin(t * 2.1) + 0.03 * math.sin(t * 7.3 + 1) + (0.04 if (f % 97) < 2 else 0))
    g = cv2.resize(GRAO[f % 6], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(im * VINHETA + g * 0.025, 0, 1)


# ---------------- vídeo ----------------
class Clipe:
    def __init__(self, arq, ini=0.0, vel=1.0):
        self.arq, self.ini, self.vel = str(arq), ini, vel; self.cap = None; self.idx = -1; self.fr = None

    def quadro(self, tl):
        if self.cap is None:
            self.cap = cv2.VideoCapture(self.arq); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        alvo = int((self.ini + tl * self.vel) * self.fps) % max(1, self.n - 1)
        if alvo < self.idx or alvo > self.idx + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, alvo); self.idx = alvo - 1
        while self.idx < alvo:
            ok, fr = self.cap.read(); self.idx += 1
            if ok: self.fr = fr
        im = cv2.resize(self.fr, (W, H), interpolation=cv2.INTER_AREA) if self.fr is not None else np.zeros((H, W, 3), np.uint8)
        return im.astype(np.float32) / 255


# ---------------- planos ----------------
PLANOS = []   # (inicio, fn(t, f), corte_seco)


def foto(t0, arq, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, tipo="neutro", nev=0.0, abajur=False, corte=False, dur=8.0, escuro=1.0):
    c1 = c1 or c0

    def fn(t, f):
        im = kb(carregar(arq), suave((t - t0) / dur) * 0.6 + 0.4 * min(1, (t - t0) / dur), z[0], z[1], c0, c1)
        im = grade(im, tipo) * escuro
        if nev: im = neve(im, t, nev)
        return acabamento(im, f, abajur, t)
    PLANOS.append((t0, fn, corte))


def video(t0, arq, ini=0.0, vel=1.0, tipo="frio", nev=0.0, z=(1.0, 1.06), escuro=1.0, corte=False, dur=8.0):
    c = Clipe(arq, ini, vel)

    def fn(t, f):
        im = c.quadro(t - t0); im = kb(im, min(1, (t - t0) / dur), z[0], z[1], (0.5, 0.5), (0.5, 0.5))
        im = grade(im, tipo) * escuro
        if nev: im = neve(im, t, nev)
        return acabamento(im, f)
    PLANOS.append((t0, fn, corte))


def preto(t0, corte=True):
    PLANOS.append((t0, lambda t, f: np.zeros((H, W, 3), np.float32), corte))


_botao = None


def vigia(t0, pose, botao=False, dur=8.0):
    """o Vigia no abrigo (avatar HD), respirando; com o botão de inscrição se pedir"""
    global _botao

    def fn(t, f):
        global _botao
        fundo = grade(kb(carregar(ABRIGO), (t - t0) / dur, 1.04, 1.1, (0.5, 0.5), (0.5, 0.45)), "noite") * 0.75
        av = cv2.imread(str(AVATAR / f"{pose}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        alt = int(760 * (1 + 0.006 * math.sin((t - t0) * 1.5))); e = alt / av.shape[0]
        av = cv2.resize(av, (int(av.shape[1] * e), alt), interpolation=cv2.INTER_AREA)
        x0, y0 = W // 2 - av.shape[1] // 2, H - alt + 40
        a = av[..., 3:4]; reg = fundo[max(0, y0):y0 + alt, x0:x0 + av.shape[1]]
        a = a[: reg.shape[0]]; reg[:] = reg * (1 - a) + av[: reg.shape[0], :, :3] * 0.92 * a
        if botao and t > t0 + 1.0:
            if _botao is None:
                b = Image.new("RGBA", (520, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
                d.rounded_rectangle((0, 0, 519, 119), 22, fill=(204, 18, 18, 235)); d.text((260, 60), "INSCREVA-SE  🔔", font=ImageFont.truetype(FONTE, 58), fill=(255, 255, 255, 255), anchor="mm")
                _botao = np.asarray(b).astype(np.float32)[..., [2, 1, 0, 3]] / 255
            k = suave((t - t0 - 1.0) / 0.4); bx, by = W // 2 - 260, int(H - 200 + (1 - k) * 80)
            reg2 = fundo[by:by + 120, bx:bx + 520]; ab = _botao[..., 3:4] * k
            reg2[:] = reg2 * (1 - ab) + _botao[..., :3] * ab
        return acabamento(fundo, f)
    PLANOS.append((t0, fn, False))


def montar():
    D = lambda n: DRV / f"d{n:02d}.png"; C = lambda n: CAND / f"{n:03d}.jpg"; V = lambda n: VID / f"pixabay_{n}.mp4"
    K = lambda nome: CART / f"{nome}.png"
    a = lambda s, fr, n=1, ant=0.35: achar(s, fr, n) - ant
    # ---------- GANCHO ----------
    preto(0.0)
    foto(0.6, D(47), (1.0, 1.12), abajur=True, dur=6)                                    # a lata fechada
    foto(a("gancho", "Lata de biscoito"), D(33), (1.05, 1.15), (0.4, 0.6), abajur=True)
    foto(a("gancho", "Dentro só"), D(46), (1.0, 1.1), abajur=True)
    foto(a("gancho", "Todos de Natal"), D(38), (1.0, 1.08), abajur=True)
    foto(a("gancho", "Todos com a mesma figura"), D(45), (1.0, 1.18), (0.5, 0.45), abajur=True)
    foto(a("gancho", "Saudações do Krampus"), D(45), (1.25, 1.6), (0.5, 0.5), (0.5, 0.12), abajur=True, dur=4)
    foto(a("gancho", "Eu virei o primeiro"), D(40), (1.0, 1.1), (0.6, 0.5), abajur=True)
    foto(a("gancho", "No verso"), K("v01"), (1.0, 1.25), (0.5, 0.5), (0.33, 0.42), abajur=True, dur=10)
    foto(a("gancho", "Ele passou pela janela hoje"), D(8), (1.0, 1.15), (0.5, 0.5), (0.55, 0.45), tipo="frio", nev=0.4)
    foto(a("gancho", "Eu fui virando os outros"), D(19), (1.0, 1.12), abajur=True)
    foto(a("gancho", "E o último cartão"), D(34), (1.0, 1.08), corte=False)
    foto(a("gancho", "O último tem a data"), D(34), (1.15, 1.9), (0.5, 0.5), (0.8, 0.3), dur=5)
    preto(M["vigia"] - 1.6, corte=False)
    # ---------- VIGIA ----------
    vigia(M["vigia"] - 0.2, "c_serio_frontal")
    vigia(a("vigia", "Feliz Natal"), "s_sorriso_sombrio")
    vigia(a("vigia", "Se inscreve"), "c_falando", botao=True)
    vigia(a("vigia", "E no fim"), "s_encarando")
    # ---------- CARTÃO 2 ----------
    foto(M["c02"] - 1.2, D(49), (1.0, 1.12), abajur=True)
    video(a("c02", "Nas montanhas da Áustria"), V(223112), 5, tipo="frio", nev=0.3)
    foto(a("c02", "Vem de uma palavra"), C(133), (1.05, 1.2), tipo="noite")
    foto(a("c02", "Ele chega numa noite"), D(29), (1.0, 1.15), abajur=True)
    foto(a("c02", "Lá o Natal começa antes"), D(32), (1.0, 1.12), (0.4, 0.5), (0.6, 0.6), abajur=True)
    foto(a("c02", "Ele entra junto"), D(32), (1.3, 1.6), (0.65, 0.7), (0.68, 0.72), abajur=True, dur=4)
    foto(a("c02", "Coberto de pelo preto"), C(125), (1.0, 1.15), tipo="noite")
    foto(a("c02", "A língua comprida"), C(167), (1.0, 1.15), tipo="noite")
    foto(a("c02", "E os pés"), D(9), (1.0, 1.12), (0.5, 0.6), tipo="frio")
    foto(a("c02", "O outro é casco"), D(9), (1.35, 1.6), (0.72, 0.6), tipo="frio", corte=True, dur=4)
    foto(a("c02", "Você ouve ele antes"), D(15), (1.0, 1.15), tipo="frio")
    foto(a("c02", "Na mão um feixe"), D(11), (1.0, 1.12), tipo="frio", nev=0.5)
    foto(a("c02", "O cesto é pras crianças"), D(45), (1.1, 1.35), (0.5, 0.55), (0.48, 0.65), abajur=True)
    foto(a("c02", "Umas avós diziam"), D(6), (1.0, 1.12), tipo="frio", nev=0.3)
    foto(a("c02", "Outras que comia"), C(169), (1.0, 1.15), tipo="noite")
    foto(a("c02", "A maioria só dizia"), C(228), (1.0, 1.12), tipo="noite")
    foto(a("c02", "No verso deste"), K("v02"), (1.0, 1.22), (0.5, 0.5), (0.33, 0.45), abajur=True, dur=12)
    # ---------- CARTÃO 3 (30/11) ----------
    foto(M["c03"] - 1.8, D(32), (1.0, 1.15), (0.5, 0.5), (0.5, 0.42), abajur=True)
    foto(a("c03", "Muita gente diz"), C(105), (1.0, 1.15), tipo="noite")
    foto(a("c03", "Ninguém consegue provar"), C(105), (1.2, 1.4), (0.5, 0.5), (0.42, 0.45), tipo="noite", dur=4)
    video(a("c03", "O que se sabe"), V(144742), 30, tipo="frio", nev=0.4)
    foto(a("c03", "São Nicolau entrava"), C(183), (1.0, 1.18), tipo="noite")
    foto(a("c03", "Quem não sabia"), D(32), (1.3, 1.7), (0.7, 0.72), (0.72, 0.75), abajur=True, dur=4)
    foto(a("c03", "A Igreja usou"), C(224), (1.0, 1.15), tipo="noite")
    foto(a("c03", "O problema é que"), D(31), (1.0, 1.2), (0.5, 0.5), (0.45, 0.62), abajur=True)
    video(a("c03", "No século dezoito"), V(130878), 5, tipo="quente")
    foto(a("c03", "No verso a letra"), K("v03"), (1.0, 1.22), (0.5, 0.5), (0.33, 0.45), abajur=True, dur=10)
    # ---------- CARTÃO 5 ----------
    foto(M["c05"] - 1.5, D(31), (1.0, 1.12), abajur=True)
    foto(a("c05", "Na Áustria por mais"), D(28), (1.0, 1.12), abajur=True)
    foto(a("c05", "Era um aviso"), D(30), (1.0, 1.15), abajur=True)
    foto(a("c05", "Ele sabe o meu nome"), K("v05"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True, dur=10)
    foto(a("c05", "Ontem os sinos"), D(10), (1.0, 1.15), (0.5, 0.5), (0.45, 0.5), tipo="frio")
    foto(a("c05", "O cartão sete"), D(11), (1.0, 1.15), tipo="frio", nev=0.6)
    foto(a("c05", "O Hans da casa"), K("v07"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True)
    foto(a("c05", "A mãe dele está procurando"), D(6), (1.05, 1.2), (0.5, 0.5), (0.48, 0.62), tipo="frio", nev=0.4)
    # ---------- CARTÃO 9 ----------
    foto(M["c09"] - 1.5, D(46), (1.0, 1.1), abajur=True)
    foto(a("c09", "É um panfleto"), D(27), (1.0, 1.15), abajur=True)
    video(a("c09", "Isso existiu de verdade"), V(144742), 10, tipo="frio", nev=0.3)
    foto(a("c09", "O título era"), K("panfleto"), (1.0, 1.3), (0.5, 0.5), (0.5, 0.25), abajur=True, dur=5)
    foto(a("c09", "A ideia era acalmar"), D(5), (1.0, 1.1), tipo="frio")
    foto(a("c09", "Um país inteiro"), D(27), (1.1, 1.35), (0.5, 0.4), (0.5, 0.6), abajur=True)
    foto(a("c09", "O que as crianças"), D(4), (1.0, 1.15), tipo="frio", nev=0.6)
    foto(a("c09", "A professora leu"), K("v09"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.48), abajur=True, dur=12)
    foto(a("c09", "Mas homem não tem casco"), D(9), (1.4, 1.75), (0.73, 0.6), tipo="frio", corte=True, dur=3)
    # ---------- CARTÃO 12 ----------
    foto(M["c12"] - 1.5, C(218), (1.0, 1.15), tipo="noite")
    foto(a("c12", "No começo de dezembro"), C(163), (1.0, 1.15), tipo="noite")
    foto(a("c12", "Máscaras de madeira"), C(133), (1.15, 1.35), tipo="noite")
    foto(a("c12", "Sinos enormes"), D(15), (1.05, 1.2), tipo="frio")
    foto(a("c12", "Eles correm atrás"), C(219), (1.0, 1.15), tipo="noite")
    foto(a("c12", "Em dois mil e treze"), C(228), (1.0, 1.12), tipo="noite")
    foto(a("c12", "Oito saíram"), C(231), (1.0, 1.12), tipo="noite")
    foto(a("c12", "Todo dezembro"), C(198), (1.0, 1.12), tipo="noite")
    foto(a("c12", "Ninguém sabe quantos"), C(191), (1.05, 1.3), tipo="noite")
    foto(a("c12", "E ninguém conta"), D(2), (1.0, 1.12), tipo="frio", nev=0.5)
    foto(a("c12", "Hoje teve a corrida"), K("v12"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True, dur=12)
    foto(a("c12", "Um deles tinha casco"), D(9), (1.3, 1.5), (0.72, 0.6), tipo="frio")
    foto(a("c12", "Ele me reconheceu"), C(201), (1.2, 1.6), (0.5, 0.45), tipo="noite", corte=True, dur=4)
    # ---------- CARTÃO 16 ----------
    foto(M["c16"] - 1.8, D(24), (1.0, 1.15), abajur=True)
    foto(a("c16", "Fica torta"), D(22), (1.0, 1.15), abajur=True)
    foto(a("c16", "Cinco de dezembro"), K("v16"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.42), abajur=True)
    foto(a("c16", "O próximo"), D(4), (1.0, 1.12), tipo="frio", nev=0.7)
    foto(a("c16", "Os sinos começaram"), K("v17"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.42), abajur=True)
    foto(a("c16", "Depois no caminho"), D(4), (1.2, 1.4), (0.6, 0.65), (0.65, 0.68), tipo="frio", nev=0.8)
    foto(a("c16", "Depois no portão"), D(8), (1.0, 1.25), (0.5, 0.5), (0.52, 0.45), tipo="frio", nev=0.6)
    foto(a("c16", "Ele está parado"), K("v18"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True)
    foto(a("c16", "A vovó disse"), D(12), (1.0, 1.12), tipo="frio")
    foto(a("c16", "O cartão seguinte"), K("v19"), (1.0, 1.35), (0.5, 0.5), (0.3, 0.3), abajur=True)
    foto(M["tres_batidas"] - 0.2, D(3), (1.0, 1.08), tipo="frio", corte=True, dur=5, escuro=0.8)
    foto(a("c16", "E o próximo"), K("v19b"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.4), abajur=True)
    foto(M["ninguem"] - 0.3, D(3), (1.08, 1.2), tipo="frio", escuro=0.6)
    # ---------- CARTÃO 20 ----------
    foto(M["c20"] - 2.0, K("f20"), (1.0, 1.15), abajur=True)
    foto(a("c20", "No verso a letra"), K("v20"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True, dur=12)
    foto(a("c20", "Quando voltamos"), D(12), (1.0, 1.15), tipo="frio")
    foto(a("c20", "A cama do Peter"), D(5), (1.0, 1.2), (0.5, 0.5), (0.65, 0.45), tipo="frio", corte=True)
    foto(a("c20", "Na neve que derreteu"), D(14), (1.0, 1.2), (0.5, 0.6), (0.45, 0.65), tipo="frio")
    foto(a("c20", "A polícia disse"), D(17), (1.0, 1.15), tipo="frio", nev=0.5)
    foto(a("c20", "O cartão vinte e um"), D(13), (1.0, 1.12), abajur=True)
    foto(a("c20", "Todo ano no dia"), K("v21"), (1.0, 1.2), (0.5, 0.5), (0.33, 0.45), abajur=True)
    foto(a("c20", "Eu não abro mais"), D(3), (1.0, 1.15), tipo="frio", escuro=0.8)
    # ---------- O ÚLTIMO CARTÃO ----------
    foto(M["ultimo"] - 2.0, K("v22"), (1.0, 1.12), tipo="frio")
    foto(a("ultimo", "O vinte e três é novo"), D(34), (1.0, 1.15), abajur=True)
    foto(a("ultimo", "É a mesma figura"), D(26), (1.0, 1.2), (0.5, 0.5), (0.5, 0.6), abajur=True)
    foto(a("ultimo", "Só que o cesto"), D(26), (1.4, 1.9), (0.48, 0.62), (0.46, 0.66), abajur=True, dur=4)
    foto(a("ultimo", "Eu nunca cresci"), K("v23"), (1.0, 1.22), (0.5, 0.5), (0.33, 0.42), dur=12)
    video(a("ultimo", "Ele vai onde é verão"), V(63970), 3, tipo="quente", z=(1.0, 1.1))
    foto(a("ultimo", "Eu vi a data"), K("v23"), (1.6, 2.3), (0.8, 0.3), (0.8, 0.27), dur=5)
    foto(a("ultimo", "Quando eu terminei"), D(35), (1.0, 1.12), abajur=True)
    foto(M["batidas_aqui"] - 0.2, D(1), (1.0, 1.1), tipo="quente", corte=True, dur=6, escuro=0.85)
    foto(a("ultimo", "Eu perguntei quem era"), D(1), (1.1, 1.25), (0.42, 0.55), tipo="quente", escuro=0.8)
    # ---------- FECHO ----------
    foto(a("fecho", "Eu não abri"), D(1), (1.2, 1.35), (0.42, 0.6), tipo="quente", escuro=0.7)
    video(a("fecho", "Hoje é Natal"), V(63970), 20, tipo="quente")
    foto(a("fecho", "Se alguém bater"), D(3), (1.0, 1.15), tipo="frio", escuro=0.8)
    foto(a("fecho", "você já sabe o que"), D(8), (1.0, 1.35), (0.5, 0.5), (0.53, 0.42), tipo="frio", nev=0.7)
    foto(a("fecho", "Me conta nos comentários"), D(26), (1.0, 1.15), abajur=True)
    foto(a("fecho", "Ele está procurando"), D(1), (1.0, 1.12), tipo="quente", escuro=0.8)
    foto(a("fecho", "Feliz Natal"), D(17), (1.0, 1.12), tipo="frio", nev=0.6)
    preto(M["fim_voz"] + 3.0, corte=False)
    PLANOS.sort(key=lambda p: p[0])
    return M["fim_voz"] + 8.0


def quadro(t, f):
    ps = PLANOS; i = max(k for k, p in enumerate(ps) if p[0] <= t) if t >= ps[0][0] else 0
    im = ps[i][1](t, f)
    if i > 0 and not ps[i][2] and t < ps[i][0] + FUSAO:
        k = suave((t - ps[i][0]) / FUSAO); im = ps[i - 1][1](t, f) * (1 - k) + im * k
    return np.clip(im, 0, 1)


def render_trecho(args):
    i0, i1, arq = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(arq)],
                         stdin=subprocess.PIPE)
    for f in range(i0, i1): p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return arq


def som(dur):
    """voz + música abaixando sob a voz + efeitos"""
    out = KR / "rascunho_som.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(KR / "voz_final.wav"), "-i", str(KR / "trilha_musica.wav"),
                    "-i", str(KR / "trilha_sfx.wav"), "-filter_complex",
                    "[0]aresample=44100,pan=stereo|c0=c0|c1=c0,asplit=3[v][vsc][vsc2];[1]acompressor=threshold=0.04:ratio=4:attack=80:release=900:makeup=2.5,asplit=2[m0][m1];[m0]volume=0.42[m];"
                    "[m][vsc]sidechaincompress=threshold=0.02:ratio=4:attack=40:release=350[md];[m1]volume=0.2[piso];[2]volume=0.75[s0];[s0][vsc2]sidechaincompress=threshold=0.03:ratio=2.5:attack=40:release=400[s];"
                    "[v][md][piso][s]amix=inputs=4:normalize=0:duration=longest,afade=t=out:st=%.2f:d=3" % (dur - 3.5),
                    "-t", f"{dur:.2f}", "-ar", "48000", str(out)], check=True)
    return out


if __name__ == "__main__":
    DUR = montar()
    print(f"duração {DUR:.1f}s, {len(PLANOS)} planos", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 270)) for tt in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(KR / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    wav = som(DUR); print("som ok", flush=True)
    if "--so-som" in sys.argv: sys.exit()
    nq = int(DUR * FPS); partes = 4; passo = nq // partes + 1
    args = [(k * passo, min(nq, (k + 1) * passo), KR / f"_parte{k}.mp4") for k in range(partes)]
    with Pool(partes) as pool: feitos = pool.map(render_trecho, args)
    (KR / "_partes.txt").write_text("".join(f"file '{a}'\n" for a in feitos))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(KR / "_partes.txt"), "-i", str(wav),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(KR / "Krampus_rascunho1.mp4")], check=True)
    print("FIM", KR / "Krampus_rascunho1.mp4")
