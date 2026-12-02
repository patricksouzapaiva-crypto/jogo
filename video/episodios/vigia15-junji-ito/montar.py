"""Ep. 15 Junji Ito — montagem (01/12; molde do montar.py do Krampus).
Cada frase da narração (voz.py → /tmp/claude-0/ji/voz_final.json) puxa um plano: as 65 ilustrações do usuário em
nanquim (Drive "Junji Ito" → /tmp/claude-0/ji/drive/<nome>.png) com câmera lenta, e ~22 delas ANIMADAS no motor local
(animacoes.sh → /tmp/claude-0/ji/anim/<nome>.mp4: luz que acende/falha, figura respirando, cabelo escorrendo, espiral,
parede esticando). Grão, vinheta, fusão de 0,8 s; corte seco só nos sustos. O Vigia na apresentação e nas viradas.
Som: voz + trilha (trilha/trilha.py) abaixando sob a voz.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som]  → /tmp/claude-0/ji/JunjiIto_rascunho1.mp4"""
import json, math, re, subprocess, sys, unicodedata
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; KR = Path("/tmp/claude-0/ji")
DRV, ANI = KR / "drive", KR / "anim"
AVATAR = AQUI.parents[1] / "painel" / "avatares" / "vigia_hd"; ABRIGO = AQUI.parents[1] / "painel" / "cenarios" / "abrigo_16x9.png"
FONTE = str(AQUI.parents[1] / "painel" / "fontes" / "Anton-400-latin.ttf")
W, H, FPS = 1920, 1080, 24
FUSAO = 0.8
M = json.load(open(KR / "marcas.json"))
sys.path.insert(0, str(AQUI.parent / "creepypasta01-smile-dog"))  # noqa
from legendas import expandir                                    # "2013" → "dois mil e treze" (como no roteiro)
WS = []
for w, a_, b_, sec_ in json.load(open(KR / "voz_final.json")):
    WS += [(x, aa, bb, sec_) for x, aa, bb in expandir([(w, a_, b_)])]
rng = np.random.default_rng(15)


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
    elif tipo == "nanquim": im = im * 0.97                                                    # já é preto e branco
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
        alvo = min(int((self.ini + tl * self.vel) * self.fps), max(0, self.n - 2))   # segura o último quadro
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


_ESCRITA = {}


