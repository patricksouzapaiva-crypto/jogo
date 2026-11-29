"""Smile Dog — rascunho 2 (28/11). Usuário sobre o rascunho 1: "bem fraco e desinteressante, partes que era pra mostrar
algo sinistro não mostra, a tela o tempo todo é entediante".
O que muda (a partir de como Local 58, Mandela Catalogue e Gemini Home Entertainment funcionam):
- O MUNDANO QUE ESTRAGA: filmes institucionais e domésticos em domínio público (Prelinger: uma propaganda de TV de 1961,
  salas, sofá, quarto, desenhos de criança) — e o cachorro APARECE dentro deles: na tela da TV, no canto da sala, na
  porta, atrás do Vigia. Cada vez mais perto.
- MOSTRAR O QUE A NARRAÇÃO DESCREVE: "dentes muito humanos" → os dentes; "uma mão" → a mão; o sonho → o cachorro mais
  perto a cada corte, e o sorriso alargando.
- CARTÕES DE INSTRUÇÃO (Local 58): "NÃO OLHE PARA O CANTO ESQUERDO DA SUA TELA", com o tom de alerta.
- Trocas a cada 4–8 s; o computador vira só a "cola" entre os arquivos.
- Respiros sem narração para a imagem assustar sozinha (15 anos em 5 planos com a data da fita passando).
Reaproveita a narração, a abertura aprovada e o motor de som/trilha de montar.py.
Uso: python3 montar2.py [--quadros t1,t2,...] [--so-som]"""
import math, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import montar as M
import exemplo_gancho as E

SD, PD, W, H, FPS, SR = M.SD, M.PD, M.W, M.H, M.FPS, M.SR
IMG, REC, AVATAR = M.IMG, M.REC, M.AVATAR
suave, zoom, vhs, pil2cv, crt = M.suave, M.zoom, M.vhs, M.pil2cv, M.crt
achar, por, rosto_escondido = M.achar, M.por, M.rosto_escondido
rng = np.random.default_rng(1950)
V = IMG / "variacoes"; S = IMG / "sequencia"


# ============================== FILMES (Prelinger, domínio público) ==============================
_clips = {}


def clip(arq, ini, dur):
    """quadros de um trecho, já em W×H 4:3 (os MPEG2 da Prelinger são anamórficos)"""
    k = (arq, ini, dur)
    if k not in _clips:
        d = SD / f"clip_{Path(arq).stem}_{ini}_{dur}"
        if not d.exists():
            d.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", str(PD / arq), "-vf",
                            f"fps={FPS},scale={W}:{H}", str(d / "q%04d.png")], check=True)
        _clips[k] = sorted(d.glob("q*.png"))
    return _clips[k]


def q(arq, ini, dur, trel, lento=1.0):
    fs = clip(arq, ini, dur); i = min(len(fs) - 1, max(0, int(trel * FPS * lento)))
    return cv2.imread(str(fs[i])).astype(np.float32) / 255


PX = Path("/tmp/claude-0/sd/pexels")


def pv(vid, ini, dur, trel, lento=1.0, cx=0.5, cy=0.5):
    """vídeo do Pexels (licença Pexels: uso livre, sem crédito obrigatório), recortado em 4:3"""
    k = ("px", vid, ini, dur, cx, cy)
    if k not in _clips:
        d = SD / f"px_{vid}_{ini}_{dur}_{cx}_{cy}"
        if not d.exists():
            d.mkdir(parents=True)
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", str(PX / f"{vid}.mp4"), "-vf",
                            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}",
                            str(d / "q%04d.png")], check=True)
        _clips[k] = sorted(d.glob("q*.png"))
    fs = _clips[k]; i = min(len(fs) - 1, max(0, int(trel * FPS * lento)))
    return cv2.imread(str(fs[i])).astype(np.float32) / 255


IA = Path("/tmp/claude-0/sd/ia")


