"""Vigia 23 — A Hora de Dormir (Huggy Wuggy, Poppy Playtime) — montagem (02/01), a partir do motor do Vigia 22.
Duas linguagens:
  - ALTO-FALANTE (a CUIDADORA): o lugar onde a voz está tocando, um pouco mais frio, com a faixa do alto-falante no
    canto (PLAYCARE · ALTO-FALANTE, a hora) e a onda da voz. Antes de cada hora: o relógio da parede e o sino.
  - VIGIA (documentário): fotos H01–H36 com câmera lenta, as fichas datilografadas da fábrica, o quadro de giz, o
    comercial em VHS, os carimbos (CONFIDENCIAL, ADOTADA, FORA DO JOGO) e o quadro de cortiça de 2022.
  Movimento feito aqui (sem GPU): a fumaça vermelha descendo do duto, os olhos do gato, a luz azul da boneca.
Regra: nada gráfico com crianças; o horror está nas camas vazias, nas fichas e no que a voz não diz.
Uso: python3 montar.py [--quadros t1,t2,...] [--planos] [--so-som] [--render K N] [--baixa]"""
import json, os, re, subprocess, sys, unicodedata, difflib
from pathlib import Path
import numpy as np, cv2
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import terror as T  # noqa

RAIZ = AQUI.parents[2]
V = Path("/tmp/claude-0/vigia23"); IMG = RAIZ / "previas" / "vigia23" / "imagens"; NF = V / "narr_f"
NAR = Path(os.environ.get("V23_NARR", RAIZ / "previas" / "vigia23" / "narracao"))
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
FON = AQUI.parents[1] / "painel" / "fontes"
ANTON, ELITE, MAO, STENCIL = (str(FON / f) for f in ("Anton-400-latin.ttf", "SpecialElite-Regular.ttf", "ReenieBeanie.ttf", "StardosStencil-Bold.ttf"))
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
C = {}
ESC = 2200 / 1672                                     # imagens do Drive (1672×941) → carregar() (2200 de largura)

# ---------------------------------------------------------------- voz
FALANTE = ("[0:a]highpass=f=280,lowpass=f=3800,acompressor=threshold=-22dB:ratio=3,aecho=0.8:0.55:70|140:0.25|0.12,volume=1.4[v];"
           "[1:a]highpass=f=400,lowpass=f=5000[n];[v][n]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-19:TP=-2,aresample=48000[a]")


def filtrar():
    """CUIDADORA: só filtro de alto-falante + chiado baixo (o tom NUNCA muda). VIGIA: só volume."""
    NF.mkdir(parents=True, exist_ok=True)
    for src in sorted(NAR.glob("*_*_[0-9].wav")):
        dst = NF / src.name
        if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime: continue
        if src.name.startswith("CUIDADORA"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.008:sample_rate=24000",
                            "-filter_complex", FALANTE, "-map", "[a]", "-ac", "1", str(dst)], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "loudnorm=I=-18:TP=-2,aresample=48000", "-ac", "1", str(dst)], check=True)


filtrar()


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def achar(ws, frase, n=1):
    """índice da palavra em que a frase começa (casamento aproximado; a transcrição do Whisper erra nomes)"""
    alvo = [norm(x) for x in frase.split()]; L = len(alvo); notas = []
    for i in range(len(ws)):
        jan = [norm(w[0]) for w in ws[i:i + L]]
        r = difflib.SequenceMatcher(None, alvo, jan).ratio() + 0.15 * (jan[:1] == alvo[:1]); notas.append((r, i))
    bons = sorted([x for x in notas if x[0] >= 0.7], key=lambda x: x[1])
    picos = [x for x in bons if not any(abs(x[1] - y[1]) < L and y[0] > x[0] for y in bons)]
    if n > 1 and len(picos) >= n: return picos[n - 1][1], 1.0
    r, i = max(notas); return i, r


# ---------------------------------------------------------------- linha do tempo
#  (peça, pausa ANTES dela, [(frase onde a peça é cortada, pausa extra ali)])   "@" = trecho avulso (arquivo, s0, s1)
PECAS = [("CUIDADORA_06h_1", 9.0, []),
         ("VIGIA_06h_1", 1.6, [("Embaixo da maior fábrica", 4.2)]),
         ("CUIDADORA_08h_1", 5.2, []), ("VIGIA_08h_1", 1.5, []), ("CUIDADORA_08h_2", 1.4, []),
         ("CUIDADORA_12h_1", 5.2, []), ("VIGIA_12h_1", 1.5, [("Não fecha os olhos", 1.5), ("Tenta imaginar", 1.6)]),
         ("CUIDADORA_12h_2", 1.4, []),
         ("CUIDADORA_18h_1", 5.2, [("Parabéns", 5.0)]), ("VIGIA_18h_1", 1.8, []), ("CUIDADORA_18h_2", 1.4, []),
         ("CUIDADORA_21h_1", 5.2, []), ("VIGIA_21h_1", 1.5, []), ("CUIDADORA_21h_2", 1.4, []),
         ("VIGIA_alegria_1", 6.0, []), ("CUIDADORA_alegria_1", 1.5, []),
         ("VIGIA_alegria_2", 1.4, [("E quem fez tudo isso", 0.0)]),
         ("@CUIDADORA_alegria_1", 0.9, (9.3, 11.19)),                 # "Está tudo bem. Fiquem nas su—" (a gravação para)
         ("VIGIA_alegria_2#1", 3.4, None),
         ("VIGIA_fora_1", 4.5, []),
         ("VIGIA_fim_1", 5.5, []), ("CUIDADORA_fim_1", 1.8, [("Conta de novo", 3.0), ("não abraça", 1.4)])]

SEGS = []            # (arquivo, s0, s1, t0 no vídeo, peça)
WSA = {}             # peça → [(palavra, t0, t1)] em segundos do vídeo
AFALA = []           # intervalos em que a CUIDADORA fala (para a onda e o chiado)


def dur(arq): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


t = 0.0; _pend = {}
for nome, pausa, cortes in PECAS:
    t += pausa
    if nome.startswith("@"):
        arq = NF / f"{nome[1:]}.wav"; s0, s1 = cortes
        SEGS.append((arq, s0, s1, t, nome)); AFALA.append((t, t + s1 - s0)); t += s1 - s0; continue
    if "#" in nome:                                    # continuação de uma peça cortada antes
        arq, s0, s1, ws, base = _pend.pop(nome)
        SEGS.append((arq, s0, s1, t, base)); WSA[base] += [(w, a0 - s0 + t, a1 - s0 + t) for w, a0, a1 in ws if s0 - 0.05 <= a0 < s1]
        t += s1 - s0; continue
    arq = NF / f"{nome}.wav"; ws = json.load(open(NAR / f"{nome}.json")); D = dur(arq)
    pontos = [0.0]; extras = []
    for frase, ex in cortes:
        i, r = achar(ws, frase)
        if r < 0.6: raise KeyError(f"{nome}: corte {frase!r} ({r:.2f})")
        pontos.append((ws[i - 1][2] + ws[i][1]) / 2 if i else ws[i][1]); extras.append(ex)
    pontos.append(D); WSA[nome] = []
    for k in range(len(pontos) - 1):
        s0, s1 = pontos[k], pontos[k + 1]
        if k and nome == "VIGIA_alegria_2":            # a 2ª metade entra depois do trecho avulso
            _pend[f"{nome}#{k}"] = (arq, s0, s1, ws, nome); break
        if k: t += extras[k - 1]
        SEGS.append((arq, s0, s1, t, nome))
        WSA[nome] += [(w, a0 - s0 + t, a1 - s0 + t) for w, a0, a1 in ws if s0 - 0.05 <= a0 < s1]
        if nome.startswith("CUIDADORA"): AFALA.append((t, t + s1 - s0))
        t += s1 - s0
