"""Ep. 20 Hinterkaifeck: Alguém Morava no Sótão — montagem (12/12), a partir do motor do Vigia 19.
Documentário, não criatura: nada de flash nem susto. As imagens geradas (imgs/, pedido do usuário no Drive) fazem os
lugares e objetos; rostos de vítimas nunca são inventados. Gravuras reais (Debret, Rugendas, auto-da-fé de 1722,
mercado de Pernambuco) entram como DOCUMENTO: emolduradas sobre o próprio papel desfocado, com crédito na tela.
Nomes, datas e frases de processo em máquina de escrever. Lenda e documento: a lenda ganha o tom azul da noite.
Narração em 5 blocos (/tmp/claude-0/v20/narracao/bN_*.wav + .json com as palavras); cada plano tem âncora na frase.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som] [--render K N] [--baixa]"""
import json, os, re, subprocess, sys, unicodedata, difflib
import soundfile as sf
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import terror as T  # noqa

V = Path("/tmp/claude-0/v20"); IMG, REAIS, NAR = V / "imgs", V / "reais", V / "narracao"
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
BLOCOS = ["b1_gancho", "b2_sinais", "b3_quatro_dias", "b4_investigacao", "b5_fecho"]
GAP = 1.6
ANTON = str(AQUI.parents[1] / "painel" / "fontes" / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
VERM = (60, 60, 225)                 # BGR
C = {}

DEB = ""
EXPO = "Exposição \u201cMord in Hinterkaifeck\u201d, Arquivo Estatal da Baviera (2026) · foto Burkhard Mücke, CC BY-SA 4.0"
CRED = {"Hinterkaifeck_Marterl": "Capelinha no local · foto Andreas Keller (uso livre)"}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# ---------------------------------------------------------------- linha do tempo
T0, DURB = {}, {}; t = 1.0
for b in BLOCOS:
    DURB[b] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(NAR / f"{b}.wav")],
                                   capture_output=True, text=True).stdout)
    T0[b] = t; t += DURB[b] + (3.2 if b != BLOCOS[-1] else GAP)     # respiro maior entre capítulos (a cartela)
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
    if n not in C:
        for d, ext in ((IMG, ".png"), (REAIS, ".jpg")):
            if (d / (n + ext)).exists(): C[n] = T.carregar(d / (n + ext)); break
        else: raise FileNotFoundError(n)
    return C[n]


def gravura_quadro(n, caixa=(0, 0, 1, 1)):
    """documento: o recorte inteiro dentro do quadro, sobre o próprio papel desfocado e escurecido"""
    k = (n, caixa)
    if k not in C:
        im = cv2.imread(str(REAIS / f"{n}.jpg")).astype(np.float32) / 255
        h, w = im.shape[:2]; x0, y0, x1, y1 = caixa
        im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
        im = g * np.float32([0.62, 0.80, 0.93]) + 0.04 if n.startswith(("debret", "auto", "olinda", "pern")) else im * 0.85 + g * 0.15
        LW, LH = 2200, int(2200 * H / W)
        e = max(LW / im.shape[1], LH / im.shape[0]); fundo = cv2.resize(im, (int(im.shape[1] * e) + 1, int(im.shape[0] * e) + 1))
        fy, fx = (fundo.shape[0] - LH) // 2, (fundo.shape[1] - LW) // 2
        fundo = cv2.GaussianBlur(fundo[fy:fy + LH, fx:fx + LW], (0, 0), 28) * 0.28
        e = min(LW * 0.9 / im.shape[1], LH * 0.86 / im.shape[0]); fr = cv2.resize(im, (int(im.shape[1] * e), int(im.shape[0] * e)), interpolation=cv2.INTER_AREA)
        y, x = (LH - fr.shape[0]) // 2, (LW - fr.shape[1]) // 2
        sombra = np.zeros((LH, LW), np.float32); sombra[y + 14:y + fr.shape[0] + 14, x + 14:x + fr.shape[1] + 14] = 1
        fundo = fundo * (1 - 0.6 * cv2.GaussianBlur(sombra, (0, 0), 18)[..., None])
        fundo[y:y + fr.shape[0], x:x + fr.shape[1]] = fr
        C[k] = fundo
    return C[k]


