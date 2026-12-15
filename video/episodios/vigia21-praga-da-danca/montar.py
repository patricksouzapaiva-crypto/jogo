"""Ep. 21 A Praga da Dança: a cidade que não conseguia parar — montagem (15/12), a partir do motor do Vigia 20.
Documentário até a seção 8; a seção 9 é a TEORIA DO CANAL e muda de linguagem: fitas caseiras (VHS) e o ritual.
Três tipos de material:
  - imagens geradas (pedido no Drive, D01–D35) para lugares, pés, objetos; Troffea nunca de frente;
  - documentos e gravuras reais (Commons, licença conferida) emoldurados, com crédito na tela;
  - FILMES mudos de domínio público (Fausto 1926, Häxan 1922, O Golem 1920, Nosferatu 1922): só a imagem, em P&B,
    com crédito; e as FITAS V01–V08 (geradas + vhs.py), que já vêm prontas em 1920x1080.
Narração em 5 blocos (/tmp/claude-0/v21/narracao/bN_*.wav + .json); cada plano tem âncora numa frase.
Uso: python3 montar.py [--quadros t1,t2,...] [--planos] [--so-som] [--render K N] [--baixa]"""
import json, os, re, subprocess, sys, unicodedata, difflib, glob
import soundfile as sf
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import terror as T  # noqa

V = Path("/tmp/claude-0/v21"); IMG, REAIS, NAR, FIL, FIT = V / "geradas_perg", V / "reais", V / "narracao4", V / "filmes", V / "fitas"
# 15/12: as imagens geradas entram em pergaminho (pergaminho.py: geradas/ → geradas_perg/)
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
BLOCOS = ["n1_gancho", "n1b_cidade", "n2_troffea", "n3_cura", "n4_silencio", "n5_explica", "n6_teoria", "n7_fecho"]   # narração v4
GAP = 1.6
ANTON = str(AQUI.parents[1] / "painel" / "fontes" / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
VERM = (60, 60, 225)                 # BGR
C = {}

# ---------------------------------------------------------------- material real (arquivo → crédito)
RE = {"PROIB": ("Interdiction_danse_Strasbourg_Sebastien_Brant_1518.jpg",
                "Proibição da dança em Estrasburgo, 1518, assinada por Sebastian Brant · domínio público"),
      "SPIN": ("Danse_Saint_Guy_1518_Charles_Spindler.jpg", "A dança de São Vito, 1518 · Charles Spindler, c. 1900 · domínio público"),
      "SPIN_D": ("Danse_Saint-Guy_1518_Charles_Spindler_d_tail.jpg", "A dança de São Vito, 1518 · Charles Spindler, c. 1900 · domínio público"),
      "SCHEDEL": ("Strasbourg_Argentina_1493_Schedel.jpg", "Estrasburgo na Crônica de Nuremberg, 1493 · domínio público"),
      "SCHEDEL_C": ("Hartmann_Schedel_Argentina_FL54266124_4108476_.jpg", "Estrasburgo na Crônica de Nuremberg, 1493 · domínio público"),
      "BRUEGEL64": ("Pieter_Brueghel_the_Elder._The_Dancing_Mania._Pilgrimage_of_the_Epileptics_to_th.jpg",
                    "Pieter Bruegel, o Velho, 1564 · dançarinos de Molenbeek (outro surto) · domínio público"),
      "BRUEGEL92": ("Saint_John_s_Dancers_in_Molenbeeck_1592_by_Pieter_Brueghel_II.jpg",
                    "Pieter Brueghel, o Jovem, 1592 · dançarinos de Molenbeek (outro surto) · domínio público"),
      "WALLF": ("Die_Wallfahrt_der_Fallsuechtigen_nach_Meulebeeck.jpg",
                "Peregrinos dançarinos de Molenbeek, segundo Bruegel (1564) · domínio público"),
      "HONDIUS": ("The_dancing_mania_by_Hondius_Wellcome_M0013485.jpg",
                  "Hendrik Hondius, segundo Bruegel · Wellcome Collection, CC BY 4.0"),
      "HONDIUS2": ("The_dancing_mania_Wellcome_M0014846.jpg", "Segundo Pieter Bruegel · Wellcome Collection, CC BY 4.0"),
      "RIJKS": ("Epileptici_en_hun_begeleiders_op_weg_naar_de_brug_bij_Molenbeek_Pelgrimage_naar_.jpg",
                "Peregrinação a Molenbeek, segundo Bruegel · Rijksmuseum, CC0"),
      "HECKER": ("209_Tanzwut.jpg", "J. F. C. Hecker, “Die Tanzwuth”, 1832 · foto H.-P. Haack, CC BY 3.0"),
      "HOLBEIN": ("Hans_Holbein_-_Dance_of_Death-_The_Trumpeters_of_Death_-_1929.146_-_Cleveland_Mu.jpg",
                  "Hans Holbein, o Jovem, “Dança da Morte”, c. 1526 · Cleveland Museum of Art, CC0"),
      "NARREN": ("Narrenschiff.JPG", "Sebastian Brant, “A Nau dos Insensatos”, 1494 · domínio público"),
      "ZABERN": ("Zabern_Elsa_.jpg", "Zabern (Saverne), Merian, séc. XVII · domínio público"),
      "ERGOT": ("Claviceps_purpurea_-_K_hler_s_Medizinal-Pflanzen-185.jpg",
                "Esporão do centeio · Köhler’s Medizinal-Pflanzen, 1887 · domínio público"),
      }
# ---------------------------------------------------------------- filmes (arquivo, crédito)
FI = {"FAUST": ("faust1926.mp4", "Fausto (F. W. Murnau, 1926) · domínio público"),
      "HAXAN": ("haxan1922.mp4", "Häxan (Benjamin Christensen, 1922) · domínio público"),
      "GOLEM": ("golem1920.ogv", "O Golem (Paul Wegener, 1920) · domínio público"),
      "NOSF4": ("nosf4.ogv", "Nosferatu (F. W. Murnau, 1922) · domínio público")}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# ---------------------------------------------------------------- linha do tempo
T0, DURB = {}, {}; t = 1.0
for b in BLOCOS:
    DURB[b] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(NAR / f"{b}.wav")],
                                   capture_output=True, text=True).stdout)
    T0[b] = t; t += DURB[b] + (3.2 if b != BLOCOS[-1] else GAP)