def cena(nome, prog, z0=1.0, z1=1.12, cx=0.5, cy=0.5, corte=0.5):
    """cena editada (o cachorro já dentro da foto, com luz e sombra de verdade): recorte 4:3 + câmera lenta + tremor de mão"""
    k = ("ia", nome, corte)
    if k not in _img:
        im = cv2.imread(str(IA / f"ia_{nome}.jpg")).astype(np.float32) / 255
        h, w = im.shape[:2]; cw = int(h * 4 / 3); x0 = int((w - cw) * corte)
        _img[k] = cv2.resize(im[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA)
    im = _img[k]; p = suave(prog)
    z = z0 + (z1 - z0) * p
    dx = math.sin(prog * 7.1) * 1.6 + math.sin(prog * 2.3) * 2.4; dy = math.cos(prog * 5.3) * 1.2
    M_ = np.float32([[z, 0, W / 2 - z * cx * W + dx], [0, z, H / 2 - z * cy * H + dy]])
    return cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def noturno(im, exp=0.6, sat=0.35):
    """vídeo de hoje passado para uma fita velha: menos cor, mais frio, mais escuro"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    im = im * sat + g * (1 - sat)
    return np.clip(im * np.array([1.12, 1.0, 0.85], np.float32) * exp, 0, 1)


def velho(im, exp=0.8, sat=0.5):
    """filme velho passado para fita: escurece, tira cor, esfria um pouco"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    im = im * sat + g * (1 - sat)
    return np.clip(im * np.array([1.08, 1.0, 0.9], np.float32) * exp, 0, 1)


def osd(data, hora=None, play=True):
    o = [("▶ PLAY", (60, 50))] if play else []
    o.append((data, (60, H - 110)))
    if hora: o.append((hora, (60, H - 72)))
    return o


# ============================== IMAGENS DO CACHORRO ==============================
_img = {}


def foto(p):
    if p not in _img: _img[p] = cv2.resize(cv2.imread(str(p)).astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
    return _img[p]


def foto_grande(p):
    k = ("g", p)
    if k not in _img: _img[k] = cv2.imread(str(p)).astype(np.float32) / 255
    return _img[k]


def detalhe(p, a, b, prog):
    """Ken Burns dentro da imagem original: caixa a=(x,y,w) → b=(x,y,w), proporção 4:3"""
    im = foto_grande(p); s = suave(prog)
    x = a[0] + (b[0] - a[0]) * s; y = a[1] + (b[1] - a[1]) * s; w = a[2] + (b[2] - a[2]) * s; h = w * 3 / 4
    M_ = np.float32([[W / w, 0, -x * W / w], [0, H / h, -y * H / h]])
    return cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def sorriso_largo(im, cx, cy, rx, ry, k):
    """estica a boca para os lados (o sorriso alargando) dentro de uma elipse, sem costura"""
    if k <= 0: return im
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    w = np.clip(1 - d, 0, 1) ** 1.5
    mapx = cx + (xx - cx) / (1 + k * w); mapy = yy - (k * 0.25 * w * ((xx - cx) / rx) ** 2 * ry * 0.4)   # cantos sobem
    return cv2.remap(im, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# coordenadas (em W×H) do sorriso em cada imagem
BOCA = {"02_close": (650, 285, 95, 42), "parte_02": (683, 410, 150, 70), "parte_04": (655, 365, 210, 120),
        "01_plano_medio": (640, 465, 190, 105)}


def tv(im, caixa, src, brilho=1.0):
    """põe 'src' na tela da TV (caixa x0,y0,x1,y1) com cantos arredondados, linhas e o brilho vazando na sala"""
    x0, y0, x1, y1 = caixa; w, h = x1 - x0, y1 - y0
    s = cv2.resize(src, (w, h)) * brilho
    s[::2] *= 0.82; s = cv2.GaussianBlur(s, (0, 0), 0.8)
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (12, 12), (w - 12, h - 12), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]
    out = im.copy(); out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m) + s * m
    luz = np.zeros((H, W), np.float32); cv2.rectangle(luz, (x0, y0), (x1, y1), float(s.mean()), -1)
    luz = cv2.GaussianBlur(luz, (0, 0), 60)[..., None]
    return np.clip(out + luz * 0.45 * np.array([1.1, 1.0, 0.95], np.float32), 0, 1)


def estatica(f):
    n = rng.random((H // 3, W // 3)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
    return np.repeat(n[..., None], 3, 2) * 0.7


def lampejos(tt, a, src_list, quando):
    """estática com o cachorro aparecendo por 6 quadros em 'quando' (nunca mais de 2 por segundo)"""
    f = int(tt * FPS); im = estatica(f)
    for k, qd in enumerate(quando):
        if a + qd <= tt < a + qd + 6 / FPS:
            im = src_list[k % len(src_list)] * 0.9 + im * 0.2
    return vhs(im, f, 1.5)


# ============================== INTEGRAÇÃO (28/11: "as aparições nunca devem parecer montagem") ==============================
def integrar(fundo, p, cx, base, altura, escuro=None, opac=1.0, borrar=None, frio=None, sombra=True, rel=1.0, luz_lado=0.0):
    """põe o recorte DENTRO da cena: a cor e o contraste copiados do fundo em volta, a mesma resolução/maciez do vídeo,
    luz que cai de cima e de um lado, a borda 'molhada' pela luz do fundo (light wrap) e a sombra de contato no chão.
    luz_lado: -1 = luz vem da esquerda, +1 = da direita."""
    cor, al = M.rgba(p, altura); h, w = al.shape[:2]
    x0, y0 = int(cx - w / 2), int(base - h)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb or opac <= 0.001: return fundo
    c = cor[ya - y0:yb - y0, xa - x0:xb - x0].copy(); a = al[ya - y0:yb - y0, xa - x0:xb - x0, 0].copy()
    hh, ww = a.shape
    # 1) a mesma maciez do vídeo (o recorte é nítido demais): desce de resolução e volta
    fs = max(0.25, min(1.0, 0.55 * 720 / max(H, 1) * 1.0))
    c = cv2.resize(cv2.resize(c, (max(2, int(ww * fs)), max(2, int(hh * fs))), interpolation=cv2.INTER_AREA), (ww, hh), interpolation=cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.3)
    # 2) cor e contraste do fundo em volta (transferência no Lab, só onde há bicho)
    mx, my = int(ww * 0.6), int(hh * 0.4)
    reg = fundo[max(0, ya - my):min(H, yb + my), max(0, xa - mx):min(W, xb + mx)]
    lab_b = cv2.cvtColor(np.clip(reg, 0, 1).astype(np.float32), cv2.COLOR_BGR2Lab)
    lab_c = cv2.cvtColor(np.clip(c, 0, 1).astype(np.float32), cv2.COLOR_BGR2Lab)
    m = a > 0.5
    if m.sum() > 20:
        for k, (forca_m, forca_s) in enumerate([(1.0, 1.0), (0.85, 0.6), (0.85, 0.6)]):
            mc, sc = lab_c[..., k][m].mean(), lab_c[..., k][m].std() + 1e-3
            mb, sb = lab_b[..., k].mean(), lab_b[..., k].std() + 1e-3
            if k == 0:   # o bicho fica um pouco acima do fundo (senão some), com o contraste do fundo
                alvo_m = mb * 1.15 * rel + 4; alvo_s = max(sb * 1.1, sc * 0.45)
            else:
                alvo_m = mc + (mb - mc) * forca_m; alvo_s = sc + (sb - sc) * forca_s
            lab_c[..., k] = (lab_c[..., k] - mc) / sc * alvo_s + alvo_m
        lab_c[..., 0] = np.clip(lab_c[..., 0], 0, 100)
        c = np.clip(cv2.cvtColor(lab_c, cv2.COLOR_Lab2BGR), 0, 1)
    # 3) luz: de cima para baixo cai (o chão escurece as patas) e de um lado para o outro
    vy = np.linspace(1.08, 0.72, hh, dtype=np.float32)[:, None]
    vx = (1 + 0.22 * luz_lado * np.linspace(-1, 1, ww, dtype=np.float32))[None, :]
    c = c * (vy * vx)[..., None]
    # 4) light wrap: a luz do fundo invade a borda
    borda = np.clip(cv2.GaussianBlur(a, (0, 0), 3) - cv2.erode(a, np.ones((7, 7), np.uint8)), 0, 1)[..., None]
    fb = cv2.GaussianBlur(fundo[ya:yb, xa:xb], (0, 0), 6)
    c = c * (1 - borda * 0.6) + fb * borda * 0.6
    out = fundo.copy()
    # 5) sombra de contato e oclusão no chão
    if sombra:
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(cx), int(base - hh * 0.02)), (int(ww * 0.42), max(3, int(hh * 0.05))), 0, 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), max(2, hh * 0.03))
        amb = np.zeros((H, W), np.float32)
        cv2.ellipse(amb, (int(cx), int(base)), (int(ww * 0.7), max(4, int(hh * 0.12))), 0, 0, 360, 1.0, -1)
        amb = cv2.GaussianBlur(amb, (0, 0), max(4, hh * 0.08))
        out = out * (1 - (sh * 0.55 + amb * 0.25) * opac)[..., None]
    a = (a * opac)[..., None]
    out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - a) + c * a
    # 6) o mesmo grão por cima (o recorte não pode ser mais limpo que o vídeo)
    g = rng.normal(0, 0.018, (yb - ya, xb - xa, 1)).astype(np.float32)
    out[ya:yb, xa:xb] += g * a
    return np.clip(out, 0, 1)


