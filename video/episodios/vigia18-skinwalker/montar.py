"""Ep. 18 Skinwalker — montagem completa (05/12).
Abertura fria = a prévia v3 aprovada (escuro → flash → pós-imagem → "NÃO DIGA O NOME."), depois os 5 blocos de narração
(/tmp/claude-0/sk/narracao/bN_*.wav + .json com as palavras). Cada frase puxa um plano por âncora (as primeiras palavras
da frase, achadas por semelhança na transcrição). Linguagens do terror.py: vídeo caseiro de 1996 para o rancho,
câmera de caça para as criaturas (nunca nítidas: escuro → flash longo → pós-imagem), CCTV para o instituto, térmica
borrada, máquina de escrever para nomes e datas. Trechos com crédito na tela (T01–T04), NPS e Commons livres.
Respeito ao povo Diné: do Canyon de Chelly só paisagem.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som] [--render K N]   → /tmp/claude-0/sk/Skinwalker_parte0K.mp4"""
import json, re, subprocess, sys, unicodedata, difflib
from pathlib import Path
import numpy as np, cv2

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas")); sys.path.insert(0, str(AQUI))
import terror as T  # noqa
import previa_tratamento_v3 as P3  # noqa

SK = Path("/tmp/claude-0/sk"); IMG, REAIS, FIL, TRE, NAR = SK / "imgs", SK / "reais", SK / "filmes", SK / "trechos", SK / "narracao"
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
BLOCOS = ["b1_gancho", "b2_preco", "b3_sinais", "b4_rancho", "b5_fecho"]
GAP = 1.6
C = {}


def img(n):
    if n not in C:
        for d in (IMG, REAIS):
            if (d / n).exists(): C[n] = T.carregar(d / n); break
        else: raise FileNotFoundError(n)
    return C[n]


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# ---------------------------------------------------------------- linha do tempo
INI_P3, DUR_P3 = P3.inicios()
T0 = {}; t = DUR_P3 + 1.0
DURB = {}
for b in BLOCOS:
    DURB[b] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(NAR / f"{b}.wav")],
                                   capture_output=True, text=True).stdout)
    T0[b] = t; t += DURB[b] + GAP
INTER = {"b2_preco": 0.0, "b3_sinais": 0.0}           # (reservado: respiros extras entre blocos)
FIM_VOZ = t - GAP
TOTAL = FIM_VOZ + 9.0
WS = {b: json.load(open(NAR / f"{b}.json")) for b in BLOCOS}


def a(b, frase, n=1, ant=0.25):
    """tempo absoluto do começo da frase no bloco b (janela de palavras mais parecida; n-ésima ocorrência)"""
    alvo = [norm(x) for x in frase.split()]; ws = WS[b]; L = len(alvo); notas = []
    for i in range(len(ws)):
        jan = [norm(w[0]) for w in ws[i:i + L]]
        r = difflib.SequenceMatcher(None, alvo, jan).ratio() + 0.15 * (jan[:1] == alvo[:1]); notas.append((r, i))
    bons = sorted([x for x in notas if x[0] >= 0.7], key=lambda x: x[1])
    picos = [x for x in bons if not any(abs(x[1] - y[1]) < L and y[0] > x[0] for y in bons)]
    if n > 1 and len(picos) >= n: i = picos[n - 1][1]
    else:
        r, i = max(notas)
        if r < 0.6: raise KeyError(f"{b}: '{frase}' ({r:.2f})")
    return T0[b] + ws[i][1] - ant


# ---------------------------------------------------------------- planos
PLANOS = []      # (inicio, fn(tl, f, t, dur), corte_seco)


FITA = set()        # t0 dos planos com cara de gravação (caseiro, armadilha, cctv, susto): só neles entra chiado


def plano(t0, fn, corte=False, fita=False):
    PLANOS.append((t0, fn, corte))
    if fita: FITA.add(t0)