FIM_VOZ = t
TOTAL = FIM_VOZ + 12.5
T0 = {n: min(s[3] for s in SEGS if s[4] == n) for n in WSA}
TF = {n: max(s[3] + s[2] - s[1] for s in SEGS if s[4] == n) for n in WSA}


def a(b, frase, n=1, ant=0.25):
    """segundo (no vídeo) em que a frase começa na peça b"""
    i, r = achar(WSA[b], frase, n)
    if r < 0.6:
        if "--planos" in sys.argv: print("FALHA", b, frase, round(r, 2)); return T0[b]
        raise KeyError(f"{b}: {frase!r} ({r:.2f})")
    return WSA[b][i][1] - ant


def fim(b, frase, n=1):
    i, _ = achar(WSA[b], frase, n); return WSA[b][min(len(WSA[b]) - 1, i + len(frase.split()) - 1)][2]


# ---------------------------------------------------------------- imagens e texto
def img(n):
    if n not in C: C[n] = T.carregar(IMG / f"{n}.png")
    return C[n]


_FT = {}


def fonte(arq, tam):
    if (arq, tam) not in _FT: _FT[(arq, tam)] = ImageFont.truetype(arq, tam)
    return _FT[(arq, tam)]


def texto_rgba(linhas, arq, tam, cor, larg=W, alt=H, esp=1.2, centro=True, x0=0, y0=None):
    im = Image.new("RGBA", (larg, alt)); d = ImageDraw.Draw(im); f = fonte(arq, tam)
    y = y0 if y0 is not None else (alt - tam * esp * len(linhas)) / 2
    for l in linhas:
        x = (larg - d.textlength(l, font=f)) / 2 if centro else x0
        d.text((x, y), l, font=f, fill=cor); y += tam * esp
    a_ = np.asarray(im).astype(np.float32) / 255
    return a_[..., 2::-1].copy(), a_[..., 3:4].copy()          # BGR, alfa


def sobre(im, rgb, al, k=1.0):
    return im * (1 - al * k) + rgb * al * k


def rotulo(im, s, x, y, tam=26, cor=(0.85, 0.85, 0.85), arq=MONO):
    k = ("rot", s, tam, arq)
    if k not in C:
        f = fonte(arq, tam); lg = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=f)) + 8
        m = Image.new("L", (lg, int(tam * 1.5))); ImageDraw.Draw(m).text((2, 0), s, font=f, fill=255)
        C[k] = np.asarray(m).astype(np.float32)[..., None] / 255
    m = C[k]; h, w = m.shape[:2]; h = min(h, H - y); w = min(w, W - x)
    sh = np.roll(np.roll(m[:h, :w], 2, 0), 2, 1)
    reg = im[y:y + h, x:x + w]; reg[:] = reg * (1 - sh * 0.8); reg[:] = reg * (1 - m[:h, :w]) + np.float32(cor) * m[:h, :w]
    return im


# ---------------------------------------------------------------- envoltória da voz (a onda do alto-falante)
_ENV = {}


def ENV_VOZ(ts):
    if "e" not in _ENV:
        n = int(TOTAL * 100) + 1; e = np.zeros(n, np.float32)
        for arq, s0, s1, t0, nome in SEGS:
            if "CUIDADORA" not in nome: continue
            x, sr = sf.read(str(arq), dtype="float32"); x = x[int(s0 * sr):int(s1 * sr)]
            k = sr // 100; m = len(x) // k; r = np.sqrt((x[: m * k].reshape(m, k) ** 2).mean(1)); i = int(t0 * 100)
            e[i:i + m] = r[: n - i]
        _ENV["e"] = np.clip(e / (np.percentile(e[e > 0], 95) + 1e-6), 0, 1)
    i = np.clip((np.asarray(ts) * 100).astype(int), 0, len(_ENV["e"]) - 1); return _ENV["e"][i]


# ---------------------------------------------------------------- planos
PLANOS = []      # (início, fn(tl, f, t, dur), transição, linha)


def plano(t0, fn, trans="fusao"): PLANOS.append((t0, fn, trans, sys._getframe(2).f_lineno))


def hora_de(t):
    """a hora que o alto-falante mostra: a da seção que está tocando"""
    hs = [(0, "06:00"), (T0["CUIDADORA_08h_1"] - 5, "08:00"), (T0["CUIDADORA_12h_1"] - 5, "12:00"), (T0["CUIDADORA_18h_1"] - 5, "18:00"),
          (T0["CUIDADORA_21h_1"] - 5, "21:00"), (T0["VIGIA_alegria_1"] - 6, "08/08/1995"), (T0["VIGIA_fim_1"] - 5, "21:00")]
    h = [x for x in hs if x[0] <= t][-1][1]
    if ":" in h and len(h) == 5:
        p = [x for x in hs if x[0] <= t][-1][0]; mm = min(59, int((t - p) / 12)); h = h[:3] + f"{mm:02d}"
    return h


def falante(im, t, f, frio=0.85):
    """a cena enquanto a CUIDADORA fala: mais fria e parada, faixa do alto-falante e a onda da voz"""
    g = cv2.cvtColor(np.clip(im, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
    im = (im * frio + g * (1 - frio)) * np.float32([1.03, 0.98, 0.95])
    im = T.grao(T.vinheta(im, 0.6), f, 0.03)
    rotulo(im, "PLAYCARE · ALTO-FALANTE", 48, 44, 28, (0.82, 0.86, 0.9), ELITE)
    rotulo(im, hora_de(t), W - 250 if len(hora_de(t)) > 5 else W - 150, 44, 30, (0.82, 0.86, 0.9), ELITE)
    # onda: 48 barrinhas no canto de baixo, andando com a voz
    e = ENV_VOZ(t - np.arange(48)[::-1] * 0.035)
    for k, v in enumerate(e):
        hh = int(4 + v * 46 * (0.6 + 0.4 * np.sin(k * 1.7 + t * 9) ** 2)); x = 48 + k * 9
        im[H - 60 - hh:H - 60, x:x + 5] = im[H - 60 - hh:H - 60, x:x + 5] * 0.3 + np.float32([0.78, 0.82, 0.86]) * 0.7
    return im


def fala(t0, nome, z=(1.0, 1.06), c0=(0.5, 0.5), c1=None, trans="fusao", extra=None):
    def fn(tl, f, t, d):
        im = T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.2, t=t)
        if extra: im = extra(im, tl, t).astype(np.float32)
        return falante(im, t, f)
    plano(t0, fn, trans)


def foto(t0, nome, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, escuro=1.0, trans="fusao", treme=0.4, extra=None):
    def fn(tl, f, t, d):
        im = T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=treme, t=t) * escuro
        if extra: im = extra(im, tl, t).astype(np.float32)
        return T.grao(T.vinheta(im, 0.55), f, 0.025)
    plano(t0, fn, trans)


def preto(t0, trans="corte"): plano(t0, lambda tl, f, t, d: T.grao(np.zeros((H, W, 3), np.float32), f, 0.012), trans)


def letreiro(t0, linhas, tam=44, arq=ELITE, cor=(205, 205, 205, 255), trans="corte"):
    rgb, al = texto_rgba(linhas, arq, tam, cor)
    plano(t0, lambda tl, f, t, d: T.grao(sobre(np.zeros((H, W, 3), np.float32), rgb, al, min(1, tl / 0.6) * min(1, max(0, d - tl) / 0.5)), f, 0.015), trans)