por = integrar


# ============================== CARTÕES E TELAS ==============================
def cartao(linhas, fundo=(0, 0, 0), cor=(230, 230, 230), vermelha=None, prog=1.0, tam=40):
    img = Image.new("RGB", (W, H), fundo); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(M.MONO_B, tam); total = sum(len(l) for l in linhas); mostrar = int(total * min(1, prog))
    y = H / 2 - len(linhas) * tam * 0.75
    for l in linhas:
        txt = l[:max(0, mostrar)]; mostrar -= len(l)
        w = d.textlength(l, font=f); c = (215, 40, 35) if vermelha and l in vermelha else cor
        d.text(((W - w) / 2, y), txt, font=f, fill=c); y += tam * 1.5
    return pil2cv(img)


def barras(t):
    cores = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img); bw = W / 7
    for i, c in enumerate(cores): d.rectangle([i * bw, 0, (i + 1) * bw, H * 0.72], fill=c)
    d.rectangle([0, H * 0.72, W, H], fill=(16, 16, 40))
    return pil2cv(img)


def emergencia(t, a, linhas_t):
    """o aviso de emergência: barras → tela azul com as linhas da regra (a última em vermelho)"""
    if t < a + 1.6: return barras(t)
    linhas = ["AVISO DE EMERGÊNCIA", ""] + [l for l, tl in linhas_t if t >= tl]
    return cartao(linhas, (12, 18, 110), (235, 235, 235), vermelha={"OU ELE VEM."}, tam=36)


def bbs(linhas, cursor_t=None):
    img = Image.new("RGB", (W, H), (0, 0, 8)); d = ImageDraw.Draw(img); f = ImageFont.truetype(M.MONO, 22)
    for i, (txt, cor) in enumerate(linhas): d.text((50, 50 + i * 30), txt, font=f, fill=cor)
    return pil2cv(img)


CIANO, AMARELO, BRANCO, VERDE, VERM = (80, 220, 230), (240, 220, 80), (210, 210, 210), (90, 230, 110), (230, 60, 60)


def bbs_entrada(t, a):
    L = [("╔══════════════════════════════════════╗", CIANO), ("║   C H I - N E T   B B S   ·   1992   ║", CIANO),
         ("╚══════════════════════════════════════╝", CIANO), ("", BRANCO), ("SYSOP ....... MARY E.", AMARELO),
         ("LINHAS ...... 2 (14.400 bps)", BRANCO), ("USUARIOS .... 1.212", BRANCO), ("", BRANCO),
         ("CONECTANDO...", VERDE)]
    n = int((t - a) * 4); return bbs(L[:max(1, n)])


def bbs_mensagens(t, a):
    vis = min(400, int(max(0, t - a - 2.5) ** 1.6 * 9))
    L = [("MENSAGENS NOVAS — AREA 3: GERAL", CIANO), ("", BRANCO), ("  #  DE            ASSUNTO          LIDAS", AMARELO),
         ("112  carl_w        venda de modem      14", BRANCO), ("113  dee           alguem joga doom?    31", BRANCO),
         ("114  ???           smile.jpg  [LINK]   " + f"{vis:>3}", VERM if t > a + 2.5 else BRANCO),
         ("", BRANCO), ("> ler 114_", VERDE if t > a + 6 else (0, 0, 8))]
    return bbs(L[:min(len(L), 3 + int((t - a) * 2))])


def esboco(prog):
    """o cachorro desenhado a lápis de cera num papel de criança (as bordas da foto aparecendo em traço)"""
    if "esb" not in _img:
        base = por(np.ones((H, W, 3), np.float32), REC / "02_husky_corpo_inteiro.png", W / 2, H - 10, 690, escuro=1.0, frio=False)
        g = cv2.cvtColor((base * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
        e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.6), 25, 70).astype(np.float32) / 255
        e = cv2.dilate(e, np.ones((2, 2), np.uint8))
        _img["esb"] = e
    e = _img["esb"]; yy = np.linspace(0, 1, H)[:, None]
    mask = (yy < prog * 1.15).astype(np.float32)
    papel = np.ones((H, W, 3), np.float32) * np.array([0.82, 0.86, 0.88], np.float32)
    papel *= (0.92 + 0.08 * cv2.resize(rng.random((54, 72)).astype(np.float32), (W, H)))[..., None]
    traco = (e * mask)[..., None]
    return papel * (1 - traco * 0.85) + traco * 0.85 * np.array([0.12, 0.1, 0.55], np.float32)


ESPEC = None