def foto(t0, nome, ling="filme", z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, data="JUN 18 1996", escuro=1.0, corte=False, treme=1.2):
    def fn(tl, f, t, d):
        im = T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=treme, t=t) * escuro
        return acabar(im, ling, f, t, tl, data)
    plano(t0, fn, corte, ling in ('caseiro', 'tc', 'cctv'))


def acabar(im, ling, f, t, tl, data="JUN 18 1996"):
    if ling == "caseiro": return T.caseiro(im, f, t, data)
    if ling == "tc": return T.trailcam(im, f, t, "verde", 0.4, f"10/14/1996 03:{12 + int(tl) // 60:02d}:{int(tl) % 60:02d}")
    if ling == "cctv": return T.cctv(im, f, t, "NIDS  CAM 4   03/11/1997")
    if ling == "mudo": return T.mudo(im, f, t, 0.8)
    if ling == "noite": return T.vinheta(im * np.float32([1.05, 0.97, 0.88]) * 0.75, 0.6)      # noite limpa, sem fita
    if ling == "filme": return T.vinheta(im * np.float32([0.95, 0.99, 1.03]), 0.4)
    return T.vinheta(im, 0.3)                                       # trechos reais: a imagem deles, sem fita por cima


class Clipe:
    def __init__(self, arq, ini=0.0, vel=1.0):
        self.arq, self.ini, self.vel = str(arq), ini, vel; self.cap = None; self.idx = -1; self.fr = None

    def quadro(self, tl):
        if self.cap is None:
            self.cap = cv2.VideoCapture(self.arq); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        alvo = int((self.ini + tl * self.vel) * self.fps) % max(1, self.n - 1)
        if alvo < self.idx or alvo > self.idx + 40: self.cap.set(cv2.CAP_PROP_POS_FRAMES, alvo); self.idx = alvo - 1
        while self.idx < alvo:
            ok, fr = self.cap.read(); self.idx += 1
            if ok: self.fr = fr
        if self.fr is None: return np.zeros((H, W, 3), np.float32)
        return cv2.resize(self.fr, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def clipe(t0, arq, ini=0.0, vel=0.8, ling="vhs", credito=None, z=(1.0, 1.06), escuro=1.0):
    c = Clipe(FIL / arq if (FIL / arq).exists() else TRE / arq, ini, vel)

    def fn(tl, f, t, d):
        im = T.camera(c.quadro(tl), tl / max(d, 4), z[0], z[1]) * escuro
        im = acabar(im, ling, f, t, tl)
        if credito: T.texto(im, credito, 40, H - 90 if ling != "caseiro" else 130, 0.75, (0.85, 0.85, 0.85), 1)
        return im
    plano(t0, fn, fita=ling in ('caseiro', 'tc', 'cctv'))


def maquina(t0, linhas, cor=(215, 215, 215), corte=True):
    def fn(tl, f, t, d):
        im = np.zeros((H, W, 3), np.float32); y0 = H // 2 - 45 * (len(linhas) - 1)
        acum = 0.0
        for k, s in enumerate(linhas):
            p = (tl - acum) / max(0.6, len(s) * 0.045); acum += len(s) * 0.045 + 0.35
            if p > 0: im = im + P3.maquina(s, p, y0 + 90 * k)
        return im
    plano(t0, fn, corte)


def preto(t0, corte=True): plano(t0, lambda tl, f, t, d: np.zeros((H, W, 3), np.float32), corte)


SUSTOS = []      # tempos absolutos de flash (o som usa)


def susto(t0, t_flash, nome, c=(0.5, 0.5), z=1.0, hora="03:12:06", ang=0.0, dur=0.42, anda=(0, 0), nivel=0.42):
    """escuro longo empurrando → flash ~dur s → escuro com pós-imagem (o artefato da prévia aprovada)"""
    SUSTOS.append(t_flash)
    plano(t0, lambda tl, f, t, d: P3.susto(nome, c, z, tl, t_flash - t0, f, t, hora, ang, nivel, dur, anda), True, True)


def titulo(t0, palavras, cores):
    cart = P3.cartela(palavras, [150] * len(palavras), cores)
    plano(t0, lambda tl, f, t, d: cart * min(1, tl / 0.08), True)


def abertura():
    for s, d, fn in INI_P3: plano(s, (lambda fn_: lambda tl, f, t, dd: fn_(tl, f, t))(fn), True)


def montar():
    abertura()
    B = "b1_gancho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    preto(DUR_P3)
    clipe(T0[B] - 0.4, "F4_nps_dinosaur_uintah.mp4", 20, ling="filme")
    foto(A("Um rancho isolado"), "S17_rancho_uintah.png", z=(1.0, 1.15))
    foto(A("À noite, a única luz"), "S10_Janela_acesa_no_deserto.jpg", "noite", (1.0, 1.15))
    foto(A("O dono, Terry Sherman"), "S21_pasto_vazio.png", z=(1.0, 1.12))
    clipe(A("Só que tem alguma coisa errada"), "F1_nps_lobos_yellowstone.mp4", 30, 0.6, "vhs", z=(1.18, 1.24))
    foto(A("Ele é grande demais"), "X_lobo_gigante_curral.png", "tc", (1.0, 1.12), (0.45, 0.5))
    foto(A("E ele não foge"), "X_lobo_junto_cerca.png", "tc", (1.0, 1.25), (0.55, 0.45))
    susto(A("Terry pega o rifle"), A("O lobo não cai", ant=0.0), "X_lobo_disforme_flash.png", (0.58, 0.5), 1.0, "23:41:10", dur=0.5)
    susto(A("Ele atira de novo"), A("E de novo", ant=0.0), "X_lobo_disforme_flash.png", (0.6, 0.45), 1.3, "23:41:14", 90, 0.4, (60, 0))
    foto(A("Nada. O bicho"), "S26_lobo_vai_embora.png", "tc", (1.0, 1.1), (0.6, 0.5), (0.68, 0.5))
    foto(A("Meis e depois, numa noite de verão"), "S18_luz_sobre_pasto.png", "caseiro", (1.0, 1.2), data="AUG 02 1995")
    preto(A("Terry escuta três ganidos"))
    clipe(A("Esse rancho ia ficar"), "T03_ksl_2020_rancho.mp4", 8, 0.8, "vhs", "Trecho: KSL News Utah (2020)")
    foto(A("receber cientistas, câmeras ligadas"), "S22_vigilancia_1997.png", "cctv", (1.0, 1.12))
    clipe(A("E ia ganhar um nome"), "F3_nps_ceu_noturno_glen_canyon.mp4", 10, 1.0, "noite")
    titulo(A("Skinwalker", ant=0.05), ["SKINWALKER."], [(200, 20, 20)])
    foto(A("Hoje eu vou te contar"), "X_coiote_ereto.png", "noite", (1.0, 1.2), (0.6, 0.45), escuro=0.6)
    foto(A("Pra entender o peso"), "canyon_chelly_3.jpg", "filme", (1.0, 1.15), (0.4, 0.5), (0.6, 0.5))
    foto(A("Entre o Arizona"), "monument_valley_0.jpg", "filme", (1.0, 1.12))
    foto(A("Casas a quilômetros"), "S06_Hogan_navajo_ao_crepusculo.jpg", "filme", (1.0, 1.12))
    maquina(A("Na língua deles"), ["YEE NAALDLOOSHII", '"COM ISSO, ELE ANDA DE QUATRO."'])
    maquina(A("Skinwalker, o que anda"), ["SKINWALKER", '"O QUE ANDA NA PELE"'])
    foto(A("E a primeira coisa que"), "monument_valley_3.jpg", "filme", (1.1, 1.25))
    foto(A("Tem família que não fala"), "S10_Janela_acesa_no_deserto.jpg", "noite", (1.1, 1.3), escuro=0.8)
    maquina(A("Em 2016, a pesquisadora"), ["ADRIENNE KEENE  ·  2016"])
    maquina(A("isso não é pra você saber", ant=0.1), ["ISSO NÃO É PRA VOCÊ SABER."], (235, 60, 60))
    foto(A("Então eu vou ser direto"), "monument_valley_3.jpg", "filme", (1.0, 1.1))
    clipe(A("Isso não deixa a história"), "F3_nps_ceu_noturno_glen_canyon.mp4", 40, 1.0, "noite")
    foto(A("E o pouco que se sabe"), "S09_Gancho_vazio_na_cabana.jpg", "noite", (1.0, 1.2))
    maquina(A("E o preço dessa escolha"), ["O PREÇO É ALGUÉM DA PRÓPRIA FAMÍLIA."], (235, 60, 60))

    B = "b2_preco"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 1.0, "S06_Hogan_navajo_ao_crepusculo.jpg", "filme", (1.1, 1.25), escuro=0.8)
    maquina(A("Porque o caminho oposto"), ["O CAMINHO OPOSTO."])
    foto(A("O skinwalker, na tradição"), "X_coiote_ereto.png", "noite", (1.0, 1.15), (0.6, 0.5))
    foto(A("Segundo vários relatos, pra entrar"), "S09_Gancho_vazio_na_cabana.jpg", "noite", (1.0, 1.15))
    maquina(A("Matar alguém próximo"), ["DA PRÓPRIA FAMÍLIA."], (235, 60, 60))
    maquina(A("Muitas vezes, dizem"), ["UM IRMÃO."], (235, 60, 60))
    preto(A("Para um segundo"))
    foto(A("O monstro dessa lenda"), "X_cozinha_passagem.png", "noite", (1.0, 1.15), (0.55, 0.55))
    foto(A("Ele senta na mesma mesa"), "X_cozinha_passagem.png", "noite", (1.25, 1.45), (0.48, 0.6), escuro=0.85)
    susto(A("Chorou junto"), A("com o sangue do próprio", ant=0.1), "X_criatura_recua.png", (0.5, 0.5), 1.1, "02:58:31", 0, 0.45, (-50, 0))
    foto(A("Depois disso, contam"), "coiote_2.jpg", "filme", (1.0, 1.15))
    foto(A("Ele escolhe a forma"), "coruja_1.jpg", "filme", (1.0, 1.15))
    foto(A("Há versões que dizem"), "S08_Coiote_raposa_e_coruja.jpg", "noite", (1.0, 1.15))
    maquina(A("nome inglês vem daí"), ["ELE VESTE A PELE."], (235, 60, 60))
    foto(A("E isso mexe com a vida real"), "coiote_3.jpg", "filme", (1.0, 1.12))
    foto(A("Porque ninguém quer estar"), "X_lobo_junto_cerca.png", "noite", (1.2, 1.4), (0.5, 0.4), escuro=0.7)
    foto(A("E se ele pode ser qualquer"), "S10_Janela_acesa_no_deserto.jpg", "noite", (1.0, 1.25))
    maquina(A("Segundo os relatos, você sabe"), ["VOCÊ SABE PORQUE ELE BATE."])

    B = "b3_sinais"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.8, "S10_Janela_acesa_no_deserto.jpg", "noite", (1.0, 1.3))
    foto(A("Você está deitado"), "S27_ultima_batida.png", "noite", (1.0, 1.1), escuro=0.35)
    foto(A("Não na porta"), "S27_ultima_batida.png", "noite", (1.15, 1.3), (0.4, 0.4), escuro=0.45, corte=True)
    foto(A("Depois, um arranhado"), "X_criatura_telhado.png", "tc", (1.0, 1.15), escuro=0.45)
    foto(A("Ninguém se levanta"), "X_cao_sob_mesa.png", "noite", (1.0, 1.2), (0.4, 0.62))
    plano(A("E aí vem a parte"), lambda tl, f, t, d: P3.p_janela(min(tl, 2.85), f, t))
    maquina(A("É a voz da sua mãe"), ["É A VOZ DA SUA MÃE."])
    maquina(A("Só que a sua mãe"), ["ELA ESTÁ DORMINDO NO QUARTO AO LADO."], (235, 60, 60))
    plano(A("A voz chama de novo"), lambda tl, f, t, d: P3.p_janela(2.0 + tl * 0.35 if tl < 2.6 else 2.91 + (tl - 2.6), f, t), True)
    SUSTOS.append(A("A voz chama de novo") + 2.6)
    foto(A("Essas são as imagens mais repetidas"), "S27_ultima_batida.png", "noite", (1.0, 1.12), escuro=0.6)
    foto(A("E os olhos"), "S13_Dois_olhos_vermelhos.jpg", "noite", (1.0, 1.3))
    foto(A("E tem a estrada"), "X_estrada_mesas.png", "filme", (1.0, 1.1))
    foto(A("Muitas histórias que você encontra"), "deserto_estrada_2.jpg", "noite", (1.0, 1.15), escuro=0.7)
    susto(A("E pelo retrovisor"), A("E virando a cabeça", ant=0.0), "X_criatura_caminhonete.png", (0.45, 0.5), 1.05, "01:47:02", 0, 0.5, (40, 0))
    foto(A("Só que aqui vale prestar"), "X_estrada_mesas.png", "filme", (1.15, 1.25), escuro=0.6)
    foto(A("Segundo folcloristas"), "monument_valley_3.jpg", "filme", (1.1, 1.25))
    foto(A("As histórias contadas pelos próprios"), "S06_Hogan_navajo_ao_crepusculo.jpg", "filme", (1.0, 1.15))
    foto(A("E isso muda tudo"), "S10_Janela_acesa_no_deserto.jpg", "noite", (1.2, 1.35))
    maquina(A("É outra coisa"), ["É OUTRA COISA."])
    foto(A("Pensa nisso pelo lado"), "canyon_chelly_3.jpg", "filme", (1.0, 1.12))
    clipe(A("Pra quem é de fora"), "T02_skinwalker_ranch_2013_trailer.mp4", 20, 1.0, "vhs", "Trecho: Skinwalker Ranch (2013), trailer · TrailersPlaygroundHD")
    foto(A("Pra quem é de dentro"), "S06_Hogan_navajo_ao_crepusculo.jpg", "noite", (1.1, 1.3))
    foto(A("Quando você diz em voz alta"), "X_cozinha_passagem.png", "noite", (1.0, 1.2), (0.6, 0.5))
    foto(A("Imagina viver assim"), "X_coiote_ereto.png", "noite", (1.2, 1.5), (0.6, 0.35), escuro=0.5)
    maquina(A("A Adrienne Keene resumiu"), ['"NÃO É SÓ UMA HISTÓRIA DE TERROR."', "— ADRIENNE KEENE"])
    maquina(A("E foi justamente por isso"), ["2016"])
    foto(A("A reação de escritores"), "monument_valley_0.jpg", "filme", (1.1, 1.3))
    maquina(A("Quando uma palavra dessas"), ["ELA VIRA PERSONAGEM. VIRA MEME."])
    foto(A("E se você quer ver até onde"), "S21_pasto_vazio.png", "filme", (1.0, 1.15))
    foto(A("Fica na terra de outro povo"), "S17_rancho_uintah.png", "filme", (1.15, 1.3), escuro=0.8)

    B = "b4_rancho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    clipe(T0[B] - 0.8, "F4_nps_dinosaur_uintah.mp4", 78, 0.6, "filme")
    foto(A("E daí vem uma lenda local"), "ballard_utah_0.jpg", "filme", (1.0, 1.12))
    foto(A("Em 1994, a família Sherman"), "S17_rancho_uintah.png", "caseiro", (1.0, 1.12), data="MAY 07 1994")
    maquina(A("Em junho de 1996"), ["DESERET NEWS  ·  JUNHO DE 1996"])
    foto(A("Luzes no céu"), "S18_luz_sobre_pasto.png", "caseiro", (1.0, 1.25))
    foto(A("E, flutuando no ar"), "S20_abertura_no_ar.png", "caseiro", (1.0, 1.2), (0.62, 0.35))
    foto(A("Uma noite, Terry estava"), "S19_vozes_acima.png", "noite", (1.0, 1.15))
    foto(A("Ele olhou pra cima"), "S19_vozes_acima.png", "noite", (1.2, 1.45), (0.48, 0.25), escuro=0.7, corte=True)
    clipe(A("Em outra noite, uma luz"), "F3_nps_ceu_noturno_glen_canyon.mp4", 70, 1.0, "noite")
    maquina(A("Como se tivesse respondido"), ["COMO SE TIVESSE RESPONDIDO."])
    foto(A("E tinha algado, a família"), "gado_1.jpg", "filme", (1.0, 1.15))
    foto(A("Três foram encontradas"), "gado_2.jpg", "filme", (1.05, 1.3), escuro=0.7)
    maquina(A("Nenhuma gota de sangue"), ["NENHUMA GOTA DE SANGUE.", "NENHUMA PEGADA."])
    preto(A("E aí vieram os cachorros"))
    foto(A("Segundo o relato que ficou"), "S21_pasto_vazio.png", "filme", (1.2, 1.4), (0.5, 0.7), escuro=0.6)
    maquina(A("Nunca mais foram encontrados"), ["NUNCA MAIS FORAM ENCONTRADOS."])
    foto(A("Pouco depois, os Sherman"), "S17_rancho_uintah.png", "filme", (1.0, 1.05), escuro=0.75, data="OCT 30 1996")
    foto(A("Na época, um cético"), "X_mesa_monitor_azul.png", "noite", (1.0, 1.12))
    foto(A("Mas o homem que comprou"), "S22_vigilancia_1997.png", "cctv", (1.0, 1.1))
    maquina(A("Ele queria câmeras"), ["ELE QUERIA CÂMERAS."])

    B = "b5_fecho"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.8, "S22_vigilancia_1997.png", "cctv", (1.0, 1.2))
    maquina(A("Março de 1997"), ["MARÇO DE 1997  ·  03:12"])
    foto(A("O bioquímico Colm Kelleher"), "S25_busca_sem_prova.png", "noite", (1.0, 1.15))
    plano(A("Lá em cima, nos galhos"), lambda tl, f, t, d: P3.p_termica(min(tl, 2.2), f, t), fita=True)
    susto(A("Ele atirou"), A("A coisa sumiu", ant=0.0), "S23_criatura_arvore.png", (0.45, 0.4), 1.0, "03:12:44", 0, 0.45, (0, -40))
    foto(A("Numa reportagem de 2006"), "S24_outro_no_tronco.png", "tc", (1.0, 1.15), escuro=0.55)
    foto(A("A equipe vasculhou"), "S25_busca_sem_prova.png", "noite", (1.1, 1.25))
    foto(A("O gado continuou morrendo"), "gado_2.jpg", "filme", (1.1, 1.3), escuro=0.6, data="NOV 11 1997")
    foto(A("Repara no padrão"), "X_lobo_gigante_curral.png", "noite", (1.1, 1.3), (0.3, 0.6))
    maquina(A("Como se as balas"), ["COMO SE AS BALAS NUNCA TIVESSEM", "SIDO O PROBLEMA DELA."], (235, 60, 60))
    foto(A("O instituto encerrou"), "X_mesa_monitor_azul.png", "noite", (1.0, 1.15))
    clipe(A("Em 2005, Kelleher"), "T01_hunt_for_the_skinwalker_trailer.mp4", 15, 1.0, "vhs", "Trecho: Hunt for the Skinwalker (2018), trailer · Jeremy Corbell")
    maquina(A("E pouco depois, um programa"), ["22 MILHÕES DE DÓLARES."])
    foto(A("Uma reportagem da Scientific"), "S22_vigilancia_1997.png", "filme", (1.15, 1.3))
    clipe(A("Em 2020, o empresário"), "T04_history_secret_skinwalker_ranch.mp4", 30, 1.0, "vhs", "Trecho: The Secret of Skinwalker Ranch · HISTORY")
    clipe(A("Os céticos têm"), "T03_ksl_2020_rancho.mp4", 40, 0.8, "vhs", "Trecho: KSL News Utah (2020)")
    foto(A("Décadas de vigilância"), "S21_pasto_vazio.png", "filme", (1.0, 1.2), escuro=0.8)
    foto(A("Volta comigo pro primeiro"), "S26_lobo_vai_embora.png", "noite", (1.0, 1.15), escuro=0.7)
    foto(A("Talvez fosse um lobo"), "X_lobo_gigante_curral.png", "noite", (1.0, 1.1), escuro=0.6)
    foto(A("Mas repara no que veio"), "S22_vigilancia_1997.png", "filme", (1.0, 1.1))
    foto(A("E seiscentos quilômetros ao sul"), "canyon_chelly_3.jpg", "filme", (1.15, 1.3), (0.6, 0.5), (0.45, 0.5))
    maquina(A("De um lado, gente"), ["DE UM LADO: GENTE GASTANDO MILHÕES PRA CHAMAR.", "DO OUTRO: GENTE TENTANDO NÃO CHAMAR."])
    foto(A("Eu sei de que lado"), "S06_Hogan_navajo_ao_crepusculo.jpg", "filme", (1.1, 1.25))
    foto(A("Então, se numa noite"), "S27_ultima_batida.png", "noite", (1.0, 1.15), escuro=0.5)
    foto(A("se o cachorro se esconder"), "X_cao_sob_mesa.png", "noite", (1.1, 1.3), (0.4, 0.62))
    susto(A("e se lá de fora"), A("Não responde", ant=0.0), "X_rosto_criatura_janela.png", (0.62, 0.42), 1.2, "03:12:59", 0, 0.55, (0, 0))
    maquina(A("Não abre"), ["NÃO ABRE."], (235, 60, 60))
    foto(A("Tem nome que é melhor"), "S10_Janela_acesa_no_deserto.jpg", "noite", (1.0, 1.2), escuro=0.7)
    preto(A("Até o próximo vídeo"), corte=False)
    titulo(FIM_VOZ + 1.5, ["NÃO DIGA", "O NOME."], [(235, 235, 235), (200, 20, 20)])
    preto(FIM_VOZ + 6.5, corte=False)
    PLANOS.sort(key=lambda p: p[0])