FIM_VOZ = t - GAP
TOTAL = FIM_VOZ + 8.0
WS = {b: json.load(open(NAR / f"{b}.json")) for b in BLOCOS}


def a(b, frase, n=1, ant=0.25):
    alvo = [norm(x) for x in frase.split()]; ws = WS[b]; L = len(alvo); notas = []
    for i in range(len(ws)):
        jan = [norm(w[0]) for w in ws[i:i + L]]
        r = difflib.SequenceMatcher(None, alvo, jan).ratio() + 0.15 * (jan[:1] == alvo[:1]); notas.append((r, i))
    bons = sorted([x for x in notas if x[0] >= 0.7], key=lambda x: x[1])
    picos = [x for x in bons if not any(abs(x[1] - y[1]) < L and y[0] > x[0] for y in bons)]
    if n > 1 and len(picos) >= n: i = picos[n - 1][1]
    else:
        r, i = max(notas)
        if r < 0.6:
            if "--planos" in sys.argv: print("FALHA", b, frase, round(r, 2)); return 0.0
            raise KeyError(f"{b}: {frase!r} ({r:.2f})")
    return T0[b] + ws[i][1] - ant


# ---------------------------------------------------------------- imagens
def img(n):
    """D04 / D11v1 → imagem gerada"""
    if n not in C:
        m = re.fullmatch(r"(D\d\d)(v\d)?", n)
        fs = sorted(glob.glob(str(IMG / f"*_{m.group(1)}_*{('_' + m.group(2)) if m.group(2) else ''}.png")))
        if not fs: raise FileNotFoundError(n)
        C[n] = T.carregar(fs[0])
    return C[n]


def gravura_quadro(n, caixa=(0, 0, 1, 1)):
    """documento: o recorte inteiro dentro do quadro, sobre o próprio papel desfocado e escurecido"""
    k = (n, caixa)
    if k not in C:
        im = cv2.imread(str(REAIS / RE[n][0])).astype(np.float32) / 255
        h, w = im.shape[:2]; x0, y0, x1, y1 = caixa
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
        im = im * 0.85 + g * 0.15
        LW, LH = 2200, int(2200 * H / W)
        e = max(LW / im.shape[1], LH / im.shape[0]); fundo = cv2.resize(im, (int(im.shape[1] * e) + 1, int(im.shape[0] * e) + 1))
        fy, fx = (fundo.shape[0] - LH) // 2, (fundo.shape[1] - LW) // 2
        fundo = cv2.GaussianBlur(fundo[fy:fy + LH, fx:fx + LW], (0, 0), 28) * 0.28
        e = min(LW * 0.9 / im.shape[1], LH * 0.86 / im.shape[0]); fr = cv2.resize(im, (int(im.shape[1] * e), int(im.shape[0] * e)), interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
        y, x = (LH - fr.shape[0]) // 2, (LW - fr.shape[1]) // 2
        sombra = np.zeros((LH, LW), np.float32); sombra[y + 14:y + fr.shape[0] + 14, x + 14:x + fr.shape[1] + 14] = 1
        fundo = fundo * (1 - 0.6 * cv2.GaussianBlur(sombra, (0, 0), 18)[..., None])
        fundo[y:y + fr.shape[0], x:x + fr.shape[1]] = fr
        C[k] = fundo
    return C[k]


class Clip:
    """leitura sequencial de um vídeo a partir do segundo `ini` (com velocidade `vel`); segura o último quadro"""
    def __init__(self, arq, ini=0.0, vel=1.0):
        self.arq, self.ini, self.vel, self.cap, self.ts, self.q = str(arq), ini, vel, None, None, None

    def abre(self, ts):
        if self.cap: self.cap.release()
        self.cap = cv2.VideoCapture(self.arq); self.cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000)
        ok, q = self.cap.read(); self.q = q if ok else self.q; self.ts = self.cap.get(cv2.CAP_PROP_POS_MSEC) / 1000

    def quadro(self, tl):
        alvo = self.ini + max(0.0, tl) * self.vel
        if self.cap is None or alvo < self.ts - 0.08 or alvo > self.ts + 4: self.abre(alvo)
        while self.ts + 0.001 < alvo:
            ok, q = self.cap.read()
            if not ok: break
            self.q, self.ts = q, self.cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        return self.q