def analisador(t, a, dur):
    """o espectrograma do som 6 rolando na tela: o sorriso aparece na estática"""
    global ESPEC
    if ESPEC is None:
        x = M.ler(M.SPT / "sorriso_no_espectrograma.wav")
        from scipy.signal import stft
        _, _, Z = stft(x, SR, nperseg=1024); m = np.log1p(np.abs(Z) * 40); m = m[:int(m.shape[0] * 0.7)][::-1]
        m = (m - m.min()) / (m.max() - m.min()); ESPEC = cv2.resize(m.astype(np.float32), (760, 360))
    img = Image.new("RGB", (W, H)); d = M.janela(img, 60, 80, 900, 600, "ANALISADOR DE ÁUDIO — ataque.htm", "", branco=(0, 0, 0))
    im = pil2cv(img); p = min(1, max(0, (t - a) / dur)); k = int(760 * p)
    if k > 0:
        cor = cv2.applyColorMap((ESPEC[:, :k] * 255).astype(np.uint8), cv2.COLORMAP_INFERNO).astype(np.float32) / 255
        im[170:530, 100:100 + k] = cor
    return im


# ---- a sala escura (28/11, usuário: "não gostei desse cenário do porão com esses blocos atrás") ----
# agora é um quarto de casa de verdade (Who's Boss?, 1950, domínio público): papel de parede, a porta, o canto escuro
def sala(t, z0=1.0, z1=1.12, luz=0.5):
    im = noturno(pv(19217895, 0.0, 10.0, 3.0), 0.9)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    flash = np.exp(-(((xx - W * 0.55) / 460) ** 2 + ((yy - H * 0.55) / 360) ** 2))[..., None]
    return im * (0.22 + luz * 1.1 * flash)


M.sala = sala


# ============================== O PLANO ==============================
P = M.Plano(); M.P = P; P.secoes = {}