FUSAO = 0.6


def quadro(t, f):
    ps = PLANOS; i = max([k for k, p in enumerate(ps) if p[0] <= t] or [0])
    d = (ps[i + 1][0] if i + 1 < len(ps) else TOTAL) - ps[i][0]
    im = ps[i][1](t - ps[i][0], f, t, d)
    if i > 0 and not ps[i][2] and t < ps[i][0] + FUSAO and ps[i][0] >= DUR_P3:
        dp = ps[i][0] - ps[i - 1][0]; k = T.suave((t - ps[i][0]) / FUSAO)
        im = ps[i - 1][1](t - ps[i - 1][0], f, t, dp) * (1 - k) + im * k
    return np.clip(im, 0, 1)


# ---------------------------------------------------------------- som
def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def som():
    x0 = P3.som(DUR_P3, INI_P3)                       # a abertura já mixada
    n = int(TOTAL * SR); voz = np.zeros(n, np.float32)
    for b in BLOCOS:
        v = ler(NAR / f"{b}.wav"); i = int(T0[b] * SR); voz[i:i + len(v)] += v[: n - i]
    voz = voz / (np.abs(voz).max() or 1) * 0.85
    env = np.sqrt(np.convolve(voz ** 2, np.ones(SR // 5) / (SR // 5), "same")); env = np.clip(env / (env.max() or 1) * 4, 0, 1)
    resto = TOTAL - DUR_P3
    leito = [(0, T.vento(resto, 0.6), 0.5), (0, T.drone(resto, 38, 0.7, 0.1), 0.7)]
    cama = T.misturar(resto, leito) * 0.22
    mascara = np.zeros(int(resto * SR), np.float32)                 # chiado só nos planos de gravação
    ini = [p[0] for p in PLANOS]
    for k, t0 in enumerate(ini):
        if t0 in FITA and t0 >= DUR_P3:
            t1 = ini[k + 1] if k + 1 < len(ini) else TOTAL
            mascara[int((t0 - DUR_P3) * SR):int((t1 - DUR_P3) * SR)] = 1
    r = SR // 4; mascara = np.convolve(mascara, np.ones(r) / r, "same")
    ch = T.chiado_fita(resto, 0.6)[:len(mascara)]
    cama[:len(ch)] += ch * mascara[:len(ch)] * 0.6 * 0.22
    F = []
    for s in SUSTOS:
        F += [(s - 1.9 - DUR_P3, T.carga_flash(0.75, 0.8), 0.9), (s - DUR_P3, T.clique_camera(1.2), 1.0), (s + 0.02 - DUR_P3, T.stinger(0.6), 1.0),
              (s + 0.25 - DUR_P3, T.passos_rapidos(7, 0.085, 0.8), 0.8)]
    ev = lambda b, fr, k=0.0: a(b, fr, ant=0.0) + k - DUR_P3
    F += [(ev("b1_gancho", "Terry escuta três ganidos", 1.6), T.uivo(1.4, 900, 0.2)[:SR // 2] * np.linspace(1, 0, SR // 2), 0.5), (ev("b1_gancho", "Terry escuta três ganidos", 2.3), T.uivo(1.4, 950, 0.2)[:SR // 2] * np.linspace(1, 0, SR // 2), 0.45),
          (ev("b1_gancho", "Terry escuta três ganidos", 3.0), T.uivo(1.4, 1000, 0.2)[:SR // 2] * np.linspace(1, 0, SR // 2), 0.4), (ev("b1_gancho", "Skinwalker"), T.stinger(0.9), 0.9),
          (ev("b3_sinais", "Três batidas"), T.batida_madeira(3, 0.55, 0.9), 1.0), (ev("b3_sinais", "Não na porta"), T.stinger(0.5), 0.6),
          (ev("b3_sinais", "Depois, um arranhado"), T.batida_madeira(2, 1.4, 0.5), 0.6), (ev("b3_sinais", "É a voz da sua mãe"), T.subida(2.5, 0.7), 0.6),
          (ev("b3_sinais", "Ninguém se levanta"), T.respiracao(6, 2.8, 0.8), 0.6), (ev("b4_rancho", "Uma noite, Terry estava"), T.subida(4, 0.5), 0.5),
          (ev("b5_fecho", "Lá em cima, nos galhos"), T.uivo(2.5, 480, 0.75), 0.6), (ev("b5_fecho", "Então, se numa noite"), T.batida_madeira(3, 0.55, 0.7), 0.8),
          (ev("b5_fecho", "Não abre"), T.batida_madeira(1, 0.6, 1.2), 1.0)]
    efeitos = np.zeros(int(resto * SR), np.float32)
    for t0, s, g in F:
        i = int(t0 * SR); s = s[: max(0, len(efeitos) - i)]; efeitos[i:i + len(s)] += s * g
    efeitos = efeitos / (np.abs(efeitos).max() or 1) * 0.55
    resto_mix = cama + efeitos
    i0 = int(DUR_P3 * SR); fundo = np.zeros(n, np.float32); fundo[:len(x0)] += x0[:n] * 0.9
    fundo[i0:i0 + len(resto_mix)] += resto_mix[: n - i0] * (1 - 0.45 * env[i0:i0 + len(resto_mix)])
    out = voz + fundo
    a_ = int((FIM_VOZ + 5) * SR); out[a_:] *= np.linspace(1, 0, n - a_)
    arq = SK / "Skinwalker_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = SK / f"_sk_parte{k}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 600 == 0: print(k, f, i1, flush=True)
    p.stdin.close(); p.wait(); print("fim", k, flush=True)


if __name__ == "__main__":
    montar(); print(f"total {TOTAL:.1f}s, {len(PLANOS)} planos, sustos {len(SUSTOS)}", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 270)) for tt in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(SK / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    if "--so-som" in sys.argv: print(som()); sys.exit()
    if "--render" in sys.argv:
        i = sys.argv.index("--render"); render(int(sys.argv[i + 1]), int(sys.argv[i + 2])); sys.exit()
