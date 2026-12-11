"""Ep. 19 Brasil Colônia: O Paraíso dos Cruéis — montagem (11/12).
Documentário, não criatura: nada de flash nem susto. As imagens geradas (imgs/, pedido do usuário no Drive) fazem os
lugares e objetos; rostos de vítimas nunca são inventados. Gravuras reais (Debret, Rugendas, auto-da-fé de 1722,
mercado de Pernambuco) entram como DOCUMENTO: emolduradas sobre o próprio papel desfocado, com crédito na tela.
Nomes, datas e frases de processo em máquina de escrever. Lenda e documento: a lenda ganha o tom azul da noite.
Narração em 6 blocos (/tmp/claude-0/v19/narracao/bN_*.wav + .json com as palavras); cada plano tem âncora na frase.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som] [--render K N] [--baixa]"""
import json, os, re, subprocess, sys, unicodedata, difflib
import soundfile as sf
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import terror as T  # noqa

V = Path("/tmp/claude-0/v19"); IMG, REAIS, NAR = V / "imgs", V / "reais", V / "narracao"
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
BLOCOS = ["b1_gancho", "b2_bandeirante", "b3_arvoredo", "b4_donana", "b5_baronesa", "b6_fecho"]
GAP = 1.6
ANTON = str(AQUI.parents[1] / "painel" / "fontes" / "Anton-400-latin.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
VERM = (60, 60, 225)                 # BGR
C = {}

DEB = "Jean-Baptiste Debret, Viagem Pitoresca ao Brasil (1834–39) · Library of Congress"
CRED = {
    "auto_fe": "Auto-da-fé, gravura de 1722 · Library of Congress",
    "olinda_1630": "Tomada de Olinda, Pernambuco, gravura de 1630 · Library of Congress",
    "pernambuco_mercado": "Mercado de escravizados em Pernambuco, E. Finden (1824) · Library of Congress",
    "rug_capitao_mato": "Johann Moritz Rugendas, Capitão do mato (1835) · domínio público",
    "carruagem_sec19": "Carruagem do século XIX · foto Pedro Ribeiro Simões, CC BY 2.0",
    "lagoa_jansen": "Lagoa da Jansen, São Luís · foto Gabriel Asker, CC BY-SA 4.0",
    "sl_museu_patio": "Museu Histórico e Artístico do Maranhão · foto Ciriice, CC BY-SA 4.0",
}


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
    cred = cred or (DEB if nome.startswith("debret") else CRED.get(nome, ""))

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


def montar():
    # ---------------------------------------------------------------- 1. gancho + 2. visitador
    B = "b1_gancho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    preto(0)
    foto(T0[B] - 0.3, "E01", "lenda", (1.0, 1.12), leg="SÃO LUÍS DO MARANHÃO · 14 DE NOVEMBRO DE 1876")
    foto(A("Quatro homens escravizados"), "E02", "lenda", (1.0, 1.1), (0.5, 0.5), (0.5, 0.42))
    foto(A("É um caixão pequeno"), "E03", "filme", (1.0, 1.15))
    foto(A("E ele está fechado"), "E03", "filme", (1.25, 1.45), (0.6, 0.45), escuro=0.9, corte=True)
    foto(A("A ordem que os quatro"), "E05", "filme", (1.0, 1.12), (0.5, 0.5), (0.8, 0.35))
    foto(A("Na esquina da rua Grande"), "E04", "lenda", (1.0, 1.1), (0.4, 0.5))
    foto(A("E a resposta faz ela"), "E04", "lenda", (1.2, 1.5), (0.55, 0.6), escuro=0.8)
    foto(A("O que estava dentro"), "E07", "filme", (1.0, 1.12))
    doc(A("durante mais de trezentos"), "pernambuco_mercado", z=(1.0, 1.12))
    doc(A("Com quase qualquer pessoa"), "debret_colar_ferro", (0, 0.05, 1, 0.56), z=(1.0, 1.1))
    foto(A("Tem um vídeo famoso"), "EXTRA", "filme", (1.0, 1.1), (0.3, 0.5), (0.7, 0.5))
    titulo(A("Mas teve isto", ant=0.05), ["BRASIL COLÔNIA:", "O PARAÍSO DOS CRUÉIS"], [120, 150], [(235, 235, 235), (200, 20, 20)])
    foto(A("separando o que é documento"), "EXTRA", "filme", (1.2, 1.35), (0.7, 0.55), (0.55, 0.55))

    maquina(A("Pra entender esse paraíso", ant=1.8), ["BAHIA · 1591", "A MESA DO VISITADOR"], [(150, 150, 150), (215, 215, 215)])
    foto(A("Bahia. 9 de junho", ant=0.1), "I03", "filme", (1.0, 1.12), leg="SALVADOR · 9 DE JUNHO DE 1591")
    foto(A("Ele é o visitador"), "I01", "filme", (1.0, 1.12))
    doc(A("A Inquisição portuguesa acabava"), "auto_fe", z=(1.0, 1.1))
    doc(A("numa cerimônia solene"), "auto_fe", z=(1.4, 1.6), c0=(0.35, 0.55), c1=(0.6, 0.55))
    maquina(A("prazo, 30 dias", ant=-0.6), ["30 DIAS.", '"O TEMPO DA GRAÇA."'])
    foto(A("Quem fosse até a mesa"), "I01", "filme", (1.15, 1.3), (0.62, 0.5))
    foto(A("Mas tinha um detalhe"), "I02", "filme", (1.0, 1.1), escuro=0.85)
    maquina(A("acompanhada de outros nomes"), ["E OUTROS NOMES."], [R])
    foto(A("Um notário chamado"), "I02", "filme", (1.1, 1.25), (0.45, 0.6), leg="O NOTÁRIO MANOEL FRANCISCO")
    foto(A("E gente contando o que o vizinho"), "I03", "lenda", (1.1, 1.3), (0.3, 0.4))
    doc(A("Os principais alvos"), "auto_fe", z=(1.3, 1.45), c0=(0.5, 0.7))
    maquina(A("Um historiador resumiu"), ['"A INQUISIÇÃO ACABOU POR PERVERTER', 'O CONVÍVIO SOCIAL DA COLÔNIA."'])
    foto(A("Ninguém mais sabia"), "I03", "lenda", (1.2, 1.4), (0.2, 0.4), escuro=0.75)
    foto(A("Guarda essa ideia"), "I01", "filme", (1.25, 1.4), (0.68, 0.45), escuro=0.7)
    maquina(A("Basta alguém apontar"), ["BASTA APONTAR O DEDO", "PRO LADO CERTO."])
    foto(A("E se o perigo era falar"), "B01", "filme", (1.0, 1.1))

    # ---------------------------------------------------------------- 3. bandeirante
    B = "b2_bandeirante"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["PERNAMBUCO · FIM DO SÉCULO XVII", "O HOMEM QUE PEDIU PERDÃO ADIANTADO"], [(150, 150, 150), (215, 215, 215)])
    doc(T0[B] - 0.2, "olinda_1630", (0, 0.07, 1, 0.5), z=(1.0, 1.15))
    foto(A("Na Serra da Barriga"), "B01", "filme", (1.0, 1.15), (0.6, 0.55), leg="SERRA DA BARRIGA (HOJE ALAGOAS)")
    doc(A("Expedição atrás de expedição"), "olinda_1630", (0, 0.07, 1, 0.5), z=(1.3, 1.5), c0=(0.3, 0.5), c1=(0.6, 0.5))
    foto(A("Então o governo contrata"), "B01", "filme", (1.3, 1.6), (0.65, 0.58), escuro=0.85)
    maquina(A("O nome dele é Domingos"), ["DOMINGOS JORGE VELHO", "BANDEIRANTE"], [(215, 215, 215), (150, 150, 150)])
    doc(A("Um bandeirante de São Paulo"), "rug_capitao_mato", z=(1.0, 1.08))
    foto(A("E ele não aceita"), "B02", "filme", (1.0, 1.1))
    foto(A("No contrato, ele pede"), "B02", "filme", (1.15, 1.35), (0.55, 0.7))
    maquina(A("Perdão. Perdão pelos"), ["PERDÃO", "PELOS CRIMES QUE JÁ TINHA COMETIDO."], [R, (215, 215, 215)])
    maquina(A("Um bispo de Pernambuco"), ["UM BISPO DE PERNAMBUCO:", '"NEM FALAR SABE."'], [(150, 150, 150), (215, 215, 215)])
    maquina(A("Que não se diferencia"), ['"NÃO SE DIFERENCIA DO MAIS BÁRBARO"'])
    foto(A("E que, apesar de se dizer"), "B01", "filme", (1.0, 1.12), escuro=0.8)
    maquina(A("É justo dizer"), ["JOHN MONTEIRO, HISTORIADOR:", "A DESCRIÇÃO TEM EXAGERO."], [(150, 150, 150), (215, 215, 215)])
    foto(A("Mas o que ele fez"), "B02", "filme", (1.0, 1.1), escuro=0.7)
    foto(A("a tropa dele cerca", ant=1.2), "B03", "filme", (1.0, 1.12), leg="1694 · CERCA DO MACACO")
    foto(A("vem o golpe final", ant=1.4), "B03", "filme", (1.2, 1.45), (0.6, 0.4), leg="NOVEMBRO DE 1695")
    maquina(A("E a recompensa chega"), ["TERRAS.", "A PATENTE DE MESTRE DE CAMPO."])
    foto(A("séculos depois, estátuas"), "B01", "filme", (1.1, 1.2), (0.3, 0.4), escuro=0.75)
    maquina(A("O paraíso tem essa regra"), ["SE VOCÊ É ÚTIL PRA QUEM MANDA,", "O CRIME VIRA SERVIÇO."], [(215, 215, 215), R])

    # ---------------------------------------------------------------- 4. Rua do Arvoredo
    B = "b3_arvoredo"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["PORTO ALEGRE · 1864", "O AÇOUGUE DA RUA DO ARVOREDO"], [(150, 150, 150), (215, 215, 215)])
    foto(T0[B] - 0.2, "A01", "lenda", (1.0, 1.1))
    foto(A("Dois homens desaparecem"), "A01", "lenda", (1.1, 1.25), (0.3, 0.6), (0.2, 0.6))
    maquina(A("Um caixeiro-viajante"), ["JOSÉ IGNACIO DE SOUZA ÁVILA", "JANUÁRIO MARTINS RAMOS DA SILVA"])
    foto(A("A última pessoa que viu"), "A01", "lenda", (1.2, 1.4), (0.8, 0.55))
    maquina(A("O nome dele é José Ramos"), ["JOSÉ RAMOS", "EX-INSPETOR · INFORMANTE DA POLÍCIA"], [(215, 215, 215), (150, 150, 150)])
    foto(A("Ramos diz que os dois"), "A01", "lenda", (1.3, 1.45), (0.62, 0.45), escuro=0.75)
    foto(A("No porão, restos humanos"), "A02", "filme", (1.0, 1.15), (0.5, 0.5), (0.7, 0.6), corte=True)
    foto(A("No poço, os corpos"), "A03", "lenda", (1.0, 1.15), (0.55, 0.6), corte=True)
    foto(A("Lá dentro também estavam"), "A05", "filme", (1.0, 1.12))
    maquina(A("A mulher dele, Catarina"), ["CATARINA PALSE"])
    foto(A("Quase sempre imigrantes"), "A01", "lenda", (1.0, 1.1), escuro=0.8)
    maquina(A("Presa, Catarina confessou"), ["SEIS MORTES CONFESSADAS."], [R])
    foto(A("Entre elas, a de um açougueiro"), "A04", "filme", (1.0, 1.1), leg="CARLOS CLAUSSNER, AÇOUGUEIRO")
    foto(A("E é aqui que nasce"), "A04", "filme", (1.15, 1.3), (0.75, 0.6))
    foto(A("Em forma de linguiça"), "A04", "filme", (1.4, 1.6), (0.8, 0.62), escuro=0.8, corte=True)
    maquina(A("O historiador Décio Freitas"), ["DÉCIO FREITAS, HISTORIADOR:", "AS PROVAS NÃO SE SUSTENTARAM."], [(150, 150, 150), (215, 215, 215)])
    maquina(A("Folhas do processo"), ["FOLHAS DO PROCESSO SE PERDERAM."])
    maquina(A("Agora, olha o que é documento"), ["AGORA, O QUE É DOCUMENTO."], [(150, 150, 150)])
    foto(A("O juiz do caso"), "E10", "filme", (1.0, 1.1), leg="O JUIZ ERA O CHEFE DE POLÍCIA")
    foto(A("O julgamento foi acelerado"), "E10", "filme", (1.2, 1.35), (0.8, 0.45))
    maquina(A("Catarina pegou"), ["JOSÉ RAMOS: PRISÃO PERPÉTUA. MORRE EM 1893.", "CATARINA PALSE: 13 ANOS."])
    foto(A("Ninguém sabe ao certo"), "A02", "filme", (1.2, 1.35), escuro=0.7)
    foto(A("A linguiça pode ser lenda"), "A01", "lenda", (1.0, 1.08), escuro=0.75)

    # ---------------------------------------------------------------- 5. Donana
    B = "b4_donana"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["SÃO LUÍS · SÉCULO XIX", "A CARRUAGEM DE DONANA"], [(150, 150, 150), (215, 215, 215)])
    foto(T0[B] - 0.2, "E01", "lenda", (1.05, 1.15))
    foto(A("No século XIX"), "D01", "filme", (1.0, 1.12))
    maquina(A("Ana Joaquina Jansen"), ["ANA JOAQUINA JANSEN PEREIRA", '"A RAINHA DO MARANHÃO"'], [(215, 215, 215), (150, 150, 150)])
    doc(A("Mais de trinta propriedades"), "debret_colar_ferro", (0, 0.57, 1, 0.93), z=(1.0, 1.1))
    maquina(A("Num pedido de título"), ["MAIS DE 800 PESSOAS ESCRAVIZADAS", "(PEDIDO DE TÍTULO AO IMPERADOR, 1843)"], [(215, 215, 215), (150, 150, 150)])
    foto(A("Ela financiou"), "D01", "filme", (1.15, 1.3), (0.72, 0.4))
    foto(A("E, em São Luís, contam"), "D03", "lenda", (1.0, 1.1))
    foto(A("Aqui eu preciso ser honesto"), "D01", "filme", (1.0, 1.06), escuro=0.7)
    maquina(A("A historiadora Elizabeth Abrantes"), ["ELIZABETH ABRANTES, BIÓGRAFA:", "NÃO HÁ INDÍCIO DE QUE FOSSE DIFERENTE", "DOS OUTROS SENHORES."],
            [(150, 150, 150), (215, 215, 215), (215, 215, 215)])
    foto(A("E que parte da fama"), "D03", "lenda", (1.2, 1.35), (0.7, 0.4), escuro=0.8)
    preto(A("Mas para e pensa"))
    maquina(A("Não há indício de que ela fosse pior"), ["NÃO HÁ INDÍCIO DE QUE ELA", "FOSSE PIOR QUE OS OUTROS."])
    foto(A("O mais assustador sobre"), "D01", "lenda", (1.2, 1.4), (0.72, 0.4), escuro=0.75)
    maquina(A("É ela ter sido normal"), ["É ELA TER SIDO NORMAL."], [R])
    foto(A("E mesmo assim, a cidade"), "E01", "lenda", (1.1, 1.25), (0.6, 0.6))
    doc(A("Depois que ela morreu"), "carruagem_sec19", z=(1.0, 1.1))
    foto(A("E ver passar uma carruagem"), "D02", "lenda", (1.0, 1.15), (0.45, 0.6))
    foto(A("Puxada por cavalos brancos"), "D02", "lenda", (1.3, 1.6), (0.48, 0.62), escuro=0.85)
    foto(A("Dentro, Donana"), "D02", "lenda", (1.6, 1.8), (0.38, 0.6), escuro=0.75, corte=True)
    foto(A("Dizem que quem cruza"), "D04", "lenda", (1.0, 1.12))
    foto(A("quando o dia amanhece"), "D04", "lenda", (1.3, 1.6), (0.62, 0.72))
    foto(A("A historiadora conta que"), "D03", "lenda", (1.0, 1.15), (0.6, 0.5))
    doc(A("Hoje, uma lagoa"), "lagoa_jansen", z=(1.0, 1.1))

    # ---------------------------------------------------------------- 6. Baronesa
    B = "b5_baronesa"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    maquina(T0[B] - 2.6, ["SÃO LUÍS · 14 DE NOVEMBRO DE 1876", "O CAIXÃO COM CADEADO"], [(150, 150, 150), (215, 215, 215)])
    foto(T0[B] - 0.2, "E02", "lenda", (1.1, 1.2))
    foto(A("A mulher na esquina"), "E04", "lenda", (1.05, 1.2), (0.3, 0.5), leg="GEMINIANA")
    foto(A("Ela tinha nascido escravizada"), "E04", "lenda", (1.3, 1.5), (0.25, 0.45), escuro=0.85)
    doc(A("Mas os filhos dela"), "pernambuco_mercado", z=(1.3, 1.5), c0=(0.45, 0.6))
    doc(A("A filha mais velha"), "pernambuco_mercado", z=(1.0, 1.1))
    maquina(A("Os dois meninos"), ["JACINTO, 6 ANOS", "INOCÊNCIO, 8 ANOS"])
    maquina(A("Pra uma senhora da elite"), ["ANA ROSA VIANA RIBEIRO"])
    foto(A("Mulher do chefe do Partido"), "E07", "filme", (1.0, 1.1))
    foto(A("Segundo testemunhas"), "E07", "filme", (1.2, 1.35), (0.78, 0.55), escuro=0.85)
    maquina(A("Em menos de três meses"), ["EM MENOS DE TRÊS MESES,", "OS DOIS IRMÃOS ESTAVAM MORTOS."], [(215, 215, 215), R])
    doc(A("morreu primeiro, poucas semanas", ant=1.0), "debret_cortejo_criancas", (0, 0.56, 1, 0.93), z=(1.0, 1.1))
    foto(A("de novembro, inocência agoniza", ant=1.4), "E07", "lenda", (1.3, 1.5), (0.8, 0.55), escuro=0.8)
    foto(A("Ana Rosa chama o médico"), "E08", "filme", (1.0, 1.12))
    maquina(A("E o médico escreve"), ['ATESTADO: "MORTE NATURAL."', "AMARELÃO."])
    foto(A("De madrugada, o caixão"), "E02", "lenda", (1.0, 1.1))
    foto(A("Geminiana corre pra casa"), "E01", "lenda", (1.15, 1.3), (0.7, 0.6))
    foto(A("Acham o caixão numa sala"), "E05", "filme", (1.0, 1.12), (0.5, 0.5), (0.62, 0.55))
    foto(A("Ela pede pra abrir"), "E03", "filme", (1.1, 1.3), (0.6, 0.45))
    maquina(A("E ela diz uma frase"), ["JÁ TINHA SIDO IMPEDIDA DE VER O FILHO EM VIDA.", "NÃO IA SER IMPEDIDA DE NOVO NA MORTE."])
    foto(A("Abrem."), "E06", "filme", (1.0, 1.1), corte=True)
    maquina(A("Marca de corda"), ["MARCA DE CORDA."], [R])
    foto(A("As duas tiram a roupa"), "E06", "filme", (1.2, 1.35), (0.4, 0.6), escuro=0.7)
    maquina(A("O exame oficial confirmou"), ["EXAME OFICIAL:", "CORDA · CHICOTE · QUEIMADURAS", "HEMORRAGIA NO CÉREBRO · DESNUTRIÇÃO"],
            [(150, 150, 150), (215, 215, 215), (215, 215, 215)])
    foto(A("A notícia corre a cidade"), "E09", "filme", (1.0, 1.1))
    foto(A("Tiveram que tirar gente"), "E09", "filme", (1.2, 1.35), (0.5, 0.35))
    foto(A("No processo, testemunhas"), "E07", "filme", (1.0, 1.08), escuro=0.8)
    maquina(A("Uma menina chamada Militina"), ["MILITINA:", "TODOS OS DENTES ARRANCADOS."], [(215, 215, 215), R])
    maquina(A("O motivo"), ["O MOTIVO: TER SORRIDO", "PARA O MARIDO DA PATROA."])
    foto(A("E sobre a morte de Inocêncio"), "E07", "lenda", (1.3, 1.45), (0.5, 0.45), escuro=0.7)
    maquina(A("no depoimento. Encômodo", ant=-0.6), ['"INCÔMODO."'], [R])
    maquina(A("Um promotor de vinte e sete"), ["CELSO MAGALHÃES, 27 ANOS", "PROMOTOR PÚBLICO"], [(215, 215, 215), (150, 150, 150)])
    foto(A("Acusou uma das mulheres"), "E10", "filme", (1.0, 1.1))
    foto(A("Ela ficou presa"), "E10", "filme", (1.15, 1.3), (0.3, 0.45))
    maquina(A("um júri formado pela elite"), ["FEVEREIRO DE 1877", "ABSOLVIDA."], [(150, 150, 150), R])
    foto(A("Mas a história ainda"), "E11", "filme", (1.0, 1.06), escuro=0.7)
    maquina(A("o marido de Ana Rosa"), ["28 DE MARÇO DE 1878", "CARLOS FERNANDO RIBEIRO ASSUME A PROVÍNCIA"], [(150, 150, 150), (215, 215, 215)])
    foto(A("No dia seguinte"), "E11", "filme", (1.1, 1.3), (0.55, 0.62), leg='29/03/1878 · "A BEM DO SERVIÇO PÚBLICO."')
    maquina(A("Celso Magalhães morreu"), ["CELSO MAGALHÃES", "MORRE AOS 29 ANOS."])
    foto(A("O marido ganhou"), "E07", "filme", (1.0, 1.12), escuro=0.85)
    titulo(A("Baronesa de Grajaú", ant=0.05), ["BARONESA DE GRAJAÚ"], [140], [(200, 20, 20)])

    # ---------------------------------------------------------------- 7. fecho
    B = "b6_fecho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 1.0, "EXTRA", "filme", (1.0, 1.12), escuro=0.8)
    foto(A("Não dá pra diagnosticar"), "E10", "filme", (1.0, 1.1), escuro=0.7)
    foto(A("Repara no que as quatro"), "EXTRA", "filme", (1.15, 1.3), (0.4, 0.6))
    foto(A("O visitador que"), "I01", "filme", (1.1, 1.2), corte=True)
    foto(A("O bandeirante que"), "B02", "filme", (1.1, 1.2), corte=True)
    foto(A("O informante da polícia"), "A01", "lenda", (1.1, 1.2), corte=True)
    foto(A("A senhora mais rica"), "D01", "filme", (1.1, 1.2), corte=True)
    foto(A("E a baronesa"), "E07", "filme", (1.1, 1.2), corte=True)
    maquina(A("O paraíso nunca esteve"), ["O PARAÍSO NUNCA ESTEVE NA CABEÇA DELES.", "ESTAVA EM VOLTA."], [(215, 215, 215), R])
    maquina(A("a Justiça do Maranhão anulou", ant=2.0), ["29 DE OUTUBRO DE 2026", "DEMISSÃO DE CELSO MAGALHÃES ANULADA:", "VINGANÇA POLÍTICA."],
            [(150, 150, 150), (215, 215, 215), (215, 215, 215)])
    maquina(A("política. 148 anos depois", ant=-0.8), ["148 ANOS DEPOIS."], [R])
    doc(A("O casarão da Baronesa"), "sl_museu_patio", (0, 0.12, 1, 0.75), z=(1.0, 1.08))
    foto(A("E o jardim dele"), "E12", "filme", (1.0, 1.12))
    foto(A("Jardim Inocêncio", ant=0.05), "E12", "filme", (1.12, 1.2), (0.55, 0.6), leg="JARDIM INOCÊNCIO")
    foto(A("Se você passar por São Luís"), "D02", "lenda", (1.0, 1.1), escuro=0.8)
    foto(A("Mas agora você sabe"), "E01", "lenda", (1.0, 1.1))
    foto(A("E você? Acha"), "EXTRA", "filme", (1.0, 1.08), escuro=0.75)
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
    # cama contínua: drone grave + vento; chuva nas madrugadas de São Luís (gancho, Donana, Baronesa)
    leito = [(0, T.vento(TOTAL, 0.5), 0.25)]                     # 11/12: o drone saiu, entrou a trilha (trilha_v19.py)
    for b, k0, k1 in (("b1_gancho", T0["b1_gancho"] - 1, a("b1_gancho", "Pra entender esse paraíso")),
                      ("b4_donana", T0["b4_donana"] - 1, T0["b4_donana"] + DURB["b4_donana"]),
                      ("b5_baronesa", T0["b5_baronesa"] - 1, a("b5_baronesa", "A notícia corre a cidade"))):
        d = k1 - k0; ch = T.chuva(d, 0.8); fade = np.minimum(1, np.minimum(np.arange(len(ch)), len(ch) - np.arange(len(ch))) / (2 * SR))
        leito.append((k0, ch * fade, 0.35))
    cama = T.misturar(TOTAL, leito) * 0.2
    F = []
    for b, fr, s, g in (("b1_gancho", "E ele está fechado", T.batida_madeira(1, 0.5, 0.6), 0.5),
                        ("b2_bandeirante", "Perdão. Perdão pelos", T.subida(3, 0.5), 0.4),
                        ("b4_donana", "E ver passar uma carruagem", T.batida_madeira(8, 0.32, 0.35), 0.35),     # cascos ao longe
                        ("b5_baronesa", "Marca de corda", T.subida(2.5, 0.5), 0.4),
                        ("b5_baronesa", "depoimento. Encômodo", T.batida_madeira(1, 0.5, 0.7), 0.45)):
        F.append((a(b, fr, ant=0.0), s, g))
    for b in BLOCOS[1:]:                                                   # pancada surda em cada cartela de capítulo
        F.append((T0[b] - 2.6, T.batida_madeira(1, 0.5, 0.8), 0.5))
    ef = np.zeros(n, np.float32)
    for t0, s, g in F:
        i = int(t0 * SR); s = s[: max(0, n - i)]; ef[i:i + len(s)] += s * g
    ef = ef / (np.abs(ef).max() or 1) * 0.4
    tri = V / "Vigia19_trilha.wav"
    if not tri.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "trilha_v19.py"), str(tri)], check=True)
    mus, sr_m = sf.read(str(tri), dtype="float32", always_2d=True); mus = mus.mean(1)
    if sr_m != SR: mus = np.interp(np.arange(n) * sr_m / SR, np.arange(len(mus)), mus).astype(np.float32)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    envl = np.convolve(env, np.ones(SR) / SR, "same")                        # a música abaixa devagar sob a voz
    fundo = (cama[:n] + ef) * (1 - 0.45 * env) + mus * 0.30 * (1 - 0.5 * np.clip(envl * 1.5, 0, 1))
    out = voz + fundo
    a_ = int((FIM_VOZ + 4) * SR); out[a_:] *= np.linspace(1, 0.15, n - a_)          # nunca silêncio digital
    out += T.ruido_rosa(n, 5).astype(np.float32) * 0.0015
    arq = V / "Vigia19_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts, baixa=False):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = V / f"_v19_parte{k}{'_baixa' if baixa else ''}.mp4"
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