def montar_plano():
    t = M.ABERTURA
    sec = {s: M.esticar(s) for s in ["vigia", "mary", "regra", "versoes", "ataque", "noite4", "smile", "fecho"]}

    def voz(s, inicio, respiros=()):
        """põe a narração; 'respiros' = [(frase, segundos)] abre um silêncio de narração antes da frase"""
        y, ws = sec[s]; cortes = []; P.secoes[s] = inicio
        for fr, ex in respiros:
            cortes.append((achar(ws, fr) - 0.08, ex))
        cortes.sort(); pos = 0.0; desl = 0.0; novas = []
        for c, ex in cortes + [(len(y) / SR, 0.0)]:
            pedaco = y[int(pos * SR):int(c * SR)]; P.voz.append((inicio + pos + desl, pedaco))
            novas += [(p, a + desl, b + desl) for p, a, b in ws if pos <= a < c]
            desl += ex; pos = c
        fim = inicio + len(y) / SR + desl
        return [(p, a + inicio, b + inicio) for p, a, b in novas], fim

    def plano(a, fn): P.plano(a, fn)

    def cartao_instr(a, linhas, vermelha=None, dur=5.0):
        plano(a, lambda tt, f, a=a: vhs(cartao(linhas, prog=(tt - a) * 1.4, vermelha=vermelha, tam=34), f, 0.5))
        P.sfx.append((a + 0.2, "bip", 0.5, 0.0)); return a + dur

    def noite(a, n, pasta_dur=3.0):
        plano(a, lambda tt, f: crt(pil2cv(M.pasta_a(n)[0]), f))
        a += pasta_dur; plano(a, lambda tt, f, a=a: lampejos(tt, a, [foto(M.SEQ[n - 1])], [0.5]))
        P.sfx.append((a, "estatica", 0.5, 0.0)); a += 1.2
        plano(a, lambda tt, f, a=a: crt(pil2cv(M.cartao_noite(n, tt - a - 0.3)), f)); a += 3.4
        return a

    # ---------- O VIGIA ----------
    t0 = t + 0.6; plano(t, lambda tt, f, t0=t0: M.vigia(tt, "c_serio_frontal", 0, t0, f))
    ws, fim = voz("vigia", t0 + 1.2); t = fim + 1.0; P.fita.append((t0, t))

    # ---------- MARY_E.LOG ----------
    ws, fim = voz("mary", t + 1.2, respiros=[("e do lado esquerdo", 0.8), ("uma semana depois", 2.5),
                                           ("a mary disse nao", 0.6), ("em 2007", 10.0), ("o terence achou", 2.0)])
    A = lambda fr, **k: achar(ws, fr, **k)
    a_antes, a_noite_, a_viram, a_criat = A("antes da internet"), A("uma noite alguem"), A("o que elas viram"), A("uma criatura parecida")
    a_foc, a_esq, a_sem, a_sonho = A("o focinho aberto"), A("e do lado esquerdo"), A("uma semana depois"), A("no sonho")
    a_frente, a_falava, a_espalhar, a_nao = A("a cena da foto") - 1.0, A("ele falava com ela"), A("espalhar a palavra"), A("a mary disse nao")
    a_voltou, a_quinze, a_2007 = A("e ele voltou"), A("por 15 anos"), A("um escritor que") - 1.2
    a_tranc, a_meses, a_mes = A("no dia a mary"), A("mes depois"), A("naquele mesmo")
    a_morreu, a_ter, a_chiou = A("tinha morrido", fim=True), A("o terence achou") - 1.0, A("chiou")
    plano(t, lambda tt, f, a=t: vhs(noturno(pv(16657010, 0.0, 6.0, tt - a, 0.6), 0.85), f, 1.0, osd("MAR 13 1992", "11:47 PM")))
    P.fita.append((t, a_antes))
    plano(a_antes - 0.3, lambda tt, f, a=a_antes: crt(bbs_entrada(tt, a), f)); 
    plano(a_noite_ - 0.3, lambda tt, f, a=a_noite_: crt(bbs_mensagens(tt, a), f))
    dentes = [foto(V / "01_plano_medio.png"), foto(S / "parte_04.png"), foto(V / "02_close.png")]
    plano(a_viram - 0.2, lambda tt, f, a=a_viram: lampejos(tt, a, [zoom(d_, 1.8, 0.62, 0.62) for d_ in dentes], [2.2, 4.4, 6.3]))
    P.sfx.append((a_viram, "estatica_curta", 0.3, 0.0))   # 29/11: era 7,5 s de chiado por cima da voz
    # a criatura descrita, parte por parte, na foto (mostrar o que a voz diz)
    plano(a_criat - 0.3, lambda tt, f, a=a_criat: vhs(detalhe(V / "02_close.png", (500, 0, 948), (720, 90, 560), (tt - a) / 9) *
                                                    (0.25 + 0.75 * suave((tt - a) / 3)), f, 0.8))
    plano(a_foc - 0.3, lambda tt, f, a=a_foc: vhs(detalhe(V / "01_plano_medio.png", (640, 480, 560), (820, 540, 440), (tt - a) / 10), f, 0.8))
    plano(a_esq - 0.3, lambda tt, f, a=a_esq: vhs(detalhe(V / "02_close.png", (0, 240, 640), (40, 300, 420), (tt - a) / 9), f, 0.8))
    plano(a_sem - 0.4, lambda tt, f, a=a_sem: vhs(M.envelope(tt, a), f, 0.8))
    def sonho(arq, caixa0, caixa1, a0):
        def fn(tt, f):
            im = detalhe(V / arq, caixa0, caixa1, (tt - a0) / 10)
            return vhs(im * (0.55 + 0.45 * suave((tt - a0) / 2.5)), f, 1.0)
        return fn
    a_fr = A("a cena da foto") - 1.0
    plano(a_sonho - 0.3, sonho("03_plano_aberto.png", (0, 0, 1448), (200, 60, 1240), a_sonho))       # longe, a mão perto da câmera
    plano(a_fr - 0.2, sonho("02_close.png", (0, 0, 1448), (150, 40, 1250), a_fr))                    # mais perto
    plano(a_falava - 0.4, lambda tt, f: vhs(sorriso_largo(detalhe(V / "02_close.png", (760, 60, 470), (800, 110, 390), (tt - a_falava) / 7),
                                                          W * 0.5, H * 0.63, 170, 70, 0.45 * suave((tt - a_falava) / 6)), f, 1.1))
    P.sfx.append((a_falava - 0.4, "sussurro_invertido", 0.6, 0.0))
    plano(a_espalhar - 0.2, lambda tt, f, a=a_espalhar: vhs(cartao(["ESPALHE A PALAVRA."], vermelha={"ESPALHE A PALAVRA."}, prog=(tt - a) * 2.5), f, 0.4))
    plano(a_nao - 0.3, lambda tt, f, a=a_nao: vhs(rosto_escondido(noturno(pv(8486623, 2.0, 12.0, tt - a), 0.45), 90, 90, 130, 0.12),
                                                  f, 1.0, osd("MAR 14 1992", "3:12 AM")))
    # 15 anos: ele volta, cada vez mais perto (respiro de 10 s depois de "por quinze anos")
    anos = a_voltou - 0.3; passo = (a_2007 - anos) / 5
    def ano1(tt, f, a=anos):      # o sofá: ele sentado no canto
        im = noturno(cena("quarto", (tt - a) / 6, 1.0, 1.18, 0.3, 0.6, corte=0.0), 0.85, 0.5)
        return vhs(im, f, 1.0, osd("JUN 02 1994", "3:12 AM"))
    def ano2(tt, f, a=anos + passo):   # a TV
        im = noturno(cena("tv", (tt - a) / 6, 1.0, 1.15, 0.62, 0.4, corte=1.0), 0.85, 0.5)
        return vhs(im, f, 1.0, osd("OCT 19 1998", "3:12 AM"))
    def ano3(tt, f, a=anos + 2 * passo):   # 2001: no escuro, a foto (o chão, o flash)
        im = detalhe(V / "03_plano_aberto.png", (300, 80, 1100), (560, 140, 800), (tt - a) / 6) * 0.8
        return vhs(im, f, 1.1, osd("FEB 07 2001", "3:12 AM"))
    def ano4(tt, f, a=anos + 3 * passo):  # a mão chega perto dela
        im = noturno(pv(8486623, 6.0, 8.0, tt - a), 0.42)
        return vhs(im, f, 1.2, osd("AUG 23 2004", "3:12 AM"))
    def ano5(tt, f, a=anos + 4 * passo):  # 2007: o rosto inteiro
        im = detalhe(S / "parte_02.png", (520, 180, 900), (690, 260, 560), (tt - a) / 8)
        return vhs(sorriso_largo(im, 520, 400, 200, 80, 0.2 * suave((tt - a) / 6)), f, 1.3, osd("NOV 09 2007", "3:12 AM"))
    for i, fn in enumerate([ano1, ano2, ano3, ano4, ano5]):
        plano(anos + passo * i, fn); P.sfx.append((anos + passo * i - 0.3, "estalo_fita", 0.4, 0.0))
    P.fita.append((a_sonho - 0.3, a_2007 + 20))
    P.trilha.append(("mary15", a_voltou - 0.5, a_morreu + 2.6))
    def cena_2007(tt, f, a=a_2007):
        im = noturno(pv(13633622, 0.0, 7.2, tt - a, 0.55), 0.8); im = rosto_escondido(im, 80, 200, 150, 0.16)
        return vhs(im, f, 1.0, osd("NOV 09 2007", "8:15 PM"))
    plano(a_2007, cena_2007)
    def porta(tt, f, a=a_tranc):   # ela se trancou: a porta, e por baixo dela, um par de olhos
        im = noturno(cena("corredor", (tt - a) / 13, 1.0, 1.35, 0.47, 0.5, corte=0.5), 0.85, 0.5)
        return vhs(im, f, 1.0, osd("NOV 09 2007", "8:41 PM"))
    plano(a_tranc - 0.3, porta)
    CORPO = ("Eu podia mostrar pra qualquer um. Um estranho. Um colega de trabalho. Ate pro Terence.\n"
             "E ai talvez eu dormisse. Mas e se ele mentisse?\n\n"
             "Eu nao suporto a ideia de estragar a vida de outra pessoa. E ate hoje eu nao suporto.\n\nM.")
    plano(a_meses - 0.3, lambda tt, f, a=a_meses: crt(pil2cv(M.email_janela("mary.e", "o disquete", CORPO, (tt - a - 1) * 18)), f))
    a_ment, a_outra = A("mas e se ele mentisse"), A("e tinha outra coisa")
    plano(a_ment - 0.3, lambda tt, f, a=a_ment: vhs(sorriso_largo(detalhe(S / "parte_02.png", (600, 220, 760), (680, 280, 600), (tt - a) / 8) * 0.55,
                                                                   W * 0.5, H * 0.62, 190, 80, 0.25 * suave((tt - a) / 6)), f, 1.0))
    plano(a_outra - 0.3, lambda tt, f, a=a_outra: vhs(noturno(pv(8487739, 25.0, 12.0, tt - a), 0.6), f, 1.0, osd("MAR 2008", "3:12 AM")))
    plano(a_mes - 0.3, lambda tt, f, a=a_mes: crt(pil2cv(E.txt_img(W, H, ["De: terence", "", "a mary morreu."[:max(0, int((tt - a - 3) * 9))]],
                                                                   M.MONO, 26, (190, 192, 190), x=120, y=280)), f))
    P.fades.append((a_morreu - 0.4, 3.0))
    plano(a_ter, lambda tt, f, a=a_ter: vhs(M.disquete_queimando(tt, a), f, 0.9))
    P.sfx.append((a_chiou - 0.4, "chiado_que_vira_ganido", 0.75, 0.0)); P.fita.append((a_ter, fim + 1))
    t = noite(fim + 1.4, 2)
    P.sfx.append((t - 3.0, "ofego_lento", 0.6, -0.8))
    t = cartao_instr(t, ["NÃO OLHE PARA O", "CANTO ESQUERDO", "DA SUA TELA."])

    # ---------- REGRA.TXT ----------
    ws, fim = voz("regra", t + 1.0, respiros=[("repara no que", 1.5)])
    A = lambda fr, **k: achar(ws, fr, **k)
    plano(t, lambda tt, f, a=t: vhs(rosto_escondido(M.vigia(tt, "c_preocupado", 1, a, f), 40, 330, 150, 0.12), f, 0.2))
    P.fita.append((t, t + 8))
    a_reg, a_viu, a_pal, a_se = A("a regra e simples"), A("voce viu"), A("palavra", depois=A("voce viu")), A("se nao espalhar")
    a_noite, a_rep, a_nin, a_log, a_ent = A("toda noite", fim=True), A("repara no que"), A("ninguem precisa"), A("e a mesma logica"), A("a mary entendeu")
    plano(a_reg - 0.6, lambda tt, f, a=a_reg - 0.6: vhs(emergencia(tt, a, [("VOCÊ VIU.", a_viu), ("ESPALHE A PALAVRA.", a_pal), ("OU ELE VEM.", a_se)]), f, 0.6))
    P.sfx.append((a_reg - 0.6, "tom_alerta", 0.35, 0.0))
    P.sfx.append((a_noite + 0.3, "caixinha_desafinada", 0.7, 0.0)); P.mudos.append((a_noite + 2.1, 0.9))
    def propaganda(tt, f, a=a_rep):   # a propaganda alegre de 1961... e a TV liga sozinha nele
        im = noturno(pv(20063221, 0.0, 11.0, tt - a), 0.85, 0.6)
        if tt - a > 4.0:
            k = suave((tt - a - 4.0) / 2.0)
            im = im * (1 - k) + noturno(cena("crt", (tt - a - 4) / 8, 1.0, 1.06), 0.9, 0.6) * k
        return vhs(im, f, 0.8)
    plano(a_rep - 0.4, propaganda); P.sfx.append((a_rep + 4.6, "estatica", 0.4, 0.0))
    def controle(tt, f, a=a_nin):
        im = noturno(pv(8888818, 0.0, 11.0, tt - a), 0.6)
        return vhs(im, f, 0.9)
    plano(a_nin - 0.3, controle)
    FW = [("tia_cris", "FW: FW: FW: REPASSE PRA 10 PESSOAS"), ("joao.p", "FW: FW: nao quebre a corrente!!!"),
          ("sandra.m", "FW: FW: FW: FW: leia ate o fim"), ("desconhecido", "FW: se voce nao repassar..."),
          ("marcos", "FW: FW: isso aconteceu de verdade"), ("elzahir82", "smile")]
    plano(a_log - 0.3, lambda tt, f, a=a_log: crt(pil2cv(M.email_janela(None, None, "", lista=FW[:min(6, 1 + int((tt - a) * 1.4))])), f))
    plano(a_ent - 0.3, lambda tt, f, a=a_ent: vhs(noturno(pv(4458918, 0.0, 9.9, tt - a), 0.8), f, 1.0, osd("MAR 1992", None)))
    t = noite(fim + 1.5, 3)
    t = cartao_instr(t, ["SE ELE APARECER", "NA SUA TELA,", "NÃO SORRIA DE VOLTA."], vermelha={"NÃO SORRIA DE VOLTA."})

    # ---------- VERSOES\ ----------
    ws, fim = voz("versoes", t + 1.0)
    A = lambda fr, **k: achar(ws, fr, **k)
    plano(t, lambda tt, f, a=t: M.vigia(tt, "c_falando_olhar_lado", 2, a, f)); P.fita.append((t, t + 6))
    a_porq, a_alg, a_outras, a_todasf = A("porque o"), A("algumas mostram"), A("outras um cachorro"), A("todas falsas")
    a_texto, a_gente, a_cada, a_voce = A("o texto que conta"), A("foi a gente"), A("cada pessoa que desenhou"), A("voce nao consegue")
    plano(a_porq - 0.3, lambda tt, f, a=a_porq: crt(M.pasta_versoes(tt, a), f))
    plano(a_alg - 0.2, lambda tt, f, a=a_alg: vhs(sorriso_largo(zoom(foto(S / "parte_02.png"), 1.0 + 0.15 * suave((tt - a) / 5), 0.7, 0.55),
                                                                  683, 410, 150, 70, 0.0), f, 0.9))
    plano(a_outras - 0.2, lambda tt, f, a=a_outras: vhs(sorriso_largo(zoom(foto(S / "parte_04.png"), 1.0 + 0.2 * suave((tt - a) / 6), 0.68, 0.5),
                                                                        655, 365, 210, 120, 0.3 * suave((tt - a) / 5)), f, 1.2))
    plano(a_todasf - 0.2, lambda tt, f, a=a_todasf: crt(M.pasta_versoes(tt, a - 20), f))
    TXT = ('"...dog-like creature, usually described as appearing similar to a Siberian husky..."\n\n'
           "uma criatura.\nparecida com um husky.\n\nautor: desconhecido\n2008")
    plano(a_texto - 0.3, lambda tt, f, a=a_texto: crt(pil2cv(M.bloco_notas("ORIGEM.TXT", TXT, (tt - a) * 24)), f))
    def desenho(tt, f, a=a_gente):   # um desenho de criança (o filme) → e o cachorro sendo desenhado
        return vhs(esboco((tt - a) / 8), f, 0.8)
    plano(a_gente - 0.3, desenho)
    plano(a_cada - 0.2, lambda tt, f, a=a_cada: crt(M.pasta_versoes(tt, a - 30, zoom_out=suave((tt - a) / 9)), f))
    P.trilha.append(("coracao", a_voce, None)); t = fim + 1.2

    # ---------- ATAQUE.HTM ----------
    ws, fim = voz("ataque", t + 0.8, respiros=[("e diz logo embaixo", 1.0), ("e e exatamente", 3.0)])
    A = lambda fr, **k: achar(ws, fr, **k)
    a_pag, a_diz, a_assim = A("a pagina diz"), A("e diz logo embaixo"), A("e e exatamente")
    plano(t, lambda tt, f: crt(M.navegador(tt, None), f))
    def forum(tt, f, a=a_pag):   # o fórum inundado: a mesma foto, linha após linha
        img = Image.new("RGB", (W, H), (230, 230, 230)); d = ImageDraw.Draw(img); fn_ = ImageFont.truetype(M.SANS, 14)
        tb = M.thumb(S / "parte_04.png", 120, 90); desl = int((tt - a) * 60)
        for k in range(40):
            y = 20 + k * 110 - desl
            if -100 < y < H:
                d.text((30, y), f"Re: Re: Re: post #{4012 + k}   anonimo", font=fn_, fill=(0, 0, 120))
                for j in range(6): img.paste(tb, (30 + j * 150, y + 18))
        return crt(pil2cv(img), f)
    plano(a_pag - 0.3, forum)
    plano(a_diz - 0.3, lambda tt, f: crt(M.navegador(tt, a_diz), f))
    P.trilha[-1] = ("coracao", P.trilha[-1][1], a_diz)
    a_esp = a_diz + 4.2
    plano(a_esp, lambda tt, f, a=a_esp: crt(analisador(tt, a, 3.0), f)); P.sfx.append((a_esp, "sorriso_no_espectrograma", 0.7, 0.0))
    P.sfx.append((a_diz, "estatica_curta", 0.2, 0.0))
    plano(a_assim - 0.4, lambda tt, f, a=a_assim: M.vigia(tt, "c_desconfiado_lado", 2, a, f)); P.fita.append((a_assim - 0.4, fim + 1))
    t = noite(fim + 1.4, 4)
    t = cartao_instr(t, ["VOCÊ JÁ ABRIU."], vermelha={"VOCÊ JÁ ABRIU."}, dur=4.0)

    # ---------- NOITE 4 ----------
    ws, fim = voz("noite4", t + 1.0, respiros=[("eu pensei na mary", 2.5)])
    A = lambda fr, **k: achar(ws, fr, **k)
    a_toda, a_pens, a_forte, a_esc4 = A("e toda vez"), A("eu pensei na mary"), A("eu nao sei se"), A("o escritor que")
    a_ass, a_anexo, a_term = A("o assunto era"), A("e um anexo"), A("ele termina")
    plano(t, lambda tt, f, a=t: M.vigia(tt, "c_sussurrando", 3, a, f)); P.fita.append((t, a_esc4))
    def canto(tt, f, a=a_toda):   # o canto do quarto escuro: ele espiando de trás da parede
        return vhs(noturno(cena("canto", (tt - a) / 14, 1.0, 1.45, 0.24, 0.45, corte=0.5), 1.45, 0.6), f, 1.3)
    plano(a_toda - 0.4, canto); P.sfx.append((a_toda + 2.0, "o_canto_do_quarto", 0.5, -0.85))
    plano(a_pens - 0.3, lambda tt, f, a=a_pens: vhs(rosto_escondido(noturno(pv(39949398, 0.0, 15.0, tt - a), 0.8), 620, 120, 140, 0.13),
                                                    f, 1.0, osd("NOV 09 2007", "3:12 AM")))
    def atras(tt, f, a=a_forte):  # o Vigia... e atrás dele, à esquerda, os olhos
        im = M.vigia(tt, "c_preocupado", 3, a, f)
        return vhs(rosto_escondido(im, 150, 260, 260, 0.08 + 0.17 * suave((tt - a - 2) / 6)), f, 0.2)
    plano(a_forte - 0.3, atras); P.trilha.append(("cordas", a_forte - 0.5, a_ass))
    CX = [("tia_cris", "FW: FW: FW: REPASSE PRA 10 PESSOAS"), ("revista.lendas", "sua entrevista"), ("elzahir82", "smile")]
    CORPO2 = ("hello\n\nachei seu email numa lista seu perfil diz que voce se interessa por smiledog. eu vi nao e tao ruim "
              "quanto todo mundo diz eu mandei pra voce aqui\n\nso espalhando a palavra.\n(:")
    plano(a_esc4 - 0.4, lambda tt, f, a=a_esc4: crt(pil2cv(M.email_janela(None, None, "", lista=CX, sel=2 if tt > a + 3 else None)), f))
    plano(a_ass - 0.4, lambda tt, f, a=a_ass: crt(pil2cv(M.email_janela("elzahir82", "smile", CORPO2, (tt - a) * 13, anexo=tt > a_anexo, lista=CX, sel=2)), f))
    FIMTXT = ("SMILE.TXT — o texto do escritor (o final)\n\n...uma pergunta ficou na minha cabeca.\n\n"
              "Eu poderia espalhar a palavra?\n\nSim.\nSim, eu poderia.")
    plano(a_term - 0.3, lambda tt, f, a=a_term: crt(pil2cv(M.bloco_notas("SMILE.TXT", FIMTXT, (tt - a) * 16, destaque="poderia")), f))
    t = fim + 1.6

    # ---------- SMILE.JPG ----------
    plano(t, lambda tt, f, a=t: crt(pil2cv(M.pasta_a(4, selecionado=tt > a + 3.4, cursor=(70 + 280 * suave((tt - a - 0.4) / 2.8), 200 + 166 * suave((tt - a - 0.4) / 2.8)))[0]), f))
    ws, fim = voz("smile", t + 4.0)
    P.sfx.append((t + 3.35, "clique_duplo", 0.6, 0.0))
    t_ab = fim + 0.8; CARGA = 7.0
    plano(t_ab, lambda tt, f, a=t_ab: crt(M.visualizador(tt, a + 0.8, CARGA), f))
    P.trilha.append(("shepard", t_ab, t_ab + 0.8 + CARGA)); P.sfx.append((t_ab + 0.8 + CARGA * 0.55, "dentes", 0.5, -0.7))
    t_cheia = t_ab + 0.8 + CARGA
    def cheia(tt, f, a=t_cheia):  # a foto inteira... e o sorriso abre
        im = detalhe(V / "02_close.png", (0, 0, 1448), (700, 60, 600), (tt - a) / 5)
        k = 0.5 * suave((tt - a - 1.5) / 3)
        return crt(sorriso_largo(im, W * 0.5 + (650 - W * 0.5) * (1 - suave((tt - a) / 5)), H * 0.55, 190, 80, k), f)
    plano(t_cheia, cheia)
    P.mudos.append((t_cheia + 4.6, 0.6, "tudo"))
    t = t_cheia + 5.2
    plano(t, lambda tt, f: np.zeros((H, W, 3), np.float32)); t += 1.4
    plano(t, lambda tt, f: crt(pil2cv(M.pasta_a(4)[0]), f)); P.sfx.append((t + 1.6, "ejetar", 0.8, 0.0)); t += 4.0

    # ---------- FECHO ----------
    ws, fim = voz("fecho", t + 1.4)
    a_boa = achar(ws, "eu sou o vigia")
    def fecho(tt, f, a=t):
        pose = "s_sorriso_sombrio" if tt >= a_boa - 0.2 else "s_encarando"
        im = M.vigia(tt, pose, 0, a, f)
        # atrás dele, no escuro à esquerda, os olhos e o sorriso surgem devagar (nada colado: só onde há escuro)
        return vhs(rosto_escondido(im, 175, 250, 300, 0.05 + 0.25 * suave((tt - a - 4) / 8)), f, 0.3)
    plano(t, fecho); P.fita.append((t, fim + 1))
    P.trilha.append(("fecho", t + 0.5, fim + 2.5))
    t_fim = fim + 2.0
    plano(t_fim, lambda tt, f, a=t_fim: (rosto_escondido(np.zeros((H, W, 3), np.float32), 130, 360, 220, 0.5)
                                         if a + 0.9 < tt < a + 0.9 + 1 / FPS else np.zeros((H, W, 3), np.float32)))
    P.sfx.append((t_fim + 1.0, "chiado_cortado", 0.5, 0.0))
    return t_fim + 2.6