def enche(q, cy=0.5, cx=0.5, z=1.0):
    """quadro de filme 4:3 → 16:9 cortando (cy = onde fica o corte na vertical)"""
    h, w = q.shape[:2]; e = max(W / w, H / h) * z
    r = cv2.resize(q, (int(w * e) + 1, int(h * e) + 1), interpolation=cv2.INTER_CUBIC)
    y = int((r.shape[0] - H) * cy); x = int((r.shape[1] - W) * cx)
    return r[y:y + H, x:x + W]


_TX = {}


def rotulo(s, tam=26):
    if (s, tam) not in _TX:
        fo = ImageFont.truetype(SANS, tam); im = Image.new("L", (W, tam * 2)); ImageDraw.Draw(im).text((0, 0), s, font=fo, fill=255)
        _TX[(s, tam)] = np.asarray(im).astype(np.float32) / 255
    return _TX[(s, tam)]


def por_rotulo(im, s, x, y, tam=26, cor=(0.8, 0.8, 0.8)):
    m = rotulo(s, tam)[..., None]; h = min(m.shape[0], H - y)
    sh = np.roll(np.roll(m[:h], 2, 0), 2, 1)
    im[y:y + h] = im[y:y + h] * (1 - sh * 0.8)
    im[y:y + h] = im[y:y + h] * (1 - m[:h]) + np.float32(cor) * m[:h]
    return im