def escrita(t0, nome, linhas, ini=0.5, dur_esc=3.0, z=(1.0, 1.08), caixa=(0.258, 0.08, 0.743, 0.692), dur=9.0):
    """02/12 (usuário: "na cena da folha grande em branco, uma animação de escrita com tinta, de uma frase marcante do
    narrador"): a frase vai sendo escrita a pincel (Yuji Syuku, caligrafia japonesa) dentro da folha, da esquerda pra
    direita, linha por linha; a tinta escorre um pouco no traço que acabou de aparecer. A câmera anda com a folha."""
    from PIL import Image, ImageDraw, ImageFont
    arq = DRV / f"{nome}.png"; base = carregar(arq); h, w = base.shape[:2]
    x0, y0, x1, y1 = int(caixa[0] * w), int(caixa[1] * h), int(caixa[2] * w), int(caixa[3] * h)
    bw, bh = (x1 - x0) * 0.86, (y1 - y0) * 0.84
    fonte = str(AQUI.parents[1] / "painel" / "fontes" / "YujiSyuku-400.ttf")
    tams = [t for _, t in linhas]
    k = 1.0
    while True:                                          # cabe na folha
        fs = [ImageFont.truetype(fonte, int(t * k)) for t in tams]
        larg = max(f.getlength(l) for (l, _), f in zip(linhas, fs)); alt = sum(f.size * 1.25 for f in fs)
        if larg <= bw and alt <= bh: break
        k *= 0.95
    cam = Image.new("L", (w, h), 0); d = ImageDraw.Draw(cam); ordem = np.full((h, w), 9.0, np.float32)
    y = y0 + ((y1 - y0) - alt) / 2; total = sum(f.getlength(l) for (l, _), f in zip(linhas, fs)); feito = 0.0
    for (l, _), f in zip(linhas, fs):
        lw = f.getlength(l); x = x0 + ((x1 - x0) - lw) / 2
        latim = all(ord(c) < 0x3000 for c in l)          # as letras latinas da fonte são finas: engrossa como pincel
        d.text((x, y), l, font=f, fill=255, stroke_width=max(2, int(f.size * 0.05)) if latim else 0, stroke_fill=255)
        ya, yb = int(y), int(min(h, y + f.size * 1.25)); xs = np.arange(w, dtype=np.float32)
        ordem[ya:yb] = np.minimum(ordem[ya:yb], ((feito + np.clip(xs - x, 0, lw)) / total)[None, :])
        feito += lw; y += f.size * 1.25
    alfa = np.asarray(cam).astype(np.float32) / 255
    rug = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 1.2)       # pincel: borda irregular
    alfa = np.clip(alfa * (0.8 + 0.5 * rug), 0, 1)
    tinta = np.array([0.05, 0.045, 0.05], np.float32)

    def fn(t, f):
        p = (t - t0 - ini) / dur_esc
        if p <= 0: im = base
        else:
            chave = (nome, round(min(p, 1.2), 3))
            if chave not in _ESCRITA:
                if len(_ESCRITA) > 400: _ESCRITA.clear()
                frente = np.clip((p - ordem) / 0.015, 0, 1)
                fresco = np.clip(1 - (p - ordem) / 0.08, 0, 1) * frente                   # o traço recém-feito
                a_ = alfa * frente
                a_ = np.maximum(a_, cv2.GaussianBlur(alfa * fresco, (0, 0), 2.2) * 0.55)  # a tinta molhada espalha
                _ESCRITA[chave] = base * (1 - a_[..., None]) + tinta * a_[..., None]
            im = _ESCRITA[chave]
        im = kb(im, suave((t - t0) / dur) * 0.6 + 0.4 * min(1, (t - t0) / dur), z[0], z[1], (0.5, 0.42), (0.5, 0.4))
        return acabamento(grade(im, "nanquim"), f)
    INFO.append((t0, nome)); PLANOS.append((t0, fn, False))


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
                d.rounded_rectangle((0, 0, 519, 119), 22, fill=(204, 18, 18, 235)); d.text((260, 60), "INSCREVA-SE", font=ImageFont.truetype(FONTE, 58), fill=(255, 255, 255, 255), anchor="mm")
                _botao = np.asarray(b).astype(np.float32)[..., [2, 1, 0, 3]] / 255
            k = suave((t - t0 - 1.0) / 0.4); bx, by = W // 2 - 260, int(H - 200 + (1 - k) * 80)
            reg2 = fundo[by:by + 120, bx:bx + 520]; ab = _botao[..., 3:4] * k
            reg2[:] = reg2 * (1 - ab) + _botao[..., :3] * ab
        return acabamento(fundo, f)
    PLANOS.append((t0, fn, False))


INFO = []   # (início, ilustração) — para quebrar os planos longos demais


def il(t0, nome, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, corte=False, dur=8.0, escuro=1.0):
    INFO.append((t0, nome))
    foto(t0, DRV / f"{nome}.png", z, c0, c1, tipo="nanquim", corte=corte, dur=dur, escuro=escuro)


_USO_AN = {}


def an(t0, nome, z=(1.0, 1.03), corte=False, escuro=1.0):
    """ilustração animada no motor local; se a animação não existir, a imagem parada com câmera"""
    arq = ANI / f"{nome}.mp4"; INFO.append((t0, nome))
    _USO_AN[nome] = _USO_AN.get(nome, 0) + 1          # 01/12: o usuário mandou 2 versões de alguns clipes: alterna
    if _USO_AN[nome] % 2 == 0 and (ANI / f"{nome}_b.mp4").exists(): arq = ANI / f"{nome}_b.mp4"
    if arq.exists(): video(t0, arq, tipo="nanquim", z=z, corte=corte, escuro=escuro, dur=10)
    else: il(t0, nome, (1.0, 1.08), corte=corte, escuro=escuro)