# ---- sons novos para os planos novos ----
_sfx_antigo = M.sfx_audio


def sfx_audio(nome):
    n_ = lambda d: int(d * SR)
    if nome == "bip":
        t = np.arange(n_(0.5)) / SR; return (np.sin(2 * np.pi * 1000 * t) * 0.12 * M.SP.env(n_(0.5), 0.01, 0.05)).astype(np.float32)
    if nome == "tom_alerta":   # o tom de alerta de emergência (853 + 960 Hz)
        t = np.arange(n_(2.2)) / SR; return ((np.sin(2 * np.pi * 853 * t) + np.sin(2 * np.pi * 960 * t)) * 0.09 * M.SP.env(n_(2.2), 0.02, 0.1)).astype(np.float32)
    if nome in ("estatica", "estatica_longa", "estatica_curta"):
        d = {"estatica": 1.2, "estatica_longa": 7.5, "estatica_curta": 2.0}[nome]
        x = M.SP.bp(rng.normal(0, 1, n_(d)).astype(np.float32), 400, 9000) * 0.5
        return x * M.SP.env(len(x), 0.02, 0.3)
    if nome == "estalo_fita":
        x = np.zeros(n_(0.4), np.float32); x[:900] = rng.normal(0, 1, 900) * np.exp(-np.arange(900) / 150)
        return M.SP.bp(x, 200, 6000)
    return _sfx_antigo(nome)