def relogio(t0, hora, sub, dia=None, parado=False):
    """o relógio redondo da parede do Playcare e o nome da hora (antes de cada seção, com o sino)"""
    hh, mm = int(hora[:2]), int(hora[3:])
    rgb, al = texto_rgba([sub], ELITE, 50, (215, 208, 192, 255), W, 90)
    rgbd, ald = texto_rgba([dia or ""], ELITE, 40, (110, 110, 200, 255), W, 70)

    def fn(tl, f, t, d):
        im = np.zeros((H, W, 3), np.float32) + np.float32([0.045, 0.05, 0.06])
        c = (W // 2, 440); R = 250
        cv2.circle(im, c, R + 18, (0.16, 0.2, 0.24), -1, cv2.LINE_AA); cv2.circle(im, c, R, (0.74, 0.8, 0.84), -1, cv2.LINE_AA)
        for k in range(60):
            a_ = k * np.pi / 30; r0 = R - (28 if k % 5 == 0 else 14)
            cv2.line(im, (int(c[0] + r0 * np.sin(a_)), int(c[1] - r0 * np.cos(a_))), (int(c[0] + (R - 6) * np.sin(a_)), int(c[1] - (R - 6) * np.cos(a_))),
                     (0.15, 0.15, 0.17), 5 if k % 5 == 0 else 2, cv2.LINE_AA)
        seg_ = tl * 6 if not parado else 0.0
        if parado and tl > 1.0: seg_ = (np.sin(tl * 40) * 3.0) if int(tl * 2) % 3 == 0 else 0.0   # o ponteiro preso, tremendo
        am = (mm + seg_ / 60) * np.pi / 30; ah = ((hh % 12) + mm / 60) * np.pi / 6; asg = seg_ * np.pi / 30
        for ang, L, w_ in ((ah, R * 0.52, 14), (am, R * 0.8, 9)):
            cv2.line(im, c, (int(c[0] + L * np.sin(ang)), int(c[1] - L * np.cos(ang))), (0.1, 0.1, 0.12), w_, cv2.LINE_AA)
        cv2.line(im, c, (int(c[0] + R * 0.86 * np.sin(asg)), int(c[1] - R * 0.86 * np.cos(asg))), (0.15, 0.15, 0.7), 3, cv2.LINE_AA)
        cv2.circle(im, c, 12, (0.1, 0.1, 0.12), -1, cv2.LINE_AA)
        luz = cv2.GaussianBlur(np.float32(cv2.circle(np.zeros((H, W), np.float32), c, R + 60, 1.0, -1)), (0, 0), 90)[..., None]
        im = im * (0.35 + 0.75 * luz)
        k = min(1, max(0, tl - 0.5) / 0.8); im[740:830] = sobre(im[740:830], rgb, al, k)
        if dia: im[840:910] = sobre(im[840:910], rgbd, ald, min(1, max(0, tl - 1.0) / 0.6))
        if dia: im = im * np.float32([0.85, 0.85, 1.12])                                   # a luz de emergência
        return T.grao(T.vinheta(im, 0.6), f, 0.03)
    plano(t0, fn, "corte")


def quadro_giz(t0):
    """o título escrito a giz num quadro de escola"""
    r = np.random.default_rng(23)
    base = np.ones((H, W, 3), np.float32) * np.float32([0.17, 0.22, 0.15])
    base += cv2.GaussianBlur(r.normal(0, 0.03, (H, W)).astype(np.float32), (0, 0), 18)[..., None]
    base += r.normal(0, 0.012, (H, W, 1)).astype(np.float32)
    for _ in range(14):                                                                     # marcas de apagador
        x, y = r.integers(0, W), r.integers(0, H); cv2.ellipse(base, (int(x), int(y)), (int(r.integers(120, 380)), int(r.integers(30, 90))), float(r.uniform(-20, 20)), 0, 360, (0.24, 0.27, 0.22), -1)
    base = cv2.GaussianBlur(base, (0, 0), 6)
    moldura = np.zeros((H, W, 1), np.float32); moldura[:40] = moldura[-40:] = 1; moldura[:, :40] = moldura[:, -40:] = 1
    base = base * (1 - moldura) + np.float32([0.16, 0.27, 0.38]) * moldura
    rgb, al = texto_rgba(["A Hora de Dormir"], MAO, 250, (238, 238, 232, 255), W, 330)
    gz = np.clip(r.uniform(0.35, 1.0, al.shape[:2]).astype(np.float32), 0, 1)[..., None]      # giz falhado
    al = al * gz
    rgb2, al2 = texto_rgba(["O VIGIA · Nº 23"], ELITE, 40, (200, 200, 190, 255), W, 90)
    # o traço vai aparecendo da esquerda para a direita (escrevendo)
    xs = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]

    def fn(tl, f, t, d):
        im = T.camera(base, tl / max(d, 4), 1.0, 1.05)
        p = min(1, tl / 2.2); m = np.clip((p * 1.15 - xs) * 12, 0, 1)
        im[330:660] = sobre(im[330:660], rgb, al * m, 0.92)
        im[720:810] = sobre(im[720:810], rgb2, al2, min(1, max(0, tl - 2.4) / 0.8) * 0.8)
        return T.grao(T.vinheta(im, 0.55), f, 0.02)
    plano(t0, fn, "corte")


def vhs_comercial(t0, nome, linhas, z=(1.0, 1.12), c0=(0.5, 0.5)):
    """o comercial de 1984 (recriado): a pelúcia na fita VHS, faixa amarela com o slogan"""
    rgb, al = texto_rgba(linhas, ANTON, 62, (40, 230, 255, 255), W, 200, 1.35)

    def fn(tl, f, t, d):
        im = T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0) * np.float32([1.0, 1.05, 1.12])
        im = im * 0.9 + 0.08
        k = min(1, max(0, tl - 0.6) / 0.3); im[700:900] *= 1 - 0.55 * k; im[700:900] = sobre(im[700:900], rgb, al, k)
        rotulo(im, "PLAY ▶", 60, 50, 38, (0.9, 0.9, 0.9)); rotulo(im, "SP 0:00:" + f"{int(tl):02d}", W - 330, 50, 38, (0.9, 0.9, 0.9))
        return T.vhs(im, f, t, 0.9)
    plano(t0, fn, "corte")


def ficha(t0, cab, linhas, fundo=None, escuro=0.18, trans="fusao", tam=52):
    """cartão datilografado da fábrica sobre uma imagem bem escura"""
    base = (cv2.GaussianBlur(img(fundo), (0, 0), 5) * escuro) if fundo else np.zeros((H, W, 3), np.float32)
    rgb, al = texto_rgba(linhas, ELITE, tam, (235, 228, 210, 255), W, 520, 1.35)

    def fn(tl, f, t, d):
        im = T.camera(base, tl / max(d, 4), 1.02, 1.08)
        s = cab[:int(len(cab) * min(1, tl / 1.0))]
        if s: rotulo(im, s, 120, 220, 40, (0.55, 0.8, 0.95), ELITE)
        im[300:820] = sobre(im[300:820], rgb, al, min(1, max(0, tl - 0.5) / 0.8))
        return T.grao(T.vinheta(im, 0.55), f, 0.025)
    plano(t0, fn, trans)