def montar():
    """v6 (01/12): o roteiro novo + as 18 imagens novas (N01–N18, momentos e closes, a Tomie com rosto em nanquim).
    an(): se o usuário mandar a animação (anim/<nome>.mp4), entra o vídeo; senão a imagem com câmera."""
    a = lambda s, fr, n=1, ant=0.35: achar(s, fr, n) - ant
    B1, B2, B3, B4, B5, B6, B7 = "b1_abertura", "b2_pesadelo", "b3_janela", "b4_tomie1", "b5_tomie2", "b6_regras", "b7_fecho"
    # ---------- GANCHO ----------
    preto(0.0)
    an(0.6, "N01_menino_cortina_manha", z=(1.0, 1.06))
    il(a(B1, "E do outro lado do vão"), "duas_casas", (1.0, 1.12))
    an(a(B1, "A parede cresceu durante a noite"), "parede_esticada", corte=True)
    il(a(B1, "Como se a casa inteira"), "parede_esticada", (1.1, 1.35), (0.4, 0.45), (0.3, 0.42), dur=6)
    an(M["casa_arrasta"] - 0.2, "sorriso_janela_vizinha", corte=True)
    an(M["pedia_entrar"] - 0.1, "N02_cabelos_chao_sala", corte=True)
    il(a(B1, "Uma menina que você pode matar"), "N09_tomie_retrato", (1.0, 1.1), (0.55, 0.45))
    preto(M["sempre_volta"] + 0.6, corte=False)
    # ---------- ABERTURA ----------
    vigia(a(B1, "Boa noite Eu sou o Vigia"), "c_serio_frontal")
    il(a(B1, "O homem que desenhou"), "mesa_manga", (1.0, 1.12))
    vigia(a(B1, "Hoje eu quero falar"), "c_falando")
    t_ = a(B1, "E as duas têm uma coisa em comum")
    escrita(t_, "pagina_contaminada", [("Elas moram", 260), ("muito perto", 260), ("de você.", 260)], ini=a(B1, "Elas moram muito perto de você") - t_ - 0.2, dur_esc=1.7)
    il(a(B1, "Na casa do lado") + 0.9, "janela_negra_casas", (1.0, 1.12))
    vigia(a(B1, "Então apaga a luz"), "s_sorriso_sombrio")
    # ---------- O MENINO DO TÚNEL ----------
    il(a(B1, "Ele nasceu em"), "rua_janelas", (1.0, 1.1))
    an(a(B1, "E a casa dele tinha um detalhe"), "porta_tunel")
    an(a(B1, "Pensa num menino pequeno"), "N03_menino_lanterna_tunel", z=(1.0, 1.06))
    an(a(B1, "E no túnel tinha grilos"), "grilos_caverna", corte=True)
    il(a(B1, "Numa entrevista de dois mil"), "tunel_estreito", (1.0, 1.15))
    vigia(a(B1, "Guarda isso"), "s_encarando")
    an(a(B1, "E guarda mais uma coisa"), "N04_olho_fresta", z=(1.0, 1.1), corte=True)
    il(a(B1, "As irmãs mais velhas dele"), "mesa_manga", (1.1, 1.25), (0.4, 0.6), (0.45, 0.55))
    il(a(B1, "Só que desenho não pagava"), "N05_bancada_protetico", (1.0, 1.12), (0.45, 0.5), (0.55, 0.45))
    il(a(B1, "Repara um homem que passou anos"), "N05_bancada_protetico", (1.15, 1.35), (0.3, 0.6), (0.3, 0.75), dur=5)
    il(a(B1, "Em mil novecentos e oitenta e sete ele mandou"), "pagina_virada", (1.0, 1.12))
    il(a(B1, "A história ganhou menção honrosa"), "virada_pagina", (1.0, 1.1))
    # ---------- O RESTO DO PESADELO ----------
    vigia(M["b2_pesadelo"] - 1.5, "c_falando")
    an(a(B2, "Em Uzumaki"), "espiral_fumaca")
    an(a(B2, "Um homem passa a colecionar"), "cabelos_espirais")
    il(a(B2, "A esposa dele passa"), "concha_corredor", (1.0, 1.12))
    il(a(B2, "Em Gyo peixes saem do mar"), "peixe_patas", (1.0, 1.15))
    il(a(B2, "Depois milhares"), "invasao_peixes", (1.0, 1.12))
    il(a(B2, "E tem uma que eu não consigo esquecer"), "escarpa_terremoto", (1.0, 1.12))
    il(a(B2, "E na rocha aparecem"), "muralha_silhuetas_ocas", (1.0, 1.15), corte=True)
    il(a(B2, "Gente do país inteiro"), "multidao_muralha", (1.0, 1.12))
    il(a(B2, "e encontra o buraco"), "parede_cavidades_noite", (1.0, 1.2), (0.5, 0.5), (0.45, 0.5))
    an(a(B2, "E aí vem a parte que dá frio"), "explorador_fenda")
    an(a(B2, "E entra"), "homem_abertura", corte=True)
    il(M["buraco_vai"] - 0.2, "tunel_estreito", (1.0, 1.4), (0.5, 0.5), (0.5, 0.48), dur=8)
    vigia(a(B2, "Guarda essa sensação"), "s_encarando")
    an(a(B2, "E em O Longo Sonho"), "leito_longo")
    escrita(a(B2, "Espirais peixes buracos"), "pagina_contaminada", [("Espirais.", 230), ("Peixes.", 230), ("Buracos.", 230), ("Sonhos.", 230)], ini=0.2, dur_esc=3.2)
    # ---------- A JANELA ----------
    il(M["b3_janela"] - 2.5, "janela_sorriso_estranho", (1.0, 1.1))
    an(a(B3, "Um adolescente se muda"), "mudanca_silenciosa")
    il(a(B3, "Só que a casa do lado"), "duas_casas", (1.0, 1.15))
    il(a(B3, "Pensa nisso Alguém construiu"), "mudanca_casa_vizinha", (1.0, 1.15))
    il(a(B3, "Um vizinho conta"), "vao_casas", (1.0, 1.15), (0.5, 0.5), (0.5, 0.4))
    an(a(B3, "Na primeira noite o menino deita"), "rua_janelas")
    an(a(B3, "E aí ele escuta"), "fresta_cortinas", z=(1.03, 1.07))
    an(M["ele_olha"] - 1.0, "janela_sorriso_impossivel", corte=True)
    il(a(B3, "Eu não vou te mostrar"), "sorriso_janela_vizinha", (1.05, 1.2))
    il(a(B3, "De manhã com o sol entrando"), "mao_cortina", (1.0, 1.1))
    il(a(B3, "Na noite seguinte ela volta"), "fresta_negra_cortinas", (1.0, 1.12))
    il(a(B3, "E então ela pega uma vara"), "vara_janelas", (1.0, 1.15))
    an(a(B3, "E pede com aquela voz gentil"), "N06_vara_vidro_dentro", z=(1.0, 1.08), corte=True)
    il(a(B3, "Imagina a cena"), "N06_vara_vidro_dentro", (1.12, 1.3), (0.6, 0.5), (0.7, 0.5), dur=7)
    il(a(B3, "Ele grita"), "mao_cortina", (1.05, 1.2), corte=True)
    il(a(B3, "Quando eles chegam"), "janela_negra_casas", (1.0, 1.12))
    il(a(B3, "E ela some"), "janela_sorriso_estranho", (1.05, 1.2))
    il(a(B3, "Então o menino volta"), "fresta_casas_antigas", (1.0, 1.12))
    il(a(B3, "Primeira noite de volta"), "fresta_negra_cortinas", (1.05, 1.2), (0.5, 0.5), (0.6, 0.5))
    an(a(B3, "E ela volta também"), "N07_maos_vao", z=(1.0, 1.06), corte=True)
    il(M["vai_chegar"] - 1.2, "N07_maos_vao", (1.1, 1.3), (0.4, 0.5), (0.5, 0.5), dur=4)
    an(a(B3, "E aí a gente volta pro começo"), "N01_menino_cortina_manha", z=(1.04, 1.1))
    an(a(B3, "Ela não precisa mais da vara"), "parede_esticada", z=(1.02, 1.06), corte=True)
    il(a(B3, "O que acontece depois"), "mao_cortina", (1.1, 1.2))
    il(a(B3, "Repara na distância"), "fresta_casas_antigas", (1.05, 1.2))
    an(a(B3, "E lembra do menino com medo"), "N04_olho_fresta", z=(1.05, 1.12))
    il(a(B3, "Uma casa inteira que tem um olho só"), "janela_sorriso_impossivel", (1.1, 1.25))
    il(a(B3, "E lembra de Amigara"), "parede_cavidades_noite", (1.05, 1.2))
    il(a(B3, "O buraco é a sua janela"), "janela_negra_casas", (1.1, 1.3), (0.5, 0.5), (0.5, 0.4), dur=6)
    vigia(a(B3, "Essa história virou episódio"), "c_falando")
    il(a(B3, "O silêncio do papel"), "pagina_virada", (1.0, 1.12))
    # ---------- QUEM NÃO VAI EMBORA ----------
    il(M["b4_tomie1"] - 2.0, "janela_negra_casas", (1.0, 1.1))
    vigia(a(B4, "Mas e se o perigo já estivesse dentro"), "s_encarando")
    an(a(B4, "Imagina guardar um segredo"), "N08_caixao_chuva", z=(1.0, 1.06))
    il(a(B4, "E dias depois no meio de uma aula"), "sombra_porta_sala", (1.0, 1.12))
    escrita(a(B4, "Lembra da história que ganhou"), "pagina_contaminada", [("富江", 420)], ini=1.2, dur_esc=3.5)
    an(a(B4, "O nome dela é Tomie"), "N09_tomie_retrato", z=(1.0, 1.06), corte=True)
    # ---------- TOMIE ----------
    il(a(B4, "A ideia veio de uma coisa real"), "silencio_carteiras_crisantemos", (1.0, 1.12))
    il(a(B4, "Quem já perdeu alguém"), "sala_aula_vazia", (1.0, 1.12))
    il(a(B4, "O Junji pegou esse sentimento"), "sombra_porta_sala", (1.05, 1.2))
    an(a(B4, "A história começa num funeral"), "N10_funeral_escolar", z=(1.0, 1.08))
    il(a(B4, "E a Reiko carrega um segredo"), "N10_funeral_escolar", (1.15, 1.35), (0.3, 0.55), (0.25, 0.55), dur=4)
    il(a(B4, "Aos poucos a gente descobre"), "sapato_precipicio", (1.0, 1.15))
    il(a(B4, "E a Tomie tinha um caso"), "silencio_carteiras_crisantemos", (1.05, 1.2))
    an(a(B4, "Numa discussão na beira"), "N11_penhasco_excursao", z=(1.0, 1.08), corte=True)
    il(a(B4, "Silêncio Lá embaixo"), "N11_penhasco_excursao", (1.15, 1.4), (0.65, 0.6), (0.65, 0.68), dur=4)
    il(a(B4, "O Yamamoto quer chamar ajuda"), "carteira_mochila", (1.0, 1.15))
    il(a(B4, "E aí acontece a parte"), "corredor_silhuetas", (1.0, 1.12))
    an(a(B4, "Pra sumir com o corpo"), "N12_mochilas_embrulhos", z=(1.0, 1.08), corte=True)
    il(a(B4, "E tem leitores que juram"), "triptico_mochila", (1.0, 1.12))
    il(a(B4, "Pensa nisso por um segundo"), "N12_mochilas_embrulhos", (1.12, 1.3), (0.7, 0.6), (0.6, 0.55), dur=7)
    an(a(B4, "O pedaço que coube à Reiko"), "N13_embrulho_ponte", z=(1.0, 1.08))
    il(a(B4, "Os pedaços acabam sendo encontrados"), "N08_caixao_chuva", (1.1, 1.25))
    # ---------- A VOLTA ----------
    an(M["b5_tomie2"] - 1.5, "sala_aula_entardecer")
    an(M["tomie_entra"] - 1.0, "N14_tomie_porta_sala", z=(1.0, 1.08), corte=True)
    il(a(B5, "Inteira Linda"), "N09_tomie_retrato", (1.15, 1.4), (0.55, 0.45), (0.6, 0.42), dur=5)
    il(a(B5, "E cada aluno naquela sala"), "N14_tomie_porta_sala", (1.1, 1.3), (0.4, 0.6), (0.35, 0.6), dur=6)
    an(a(B5, "Ela não acusa ninguém"), "N15_sussurro_professor", z=(1.0, 1.08), corte=True)
    an(a(B5, "E a Reiko"), "N16_tomie_ponte", z=(1.0, 1.08))
    il(a(B5, "A Reiko corre"), "N16_tomie_ponte", (1.15, 1.35), (0.75, 0.5), (0.8, 0.5), dur=3)
    il(a(B5, "Ela e o Yamamoto decidem"), "sombra_porta_entreaberta", (1.0, 1.12))
    an(a(B5, "E quem aparece e espanta"), "N09_tomie_retrato", z=(1.03, 1.08), corte=True)
    an(a(B5, "Depois disso a turma"), "corredor_silhuetas")
    il(a(B5, "A Reiko se muda"), "N13_embrulho_ponte", (1.1, 1.3), (0.5, 0.5), (0.5, 0.65), dur=6)
    an(M["mar_trouxe"] - 0.2, "N17_coracao_praia", z=(1.0, 1.1), corte=True)
    # ---------- AS REGRAS ----------
    il(M["b6_regras"] - 2.0, "fileira_mulheres", (1.0, 1.1))
    il(a(B6, "Todo homem que olha pra ela"), "N15_sussurro_professor", (1.1, 1.25), (0.3, 0.5), (0.25, 0.5))
    an(a(B6, "E aí que tá"), "cabelos_avancam")
    il(a(B6, "Até o cabelo dela é perigoso"), "N02_cabelos_chao_sala", (1.05, 1.2))
    an(a(B6, "Dizem que só o fogo"), "fios_chama")
    il(a(B6, "Numa das histórias homens obcecados"), "caixa_cabelos", (1.0, 1.15))
    an(a(B6, "Em outra um órgão dela"), "tanque_porao")
    il(a(B6, "E um médico fica obcecado"), "tanque_estilhacado", (1.0, 1.15))
    il(a(B6, "E tem uma coisa que a Tomie não controla"), "camera_fotos", (1.0, 1.15))
    an(a(B6, "Quando alguém tenta fotografar"), "negativos")
    il(a(B6, "Numa das histórias mais famosas um pintor"), "atelie_tela_coberta", (1.0, 1.12))
    an(a(B6, "o retrato mostra um segundo rosto"), "N18_tela_segundo_rosto", z=(1.0, 1.08), corte=True)
    il(a(B6, "Ela olha pro quadro"), "tela_rasgada", (1.0, 1.12))
    il(a(B6, "A Tomie virou uma das personagens"), "fileira_mulheres", (1.1, 1.25))
    vigia(a(B6, "Mas repara no que tem de diferente"), "s_encarando")
    il(a(B6, "Quem briga é o namorado"), "N12_mochilas_embrulhos", (1.05, 1.2))
    an(a(B6, "Ela só existe"), "N09_tomie_retrato", z=(1.04, 1.1))
    # ---------- FECHO ----------
    an(M["b7_fecho"] - 2.0, "sorriso_janela_vizinha", z=(1.02, 1.06))
    vigia(a(B7, "A vizinha é alguém que quer entrar"), "c_serio_frontal")
    an(a(B7, "Nas duas o terror é desejo"), "N07_maos_vao", z=(1.04, 1.1))
    il(a(B7, "Na Tomie o desejo sai de você"), "N14_tomie_porta_sala", (1.05, 1.2))
    il(a(B7, "A vizinha precisa pedir"), "N09_tomie_retrato", (1.2, 1.6), (0.56, 0.42), (0.6, 0.44), dur=12)
    il(a(B7, "E nas duas o perigo é íntimo"), "sala_aula_entardecer", (1.0, 1.12))
    an(a(B7, "O menino que tinha medo"), "N03_menino_lanterna_tunel", z=(1.04, 1.1))
    il(a(B7, "Tão perto que dá pra esticar o braço"), "N07_maos_vao", (1.15, 1.3), (0.4, 0.5), dur=5)
    an(a(B7, "Hoje quando você for dormir"), "rua_janelas")
    an(M["olhando_volta"] - 2.5, "N04_olho_fresta", z=(1.0, 1.12), corte=True)
    vigia(a(B7, "Me conta aqui nos comentários"), "c_falando", botao=True)
    vigia(a(B7, "Eu vou estar aqui"), "s_sorriso_sombrio")
    preto(M["fim_voz"] + 3.0, corte=False)
    # plano com mais de 13 s (frase longa): a mesma ilustração continua num segundo enquadramento, mais fechado
    ini = sorted(p[0] for p in PLANOS)
    for t0, nome in sorted(INFO):
        prox = min([x for x in ini if x > t0 + 0.01] or [t0])
        if prox - t0 > 13:
            foto(t0 + (prox - t0) / 2, DRV / f"{nome}.png", (1.14, 1.24), (0.44, 0.52), (0.56, 0.46), tipo="nanquim", dur=(prox - t0) / 2)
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
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", str(arq)],
                         stdin=subprocess.PIPE)
    for f in range(i0, i1): p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return arq


def som(dur):
    """voz + música abaixando sob a voz + efeitos"""
    out = KR / "rascunho_som.wav"
    if not (KR / "trilha_sfx.wav").exists():   # sem efeitos: um silêncio do tamanho do vídeo
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{dur:.2f}", str(KR / "trilha_sfx.wav")], check=True)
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
                    "-shortest", "-movflags", "+faststart", str(KR / "JunjiIto_rascunho1.mp4")], check=True)
    for a_ in feitos: Path(a_).unlink()                         # 01/12: o disco encheu — as partes saem depois de juntar
    print("FIM", KR / "JunjiIto_rascunho1.mp4")