def tipos(linhas, p, cores=None, esc=2.0, y0=None):
    """máquina de escrever (PIL), centralizada, revelada pelo tempo p"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(MONO, int(30 * esc))
    y0 = y0 if y0 is not None else H // 2 - 32 * esc * (len(linhas) - 1); acum = 0.0
    for k, s in enumerate(linhas):
        q = (p - acum) / max(0.6, len(s) * 0.045); acum += len(s) * 0.045 + 0.35
        if q <= 0: break
        n = int(len(s) * min(1, q)); x = (W - d.textlength(s, font=fo)) / 2
        c = (cores or [(215, 215, 215)] * len(linhas))[k]
        cur = "_" if (q < 1 or k == len(linhas) - 1) and int(p * 3) % 2 else ""
        d.text((x, y0 + 64 * esc * k - 20 * esc), s[:n] + cur, font=fo, fill=(c[2], c[1], c[0]))
    return np.asarray(im)[..., ::-1].astype(np.float32) / 255


def cartela(linhas, tam, cores):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fs = [ImageFont.truetype(ANTON, t) for t in tam]
    y = (H - sum(t * 1.15 for t in tam)) / 2
    for l, f, c, t_ in zip(linhas, fs, cores, tam):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c); y += t_ * 1.15
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


# ---------------------------------------------------------------- planos
PLANOS = []      # (inicio, fn(tl, f, t, dur), corte_seco)


def plano(t0, fn, corte=False): PLANOS.append((t0, fn, corte, sys._getframe(2).f_lineno))


def tom(im, ling):
    """15/12: as geradas já vêm em pergaminho sépia — sem tingir de azul/vermelho; a noite e a teoria só escurecem"""
    if ling == "noite": return T.vinheta(im * 0.82, 0.7)
    if ling == "doc": return T.vinheta(im, 0.45)
    if ling == "teoria": return T.vinheta(im * np.float32([0.9, 0.92, 1.0]) * 0.9, 0.75)
    return T.vinheta(im, 0.5)


def _tom_antigo(im, ling):
    if ling == "noite": return T.vinheta(im * np.float32([1.12, 0.92, 0.78]) * 0.85, 0.7)       # azul da noite
    if ling == "doc": return T.vinheta(im, 0.45)
    if ling == "teoria": return T.vinheta(im * np.float32([0.85, 0.85, 1.08]) * 0.9, 0.75)     # a teoria: vermelho sujo
    return T.vinheta(im * np.float32([0.88, 0.97, 1.06]), 0.5)                                  # verão quente e doente


def foto(t0, nome, ling="filme", z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, escuro=1.0, corte=False, leg=None, leg_cor=(215, 215, 215)):
    def fn(tl, f, t, d):
        im = tom(T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.6, t=t) * escuro, ling)
        im = T.grao(im, f, 0.025)
        if leg and tl > 0.6:
            tx = tipos([leg], tl - 0.6, [leg_cor], 1.3, H - 130); m = tx.max(2, keepdims=True)
            im = im * (1 - 0.85 * np.clip(cv2.GaussianBlur(m, (0, 0), 6)[..., None] * 3, 0, 1)) + tx
        return im
    plano(t0, fn, corte)


def doc(t0, nome, caixa=(0, 0, 1, 1), z=(1.0, 1.08), c0=(0.5, 0.5), c1=None, escuro=1.0):
    cred = RE[nome][1]

    def fn(tl, f, t, d):
        im = tom(T.camera(gravura_quadro(nome, caixa), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.3, t=t) * escuro, "doc")
        im = T.grao(im, f, 0.02)
        por_rotulo(im, cred, 44, H - 58, 22, (0.72, 0.72, 0.72))
        return im
    plano(t0, fn)


def filme(t0, nome, ini, vel=1.0, cy=0.5, cx=0.5, z=(1.04, 1.12), escuro=1.0, corte=False):
    """trecho de filme mudo: P&B levemente sépia, tremor de projetor, crédito"""
    clip = Clip(FIL / FI[nome][0], ini, vel); cred = FI[nome][1]

    def fn(tl, f, t, d):
        q = clip.quadro(tl).astype(np.float32) / 255
        g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)
        g = np.clip((g - 0.06) * 1.12, 0, 1)
        zz = z[0] + (z[1] - z[0]) * T.suave(tl / max(d, 4))
        g = enche(g, cy, cx, zz)
        im = np.stack([g * 0.9, g * 0.97, g * 1.04], -1) * escuro * (0.97 + 0.03 * np.sin(t * 23.0))
        im = T.grao(T.vinheta(im, 0.6), f, 0.04)
        por_rotulo(im, cred, 44, H - 58, 22, (0.7, 0.7, 0.7))
        return im
    plano(t0, fn, corte)


def fita(t0, nome, ini=0.0, corte=True):
    """fita caseira (já pronta pelo vhs.py, 1920x1080)"""
    clip = Clip(next(iter(FIT.glob(f"*_{nome}_*.mp4"))), ini)

    def fn(tl, f, t, d):
        return clip.quadro(tl).astype(np.float32) / 255
    plano(t0, fn, corte)


def maquina(t0, linhas, cores=None, corte=True, fundo=None):
    cores = [c if not isinstance(c, str) else VERM for c in (cores or [(215, 215, 215)] * len(linhas))]

    def fn(tl, f, t, d):
        im = tipos(linhas, tl, cores)
        if fundo: im = np.maximum(im, tom(T.camera(img(fundo), tl / max(d, 4), 1.05, 1.12), "noite") * 0.18)
        return T.grao(im, f, 0.02)
    plano(t0, fn, corte)


def preto(t0, corte=True): plano(t0, lambda tl, f, t, d: np.zeros((H, W, 3), np.float32), corte)


def titulo(t0, linhas, tam, cores, corte=True):
    cart = cartela(linhas, tam, cores)
    plano(t0, lambda tl, f, t, d: T.grao(cart * min(1, tl / 0.3), f, 0.02), corte)


R = "red"
CINZA, BR = (150, 150, 150), (215, 215, 215)


def montar():
    # ---------------------------------------------------------------- 1. gancho + 2. uma cidade com medo
    B = "n1_gancho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    preto(0)
    foto(T0[B] - 0.3, "D01", "filme", (1.0, 1.12), leg="ESTRASBURGO · VERÃO DE 1518")
    foto(A("Numa rua estreita de pedra"), "D02", "filme", (1.0, 1.12))
    foto(A("uma mulher sai de casa"), "D03", "filme", (1.0, 1.15), (0.5, 0.5), (0.5, 0.45))
    foto(A("Não tem música"), "D04", "filme", (1.0, 1.12), (0.5, 0.6))
    foto(A("Pelo menos, nada que"), "D28", "noite", (1.1, 1.3), escuro=0.85)
    foto(A("Ela só dança"), "D04", "filme", (1.2, 1.35), (0.5, 0.7))
    foto(A("O marido sai atrás"), "D05", "filme", (1.0, 1.12))
    foto(A("Dança a tarde inteira"), "D06", "filme", (1.0, 1.15))
    foto(A("Aí cai no chão"), "D07", "noite", (1.0, 1.12))
    foto(A("De manhã, ela se levanta"), "D02", "filme", (1.15, 1.3), escuro=0.95)
    foto(A("E volta a dançar"), "D04", "filme", (1.05, 1.2), (0.45, 0.65))
    doc(A("Uma semana depois"), "BRUEGEL92", z=(1.0, 1.12))
    maquina(A("Um mês depois, segundo"), ["1 → 30 → 400"], [R])
    foto(A("dentro dos sapatos", ant=0.9), "D13", "filme", (1.0, 1.12))
    foto(A("Alguns desmaiavam"), "D14", "filme", (1.0, 1.12))
    foto(A("E ninguém conseguia parar"), "D11v1", "filme", (1.0, 1.15))
    foto(A("O mais estranho ainda"), "D16", "filme", (1.0, 1.1), escuro=0.9)
    maquina(A("Ela contratou músicos", ant=0.1), ["A CIDADE CONTRATOU", "MÚSICOS."], [BR, R])
    titulo(A("Essa é a Praga da Dança", ant=0.05), ["A PRAGA DA DANÇA"], [150], [(200, 20, 20)])
    doc(A("quase tudo o que eu vou"), "PROIB", z=(1.0, 1.1))
    foto(A("E, no final, eu vou te contar"), "D31v1", "teoria", (1.15, 1.3), escuro=0.8)

    B = "n1b_cidade"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["ESTRASBURGO · 1518", "UMA CIDADE COM MEDO"], [CINZA, BR])
    doc(T0[B] - 0.2, "SCHEDEL_C", z=(1.0, 1.1))
    foto(A("Ficava na beira do Reno"), "D01", "filme", (1.15, 1.3), (0.55, 0.5))
    doc(A("Era a cidade de Sebastian"), "NARREN", z=(1.0, 1.06))
    filme(A("Mas por baixo da riqueza"), "FAUST", 342)
    foto(A("Fazia anos que a colheita"), "D08", "filme", (1.0, 1.12))
    filme(A("Gente morria de fome"), "FAUST", 446, cy=0.45)
    filme(A("Uma doença nova"), "FAUST", 760, cy=0.4)
    foto(A("E as pessoas daquele tempo"), "D09", "filme", (1.0, 1.12), escuro=0.95)
    foto(A("São Vito. Se você"), "D09", "noite", (1.15, 1.35), (0.5, 0.35))
    doc(A("Antes de 1518"), "HONDIUS", z=(1.0, 1.1))
    maquina(A("Mais de dez vezes"), ["1374 – 1518", "MAIS DE DEZ SURTOS AO LONGO DO RENO"], [CINZA, BR])
    foto(A("Então quando aquela mulher"), "D03", "filme", (1.1, 1.25), (0.5, 0.5))
    foto(A("Ou achava que sabia", ant=0.05), "D28", "noite", (1.0, 1.15), escuro=0.8)

    # ---------------------------------------------------------------- 3. Frau Troffea + 4. o contágio
    B = "n2_troffea"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["14 DE JULHO DE 1518", "FRAU TROFFEA"], [CINZA, BR])
    foto(T0[B] - 0.2, "D03", "filme", (1.0, 1.12))
    foto(A("Senhora Troffea"), "D06", "filme", (1.1, 1.25), (0.5, 0.6))
    foto(A("No terceiro dia"), "D10", "filme", (1.0, 1.12))
    filme(A("Vendedores, carregadores"), "GOLEM", 575)
    foto(A("Todos parados, olhando"), "D10", "filme", (1.15, 1.3), (0.5, 0.45))
    foto(A("Ninguém sabia o que fazer"), "D05", "filme", (1.1, 1.2), escuro=0.9)
    foto(A("Depois de quatro a seis"), "D15", "filme", (1.0, 1.12))
    doc(A("pra um santuário de São Vito"), "ZABERN", z=(1.0, 1.15), c0=(0.3, 0.5), c1=(0.6, 0.5))
    foto(A("Ela foi embora"), "D15", "filme", (1.15, 1.3), (0.6, 0.5), escuro=0.9)
    foto(A("mas a dança ficou", ant=0.3), "D11v2", "filme", (1.0, 1.15))

    maquina(A("No fim da primeira semana", ant=0.1), ["FIM DE JULHO", "O CONTÁGIO"], [CINZA, BR])
    doc(A("mais de 30 pessoas", ant=0.1), "SPIN_D", z=(1.0, 1.1))
    foto(A("Homens. Mulheres"), "D12", "filme", (1.0, 1.12))
    foto(A("Contam que suavam"), "D12", "filme", (1.2, 1.35), (0.4, 0.4))
    foto(A("Os sapatos e os tamancos"), "D13", "filme", (1.1, 1.25))
    filme(A("E não era festa"), "HAXAN", 3096, vel=0.8)
    doc(A("Os que dançavam não"), "BRUEGEL64", z=(1.0, 1.12))
    foto(A("E os que olhavam"), "D10", "noite", (1.1, 1.2), escuro=0.85)
    filme(A("Porque, se aquilo era"), "HAXAN", 5146, vel=0.85)

    # ---------------------------------------------------------------- 5. a cura + 6. quantos morreram?
    B = "n3_cura"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["AGOSTO DE 1518", "A CURA"], [CINZA, BR])
    foto(T0[B] - 0.2, "D16", "filme", (1.0, 1.1))
    foto(A("Primeiro, ouviu os médicos"), "D16", "filme", (1.15, 1.3), (0.6, 0.5))
    maquina(A("Era uma doença natural"), ["“DOENÇA NATURAL,", "VINDA DO SANGUE SUPERAQUECIDO.”"], [BR, BR])
    maquina(A("Dançar mais"), ["O REMÉDIO:", "DANÇAR MAIS."], [CINZA, R])
    foto(A("Então a cidade organizou"), "D17", "filme", (1.0, 1.12))
    foto(A("No mercado de cavalos"), "D18", "filme", (1.0, 1.12))
    foto(A("E a cidade pagou músicos"), "D19", "filme", (1.0, 1.12))
    foto(A("Tocando dia e noite"), "D20", "noite", (1.0, 1.15))
    foto(A("Contrataram até homens"), "D21", "filme", (1.0, 1.12))
    doc(A("A ideia era cansar"), "SPIN", z=(1.0, 1.12), c0=(0.5, 0.6), c1=(0.5, 0.45))
    filme(A("Não funcionou", ant=0.05), "FAUST", 860, corte=True)
    foto(A("Com música nas praças"), "D18", "filme", (1.15, 1.3), (0.5, 0.45))
    foto(A("E mais gente entrava"), "D11v1", "filme", (1.1, 1.25), escuro=0.9)

    maquina(A("E aí vem a pergunta", ant=0.1), ["1518", "QUANTOS MORRERAM?"], [CINZA, BR])
    foto(A("Quantas pessoas morreram"), "D07", "noite", (1.0, 1.12), escuro=0.85)
    maquina(A("As crônicas e as lendas"), ["15 MORTOS", "POR DIA."], [BR, R])
    foto(A("De infarto"), "D14", "noite", (1.1, 1.25), escuro=0.85)
    filme(A("Uma crônica conta"), "NOSF4", 522.5, vel=0.8)
    foto(A("E, enquanto isso, a música"), "D20", "noite", (1.0, 1.15))
    foto(A("Em agosto, a cidade"), "D18", "noite", (1.0, 1.1), escuro=0.75)

    # ---------------------------------------------------------------- 7. o silêncio + 8. o que foi aquilo?
    B = "n4_silencio"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["AGOSTO – SETEMBRO DE 1518", "O SILÊNCIO"], [CINZA, BR])
    foto(T0[B] - 0.2, "D22", "filme", (1.0, 1.1))
    foto(A("Se aquilo era castigo"), "D09", "noite", (1.0, 1.12))
    foto(A("Os palcos foram desmontados"), "D22", "filme", (1.15, 1.3), (0.4, 0.5))
    doc(A("E Estrasburgo proibiu"), "PROIB", z=(1.0, 1.12))
    maquina(A("As únicas exceções"), ["CASAMENTO. PRIMEIRA MISSA.", "DENTRO DE CASA. SÓ CORDAS."], [BR, BR])
    foto(A("Tambor e pandeiro, nunca", ant=0.05), "D23", "filme", (1.0, 1.15), corte=True)
    foto(A("E os que ainda dançavam"), "D24", "filme", (1.0, 1.12))
    foto(A("O que acontecia lá"), "D25", "noite", (1.0, 1.12))
    foto(A("Os padres colocavam"), "D09", "noite", (1.1, 1.25), (0.5, 0.4))
    foto(A("Calçavam neles sapatos"), "D26v1", "filme", (1.0, 1.15))
    foto(A("Jogavam água benta"), "D26v2", "filme", (1.0, 1.12))
    foto(A("pintavam cruzes com óleo"), "D27", "filme", (1.0, 1.15), (0.5, 0.5), (0.55, 0.55))
    foto(A("E, segundo as crônicas"), "D25", "filme", (1.1, 1.2))
    foto(A("Em mais ou menos uma semana"), "D24", "filme", (1.15, 1.3), escuro=0.9)
    foto(A("No começo de setembro"), "D02", "filme", (1.0, 1.1))

    B = "n5_explica"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["1518 – HOJE", "O QUE FOI AQUILO?"], [CINZA, BR])
    doc(T0[B] - 0.2, "HECKER", z=(1.0, 1.1))
    maquina(A("Paracelso, o médico"), ["PARACELSO, c. 1526:", "“ELA FINGIU.”"], [CINZA, BR])
    foto(A("Começou a dançar só pra"), "D05", "filme", (1.1, 1.25), escuro=0.9)
    doc(A("No século vinte"), "ERGOT", z=(1.0, 1.12))
    maquina(A("Mas o historiador John"), ["JOHN WALLER, HISTORIADOR", "“A TIME TO DANCE, A TIME TO DIE” (2008)"], [BR, CINZA])
    foto(A("Esse fungo aperta"), "D14", "filme", (1.1, 1.25), escuro=0.9)
    foto(A("A explicação de Waller"), "D10", "filme", (1.0, 1.12), escuro=0.9)
    maquina(A("Ele chama de doença"), ["DOENÇA PSICOGÊNICA", "EM MASSA"], [BR, BR])
    filme(A("Uma cidade inteira com fome"), "HAXAN", 5162, vel=0.85)
    foto(A("Quando o corpo está"), "D12", "noite", (1.15, 1.3), escuro=0.9)
    maquina(A("Isso não é coisa só"), ["TANZÂNIA · 1962", "A EPIDEMIA DE RISO"], [CINZA, BR])
    filme(A("Ninguém foi envenenado"), "HAXAN", 5165, vel=0.9)
    foto(A("Se uma cidade inteira"), "D01", "noite", (1.0, 1.12), escuro=0.8)

    # ---------------------------------------------------------------- 9. a nossa teoria
    B = "n6_teoria"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    fita(T0[B] - 0.4, "V01")
    fita(A("Mas tem detalhes que ela"), "V02")
    titulo(A("E agora vem a nossa", ant=0.15), ["TEORIA DO ÚLTIMO ABRIGO", "A PORTA"], [64, 150], [(150, 150, 150), (200, 20, 20)])
    foto(A("Lembra do Paracelso"), "D03", "teoria", (1.0, 1.12))
    foto(A("E se ele estava certo"), "D30", "teoria", (1.0, 1.12))
    foto(A("Ninguém dança sem ritmo"), "D29v1", "teoria", (1.0, 1.15))
    filme(A("entrar em transe, um ritual", ant=-1.2), "FAUST", 1180, corte=True)
    foto(A("E se Frau Troffea não"), "D30", "teoria", (1.15, 1.3), (0.45, 0.6))
    foto(A("Uma batida no chão"), "D29v2", "teoria", (1.0, 1.15))
    foto(A("Não uma dança"), "D28", "teoria", (1.1, 1.3))
    foto(A("Uma chave, girando"), "D31v1", "teoria", (1.0, 1.2), (0.5, 0.5), (0.5, 0.52))
    filme(A("E todo ritual tem"), "HAXAN", 3160, vel=0.8)
    foto(A("No começo, era só ela"), "D06", "teoria", (1.05, 1.2))
    foto(A("Quem olhava sentia"), "D10", "teoria", (1.1, 1.25))
    foto(A("primeiro 30, depois 100"), "D11v1", "teoria", (1.0, 1.15))
    doc(A("depois 400. Eles"), "BRUEGEL92", z=(1.1, 1.25))
    filme(A("Eles não estavam pegando"), "GOLEM", 610, vel=0.85)
    filme(A("Estavam sendo chamados"), "GOLEM", 2220, vel=0.85)
    foto(A("Agora olha o que aconteceu"), "D15", "teoria", (1.0, 1.12))
    foto(A("A dança não parou"), "D11v2", "teoria", (1.1, 1.25))
    filme(A("Porque um ritual, depois"), "FAUST", 1200, vel=0.85)
    foto(A("E aí a cidade fez"), "D18", "teoria", (1.0, 1.12))
    foto(A("Montou palcos"), "D20", "teoria", (1.0, 1.2))
    filme(A("Sem saber, Estrasburgo"), "GOLEM", 2250, vel=0.85)
    foto(A("E talvez alguém tenha"), "D16", "teoria", (1.05, 1.2))
    foto(A("O que foi proibido"), "D23", "teoria", (1.0, 1.15))
    doc(A("pandeiro. Sol que bate", ant=-0.6), "HOLBEIN", z=(1.0, 1.15), c0=(0.5, 0.45))
    fita(A("E tem o último detalhe"), "V03")
    fita(A("Em Saverne, os padres"), "V04")
    foto(A("Pintavam cruzes de óleo"), "D27", "teoria", (1.05, 1.2))
    fita(A("A única parte do corpo"), "V05")
    fita(A("Como quem fecha uma porta"), "V06")
    foto(A("E fechou"), "D31v2", "teoria", (1.0, 1.1), escuro=0.85)
    foto(A("Mas ninguém nunca perguntou"), "D32", "teoria", (1.0, 1.15))
    fita(A("O que Frau Troffea estava"), "V07")
    foto(A("E ela, a primeira"), "D25", "noite", (1.0, 1.12), escuro=0.85)
    foto(A("As crônicas não dizem"), "D26v2", "noite", (1.1, 1.25), escuro=0.75)

    # ---------------------------------------------------------------- 10. fecho
    B = "n7_fecho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(A("Hoje, Estrasburgo é"), "D33", "noite", (1.0, 1.12))
    foto(A("Não tem nenhuma placa"), "D34", "noite", (1.0, 1.12))
    foto(A("A gente nunca vai saber"), "D04", "filme", (1.1, 1.3), (0.5, 0.65))
    foto(A("Primeiro tentou curar"), "D19", "filme", (1.05, 1.15), escuro=0.9)
    foto(A("Depois tentou curar"), "D23", "noite", (1.05, 1.15))
    foto(A("E no fim, calçou"), "D26v1", "noite", (1.1, 1.25))
    fita(A("Quinhentos anos depois"), "V08")
    foto(A("Mas se um dia"), "D35", "noite", (1.0, 1.1), escuro=0.9)
    foto(A("Não bata o pé", ant=0.05), "D35", "noite", (1.15, 1.25), (0.5, 0.75), escuro=0.7, corte=True)
    preto(FIM_VOZ + 0.8, corte=False)
    titulo(FIM_VOZ + 1.6, ["ÚLTIMO ABRIGO"], [110], [(200, 200, 200)], corte=False)
    preto(FIM_VOZ + 6.0, corte=False)
    PLANOS.sort(key=lambda p: p[0])


FUSAO = 1.1   # 15/12: transição de tinta (precisa de um pouco mais de tempo que a fusão)


_MANCHA = {}


def mancha(i):
    """campo da TRANSIÇÃO DE TINTA do plano i (fixo por plano): ruído em várias escalas + um centro onde a tinta cai
    primeiro. Valor baixo = a tinta chega antes."""
    if i not in _MANCHA:
        if len(_MANCHA) > 3: _MANCHA.pop(next(iter(_MANCHA)))
        r = np.random.default_rng(1518 + i); h, w = H // 4, W // 4; acc = np.zeros((h, w), np.float32); amp = 1.0
        for e in (40, 20, 10, 5, 2):
            n = r.standard_normal((h // e + 2, w // e + 2)).astype(np.float32)
            acc += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp; amp *= 0.55
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        cy, cx = r.uniform(0.3, 0.7), r.uniform(0.25, 0.75); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        rad = np.hypot(yy / h - cy, (xx / w - cx) * W / H); rad /= rad.max()
        _MANCHA[i] = cv2.resize(0.55 * rad + 0.45 * acc, (W, H), interpolation=cv2.INTER_CUBIC)
    return _MANCHA[i]


TINTA = np.float32([0.07, 0.09, 0.13])     # BGR: tinta ferrogálica (marrom quase preto)


def transicao_tinta(a, b, k, i):
    """a cena nova aparece por uma mancha de tinta que se espalha sobre o pergaminho: a borda da mancha é escura,
    irregular e molhada (tinta viva), o miolo já mostra a imagem nova"""
    n = mancha(i); fr = k * 1.16 - 0.08
    m = np.clip((fr - n) / 0.035, 0, 1)[..., None]                      # onde a tinta já passou → imagem nova
    borda = np.exp(-((n - fr) / 0.045) ** 2)[..., None] * (1 - 0.5 * k)  # a frente úmida da tinta
    im = a * (1 - m) + b * m
    return im * (1 - 0.85 * borda) + TINTA * 0.85 * borda


def quadro(t, f):
    ps = PLANOS; i = max([k for k, p in enumerate(ps) if p[0] <= t] or [0])
    d = (ps[i + 1][0] if i + 1 < len(ps) else TOTAL) - ps[i][0]
    im = ps[i][1](t - ps[i][0], f, t, d)
    if i > 0 and not ps[i][2] and t < ps[i][0] + FUSAO:
        dp = ps[i][0] - ps[i - 1][0]; k = T.suave((t - ps[i][0]) / FUSAO)
        im = transicao_tinta(ps[i - 1][1](t - ps[i - 1][0], f, t, dp), im, k, i)
    if t < 1.0: im = im * T.suave(t)
    return np.clip(im, 0, 1)


# ---------------------------------------------------------------- som
def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def media(x, k):
    """média móvel rápida (soma acumulada)"""
    c = np.cumsum(np.pad(x.astype(np.float64), (k // 2, k - k // 2)))
    return ((c[k:] - c[:-k]) / k)[: len(x)].astype(np.float32)


def som():
    n = int(TOTAL * SR); voz = np.zeros(n, np.float32)
    for b in BLOCOS:
        v = ler(NAR / f"{b}.wav"); i = int(T0[b] * SR); voz[i:i + len(v)] += v[: n - i]
    voz = voz / (np.abs(voz).max() or 1) * 0.85
    env = np.sqrt(np.maximum(media(voz ** 2, SR // 5), 0)); env = np.clip(env / (env.max() or 1) * 4, 0, 1)
    ef = np.zeros(n, np.float32)
    # chiado de fita sob cada fita VHS (só na seção da teoria e no fecho)
    fitas = [p for p in PLANOS if getattr(p[1], "__qualname__", "").startswith("fita")]
    for k, p in enumerate(PLANOS):
        if p in fitas:
            t1 = PLANOS[k + 1][0] if k + 1 < len(PLANOS) else p[0] + 6
            s = T.chiado_fita(t1 - p[0], 0.6); i = int(p[0] * SR); s = s[: max(0, n - i)]; ef[i:i + len(s)] += s * 0.5
    # batidas surdas e lentas, como alguém do outro lado (baixas, nunca susto)
    for b, fr in (("n6_teoria", "Uma batida no chão"), ("n6_teoria", "Como quem fecha uma porta")):
        try: t0 = a(b, fr, ant=-0.4)
        except KeyError: continue
        s = T.batida_madeira(3, 0.9, 0.5); i = int(t0 * SR); s = s[: max(0, n - i)]; ef[i:i + len(s)] += s * 0.35
    ef = ef / (np.abs(ef).max() or 1) * 0.35
    tri = V / "Vigia21_trilha.wav"
    if not tri.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "trilha_v21.py"), str(tri)], check=True)
    mus, sr_m = sf.read(str(tri), dtype="float32", always_2d=True); mus = mus.mean(1)
    if sr_m != SR: mus = np.interp(np.arange(n) * sr_m / SR, np.arange(len(mus)), mus).astype(np.float32)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    envl = media(env, SR)
    fundo = ef * (1 - 0.45 * env) + mus * 0.42 * (1 - 0.5 * np.clip(envl * 1.5, 0, 1))
    out = voz + fundo
    a_ = int((FIM_VOZ + 4) * SR); out[a_:] *= np.linspace(1, 0.15, n - a_)          # nunca silêncio digital
    out += T.ruido_rosa(n, 5).astype(np.float32) * 0.0015
    arq = V / "Vigia21_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts, baixa=False):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = V / f"_v21_parte{k}{'_baixa' if baixa else ''}.mp4"
    esc = ["-vf", "scale=960:540"] if baixa else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *esc,
                          "-c:v", "libx264", "-preset", "veryfast" if baixa else "medium", "-crf", "26" if baixa else "21", "-pix_fmt", "yuv420p", str(arq)],
                         stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 600 == 0: print(k, f, i1, flush=True)
    p.stdin.close(); p.wait(); print("fim", k, flush=True)


if __name__ == "__main__":
    montar(); print(f"total {TOTAL:.1f}s, {len(PLANOS)} planos", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 270)) for tt in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(V / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    if "--planos" in sys.argv:
        for k, p in enumerate(PLANOS): print(f"{p[0]:7.1f}  {(PLANOS[k + 1][0] if k + 1 < len(PLANOS) else TOTAL) - p[0]:5.1f}  L{p[3]}")
        sys.exit()
    if "--so-som" in sys.argv: print(som()); sys.exit()
    if "--render" in sys.argv:
        i = sys.argv.index("--render"); render(int(sys.argv[i + 1]), int(sys.argv[i + 2]), "--baixa" in sys.argv); sys.exit()