def papel(w, h, seed, cor=(0.78, 0.86, 0.9)):
    r = np.random.default_rng(seed)
    p = np.ones((h, w, 3), np.float32) * np.float32(cor); p += r.normal(0, 0.02, (h, w, 1)).astype(np.float32)
    p *= cv2.resize(r.uniform(0.86, 1.0, (h // 30, w // 30)).astype(np.float32), (w, h))[..., None]
    return p


def ficha_1170(t0, t_campo):
    """a ficha do experimento 1170: o campo 'reação ao despertar' e a letra de alguém: 'Não fecha os olhos.'"""
    pw, ph = 1300, 1500; pap = papel(pw, ph, 1170)
    im0 = Image.fromarray((np.clip(pap, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im0)
    ft = fonte(ELITE, 50); fs = fonte(ELITE, 42)
    d.text((80, 70), "PLAYTIME CO. · INICIATIVA CORPOS MAIORES", font=ft, fill=(40, 38, 50))
    d.line((80, 135, pw - 80, 135), fill=(60, 60, 70), width=3)
    campos = [("EXPERIMENTO Nº", "1170"), ("DESIGNAÇÃO", "HUGGY WUGGY"), ("ORIGEM DO VOLUNTÁRIO", "████████████"),
              ("IDADE", "██"), ("FUNÇÃO", "SEGURANÇA / ENTRADA"), ("OBSERVAÇÕES", "sorriso permanente")]
    y = 200
    for c_, v in campos:
        d.text((80, y), c_ + ":", font=fs, fill=(55, 52, 60))
        if v.startswith("█"): d.rectangle((600, y + 4, 600 + 34 * len(v), y + 44), fill=(18, 18, 22))
        else: d.text((600, y), v, font=fs, fill=(30, 30, 40))
        y += 92
    d.text((80, y + 20), "REAÇÃO AO DESPERTAR:", font=ft, fill=(40, 38, 50))
    d.line((80, y + 170, pw - 80, y + 170), fill=(90, 90, 100), width=2)
    y_campo = y + 85
    base = np.asarray(im0)[..., ::-1].astype(np.float32) / 255
    rgbm, alm = texto_rgba(["Não fecha os olhos."], MAO, 120, (35, 20, 120, 255), pw, 150, 1.0, centro=False, x0=90)
    xs = np.linspace(0, 1, pw, dtype=np.float32)[None, :, None]
    mesa = cv2.GaussianBlur(img("H16"), (0, 0), 3) * 0.35

    def fn(tl, f, t, d):
        fol = base.copy()
        if t >= t_campo:
            p = min(1, (t - t_campo) / 1.3); m = np.clip((p * 1.1 - xs) * 10, 0, 1)
            fol[y_campo:y_campo + 150] = sobre(fol[y_campo:y_campo + 150], rgbm, alm * m, 0.95)
        tela = cv2.resize(mesa, (W, H)).copy() if mesa.shape[:2] != (H, W) else mesa.copy()
        tela = T.camera(img("H16"), 0.3, 1.0, 1.0) * 0.32
        # a folha inteira, depois o close no campo
        zf = 1.0 if t < t_campo - 0.3 else 1.0 + 1.1 * T.suave((t - t_campo + 0.3) / 2.5)
        cy = 0.35 + 0.34 * T.suave((t - t_campo + 0.3) / 2.5) if t >= t_campo - 0.3 else 0.5
        alt = int(H * 0.95 * zf); lg = int(alt * pw / ph)
        f2 = cv2.resize(fol, (lg, alt), interpolation=cv2.INTER_AREA)
        x0 = (W - lg) // 2; y0 = int(H / 2 - cy * alt)
        ya, yb = max(0, y0), min(H, y0 + alt); xa, xb = max(0, x0), min(W, x0 + lg)
        tela[ya:yb, xa:xb] = f2[ya - y0:yb - y0, xa - x0:xb - x0]
        return T.grao(T.vinheta(tela, 0.6), f, 0.03)
    plano(t0, fn, "corte")


def jornal(titulo, sub, seed, w=560, h=820):
    """recorte de jornal (texto nosso, em português; o texto corrido é ilegível de propósito)"""
    r = np.random.default_rng(seed); pap = papel(w, h, seed, (0.66, 0.8, 0.86))
    im = Image.fromarray((np.clip(pap, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ft = fonte(ANTON, 54); y = 40
    for l in titulo: d.text(((w - d.textlength(l, font=ft)) / 2, y), l, font=ft, fill=(35, 30, 28)); y += 70
    fs = fonte(ELITE, 26); y += 10
    for l in sub: d.text((40, y), l, font=fs, fill=(55, 50, 45)); y += 40
    y += 16
    while y < h - 40:
        for c_ in (40, w // 2 + 10): d.rectangle((c_, y, c_ + int(r.uniform(0.7, 1.0) * (w // 2 - 60)), y + 9), fill=(110, 100, 92))
        y += 22
    return np.asarray(im)[..., ::-1].astype(np.float32) / 255


CORTICA = None


def cortica():
    global CORTICA
    if CORTICA is None:
        r = np.random.default_rng(3)
        CORTICA = cv2.resize(r.uniform(0.2, 0.32, (H // 6, W // 6, 1)).astype(np.float32), (W, H))[..., None] * np.float32([0.45, 0.62, 0.8])
        CORTICA = CORTICA + r.normal(0, 0.02, (H, W, 1)).astype(np.float32)
    return CORTICA


def colar_papel(im, j, x, y, ang, al):
    h, w = j.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    jr = cv2.warpAffine(j, M, (w, h)); m = cv2.warpAffine(np.ones((h, w), np.float32), M, (w, h))
    sh = cv2.GaussianBlur(m, (0, 0), 12)[..., None]; m = m[..., None]
    hh, ww = min(h, H - y), min(w, W - x)
    reg = im[y:y + hh, x:x + ww]; reg[:] = reg * (1 - 0.55 * sh[:hh, :ww] * al)
    reg[:] = reg * (1 - m[:hh, :ww] * al) + jr[:hh, :ww] * m[:hh, :ww] * al


def recortes_2022(t0, tempos):
    J = [jornal(["BRINCADEIRA", "'HUGGY WUGGY'", "ASSUSTA ESCOLAS"], ["Abril de 2022 · Inglaterra"], 11),
         jornal(["POLÍCIA DE", "DORSET ALERTA", "OS PAIS"], ["Crianças imitam boneco", "de jogo no recreio."], 12),
         jornal(["MILÃO: 500", "PELÚCIAS", "APREENDIDAS"], ["Turquia proíbe a venda", "do boneco."], 13)]
    pos = [(120, 120, -4), (690, 160, 3), (1250, 110, -2)]

    def fn(tl, f, t, d):
        im = cortica().copy()
        for k, (tq, (x, y, ang)) in enumerate(zip(tempos, pos)):
            if t >= tq: colar_papel(im, J[k], x, y, ang, min(1, (t - tq) / 0.35))
        k = sum(t >= x for x in tempos) - 1; cx = [0.3, 0.5, 0.75][max(0, k)]
        im = T.camera(im, 0.5, 1.05, 1.05, (cx, 0.5))
        return T.grao(T.vinheta(im, 0.5), f, 0.02)
    plano(t0, fn, "fusao")


def aviso_escola(t0):
    """o aviso da escola aos pais (recriado, nomes tarjados)"""
    pw, ph = 1100, 1400; pap = papel(pw, ph, 2022, (0.9, 0.93, 0.95))
    im0 = Image.fromarray((np.clip(pap, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im0)
    ft = fonte(ELITE, 44); fs = fonte(ELITE, 34)
    d.text((70, 70), "ESCOLA PRIMÁRIA", font=ft, fill=(30, 30, 35)); d.rectangle((470, 76, 820, 116), fill=(18, 18, 22)); d.text((70, 125), "Aviso aos pais e responsáveis · abril de 2022", font=fs, fill=(50, 50, 55))
    d.line((70, 180, pw - 70, 180), fill=(80, 80, 90), width=2)
    linhas = ["Prezadas famílias,", "", "Fomos informados de que alguns alunos estão", "brincando de um jogo chamado \"Huggy Wuggy\".",
              "Durante a brincadeira, uma criança abraça a", "outra com força e diz coisas assustadoras", "no ouvido do colega.", "",
              "Pedimos que conversem com seus filhos sobre", "o que eles assistem sozinhos na internet.", "", "Atenciosamente,", "", "#TARJA", "Direção"]
    y = 220
    for l in linhas:
        if l == "#TARJA": d.rectangle((70, y + 4, 520, y + 40), fill=(18, 18, 22))
        else: d.text((70, y), l, font=fs, fill=(35, 35, 40))
        y += 52
    base = np.asarray(im0)[..., ::-1].astype(np.float32) / 255

    def fn(tl, f, t, d_):
        tela = cortica() * 0.7
        tela = tela.copy(); alt = int(H * 1.25); lg = int(alt * pw / ph)
        f2 = cv2.resize(base, (lg, alt), interpolation=cv2.INTER_AREA)
        dy = int(-0.18 * alt * T.suave(tl / max(d_, 4))); x0 = (W - lg) // 2; y0 = 40 + dy
        ya, yb = max(0, y0), min(H, y0 + alt)
        tela[ya:yb, x0:x0 + lg] = f2[ya - y0:yb - y0]
        return T.grao(T.vinheta(tela, 0.55), f, 0.02)
    plano(t0, fn, "fusao")


# ---------------------------------------------------------------- movimento feito aqui
_RNG_F = np.random.default_rng(5)
_FUMO = [cv2.GaussianBlur(_RNG_F.uniform(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3) for _ in range(2)]


def fumaca(forca=1.0, ini=0.0):
    """fumaça vermelha descendo do duto do teto (H22: duto em x≈1170, y≈75 da imagem original)"""
    def ex(im, tl, t):
        p = min(1, max(0, tl - ini) / 6.0)
        yy, xx = T._YY / H, T._XX / W
        # ruído rolando para baixo e abrindo em leque a partir do duto
        n1 = np.roll(cv2.resize(_FUMO[0], (W, H)), int(tl * 22) % H, 0); n2 = np.roll(cv2.resize(_FUMO[1], (W, H)), int(tl * 35) % H, 0)
        n = (0.6 * n1 + 0.4 * np.roll(n2, int(tl * 9), 1))
        cx = np.float32(0.615 + 0.03 * np.sin(tl * 0.3)); larg = 0.03 + yy * 0.32
        cone = np.exp(-((xx - cx) / larg) ** 2) * np.clip(1 - (yy - 0.08) / (0.15 + 0.85 * p), 0, 1) * (yy > 0.05)
        m = np.clip(cone * (n * 1.6 - 0.25) * p * forca, 0, 0.8)[..., None]
        return im * (1 - m * 0.55) + m * np.float32([0.1, 0.08, 0.6])
    return ex


def olhos(pts, cor=(0.35, 0.9, 1.0), raio=6, lento=True):
    """olhos que acendem devagar e piscam uma vez"""
    def ex(im, tl, t):
        k = min(1, tl / 3.0) if lento else 1.0
        if 4.2 < tl % 7.0 < 4.35: k = 0.0
        return T.olhos_brilhando(im, pts, raio, 0.55 * k, cor)
    return ex


def pisca_vermelho(im, tl, t):
    k = 0.75 + 0.25 * (np.sin(t * 3.1) > 0.2)
    return im * np.float32([k * 0.9, k * 0.9, 0.55 + 0.45 * k])


def luz_azul(pt):
    def ex(im, tl, t):
        k = 0.5 + 0.5 * np.sin(t * 2.2) ** 8
        return T.olhos_brilhando(im, [pt], 9, 0.9 * k, (1.0, 0.45, 0.2))
    return ex


def ponto(nome, x, y, z, c0, tl_p=0.5):
    """posição na tela de um ponto (x, y) da imagem original, para um plano com camera(z, c0) fixo"""
    im = img(nome); h, w = im.shape[:2]; cw = min(w, h * W / H) / z; ch = cw * H / W
    x0 = min(max(0, c0[0] * w - cw / 2), w - cw); y0 = min(max(0, c0[1] * h - ch / 2), h - ch)
    return ((x * ESC - x0) * W / cw, (y * ESC - y0) * H / ch)


def foto_fixa(t0, nome, z, c0, extra, escuro=1.0, trans="fusao", alto=False):
    """foto sem empurrão (para os efeitos ficarem presos no lugar certo)"""
    def fn(tl, f, t, d):
        im = T.camera(img(nome), 0.0, z, z, c0) * escuro
        im = extra(im, tl, t).astype(np.float32)
        return falante(im, t, f) if alto else T.grao(T.vinheta(im, 0.55), f, 0.025)
    plano(t0, fn, trans)


# ---------------------------------------------------------------- carimbos
SELOS = []
COR_SELO = {"CONFIDENCIAL": (45, 45, 190), "ADOTADA": (45, 45, 190), "ADOTADO": (45, 45, 190), "FORA DO JOGO": (40, 150, 215),
            "VISTO": (95, 150, 95)}


def selo(t0, tipo, nota=None): SELOS.append((t0, tipo, nota))


def desenha_selo(tipo, nota):
    k = ("selo", tipo, nota)
    if k not in C:
        cor = COR_SELO[tipo]; f = fonte(STENCIL, 140); lg = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(tipo, font=f))
        w, h = lg + 120, 320 if nota else 240
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); c4 = (cor[2], cor[1], cor[0], 235)
        d.rectangle((8, 8, w - 8, h - 8), outline=c4, width=10); d.rectangle((26, 26, w - 26, h - 26), outline=c4, width=4)
        d.text(((w - lg) / 2, 34), tipo, font=f, fill=c4)
        if nota: f2 = fonte(ELITE, 44); d.text(((w - d.textlength(nota, font=f2)) / 2, 215), nota, font=f2, fill=c4)
        a_ = np.asarray(im.rotate(-7, expand=True, resample=Image.BICUBIC)).astype(np.float32) / 255
        r = np.random.default_rng(len(tipo)).uniform(0.55, 1.0, a_.shape[:2]).astype(np.float32)
        a_[..., 3] *= cv2.GaussianBlur(r, (0, 0), 1.2)
        C[k] = (a_[..., 2::-1].copy(), a_[..., 3:4].copy())
    return C[k]


def por_selos(im, t):
    for t0, tipo, nota in SELOS:
        if not (t0 <= t < t0 + 3.4): continue
        rgb, al = desenha_selo(tipo, nota); tl = t - t0
        e = 1.25 - 0.25 * T.suave(tl / 0.12); k = min(1, tl / 0.06) * min(1, (3.4 - tl) / 0.5)
        r2 = cv2.resize(rgb, None, fx=e, fy=e); a2 = cv2.resize(al, None, fx=e, fy=e)[..., None]
        h, w = r2.shape[:2]; h = min(h, H); w = min(w, W - 60); y, x = (H - h) // 2 + 120, W - w - 100
        y = min(y, H - h); reg = im[y:y + h, x:x + w]; reg[:] = reg * (1 - a2[:h, :w] * 0.92 * k) + r2[:h, :w] * a2[:h, :w] * 0.92 * k
    return im


# ---------------------------------------------------------------- a montagem
def montar():
    A = a
    preto(0)
    letreiro(0.6, ["Baseado nos jogos Poppy Playtime,", "da Mob Entertainment."], 40)
    relogio(4.6, "06:00", "06h00 · ACORDAR")
    # ------------------------------------------------ 06h
    B = "CUIDADORA_06h_1"
    fala(T0[B] - 0.6, "H01", (1.0, 1.08))
    fala(A(B, "Agora como todo dia"), "H03", (1.0, 1.1), (0.55, 0.4))
    fala(A(B, "Uma duas três"), "H02", (1.0, 1.08))
    fala(A(B, "A cama da janela"), "H04", (1.0, 1.12), (0.45, 0.5))
    selo(A(B, "A Mia foi adotada", ant=-0.9), "ADOTADA")
    fala(A(B, "Não precisa chorar"), "H04", (1.15, 1.3), (0.45, 0.55))
    fala(A(B, "Arrumem os lençóis"), "H01", (1.08, 1.16), (0.3, 0.6))
    B = "VIGIA_06h_1"
    foto(T0[B] - 0.5, "H03", (1.12, 1.25), (0.62, 0.35), escuro=0.85)
    foto(A(B, "As crianças do play care"), "H02", (1.0, 1.12))
    foto(A(B, "Ninguém perguntava"), "H04", (1.0, 1.1), escuro=0.85)
    foto(A(B, "e as fichas da fábrica"), "H16", (1.0, 1.12))
    selo(A(B, "Quem perguntava era adotado", ant=-1.2), "ADOTADO", "PRIMEIRO")
    quadro_giz(A(B, "Embaixo da maior fábrica") - 4.0)
    foto(A(B, "Embaixo da maior fábrica"), "H27", (1.0, 1.1), escuro=0.9)
    foto(A(B, "A própria empresa"), "H10", (1.0, 1.1))
    foto(A(B, "Muitos brinquedos"), "H09", (1.0, 1.12))
    foto(A(B, "Hoje você vai passar"), "H01", (1.0, 1.1))
    foto(A(B, "Você é uma criança"), "H02", (1.1, 1.22), (0.5, 0.45))
    foto(A(B, "e faz um mês"), "H04", (1.1, 1.25), (0.45, 0.5), escuro=0.85)
    # ------------------------------------------------ 08h
    B = "CUIDADORA_08h_1"
    relogio(T0[B] - 4.8, "08:00", "08h00 · BRINCAR")
    fala(T0[B] - 0.6, "H05", (1.0, 1.08))
    fala(A(B, "Hoje tem brinquedo novo"), "H06", (1.0, 1.1), (0.5, 0.45))
    fala(A(B, "Sabe para que servem"), "H08", (1.0, 1.1))
    fala(A(B, "Diga o nome dele"), "H06", (1.15, 1.3), (0.5, 0.35))
    fala(A(B, "Agora escolha um amigo"), "H07", (1.0, 1.1), (0.5, 0.6))
    fala(A(B, "Mais apertado"), "H07", (1.2, 1.4), (0.5, 0.65))
    B = "VIGIA_08h_1"
    foto(T0[B] - 0.4, "H09", (1.0, 1.1))
    foto(A(B, "Foi o brinquedo mais vendido"), "H09", (1.15, 1.3), (0.6, 0.4))
    vhs_comercial(A(B, "A propaganda prometia"), "H06", ["HUGGY WUGGY · 1984", "UM AMIGO QUE TE ABRAÇA PRA SEMPRE"])
    foto(A(B, "No playcare o abraço"), "H07", (1.0, 1.1), trans="corte")
    foto(A(B, "Parece carinho"), "H07", (1.15, 1.3), (0.5, 0.62), escuro=0.9)
    foto(A(B, "Que um abraço não termina"), "H08", (1.1, 1.25), (0.35, 0.5), escuro=0.85)
    foto(A(B, "E que se doer"), "H15", (1.0, 1.08), escuro=0.75)
    foto(A(B, "Crianças aprendem tudo"), "H05", (1.0, 1.1))
    foto(A(B, "E no playcare a brincadeira"), "H07", (1.3, 1.5), (0.5, 0.62), escuro=0.75)
    B = "CUIDADORA_08h_2"
    fala(T0[B] - 0.5, "H05", (1.1, 1.18), (0.5, 0.6))
    # ------------------------------------------------ 12h
    B = "CUIDADORA_12h_1"
    relogio(T0[B] - 4.8, "12:00", "12h00 · O REMÉDIO")
    fala(T0[B] - 0.6, "H10", (1.0, 1.08))
    fala(A(B, "Cada um pega"), "H10", (1.2, 1.4), (0.5, 0.82))
    fala(A(B, "Vocês querem crescer"), "H10", (1.4, 1.6), (0.5, 0.85))
    B = "VIGIA_12h_1"
    ficha(T0[B] - 0.4, "PLAYTIME CO. · DOCUMENTO INTERNO", ["INICIATIVA CORPOS MAIORES", "", "Objetivo: brinquedos que andem,", "pensem e obedeçam."], "H16")
    selo(A(B, "a iniciativa corpos maiores", ant=-0.8), "CONFIDENCIAL")
    foto(A(B, "E para um brinquedo pensar"), "H12", (1.0, 1.1))
    ficha(A(B, "As fichas não usam"), "PLAYTIME CO. · REGISTRO", ["PESSOA  ✗", "VOLUNTÁRIO", "PACIENTE", "Nº 1170"], "H16")
    foto(A(B, "E as fichas não dizem"), "H16", (1.0, 1.12))
    foto(A(B, "O orfanato ficava embaixo"), "H11", (1.0, 1.12))
    foto(A(B, "O problema segundo"), "H12", (1.05, 1.15), (0.55, 0.55))
    foto(A(B, "Então primeiro eles ajustavam"), "H13", (1.0, 1.1))
    foto(A(B, "Depois quando não dava mais"), "H14", (1.0, 1.15), (0.6, 0.45))
    foto(A(B, "Os braços do 1170"), "H13", (1.12, 1.3), (0.35, 0.65), escuro=0.85)
    foto(A(B, "A boca vai quase"), "H15", (1.0, 1.12), (0.5, 0.55))
    foto(A(B, "E ele sorri"), "H15", (1.25, 1.45), (0.5, 0.62), escuro=0.85)
    ficha_1170(A(B, "A ficha tem um campo"), fim(B, "alguém escreveu uma palavra só") + 0.4)
    foto(A(B, "Tenta imaginar"), "H14", (1.2, 1.4), (0.62, 0.45), escuro=0.8, trans="corte")
    foto(A(B, "costurado por fora"), "H15", (1.35, 1.6), (0.35, 0.35), escuro=0.8)
    foto(A(B, "Esse é o brinquedo"), "H06", (1.0, 1.1), (0.5, 0.45))
    foto(A(B, "O 1170 era o produto", ant=0.1), "H15", (1.08, 1.18), escuro=0.8, trans="corte")
    B = "CUIDADORA_12h_2"
    fala(T0[B] - 0.5, "H10", (1.3, 1.5), (0.5, 0.85))
    # ------------------------------------------------ 18h
    B = "CUIDADORA_18h_1"
    relogio(T0[B] - 4.8, "18:00", "18h00 · A ADOÇÃO")
    fala(T0[B] - 0.6, "H18", (1.0, 1.06))
    fala(A(B, "Eu vou falar"), "H17", (1.0, 1.1))
    fala(A(B, "Os outros batem palmas"), "H18", (1.08, 1.18), (0.4, 0.5))
    fala(A(B, "Vamos lá") + 1.2, "H17", (1.15, 1.5), (0.5, 0.5))                           # a pausa: só o chiado, a porta
    B = "VIGIA_18h_1"
    foto(T0[B] - 0.4, "H18", (1.0, 1.1))
    foto(A(B, "A criança chamada"), "H17", (1.0, 1.12))
    foto(A(B, "Pensando que isso faz"), "H04", (1.0, 1.12), escuro=0.85)
    foto(A(B, "A playtime transformou"), "H18", (1.15, 1.3), (0.6, 0.5))
    foto(A(B, "O caminho da porta azul"), "H17", (1.2, 1.45), (0.5, 0.5), escuro=0.9)
    foto(A(B, "Na entrada tinha uma estátua"), "H19", (1.0, 1.1))
    foto(A(B, "Todo dia as crianças"), "H21", (1.0, 1.1))
    foto(A(B, "Nos relatórios o 1170"), "H19", (1.15, 1.3), (0.5, 0.35))
    foto(A(B, "E aqui tem um detalhe"), "H20", (1.0, 1.08), escuro=0.9)
    foto(A(B, "Mas o 1170 não estava"), "H20", (1.15, 1.3), (0.45, 0.45), escuro=0.85)
    foto(A(B, "Guardava de dentro para fora"), "H20", (1.35, 1.55), (0.42, 0.42), escuro=0.8, trans="corte")
    foto(A(B, "Ninguém que passava"), "H17", (1.3, 1.5), (0.5, 0.5), escuro=0.7)
    B = "CUIDADORA_18h_2"
    fala(T0[B] - 0.5, "H18", (1.2, 1.3), (0.5, 0.55))
    # ------------------------------------------------ 21h
    B = "CUIDADORA_21h_1"
    relogio(T0[B] - 4.8, "21:00", "21h00 · HORA DE DORMIR")
    fala(T0[B] - 0.6, "H22", (1.0, 1.06))
    fala(A(B, "Vocês vão sentir"), "H22", (1.0, 1.0), (0.6, 0.3), extra=fumaca(0.9))
    fala(A(B, "Se acordarem no meio"), "H23", (1.0, 1.06))
    fala(A(B, "Se alguém sentar"), "H24", (1.0, 1.1), (0.5, 0.6))
    B = "VIGIA_21h_1"
    foto_fixa(T0[B] - 0.4, "H22", 1.0, (0.5, 0.5), fumaca(1.0, -8))
    foto(A(B, "Quem soltava fumaça"), "H23", (1.0, 1.08))
    pe = [ponto("H23", 1074, 472, 1.4, (0.64, 0.5)), ponto("H23", 1102, 468, 1.4, (0.64, 0.5))]
    foto_fixa(A(B, "Ele também tinha um número"), "H23", 1.4, (0.64, 0.5), olhos(pe, raio=7))
    foto(A(B, "Agora era ele quem"), "H22", (1.05, 1.15), extra=fumaca(0.8, -20))
    foto(A(B, "E o que acontecia"), "H29", (1.0, 1.08), escuro=0.7)
    foto(A(B, "Mas de manhã"), "H25", (1.0, 1.12), (0.3, 0.55))
    foto(A(B, "e com marcas no braço"), "H26", (1.0, 1.15), (0.45, 0.6))
    foto(A(B, "Marcas cumpridas demais"), "H26", (1.3, 1.5), (0.45, 0.62), escuro=0.9)
    foto(A(B, "Ninguém contava"), "H24", (1.1, 1.25), (0.5, 0.6), escuro=0.8)
    B = "CUIDADORA_21h_2"
    fala(T0[B] - 0.5, "H22", (1.1, 1.2), (0.5, 0.6), extra=fumaca(0.7, -30))
    # ------------------------------------------------ 08/08/1995
    B = "VIGIA_alegria_1"
    relogio(T0[B] - 5.6, "08:00", "A HORA DA ALEGRIA", "08 · 08 · 1995", parado=True)
    foto(T0[B] - 0.4, "H29", (1.0, 1.08), extra=pisca_vermelho)
    foto(A(B, "Na playtime esse dia"), "H27", (1.0, 1.1), extra=pisca_vermelho)
    foto(A(B, "Os experimentos saíram"), "H28", (1.0, 1.15), (0.6, 0.5))
    foto(A(B, "Os relatórios param"), "H27", (1.15, 1.3), (0.6, 0.4), extra=pisca_vermelho)
    foto(A(B, "e a parte mais perturbadora"), "H29", (1.15, 1.3), (0.78, 0.4), extra=pisca_vermelho)
    B = "CUIDADORA_alegria_1"
    fala(T0[B] - 0.5, "H29", (1.0, 1.1), (0.5, 0.5), extra=pisca_vermelho)
    fala(A(B, "Não respondam"), "H01", (1.0, 1.08), extra=pisca_vermelho)
    B = "VIGIA_alegria_2"
    foto(T0[B] - 0.4, "H29", (1.2, 1.4), (0.78, 0.42), extra=pisca_vermelho)
    t_frag = [s[3] for s in SEGS if s[4] == "@CUIDADORA_alegria_1"][0]
    fala(t_frag - 0.3, "H03", (1.2, 1.3), (0.55, 0.4), trans="corte", extra=pisca_vermelho)
    preto(t_frag + 11.19 - 9.3)                                                                # a gravação para no meio da frase
    foto(A(B, "E quem fez tudo isso") - 0.6, "H28", (1.15, 1.3), (0.7, 0.5), escuro=0.8, trans="fusao")
    foto(A(B, "O protótipo experimento"), "H30", (1.0, 1.12))
    foto(A(B, "E ele continua lá embaixo"), "H30", (1.15, 1.35), (0.6, 0.55), escuro=0.9)
    foto(A(B, "Nos capítulos mais recentes"), "H31", (1.0, 1.1))
    foto(A(B, "O primeiro brinquedo vivo"), "H31", (1.2, 1.45), (0.62, 0.55))
    foto(A(B, "O homem que construiu"), "H11", (1.05, 1.2), escuro=0.8)
    # ------------------------------------------------ FORA DO JOGO
    B = "VIGIA_fora_1"
    t_f = T0[B]
    plano(t_f - 4.3, lambda tl, f, t, d: T.grao(T.vinheta(cortica().copy(), 0.5), f, 0.02), "fusao")
    selo(t_f - 3.3, "FORA DO JOGO")
    foto(t_f - 0.3, "H36", (1.0, 1.1), escuro=0.85)
    foto(A(B, "Em poucos meses"), "H33", (1.0, 1.12))
    foto(A(B, "E em 2022 nos recreios"), "H32", (1.0, 1.12))
    recortes_2022(A(B, "Em abril"), [A(B, "Em abril"), A(B, "e a polícia de Dorset"), A(B, "Crianças pequenas")])
    aviso_escola(A(B, "Uma criança abraçava outra"))
    foto(A(B, "Cantavam uma música"), "H32", (1.15, 1.3), (0.7, 0.6), escuro=0.85)
    foto(A(B, "Parte foi exagero"), "H33", (1.1, 1.2), (0.4, 0.5))
    foto(A(B, "mas o recreio foi real"), "H32", (1.3, 1.5), (0.72, 0.65), escuro=0.8)
    foto(A(B, "A gente sempre acha"), "H36", (1.05, 1.15), escuro=0.8)
    foto(A(B, "Em maio de 2014"), "H34", (1.0, 1.1))
    foto(A(B, "A amiga foi atacada"), "H34", (1.15, 1.3), (0.45, 0.7), escuro=0.85)
    foto(A(B, "Um monstro não precisa"), "H34", (1.3, 1.5), (0.5, 0.5), escuro=0.7)
    pa = ponto("H35", 898, 468, 1.0, (0.5, 0.5))
    foto_fixa(A(B, "E tem uma última coisa"), "H35", 1.0, (0.5, 0.5), luz_azul(pa))
    pa2 = ponto("H35", 898, 468, 1.5, (0.5, 0.45))
    foto_fixa(A(B, "Ela conversava"), "H35", 1.5, (0.5, 0.45), luz_azul(pa2), escuro=0.9)
    pa3 = ponto("H35", 898, 468, 2.2, (0.5, 0.5))
    foto_fixa(A(B, "A boneca que conversava"), "H35", 2.2, (0.5, 0.5), luz_azul(pa3), escuro=0.85, trans="corte")
    # ------------------------------------------------ FIM
    B = "VIGIA_fim_1"
    relogio(T0[B] - 5.3, "21:00", "HORA DE DORMIR")
    foto(T0[B] - 0.4, "H29", (1.0, 1.08), escuro=0.8)
    foto(A(B, "O hug era o 1170"), "H09", (1.15, 1.3), (0.6, 0.4), escuro=0.85)
    foto(A(B, "E o brinquedo que ele virou"), "H36", (1.0, 1.08))
    foto(A(B, "no abraço de alguém"), "H36", (1.2, 1.4), (0.68, 0.7), escuro=0.9)
    B = "CUIDADORA_fim_1"
    fala(T0[B] - 0.5, "H36", (1.0, 1.05), (0.5, 0.5))
    fala(A(B, "Conta os bichos"), "H36", (1.2, 1.35), (0.3, 0.45))                          # a prateleira
    fala(A(B, "Conta de novo"), "H36", (1.2, 1.35), (0.3, 0.45), trans="corte")
    fala(A(B, "Se der um a mais"), "H36", (1.5, 1.9), (0.68, 0.62), trans="corte")           # a pelúcia azul na cama
    preto(fim(B, "não abraça") + 0.15)
    letreiro(FIM_VOZ + 4.4, ["ÚLTIMO ABRIGO"], 110, ANTON, (200, 200, 200, 255))
    preto(FIM_VOZ + 9.8, "fusao")
    PLANOS.sort(key=lambda p: p[0])


FUSAO, CHIADO = 0.7, 0.22


def chiado(f):
    r = np.random.default_rng(f); g = r.uniform(0, 1, (H // 4, W // 4)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.repeat(g, 3, 2) * 0.8


def quadro(t, f):
    ps = PLANOS; i = max([k for k, p in enumerate(ps) if p[0] <= t] or [0])
    d = (ps[i + 1][0] if i + 1 < len(ps) else TOTAL) - ps[i][0]
    im = ps[i][1](t - ps[i][0], f, t, d); tr = ps[i][2]
    if i > 0 and tr == "fusao" and t < ps[i][0] + FUSAO:
        dp = ps[i][0] - ps[i - 1][0]; k = T.suave((t - ps[i][0]) / FUSAO)
        im = ps[i - 1][1](t - ps[i - 1][0], f, t, dp) * (1 - k) + im * k
    if i > 0 and tr == "chiado" and t < ps[i][0] + CHIADO:
        k = 1 - (t - ps[i][0]) / CHIADO; im = im * (1 - k) + chiado(f) * k
    im = por_selos(im, t)
    return np.clip(im, 0, 1)


# ---------------------------------------------------------------- som
def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def media(x, k):
    c = np.cumsum(np.pad(x.astype(np.float64), (k // 2, k - k // 2))); return ((c[k:] - c[:-k]) / k)[: len(x)].astype(np.float32)


def por(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i < 0: return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g


def sala(d, seed=11):
    """o ar do prédio: ruído grave e largo, variando devagar (regra: ambiente só de fundo, nunca alto)"""
    n = int(d * SR); x = T.passa(T.ruido_rosa(n, seed).astype(np.float32), 60, 700)
    lfo = np.interp(np.arange(n), np.linspace(0, n, 40), np.random.default_rng(seed).uniform(0.7, 1.0, 40)).astype(np.float32)
    return x * lfo


def hiss_falante(d):
    n = int(d * SR); return T.passa(T.ruido_rosa(n, 21).astype(np.float32), 500, 4500)


def som():
    n = int(TOTAL * SR); voz = np.zeros(n, np.float32); ef = np.zeros(n, np.float32)
    cache = {}
    for arq, s0, s1, t0, nome in SEGS:
        if arq not in cache: cache[arq] = ler(arq)
        x = cache[arq][int(s0 * SR):int(s1 * SR)].copy()
        fa = int(0.012 * SR); x[:fa] *= np.linspace(0, 1, fa); x[-fa:] *= np.linspace(1, 0, fa)
        por(voz, x, t0)
    voz = voz / (np.abs(voz).max() or 1) * 0.85
    env = np.sqrt(np.maximum(media(voz ** 2, SR // 5), 0)); env = np.clip(env / (env.max() or 1) * 4, 0, 1)
    ef += sala(TOTAL) * 0.05
    # o chiado do alto-falante: aberto um pouco antes da cuidadora e fechado um pouco depois (e segue na pausa do "Parabéns")
    hs = hiss_falante(TOTAL)
    for t0, t1 in AFALA:
        i0, i1 = int(max(0, t0 - 0.8) * SR), int(min(TOTAL, t1 + 0.6) * SR)
        e = np.ones(i1 - i0, np.float32); r = min(len(e) // 3, int(0.4 * SR)); e[:r] = np.linspace(0, 1, r); e[-r:] = np.linspace(1, 0, r)
        ef[i0:i1] += hs[i0:i1] * e * 0.018
    t_p = a("CUIDADORA_18h_1", "Parabéns", ant=0.0); i0, i1 = int((t_p - 5.2) * SR), int(t_p * SR)
    ef[i0:i1] += hs[i0:i1] * 0.022                                                              # a pausa longa antes do "Parabéns"
    for t0, tipo, _ in SELOS: por(ef, T.batida_madeira(1, 0.5, 0.8), t0, 0.45)                # carimbo
    t_frag = [s for s in SEGS if s[4] == "@CUIDADORA_alegria_1"][0]; t_corte = t_frag[3] + t_frag[2] - t_frag[1]
    por(ef, T.clique_camera(0.9), t_corte, 0.55)                                               # a gravação para
    por(ef, hs[:int(3.0 * SR)] * 1.3, t_corte + 0.05, 0.03)                                    # 3 s de chiado
    por(ef, T.chiado_fita(1.2, 0.6), a("VIGIA_12h_1", "Não fecha os olhos", ant=0.6), 0.5)
    tri = V / "Vigia23_trilha.wav"
    if not tri.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(AQUI / "trilha_v23.py"), str(tri)], check=True)
    mus, sr_m = sf.read(str(tri), dtype="float32", always_2d=True); mus = mus.mean(1)
    if sr_m != SR: mus = np.interp(np.arange(n) * sr_m / SR, np.arange(len(mus)), mus).astype(np.float32)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    envl = media(env, SR)
    out = voz + ef * (1 - 0.35 * env) + mus * 0.4 * (1 - 0.5 * np.clip(envl * 1.5, 0, 1))
    a_ = int((FIM_VOZ + 9) * SR); out[a_:] *= np.linspace(1, 0.15, n - a_)
    out += T.ruido_rosa(n, 5).astype(np.float32) * 0.0015                                      # nunca silêncio digital
    arq = V / "Vigia23_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts, baixa=False):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = V / f"_v23_parte{k}{'_baixa' if baixa else ''}.mp4"
    esc = ["-vf", "scale=960:540"] if baixa else ["-vf", "noise=alls=2:allf=t"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *esc,
                          "-c:v", "libx264", "-preset", "veryfast" if baixa else "medium", "-crf", "24" if baixa else "18",
                          *([] if baixa else ["-tune", "grain"]), "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 600 == 0: print(k, f, i1, flush=True)
    p.stdin.close(); p.wait(); print("fim", k, flush=True)


if __name__ == "__main__":
    V.mkdir(parents=True, exist_ok=True)
    montar(); print(f"total {TOTAL:.1f}s, {len(PLANOS)} planos, {len(SELOS)} selos", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 270)) for tt in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(V / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    if "--planos" in sys.argv:
        for k, p in enumerate(PLANOS): print(f"{p[0]:7.1f}  {(PLANOS[k + 1][0] if k + 1 < len(PLANOS) else TOTAL) - p[0]:5.1f}  {p[2]:6s} L{p[3]}")
        sys.exit()
    if "--so-som" in sys.argv: print(som()); sys.exit()
    if "--render" in sys.argv:
        i = sys.argv.index("--render"); render(int(sys.argv[i + 1]), int(sys.argv[i + 2]), "--baixa" in sys.argv); sys.exit()