M.sfx_audio = sfx_audio


if __name__ == "__main__":
    DUR = montar_plano()
    print(f"duração {DUR:.1f}s ({int(DUR // 60)}:{int(DUR % 60):02d}), {len(P.planos)} planos", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((M.quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 360)) for tt in ts]
        for im, tt in zip(ims, ts): cv2.putText(im, f"{tt:.0f}", (8, 24), 0, 0.7, (0, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(SD / "folha2.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    if "--planos" in sys.argv:
        print(" ".join(f"{a:.1f}" for a, _ in P.planos)); sys.exit()
    wav = M.som(DUR); print("som ok", flush=True)
    if "--so-som" in sys.argv: sys.exit()
    nq = int(DUR * FPS); partes = 4; passo = nq // partes + 1
    args = [(k * passo, min(nq, (k + 1) * passo), SD / f"_parte{k}.mp4") for k in range(partes)]
    with Pool(partes) as pool:
        feitos = pool.map(M.render_trecho, args)
    (SD / "_partes.txt").write_text("".join(f"file '{a}'\n" for a in feitos))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(SD / "_partes.txt"), "-i", str(wav),
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(SD / "SmileDog_rascunho3.mp4")], check=True)
    print("FIM", SD / "SmileDog_rascunho3.mp4")
