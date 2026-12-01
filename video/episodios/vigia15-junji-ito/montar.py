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


INFO = []   # (início, ilustração) — para quebrar os planos longos demais


def il(t0, nome, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, corte=False, dur=8.0, escuro=1.0):
    INFO.append((t0, nome))
    foto(t0, DRV / f"{nome}.png", z, c0, c1, tipo="nanquim", corte=corte, dur=dur, escuro=escuro)


def an(t0, nome, z=(1.0, 1.03), corte=False, escuro=1.0):
    """ilustração animada no motor local; se a animação não existir, a imagem parada com câmera"""
    arq = ANI / f"{nome}.mp4"; INFO.append((t0, nome))
    if arq.exists(): video(t0, arq, tipo="nanquim", z=z, corte=corte, escuro=escuro, dur=10)
    else: il(t0, nome, (1.0, 1.08), corte=corte, escuro=escuro)


def montar():
    a = lambda s, fr, n=1, ant=0.35: achar(s, fr, n) - ant
    # ---------- GANCHO ----------
    preto(0.0)
    il(0.8, "duas_casas", (1.0, 1.12), dur=6)
    il(a("b1_abertura", "O seu quarto tem uma janela"), "vao_casas", (1.0, 1.12), (0.5, 0.5), (0.5, 0.4))
    il(a("b1_abertura", "Nessa parede tem uma janela"), "janela_negra_casas", (1.0, 1.15))
    an(a("b1_abertura", "Uma noite você ouve alguém chamar"), "fresta_cortinas")
    an(a("b1_abertura", "Você olha"), "sorriso_janela_vizinha", corte=True)
    an(a("b1_abertura", "E ela pede vem me visitar"), "janela_sorriso_impossivel")
    il(a("b1_abertura", "Você não vai"), "mao_cortina", (1.0, 1.1))
    an(M["ela_vem"] - 1.8, "parede_esticada", corte=True)
    il(a("b1_abertura", "Essa história foi desenhada"), "mesa_manga", (1.0, 1.12))
    il(a("b1_abertura", "O nome dele é Junji Ito"), "pagina_virada", (1.0, 1.1))
    an(a("b1_abertura", "E no final eu vou te contar"), "cabelos_avancam")
    an(a("b1_abertura", "E que não consegue morrer"), "corredor_silhuetas", corte=True)
    preto(M["nao_morre"] + 0.2, corte=False)
    # ---------- VIGIA ----------
    vigia(a("b1_abertura", "Boa noite Eu sou o Vigia"), "c_serio_frontal")
    vigia(a("b1_abertura", "Se inscreve e ativa"), "c_falando", botao=True)
    vigia(a("b1_abertura", "Só não à noite"), "s_sorriso_sombrio")
    # ---------- QUEM É ----------
    il(a("b1_abertura", "Junji Ito nasceu"), "rua_janelas", (1.0, 1.1))
    il(a("b1_abertura", "Ele tinha duas irmãs"), "mesa_vigia", (1.0, 1.1))
    an(a("b1_abertura", "E tem um detalhe da casa"), "porta_tunel")
    an(a("b1_abertura", "Escuro Cheio de grilos"), "grilos_caverna")
    il(a("b1_abertura", "Uma criança que toda noite"), "porta_distante", (1.0, 1.2), (0.5, 0.5), (0.5, 0.45), dur=10)
    il(a("b1_abertura", "Ele desenhava desde"), "mesa_manga", (1.1, 1.25), (0.4, 0.6), (0.45, 0.55))
    il(a("b1_abertura", "Em mil novecentos e oitenta e sete ele mandou"), "pagina_contaminada", (1.0, 1.12))
    il(a("b1_abertura", "Poucos anos depois"), "virada_pagina", (1.0, 1.1))
    il(a("b1_abertura", "E começou a desenhar"), "pagina_virada", (1.05, 1.2), (0.5, 0.5), (0.4, 0.35))
    # ---------- A JANELA ----------
    il(M["b2_janela"] - 2.5, "janela_sorriso_estranho", (1.0, 1.12))
    an(a("b2_janela", "Um menino muda de casa"), "mudanca_silenciosa")
    il(a("b2_janela", "E logo no primeiro dia"), "mudanca_casa_vizinha", (1.0, 1.12))
    il(a("b2_janela", "Quase encostada"), "fresta_casas_antigas", (1.0, 1.15))
    il(a("b2_janela", "Os vizinhos contam"), "janela_negra_casas", (1.1, 1.25), (0.5, 0.5), (0.55, 0.45))
    il(a("b2_janela", "E aí começam as noites"), "fresta_negra_cortinas", (1.0, 1.12))
    an(a("b2_janela", "Depois entende que é uma voz"), "fresta_cortinas", z=(1.03, 1.07))
    il(a("b2_janela", "Ele abre a cortina"), "mao_cortina", (1.0, 1.2), (0.6, 0.5), (0.65, 0.45), dur=5)
    an(M["abre_cortina"] - 0.3, "sorriso_janela_vizinha", z=(1.02, 1.08), corte=True)
    an(a("b2_janela", "E a voz doce pede"), "janela_sorriso_impossivel", z=(1.02, 1.08))
    il(a("b2_janela", "Ele fecha a cortina"), "mao_cortina", (1.1, 1.2), (0.55, 0.5))
    il(a("b2_janela", "Na noite seguinte"), "fresta_negra_cortinas", (1.05, 1.2), (0.5, 0.5), (0.6, 0.5))
    il(a("b2_janela", "Ele não vai Então ela tenta vir"), "vara_janelas", (1.0, 1.15))
    il(a("b2_janela", "E não dá certo"), "vara_janelas", (1.15, 1.3), (0.5, 0.5), (0.4, 0.5), dur=5)
    an(a("b2_janela", "E é aí que o Junji Ito faz"), "parede_esticada", z=(1.02, 1.06))
    il(a("b2_janela", "O menino já nem precisa"), "janela_negra_casas", (1.0, 1.15), (0.5, 0.5), (0.5, 0.4))
    il(a("b2_janela", "Não tem fuga"), "parede_esticada", (1.1, 1.45), (0.35, 0.45), (0.3, 0.42), dur=7)
    vigia(a("b2_janela", "Por que isso é tão sinistro"), "s_encarando")
    an(a("b2_janela", "Primeiro o lugar"), "fresta_cortinas", z=(1.05, 1.1))
    il(a("b2_janela", "Segundo dizer não não adianta"), "mao_cortina", (1.0, 1.1))
    il(a("b2_janela", "E terceiro repara"), "parede_esticada", (1.0, 1.12))
    il(a("b2_janela", "E como quase tudo no Junji Ito"), "janela_sorriso_estranho", (1.05, 1.2))
    an(a("b2_janela", "Já reparou quantas janelas"), "rua_janelas")
    # ---------- A MONTANHA ----------
    il(M["b3_montanha"] - 2.5, "janela_negra_casas", (1.0, 1.1))
    il(a("b3_montanha", "Você vai sozinho"), "tunel_estreito", (1.0, 1.15))
    an(a("b3_montanha", "Depois de um terremoto"), "tv_montanha")
    il(a("b3_montanha", "uma montanha no Japão"), "escarpa_terremoto", (1.0, 1.12))
    il(a("b3_montanha", "E ela está cheia de buracos"), "muralha_silhuetas_ocas", (1.0, 1.15), corte=True)
    il(a("b3_montanha", "Ninguém sabe quem fez"), "muralha_silhuetas_negras", (1.0, 1.12))
    an(a("b3_montanha", "A notícia passa na TV"), "tv_montanha", z=(1.04, 1.08))
    il(a("b3_montanha", "E aí acontece uma coisa estranha"), "multidao_muralha", (1.0, 1.12))
    il(a("b3_montanha", "Porque cada um sente"), "parede_cavidades_noite", (1.0, 1.15))
    an(a("b3_montanha", "Um rapaz Owaki"), "explorador_fenda")
    il(a("b3_montanha", "E um homem no meio da multidão"), "roupas_dobradas", (1.0, 1.15))
    il(a("b3_montanha", "Os outros tentam segurar"), "parede_cavidades_noite", (1.1, 1.25), (0.5, 0.5), (0.45, 0.55))
    il(a("b3_montanha", "Naquela noite o Owaki tem um sonho"), "guardas_montanha", (1.0, 1.12))
    il(a("b3_montanha", "E lá dentro o túnel continua"), "tunel_estreito", (1.0, 1.5), (0.5, 0.5), (0.5, 0.48), dur=10)
    il(a("b3_montanha", "Ele acorda"), "parede_cavidades_noite", (1.0, 1.1))
    an(a("b3_montanha", "encontra o buraco dele"), "homem_abertura")
    il(M["ele_entra"] - 0.1, "muralha_silhuetas_ocas", (1.2, 1.45), (0.5, 0.5), (0.45, 0.5), corte=True, dur=5)
    il(a("b3_montanha", "O final é do outro lado"), "montanha_fendas_retorcidas", (1.0, 1.12))
    il(a("b3_montanha", "E dentro de um deles"), "montanha_fendas_retorcidas", (1.15, 1.6), (0.5, 0.5), (0.55, 0.5), dur=9)
    vigia(M["saindo"] + 0.2, "s_encarando")
    il(a("b3_montanha", "Porque ninguém é obrigado"), "multidao_muralha", (1.05, 1.2))
    il(a("b3_montanha", "E isso tem um nome"), "escarpa_terremoto", (1.05, 1.2))
    il(a("b3_montanha", "A Amigara é esse segundo"), "parede_cavidades_noite", (1.05, 1.2))
    il(a("b3_montanha", "E repara no buraco"), "tunel_estreito", (1.1, 1.3))
    an(a("b3_montanha", "Lembra do menino que atravessava"), "porta_tunel", z=(1.04, 1.08))
    # ---------- AS OUTRAS ----------
    vigia(M["b4_outras"] - 1.5, "c_falando")
    an(a("b4_outras", "Uzumaki Uma cidade inteira"), "espiral_fumaca")
    an(a("b4_outras", "O cabelo de uma menina"), "cabelos_espirais")
    il(a("b4_outras", "Pessoas que aos poucos viram caracóis"), "concha_corredor", (1.0, 1.12))
    an(a("b4_outras", "O inimigo não é um monstro"), "espiral_fumaca", z=(1.05, 1.1))
    il(a("b4_outras", "O próprio Junji Ito contou que pegou"), "mesa_manga", (1.0, 1.1))
    il(a("b4_outras", "Gyo Peixes que saem do mar"), "peixe_patas", (1.0, 1.15))
    il(a("b4_outras", "Depois dos peixes"), "invasao_peixes", (1.0, 1.12))
    il(a("b4_outras", "Ele contou que a ideia veio"), "invasao_peixes", (1.12, 1.3), (0.5, 0.5), (0.35, 0.6))
    an(a("b4_outras", "E O Longo Sonho"), "leito_longo")
    il(a("b4_outras", "Ele tem medo de dormir"), "leito_longo", (1.1, 1.3), (0.5, 0.5), (0.5, 0.6))
    il(a("b4_outras", "O próprio Junji Ito conta do que tem medo"), "fresta_hospital", (1.0, 1.15))
    an(a("b4_outras", "Repara está tudo lá"), "grilos_caverna")
    il(a("b4_outras", "E o ser observado"), "multidao_muralha", (1.1, 1.25))
    il(a("b4_outras", "E tem a técnica"), "virada_pagina", (1.0, 1.1))
    il(a("b4_outras", "Junji Ito desenha o horror"), "pagina_contaminada", (1.05, 1.2))
    il(a("b4_outras", "E num mangá o leitor controla"), "pagina_virada", (1.0, 1.15))
    il(a("b4_outras", "Igual ao menino abrindo a cortina"), "mao_cortina", (1.05, 1.15))
    an(a("b4_outras", "Igual ao Owaki entrando no buraco"), "homem_abertura", z=(1.04, 1.07))
    vigia(a("b4_outras", "E nenhuma das histórias explica"), "s_encarando")
    an(a("b4_outras", "Mas falta um medo"), "sala_aula_entardecer")
    il(a("b4_outras", "E pra falar dela"), "silencio_carteiras_crisantemos", (1.0, 1.1))
    # ---------- TOMIE ----------
    il(M["b5_tomie1"] - 2.0, "pagina_contaminada", (1.0, 1.1))
    an(a("b5_tomie1", "Tomie"), "cabelos_avancam", z=(1.03, 1.07), corte=True)
    il(a("b5_tomie1", "Ela nasceu de uma lembrança"), "sala_aula_vazia", (1.0, 1.12))
    il(a("b5_tomie1", "E ele pensou"), "sombra_porta_sala", (1.0, 1.12))
    il(a("b5_tomie1", "Uma turma de colégio está de luto"), "silencio_carteiras_crisantemos", (1.0, 1.15))
    il(a("b5_tomie1", "E todo mundo ali sabe"), "sala_aula_entardecer", (1.05, 1.15))
    il(a("b5_tomie1", "O professor deles Takagi"), "sapato_precipicio", (1.0, 1.15))
    il(a("b5_tomie1", "Pra ninguém descobrir"), "triptico_mochila", (1.0, 1.1))
    il(a("b5_tomie1", "A melhor amiga dela ficou com o coração"), "carteira_mochila", (1.0, 1.15))
    an(a("b5_tomie1", "Então logo depois do enterro"), "sombra_porta_entreaberta")
    il(a("b5_tomie1", "E a Tomie entra"), "sombra_porta_sala", (1.1, 1.3), (0.6, 0.6), corte=True)
    il(a("b5_tomie1", "A turma inteira sabe"), "sala_aula_vazia", (1.05, 1.2))
    an(a("b5_tomie1", "A partir daí o Junji Ito vai mostrando"), "cabelos_avancam", z=(1.05, 1.09))
    an(a("b5_tomie1", "Primeira regra"), "corredor_silhuetas")
    il(a("b5_tomie1", "Segunda regra"), "fileira_mulheres", (1.0, 1.15))
    il(a("b5_tomie1", "Terceira regra ela volta"), "gota_azulejos", (1.0, 1.25), (0.4, 0.55))
    il(a("b5_tomie1", "Se o assassino corta o corpo"), "triptico_mochila", (1.05, 1.15))
    an(a("b5_tomie1", "E a quarta regra"), "fios_chama")
    an(a("b6_tomie2", "Numa das histórias uma menina espera"), "corredor_hospital")
    il(a("b6_tomie2", "Dias depois começa um boato"), "fresta_hospital", (1.0, 1.15))
    an(a("b6_tomie2", "O boato é verdade"), "tanque_porao")
    il(a("b6_tomie2", "No fim encontram no porão"), "tanque_estilhacado", (1.0, 1.15))
    il(a("b6_tomie2", "Outra regra aparece"), "camera_fotos", (1.0, 1.15))
    an(a("b6_tomie2", "A câmera mostra o que os olhos"), "negativos")
    il(a("b6_tomie2", "E tem a história que eu acho a mais triste"), "atelie_tela_coberta", (1.0, 1.12))
    il(a("b6_tomie2", "Ele pinta"), "atelie_tela_cortada", (1.0, 1.15), corte=True)
    il(a("b6_tomie2", "É a única vez"), "tela_rasgada", (1.0, 1.12))
    il(a("b6_tomie2", "E o Junji Ito vai cada vez mais longe"), "caixa_cabelos", (1.0, 1.15))
    il(a("b6_tomie2", "Tem a história em que a Tomie é transformada"), "gota_saque", (1.0, 1.15))
    il(a("b6_tomie2", "E tem a de um homem tão vaidoso"), "fileira_mulheres", (1.1, 1.25))
    an(M["b7_fecho"] - 2.0, "corredor_silhuetas", z=(1.04, 1.08))
    vigia(a("b7_fecho", "Mas repara no que a história faz"), "s_encarando")
    il(a("b7_fecho", "O monstro da Tomie"), "sapato_precipicio", (1.05, 1.2))
    il(a("b7_fecho", "Uma pesquisadora"), "fileira_mulheres", (1.0, 1.12))
    an(a("b7_fecho", "E aí está a ideia mais perturbadora"), "cabelos_avancam", z=(1.06, 1.1))
    il(a("b7_fecho", "E lembra do medo que faltava"), "silencio_carteiras_crisantemos", (1.05, 1.2))
    il(a("b7_fecho", "A Tomie virou nove filmes"), "mesa_manga", (1.0, 1.1))
    # ---------- FECHO ----------
    il(a("b7_fecho", "Junji Ito hoje é um dos"), "mesa_vigia", (1.0, 1.12))
    vigia(a("b7_fecho", "E é isso que eu acho"), "c_serio_frontal")
    an(a("b7_fecho", "É o da coisa que te chama"), "parede_esticada", z=(1.04, 1.08))
    an(a("b7_fecho", "Do buraco que tem o seu formato"), "homem_abertura", z=(1.05, 1.08))
    an(a("b7_fecho", "E da menina que você não consegue esquecer"), "corredor_silhuetas", z=(1.06, 1.1))
    vigia(a("b7_fecho", "Me conta nos comentários"), "c_falando", botao=True)
    vigia(a("b7_fecho", "Boa noite"), "s_sorriso_sombrio")
    an(a("b7_fecho", "E se um dia na sua escola"), "sombra_porta_entreaberta", z=(1.04, 1.08))
    an(a("b7_fecho", "não se apaixona"), "cabelos_avancam", z=(1.08, 1.14), corte=True)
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