_TX = {}


def rotulo(s, tam=26, cor=(200, 200, 200)):
    """texto com acento (PIL) → (máscara alfa, cor) cacheado"""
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


def tipos(linhas, p, cores=None, esc=1.4, y0=None, fundo=None):
    """máquina de escrever (PIL), centralizada, revelada pela fração de tempo p (s desde o começo do plano)"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(MONO, int(30 * esc))
    y0 = y0 if y0 is not None else H // 2 - 45 * (len(linhas) - 1); acum = 0.0
    for k, s in enumerate(linhas):
        q = (p - acum) / max(0.6, len(s) * 0.045); acum += len(s) * 0.045 + 0.35
        if q <= 0: break
        n = int(len(s) * min(1, q)); x = (W - d.textlength(s, font=fo)) / 2
        c = (cores or [(215, 215, 215)] * len(linhas))[k]
        cur = "_" if (q < 1 or k == len(linhas) - 1) and int(p * 3) % 2 else ""
        d.text((x, y0 + 90 * k - 20 * esc), s[:n] + cur, font=fo, fill=(c[2], c[1], c[0]))
    return np.asarray(im)[..., ::-1].astype(np.float32) / 255


def cartela(linhas, tam, cores):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fs = [ImageFont.truetype(ANTON, t) for t in tam]
    y = (H - sum(t * 1.15 for t in tam)) / 2
    for l, f, c, t_ in zip(linhas, fs, cores, tam):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c); y += t_ * 1.15
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


# ---------------------------------------------------------------- planos
PLANOS = []      # (inicio, fn(tl, f, t, dur), corte_seco)


def plano(t0, fn, corte=False): PLANOS.append((t0, fn, corte))


def tom(im, ling):
    if ling == "lenda": return T.vinheta(im * np.float32([1.12, 0.92, 0.78]) * 0.85, 0.7)      # noite azul da lenda
    if ling == "doc": return T.vinheta(im, 0.45)
    return T.vinheta(im * np.float32([0.92, 0.98, 1.04]), 0.5)                                  # filme quente


def foto(t0, nome, ling="filme", z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, escuro=1.0, corte=False, leg=None, leg_cor=(215, 215, 215)):
    def fn(tl, f, t, d):
        im = tom(T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.6, t=t) * escuro, ling)
        im = T.grao(im, f, 0.025)
        if leg and tl > 0.6:
            tx = tipos([leg], tl - 0.6, [leg_cor], 1.0, H - 120); m = tx.max(2, keepdims=True)
            im = im * (1 - 0.85 * np.clip(cv2.GaussianBlur(m, (0, 0), 6)[..., None] * 3, 0, 1)) + tx
        return im
    plano(t0, fn, corte)


def doc(t0, nome, caixa=(0, 0, 1, 1), z=(1.0, 1.08), c0=(0.5, 0.5), c1=None, cred=None, escuro=1.0):
    cred = cred or CRED.get(nome, EXPO)

    def fn(tl, f, t, d):
        im = tom(T.camera(gravura_quadro(nome, caixa), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.3, t=t) * escuro, "doc")
        im = T.grao(im, f, 0.02)
        if cred: por_rotulo(im, cred, 44, H - 58, 22, (0.72, 0.72, 0.72))
        return im
    plano(t0, fn)


def maquina(t0, linhas, cores=None, corte=True, fundo=None):
    cores = [c if not isinstance(c, str) else VERM for c in (cores or [(215, 215, 215)] * len(linhas))]

    def fn(tl, f, t, d):
        im = tipos(linhas, tl, cores)
        if fundo: im = np.maximum(im, tom(T.camera(img(fundo), tl / max(d, 4), 1.05, 1.12), "lenda") * 0.18)
        return T.grao(im, f, 0.02)
    plano(t0, fn, corte)


def preto(t0, corte=True): plano(t0, lambda tl, f, t, d: np.zeros((H, W, 3), np.float32), corte)


def titulo(t0, linhas, tam, cores, corte=True):
    cart = cartela(linhas, tam, cores)
    plano(t0, lambda tl, f, t, d: T.grao(cart * min(1, tl / 0.3), f, 0.02), corte)


R = "red"


SCH = "Aussageprotokoll_von_Lorenz_Schlittenbauer"; BRU = "Aussage_von_Josef_Brummer_ber_Karl_Gabriels_Tod"
PLA = "Plakat_mit_Belohnung_von_100_000_Mark"; ARMA = "Reuthaue_als_mutma_liche_Mordwaffe_2"
SANT = "Sterbebildchen_der_sechs_Ermordeten"; ARV = "Stammbaum_der_Familie_Gruber"; MART = "Hinterkaifeck_Marterl"
CINZA, BR = (150, 150, 150), (215, 215, 215)


def montar():
    # ---------------------------------------------------------------- 1. gancho + 2. a fazenda
    B = "b1_gancho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    preto(0)
    foto(T0[B] - 0.3, "H01", "lenda", (1.0, 1.12), leg="BAVIERA, ALEMANHA · MARÇO DE 1922")
    foto(A("Um fazendeiro chamado"), "H02A", "filme", (1.0, 1.15), (0.5, 0.6), (0.5, 0.45))
    foto(A("Elas saem da floresta"), "H02B", "filme", (1.2, 1.4), (0.5, 0.35), (0.5, 0.55))
    foto(A("Ele procura as pegadas"), "H03", "filme", (1.0, 1.15))
    maquina(A("Não tem nenhuma", ant=0.1), ["NENHUMA VOLTANDO."], [R])
    foto(A("Nas noites seguintes"), "H07A", "lenda", (1.0, 1.15), escuro=0.9)
    foto(A("Andreas sobe"), "H08", "lenda", (1.0, 1.12), (0.5, 0.6), (0.5, 0.3))
    foto(A("Uma semana depois"), "H01", "lenda", (1.15, 1.3), escuro=0.75)
    foto(A("E durante os quatro dias"), "H13", "filme", (1.0, 1.12))
    foto(A("Acendeu o fogo"), "H16A", "lenda", (1.0, 1.1), escuro=0.9)
    foto(A("Até hoje, mais de cem"), "H07B", "lenda", (1.2, 1.4), (0.5, 0.4), escuro=0.8)
    titulo(A("Esse é o crime sem solução", ant=0.05), ["HINTERKAIFECK"], [170], [(200, 20, 20)])
    doc(A("E eu vou te contar tudo"), PLA, z=(1.0, 1.1))

    maquina(A("Hinterkaifeck não era uma aldeia", ant=1.8), ["HINTERKAIFECK · ALTA BAVIERA", "A FAZENDA NO FIM DO MUNDO"], [CINZA, BR])
    foto(A("Hinterkaifeck não era uma aldeia", ant=0.1), "H01", "filme", (1.0, 1.12), leg="~70 KM AO NORTE DE MUNIQUE")
    foto(A("O vizinho mais próximo"), "H06", "filme", (1.0, 1.1), escuro=0.9)
    foto(A("Moravam ali cinco pessoas"), "H13", "filme", (1.05, 1.15), escuro=0.85)
    doc(A("Andreas Gruber, sessenta"), ARV, z=(1.0, 1.12))
    maquina(A("A mulher dele"), ["ANDREAS GRUBER, 63", "CÄZILIA GRUBER, 72", "VIKTORIA GABRIEL, 35"], [BR, BR, BR])
    doc(A("tinha morrido na Primeira"), BRU, z=(1.0, 1.1))
    maquina(A("E os dois filhos"), ["CÄZILIA, 7", "JOSEF, 2"], [BR, BR])
    foto(A("A vizinhança sabia"), "H01", "lenda", (1.2, 1.35), (0.4, 0.55), escuro=0.8)
    maquina(A("Em 1915, um tribunal"), ["NEUBURG · 1915", "ANDREAS E VIKTORIA CONDENADOS POR INCESTO"], [CINZA, BR])
    foto(A("Quando o pequeno Josef"), "H11", "lenda", (1.0, 1.1), escuro=0.85)
    doc(A("O vizinho, Lorenz Schlittenbauer"), SCH, z=(1.0, 1.1))
    maquina(A("reconheceu um menino e pagou"), ["1.800 MARCOS."])
    maquina(A("Guarda esse nome"), ["LORENZ SCHLITTENBAUER"], [R])

    # ---------------------------------------------------------------- 3. sinais + 4. um dia de trabalho
    B = "b2_sinais"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["INVERNO DE 1922", "OS SINAIS"], [CINZA, BR])
    foto(T0[B] - 0.2, "H01", "lenda", (1.0, 1.1))
    foto(A("Em meados de março"), "H04", "filme", (1.0, 1.15), leg="MÜNCHNER ZEITUNG")
    foto(A("Mas ninguém naquela região"), "H04", "filme", (1.2, 1.35), escuro=0.85)
    maquina(A("Depois, some uma chave"), ["UMA CHAVE SOME."])
    foto(A("O cadeado do galpão"), "H05", "filme", (1.0, 1.15))
    foto(A("Uma vaca aparece solta"), "H12", "filme", (1.0, 1.12))
    foto(A("Um homem de bigode"), "H06", "lenda", (1.0, 1.25), (0.5, 0.5), (0.5, 0.45))
    foto(A("E então, as pegadas"), "H02A", "filme", (1.1, 1.3), (0.5, 0.6), (0.5, 0.4))
    foto(A("E nenhuma indo embora"), "H03", "filme", (1.15, 1.3), escuro=0.9)
    foto(A("À noite, a família escuta"), "H07B", "lenda", (1.0, 1.2), (0.5, 0.6), (0.5, 0.4))
    foto(A("Andreas sobe"), "H08", "lenda", (1.1, 1.3), escuro=0.85)
    foto(A("Os vizinhos oferecem"), "H06", "filme", (1.1, 1.2), escuro=0.8)
    foto(A("Contam que a empregada"), "H09", "lenda", (1.0, 1.1), escuro=0.85)
    maquina(A("Nos documentos, só está"), ["NOS DOCUMENTOS:", "SAIU EM SETEMBRO DE 1921."], [CINZA, BR])
    foto(A("E no dia trinta e um"), "H01", "filme", (1.0, 1.08))

    maquina(A("O nome dela era Maria", ant=1.8), ["31 DE MARÇO DE 1922", "UM DIA DE TRABALHO"], [CINZA, BR])
    maquina(A("O nome dela era Maria", ant=0.1), ["MARIA BAUMGARTNER, 44", "EMPREGADA"], [BR, CINZA])
    foto(A("Ela chega na tarde"), "H01", "filme", (1.05, 1.2), leg="SEXTA-FEIRA, 31 DE MARÇO")
    foto(A("Essa irmã é"), "H02B", "filme", (1.3, 1.45), escuro=0.8)
    foto(A("Maria arruma as coisas"), "H09", "filme", (1.0, 1.12))
    maquina(A("Ela trabalhou em Hinterkaifeck"), ["ELA TRABALHOU LÁ", "POR UM DIA."], [BR, R])
    foto(A("Naquela noite"), "H10", "lenda", (1.0, 1.15), escuro=0.9)
    maquina(A("A polícia depois reconstruiu"), ["VIKTORIA", "CÄZILIA", "ANDREAS", "A MENINA"], [BR, BR, BR, BR])
    doc(A("Os quatro foram atingidos"), ARMA, z=(1.0, 1.1))
    foto(A("Mais tarde, a polícia fez"), "H10", "lenda", (1.2, 1.35), (0.5, 0.5), escuro=0.8)
    foto(A("Depois, o assassino entra"), "H09", "lenda", (1.1, 1.25), escuro=0.75)
    foto(A("E o pequeno Josef"), "H11", "lenda", (1.0, 1.12), escuro=0.8)
    preto(A("A autópsia mostrou"))
    foto(A("A menina Cäzilia não"), "H10", "lenda", (1.3, 1.5), (0.5, 0.65), escuro=0.6)

    # ---------------------------------------------------------------- 5. quatro dias + 6. o mecânico
    B = "b3_quatro_dias"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["1 A 4 DE ABRIL DE 1922", "QUATRO DIAS"], [CINZA, BR])
    foto(T0[B] - 0.2, "H01", "lenda", (1.1, 1.25), escuro=0.85)
    maquina(A("O assassino não fugiu"), ["O ASSASSINO NÃO FUGIU."], [R])
    foto(A("Os investigadores encontraram"), "H12", "filme", (1.0, 1.12))
    foto(A("Alguém comeu o pão"), "H13", "filme", (1.1, 1.25))
    foto(A("E alguém usou o fogo"), "H16B", "lenda", (1.0, 1.12), escuro=0.9)
    foto(A("E durante esses quatro dias"), "H01", "filme", (1.2, 1.3), escuro=0.85)
    foto(A("Sábado, três da manhã"), "H14", "lenda", (1.0, 1.25), (0.5, 0.5), (0.5, 0.45), leg="SÁBADO, 1º DE ABRIL · 3H")
    foto(A("No mesmo sábado"), "H15", "filme", (1.0, 1.12))
    foto(A("A menina não vai"), "H20", "filme", (1.0, 1.1), escuro=0.7)
    foto(A("Segunda-feira, o carteiro"), "H15", "filme", (1.15, 1.25), escuro=0.85)
    foto(A("Numa dessas noites"), "H16A", "lenda", (1.0, 1.2), (0.5, 0.5), (0.5, 0.4))
    maquina(A("Nunca se descobriu"), ["O QUE FOI QUEIMADO", "NAQUELE FORNO?"], [BR, R])

    maquina(A("Um mecânico chamado Hofner", ant=4.2), ["4 DE ABRIL DE 1922", "O MECÂNICO"], [CINZA, BR])
    foto(A("Um mecânico chamado Hofner", ant=2.6), "H18", "filme", (1.0, 1.12))
    foto(A("As vacas estão berrando"), "H12", "filme", (1.1, 1.25))
    foto(A("Ele chama"), "H17", "filme", (1.0, 1.08), escuro=0.9)
    foto(A("Depois, faz o que"), "H18", "filme", (1.15, 1.3), (0.4, 0.5))
    foto(A("O cachorro, que estava solto"), "H17", "filme", (1.0, 1.2), (0.5, 0.5), (0.55, 0.45))
    maquina(A("Ou seja: enquanto"), ["ALGUÉM ESTAVA", "LÁ DENTRO."], [BR, R])
    foto(A("Hofner comenta"), "H01", "filme", (1.05, 1.15))
    doc(A("O vizinho, Lorenz Schlittenbauer"), SCH, z=(1.1, 1.25), c0=(0.4, 0.5))
    foto(A("No celeiro, debaixo de palha"), "H10", "lenda", (1.1, 1.25), escuro=0.6)
    foto(A("Schlittenbauer entra sozinho"), "H08", "lenda", (1.0, 1.12), escuro=0.8)
    foto(A("E o bebê"), "H11", "lenda", (1.15, 1.25), escuro=0.6)
    maquina(A("E faz uma coisa"), ["ELE MEXE NOS CORPOS", "ANTES DA POLÍCIA CHEGAR."], [BR, R])

    # ---------------------------------------------------------------- 7. investigação + 8. quem era?
    B = "b4_investigacao"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["5 DE ABRIL DE 1922", "A INVESTIGAÇÃO"], [CINZA, BR])
    foto(T0[B] - 0.2, "H19", "filme", (1.0, 1.12), leg="POLÍCIA DE MUNIQUE")
    foto(A("Não foi roubo"), "H13", "filme", (1.2, 1.35), escuro=0.85)
    foto(A("A autópsia é feita"), "H19", "filme", (1.15, 1.3), escuro=0.8)
    maquina(A("sem pistas, a polícia chegou"), ["OS CRÂNIOS", "FORAM LEVADOS A MÉDIUNS."], [BR, R])
    preto(A("Não disseram", ant=0.05))
    doc(A("O governo oferece"), PLA, z=(1.0, 1.15), c0=(0.5, 0.35), c1=(0.5, 0.55))
    maquina(A("Cerca de cem suspeitos"), ["~100 SUSPEITOS.", "NENHUM JULGAMENTO."], [BR, R])
    foto(A("As seis vítimas são enterradas"), "H20", "filme", (1.0, 1.12), leg="WAIDHOFEN · 8 DE ABRIL DE 1922")
    doc(A("Sem os crânios"), SANT, z=(1.0, 1.1))
    foto(A("Em 1923, a fazenda"), "H21", "filme", (1.0, 1.12), leg="1923")
    doc(A("E durante a demolição"), ARMA, z=(1.0, 1.15))
    foto(A("escondida debaixo do assoalho"), "H22", "lenda", (1.0, 1.15))
    foto(A("No sótão", ant=0.05), "H07A", "lenda", (1.2, 1.45), (0.5, 0.45), escuro=0.85)

    maquina(A("Mais de cem anos depois", ant=1.8), ["1922 – HOJE", "QUEM ERA?"], [CINZA, BR])
    maquina(A("Mais de cem anos depois", ant=0.1), ["1. O VIZINHO", "2. O MORTO", "3. O ESTRANHO"], [BR, BR, BR])
    doc(A("O primeiro é o vizinho"), SCH, z=(1.0, 1.12))
    foto(A("Contam que, no bar"), "H06", "lenda", (1.1, 1.25), escuro=0.75)
    maquina(A("Morreu em 1941"), ["LORENZ SCHLITTENBAUER", "MORRE EM 1941. NUNCA DENUNCIADO."], [BR, CINZA])
    doc(A("O segundo é um morto"), BRU, z=(1.0, 1.12))
    foto(A("Depois da Segunda Guerra"), "H14", "lenda", (1.15, 1.3), escuro=0.8)
    maquina(A("Parte desses depoimentos"), ["DEPOIMENTOS", "PARCIALMENTE RETIRADOS."], [BR, CINZA])
    foto(A("E o terceiro não tem nome"), "H07B", "lenda", (1.0, 1.2), (0.5, 0.5), (0.5, 0.4))
    foto(A("Talvez mais"), "H08", "lenda", (1.2, 1.4), escuro=0.75)
    maquina(A("Em 2007, quinze alunos"), ["FÜRSTENFELDBRUCK · 2007", "RELATÓRIO DE 188 PÁGINAS"], [CINZA, BR])
    maquina(A("Concluíram que o assassino"), ["O ASSASSINO NUNCA VAI", "PODER SER IDENTIFICADO."], [BR, BR])
    maquina(A("E disseram mais uma coisa"), ["TODOS CHEGARAM", "AO MESMO SUSPEITO."], [BR, R])
    foto(A("Mas se recusaram"), "H23", "filme", (1.0, 1.1), escuro=0.85)

    # ---------------------------------------------------------------- 9. fecho
    B = "b5_fecho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 1.0, "H23", "filme", (1.05, 1.15))
    doc(A("Tem um campo, a beira"), MART, z=(1.0, 1.08))
    doc(A("Andreas. Cäzilia"), SANT, z=(1.1, 1.25), c0=(0.5, 0.4), c1=(0.5, 0.6))
    foto(A("Se você acha que sabe"), "H07A", "lenda", (1.0, 1.1), escuro=0.8)
    foto(A("Mas antes de dormir"), "H24A", "lenda", (1.0, 1.08), escuro=0.9)
    foto(A("Escuta o teto", ant=0.05), "H24B", "lenda", (1.1, 1.35), (0.5, 0.5), escuro=0.8)
    preto(A("Até o próximo vídeo"), corte=False)
    titulo(FIM_VOZ + 1.2, ["ÚLTIMO ABRIGO"], [110], [(200, 200, 200)], corte=False)
    preto(FIM_VOZ + 6.0, corte=False)
    PLANOS.sort(key=lambda p: p[0])


FUSAO = 0.7


def quadro(t, f):
    ps = PLANOS; i = max([k for k, p in enumerate(ps) if p[0] <= t] or [0])
    d = (ps[i + 1][0] if i + 1 < len(ps) else TOTAL) - ps[i][0]
    im = ps[i][1](t - ps[i][0], f, t, d)
    if i > 0 and not ps[i][2] and t < ps[i][0] + FUSAO:
        dp = ps[i][0] - ps[i - 1][0]; k = T.suave((t - ps[i][0]) / FUSAO)
        im = ps[i - 1][1](t - ps[i - 1][0], f, t, dp) * (1 - k) + im * k
    if t < 1.0: im = im * T.suave(t)
    return np.clip(im, 0, 1)


# ---------------------------------------------------------------- som
def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def som():
    n = int(TOTAL * SR); voz = np.zeros(n, np.float32)
    for b in BLOCOS:
        v = ler(NAR / f"{b}.wav"); i = int(T0[b] * SR); voz[i:i + len(v)] += v[: n - i]
    voz = voz / (np.abs(voz).max() or 1) * 0.85
    env = np.sqrt(np.convolve(voz ** 2, np.ones(SR // 5) / (SR // 5), "same")); env = np.clip(env / (env.max() or 1) * 4, 0, 1)
    # 12/12: vento e chuva saíram (o usuário ouviu um chiado por cima da trilha); o fundo agora é só trilha + efeitos
    cama = np.zeros(n, np.float32)
    F = []
    for b, fr, s, g in (("b1_gancho", "a família escuta passos", T.batida_madeira(2, 0.75, 0.35), 0.35),     # passos no sótão
                        ("b2_sinais", "escuta passos no sótão", T.batida_madeira(2, 0.75, 0.35), 0.35),
                        ("b2_sinais", "Ela trabalhou em Hinterkaifeck", T.batida_madeira(1, 0.5, 0.6), 0.45),
                        ("b3_quatro_dias", "a porta está trancada", T.batida_madeira(1, 0.5, 0.7), 0.45),
                        ("b4_investigacao", "O mesmo lugar dos passos", T.batida_madeira(2, 0.75, 0.35), 0.35)):
        F.append((a(b, fr, ant=0.0), s, g))
    for b in BLOCOS[1:]:                                                   # pancada surda em cada cartela de capítulo
        F.append((T0[b] - 2.6, T.batida_madeira(1, 0.5, 0.8), 0.5))
    ef = np.zeros(n, np.float32)
    for t0, s, g in F:
        i = int(t0 * SR); s = s[: max(0, n - i)]; ef[i:i + len(s)] += s * g
    ef = ef / (np.abs(ef).max() or 1) * 0.4
    tri = V / "Vigia20_trilha.wav"
    if not tri.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "trilha_v20.py"), str(tri)], check=True)
    mus, sr_m = sf.read(str(tri), dtype="float32", always_2d=True); mus = mus.mean(1)
    if sr_m != SR: mus = np.interp(np.arange(n) * sr_m / SR, np.arange(len(mus)), mus).astype(np.float32)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    envl = np.convolve(env, np.ones(SR) / SR, "same")                        # a música abaixa devagar sob a voz
    fundo = (cama[:n] + ef) * (1 - 0.45 * env) + mus * 0.42 * (1 - 0.5 * np.clip(envl * 1.5, 0, 1))
    out = voz + fundo
    a_ = int((FIM_VOZ + 4) * SR); out[a_:] *= np.linspace(1, 0.15, n - a_)          # nunca silêncio digital
    out += T.ruido_rosa(n, 5).astype(np.float32) * 0.0015
    arq = V / "Vigia20_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts, baixa=False):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = V / f"_v20_parte{k}{'_baixa' if baixa else ''}.mp4"
    esc = ["-vf", "scale=960:540"] if baixa else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *esc,
                          "-c:v", "libx264", "-preset", "veryfast" if baixa else "medium", "-crf", "26" if baixa else "23", "-pix_fmt", "yuv420p", str(arq)],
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
        for p in PLANOS: print(f"{p[0]:7.1f}")
        sys.exit()
    if "--so-som" in sys.argv: print(som()); sys.exit()
    if "--render" in sys.argv:
        i = sys.argv.index("--render"); render(int(sys.argv[i + 1]), int(sys.argv[i + 2]), "--baixa" in sys.argv); sys.exit()
