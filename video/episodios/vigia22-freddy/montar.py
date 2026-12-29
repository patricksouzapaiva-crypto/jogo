"""Vigia 22 — A Confissão (William Afton, Five Nights at Freddy's) — montagem (29/12), a partir do motor do Vigia 21.
Duas linguagens:
  - FITAS DO AFTON: o monitor do vigia (câmeras de segurança F01–F12), relógio da hora no canto, troca de câmera com
    chiado; antes de cada fita, a etiqueta escrita à mão e o clique do gravador. Voz com filtro de fita (tom intacto).
  - VIGIA (falso documentário): lembranças F13–F37 com câmera lenta, as PROVAS 01–06 feitas aqui (fita de treinamento,
    a mordida, recortes de jornal, ligação gravada, tela de 8 bits, gravação final) e os SELOS carimbados
    (CONFERIDO verde apagado, FALSO vermelho, OMITIDO âmbar).
  - 3 animações da GPU (Kaggle/Wan 2.2) em momentos pontuais: marionete, chuva, incêndio (regra: com moderação).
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
V = Path("/tmp/claude-0/vigia22"); IMG = V / "drive"; NF = V / "narr_f2"
NAR = RAIZ / "previas" / "vigia22" / "narracao_v2"; ANIM = RAIZ / "previas" / "vigia22" / "anim"
W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
FON = AQUI.parents[1] / "painel" / "fontes"
ANTON, ELITE, MAO, STENCIL = (str(FON / f) for f in ("Anton-400-latin.ttf", "SpecialElite-Regular.ttf", "ReenieBeanie.ttf", "StardosStencil-Bold.ttf"))
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
C = {}

# ---------------------------------------------------------------- linha do tempo (ordem das fitas e do documentário)
#  (bloco, pausa ANTES dele)
ORDEM = [("AFTON_00h", 6.0), ("VIGIA_00h", 1.5), ("AFTON_01h", 2.8), ("VIGIA_01h", 1.3), ("AFTON_02h", 2.8), ("VIGIA_02h", 1.3),
         ("AFTON_03h", 2.8), ("VIGIA_03h", 1.3), ("AFTON_04h", 2.8), ("VIGIA_04h", 1.3), ("AFTON_05h", 2.8), ("VIGIA_05h", 1.3),
         ("VIGIA_06h", 2.6), ("AFTON_06h", 3.4), ("VIGIA_06h_fim", 3.6)]
HORA = {b: int(b.split("_")[1][:2]) for b, _ in ORDEM}
FITA = {"AFTON_00h": 1, "AFTON_01h": 2, "AFTON_02h": 3, "AFTON_03h": 4, "AFTON_04h": 5, "AFTON_05h": 6, "AFTON_06h": 7}


def filtrar_afton():
    """filtro de fita aprovado (28/12): graves +5 dB/120 Hz, passa-baixa 5,5 kHz, compressão leve, eco curto de sala,
    chiado rosa baixo. NUNCA mexe no tom."""
    NF.mkdir(parents=True, exist_ok=True)
    for b, _ in ORDEM:
        src, dst = NAR / f"{b}.wav", NF / f"{b}.wav"
        if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime: continue
        if b.startswith("AFTON"):
            fc = ("[0:a]highpass=f=70,bass=g=5:f=120,lowpass=f=5500,acompressor=threshold=-20dB:ratio=2.5,"
                  "aecho=0.8:0.5:30|60:0.15|0.08,volume=1.5[v];[1:a]highpass=f=300,lowpass=f=7000[n];"
                  "[v][n]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-18:TP=-2,aresample=48000[a]")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-f", "lavfi", "-i", "anoisesrc=color=pink:amplitude=0.010:sample_rate=24000",
                            "-filter_complex", fc, "-map", "[a]", "-ac", "1", str(dst)], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "loudnorm=I=-18:TP=-2,aresample=48000", "-ac", "1", str(dst)], check=True)


filtrar_afton()


def dur(arq): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout)


T0, DURB = {}, {}; t = 0.0
for b, pausa in ORDEM:
    t += pausa; T0[b] = t; DURB[b] = dur(NF / f"{b}.wav"); t += DURB[b]
FIM_VOZ = t
TOTAL = FIM_VOZ + 9.0
WS = {b: json.load(open(NAR / f"{b}.json")) for b, _ in ORDEM}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def a(b, frase, n=1, ant=0.25):
    """segundo (no vídeo) em que a frase começa no bloco b"""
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
            if "--planos" in sys.argv: print("FALHA", b, frase, round(r, 2)); return T0[b]
            raise KeyError(f"{b}: {frase!r} ({r:.2f})")
    return T0[b] + ws[i][1] - ant


def fim(b, frase, n=1):
    """segundo em que a frase TERMINA (fim da última palavra)"""
    alvo = frase.split(); t0 = a(b, frase, n, 0)
    ws = WS[b]; i = min(range(len(ws)), key=lambda k: abs(T0[b] + ws[k][1] - t0))
    return T0[b] + ws[min(len(ws) - 1, i + len(alvo) - 1)][2]


# ---------------------------------------------------------------- imagens
def img(n):
    if n not in C: C[n] = T.carregar(IMG / f"{n}.png")
    return C[n]


class Clip:
    """vídeo lido em sequência; depois do fim segura o último quadro"""
    def __init__(self, arq):
        cap = cv2.VideoCapture(str(arq)); self.q = []
        while True:
            ok, q = cap.read()
            if not ok: break
            self.q.append(q)
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 24

    def quadro(self, tl, laco=False, vel=1.0):
        """laco: repete com fusão de 0,5 s entre o fim e o começo (chuva); vel < 1: câmera lenta"""
        n = len(self.q); i = int(max(0, tl) * self.fps * vel)
        if not laco: return self.q[min(n - 1, i)]
        x = int(0.5 * self.fps); per = n - x; k = i % per
        if k < x and i >= per:                                   # emenda: o fim se dissolve no começo
            a_ = k / x; return (self.q[per + k].astype(np.float32) * (1 - a_) + self.q[k].astype(np.float32) * a_).astype(np.uint8)
        return self.q[k]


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


# ---------------------------------------------------------------- planos
PLANOS = []      # (início, fn(tl, f, t, dur), transição) transição: "corte" | "fusao" | "chiado"


def plano(t0, fn, trans="fusao"): PLANOS.append((t0, fn, trans, sys._getframe(2).f_lineno))


NOME_CAM = {"F01": "CAM 01 · SALA SEGURA", "F02": "CAM 02 · PALCO", "F03": "CAM 02 · PALCO", "F04": "CAM 03 · SALA DE FESTAS",
            "F05": "CAM 04 · CORREDOR DOS FUNDOS", "F06": "CAM 04 · CORREDOR DOS FUNDOS", "F07": "CAM 05 · CORREDOR LESTE",
            "F08": "CAM 06 · ENSEADA PIRATA", "F09": "CAM 07 · ESCRITÓRIO", "F10": "CAM 07 · ESCRITÓRIO", "F11": "CAM 08 · COZINHA",
            "F12": "CAM 09 · DEPÓSITO"}


def hora_de(t):
    """relógio do monitor: a hora da fita que está tocando (ou a última), minutos andando pelo bloco"""
    b = max((x for x, _ in ORDEM if T0[x] - 3 <= t), key=lambda x: T0[x], default="AFTON_00h")
    p = min(1, max(0, (t - T0[b]) / max(1, DURB[b]))); h = HORA[b]
    return f"{h:02d}:{int(p * 50) if b != 'AFTON_06h' else 0:02d}" if b not in ("VIGIA_06h",) else ("05:59" if p > 0.8 else f"05:{int(40 + p * 19):02d}")


def monitor(im, t, f, cam):
    """moldura do monitor do vigia sobre uma câmera: nome da câmera, REC piscando, relógio, linhas de varredura"""
    im = im * (0.96 + 0.04 * np.sin(t * 50.0)) ; im = T.grao(im, int(t * 8), 0.045)
    im = im * C.setdefault("scan", np.float32(0.9 + 0.1 * (np.arange(H) % 3 != 0))[:, None, None])
    rotulo(im, NOME_CAM.get(cam, cam), 48, 44, 30, (0.86, 0.9, 0.86))
    rotulo(im, hora_de(t), W - 190, 44, 36, (0.86, 0.9, 0.86))
    if int(t * 1.25) % 2: rotulo(im, "● REC", W - 190, 96, 26, (0.25, 0.25, 0.9))
    return T.vinheta(im, 0.55)


def cam(t0, nome, z=(1.0, 1.08), c0=(0.5, 0.5), c1=None, trans="chiado"):
    def fn(tl, f, t, d): return monitor(T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1), t, f, nome)
    plano(t0, fn, trans)


def foto(t0, nome, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, escuro=1.0, trans="fusao", treme=0.4):
    def fn(tl, f, t, d):
        im = T.camera(img(nome), tl / max(d, 4), z[0], z[1], c0, c1, treme=treme, t=t) * escuro
        return T.grao(T.vinheta(im, 0.55), f, 0.025)
    plano(t0, fn, trans)


def anim(t0, arq, recorte=None, escuro=1.0, trans="fusao", z=(1.0, 1.05), laco=False, vel=1.0):
    """animação da GPU: só a imagem, ampliada, com o mesmo grão das fotos"""
    def fn(tl, f, t, d):
        if "clip" not in fn.__dict__: fn.clip = Clip(ANIM / arq)
        q = fn.clip.quadro(tl, laco, vel).astype(np.float32) / 255
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
        q = T.camera(q, tl / max(d, 4), z[0], z[1])
        return T.grao(T.vinheta(q * escuro, 0.55), f, 0.03)
    plano(t0, fn, trans)


def preto(t0, trans="corte"): plano(t0, lambda tl, f, t, d: T.grao(np.zeros((H, W, 3), np.float32), f, 0.012), trans)


def letreiro(t0, linhas, tam=44, arq=ELITE, cor=(205, 205, 205, 255), trans="corte"):
    rgb, al = texto_rgba(linhas, arq, tam, cor)
    plano(t0, lambda tl, f, t, d: T.grao(sobre(np.zeros((H, W, 3), np.float32), rgb, al, min(1, tl / 0.6) * min(1, max(0, d - tl) / 0.5)), f, 0.015), trans)


def etiqueta(t0, n, h):
    """antes de cada fita: a fita no escuro com a etiqueta escrita à mão"""
    fundo = cv2.GaussianBlur(img("F36"), (0, 0), 9) * 0.22
    rgb, al = texto_rgba([f"FITA {n}", f"{h:02d}:00"], MAO, 120, (235, 228, 205, 255), 900, 360, 1.0)

    def fn(tl, f, t, d):
        im = T.camera(fundo, tl / max(d, 3), 1.0, 1.05)
        x0, y0 = (W - 900) // 2, (H - 360) // 2
        lab = im[y0:y0 + 360, x0:x0 + 900]; papel = np.float32([0.62, 0.72, 0.78]) * 0.55
        lab[:] = lab * 0.25 + papel
        lab[:] = sobre(lab, rgb * 0.15, al, 0.95)          # tinta escura (azul quase preto)
        return T.grao(T.vinheta(im * min(1, tl / 0.4), 0.6), f, 0.03)
    plano(t0, fn, "corte")


# ---------------------------------------------------------------- PROVAS (feitas por nós)
def cab_prova(im, n, nome, tl):
    s = f"PROVA {n:02d} · {nome}" if isinstance(n, int) else f"PROVA {n} · {nome}"; k = int(len(s) * min(1, tl / 1.2))
    if k: rotulo(im, s[:k], 48, 40, 30, (0.8, 0.86, 0.95), ELITE)
    return im


def prova_treino(t0, n, linhas_t):
    """PROVA 01 — fita de treinamento (VHS): tela azul de manual, as frases aparecem quando a voz lê"""
    def fn(tl, f, t, d):
        im = np.zeros((H, W, 3), np.float32) + np.float32([0.42, 0.16, 0.08])
        rgb, al = texto_rgba(["TREINAMENTO DE FUNCIONÁRIOS", "FANTASIAS DE MOLA · USO DUPLO"], ELITE, 46, (240, 240, 240, 255), W, 260, 1.3)
        im[110:370] = sobre(im[110:370], rgb, al)
        for k, (tq, s) in enumerate(linhas_t):
            if t >= tq:
                r, al2 = texto_rgba([s], ELITE, 40, (255, 236, 150, 255), W, 80, 1.0)
                y = 470 + 110 * k; im[y:y + 80] = sobre(im[y:y + 80], r, al2, min(1, (t - tq) / 0.4))
        cab_prova(im, n, "FITA DE TREINAMENTO (RECRIADA)", tl)
        return T.vhs(im, f, t, 0.8)
    plano(t0, fn, "chiado")


def jornal(titulo, sub, seed):
    """um recorte de jornal amarelado (texto nosso, em português)"""
    r = np.random.default_rng(seed); w, h = 760, 900
    pap = np.ones((h, w, 3), np.float32) * np.float32([0.62, 0.78, 0.84]); pap += r.normal(0, 0.025, (h, w, 1)).astype(np.float32)
    pap *= cv2.GaussianBlur(r.uniform(0.85, 1.0, (h // 20, w // 20)).astype(np.float32), (0, 0), 2)[..., None].repeat(20, 0).repeat(20, 1)[:h, :w]
    im = Image.fromarray((np.clip(pap, 0, 1)[..., ::-1] * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ft = fonte(ANTON, 64); y = 40
    for l in titulo: d.text(((w - d.textlength(l, font=ft)) / 2, y), l, font=ft, fill=(35, 30, 28)); y += 74
    fs = fonte(ELITE, 30); y += 10
    for l in sub: d.text((40, y), l, font=fs, fill=(55, 50, 45)); y += 40
    y += 16
    while y < h - 40:                                     # colunas de texto (linhas cinzas, ilegíveis de propósito)
        for c in (40, w // 2 + 10):
            d.rectangle((c, y, c + int(r.uniform(0.7, 1.0) * (w // 2 - 60)), y + 9), fill=(110, 100, 92))
        y += 22
    return np.asarray(im)[..., ::-1].astype(np.float32) / 255


def prova_jornais(t0, n, tempos):
    cortica = cv2.resize(np.random.default_rng(3).uniform(0.2, 0.32, (H // 6, W // 6, 1)).astype(np.float32), (W, H))[..., None] * np.float32([0.45, 0.62, 0.8])
    J = [jornal(["DUAS CRIANÇAS", "DESAPARECEM", "EM PIZZARIA"], ["Suspeito é preso; buscas continuam."], 1),
         jornal(["CINCO CRIANÇAS", "LEVADAS À SALA", "DOS FUNDOS"], ["Homem usava fantasia de mascote.", "Corpos não foram encontrados."], 2),
         jornal(["PIZZARIA PODE", "SER FECHADA"], ["Pais reclamam de cheiro forte", "nos robôs e de manchas nos olhos", "e na boca dos mascotes."], 3)]
    pos = [(160, 120, -4), (700, 150, 3), (1220, 110, -2)]

    def fn(tl, f, t, d):
        im = cortica.copy()
        for k, (tq, (x, y, ang)) in enumerate(zip(tempos, pos)):
            if t < tq: continue
            j = J[k]; M = cv2.getRotationMatrix2D((380, 450), ang, 1.0)
            jr = cv2.warpAffine(j, M, (760, 900), borderValue=(0, 0, 0)); m = cv2.warpAffine(np.ones((900, 760), np.float32), M, (760, 900))[..., None]
            sh = cv2.GaussianBlur(m, (0, 0), 12)[..., None] if m.ndim == 2 else cv2.GaussianBlur(m[..., 0], (0, 0), 12)[..., None]
            al = min(1, (t - tq) / 0.35); hh, ww = min(900, H - y), min(760, W - x)
            reg = im[y:y + hh, x:x + ww]; reg[:] = reg * (1 - 0.55 * sh[:hh, :ww] * al)
            reg[:] = reg * (1 - m[:hh, :ww] * al) + jr[:hh, :ww] * m[:hh, :ww] * al
        # câmera lenta indo para o recorte mais novo
        k = sum(t >= x for x in tempos) - 1; cx = [0.3, 0.5, 0.75][max(0, k)]
        im = T.camera(im, 0.5, 1.05, 1.05, (cx, 0.5))
        cab_prova(im, n, "RECORTES DO QUADRO DE CORTIÇA (RECRIADOS)", tl)
        return T.grao(T.vinheta(im, 0.5), f, 0.02)
    plano(t0, fn, "fusao")


def prova_telefone(t0, n, frase=None, t_frase=None, tit="LIGAÇÃO GRAVADA · NOITE 1", nome="LIGAÇÃO GRAVADA (FILTRO DE TELEFONE)"):
    """PROVA 04 — ligação gravada: secretária eletrônica sobre o escritório, onda da voz andando"""
    fundo = cv2.GaussianBlur(img("F09"), (0, 0), 6) * 0.2

    def fn(tl, f, t, d):
        im = T.camera(fundo, tl / max(d, 4), 1.05, 1.1)
        cv2.rectangle(im, (260, 330), (W - 260, 760), (0.08, 0.08, 0.08), -1); cv2.rectangle(im, (260, 330), (W - 260, 760), (0.35, 0.4, 0.42), 2)
        rotulo(im, tit, 300, 360, 34, (0.75, 0.8, 0.8), ELITE)
        rotulo(im, f"▶ {int(tl // 60):02d}:{int(tl % 60):02d}", W - 470, 360, 34, (0.4, 0.85, 0.4), MONO)
        xs = np.arange(300, W - 300, 9); amp = ENV_VOZ(t + (xs - W / 2) / 900.0)
        for x, av in zip(xs, amp): hh = int(8 + av * 150); cv2.line(im, (int(x), 560 - hh), (int(x), 560 + hh), (0.35, 0.8, 0.45), 4)
        if frase and t >= t_frase:
            rgb, al = texto_rgba(frase, ELITE, 40, (240, 230, 190, 255), W, 200, 1.25)
            im[780:980] = sobre(im[780:980], rgb, al, min(1, (t - t_frase) / 0.5))
        cab_prova(im, n, nome, tl)
        return T.grao(T.vinheta(im, 0.5), f, 0.02)
    plano(t0, fn, "chiado")


def prova_8bits(t0, n, t_palavras):
    """PROVA 05 — tela de 8 bits NOSSA: um urso de pixels segue uma sombra roxa; depois só as duas palavras"""
    def fn(tl, f, t, d):
        lo = np.zeros((90, 160, 3), np.float32)
        if t < t_palavras:
            x = int(8 + min(1, tl / max(1, t_palavras - (t - tl) - 1)) * 96)
            for k in range(3): cv2.rectangle(lo, (0, 70 + k * 6), (160, 70 + k * 6), (0.22, 0.22, 0.22), -1)
            ub = (0.12, 0.28, 0.5); cv2.rectangle(lo, (x, 54), (x + 7, 68), ub, -1); cv2.rectangle(lo, (x + 1, 47), (x + 6, 53), ub, -1)  # urso
            cv2.rectangle(lo, (x + 1, 45), (x + 2, 46), ub, -1); cv2.rectangle(lo, (x + 5, 45), (x + 6, 46), ub, -1)                       # orelhas
            cv2.rectangle(lo, (x + 1, 41), (x + 6, 43), (0.05, 0.05, 0.05), -1)                                                           # cartola
            sx = min(150, x + 24); cv2.rectangle(lo, (sx, 48), (sx + 5, 68), (0.5, 0.12, 0.42), -1); cv2.rectangle(lo, (sx + 1, 42), (sx + 4, 47), (0.5, 0.12, 0.42), -1)
            if x > 70:                                                                                                                  # cinco crianças no chão
                for k in range(5): cv2.rectangle(lo, (112 + k * 9, 66), (118 + k * 9, 68), (0.75, 0.75, 0.75), -1)
        else:
            im = Image.new("RGB", (160, 90)); dd = ImageDraw.Draw(im); fo = ImageFont.load_default()
            dd.text((52, 38), "SALVE-OS", font=fo, fill=(230, 230, 230)); lo = np.asarray(im).astype(np.float32)[..., ::-1] / 255
            if int(t * 2) % 2: lo *= 0.85
        im = cv2.resize(lo, (W, H), interpolation=cv2.INTER_NEAREST)
        cab_prova(im, n, "TELA DE 8 BITS (DESENHO NOSSO)", tl)
        return T.grao(T.vinheta(im, 0.4), f, 0.02)
    plano(t0, fn, "chiado")


def bolo_8bits(t0, t_carro):
    """o joguinho do bolo (desenho NOSSO, 8 bits): o urso entrega bolo; lá fora, na chuva, uma menina chora; o carro roxo"""
    r = np.random.default_rng(5)

    def fn(tl, f, t, d):
        lo = np.zeros((90, 160, 3), np.float32)
        cv2.rectangle(lo, (0, 0), (104, 89), (0.07, 0.05, 0.05), -1)                       # salão
        cv2.rectangle(lo, (104, 0), (106, 89), (0.3, 0.3, 0.3), -1)                         # parede
        for k in range(6):                                                                  # crianças felizes nas mesas
            cx = 14 + (k % 3) * 30; cy = 30 + (k // 3) * 30; c = [(0.2, 0.7, 0.9), (0.8, 0.5, 0.2), (0.3, 0.8, 0.3)][k % 3]
            cv2.rectangle(lo, (cx, cy), (cx + 4, cy + 7), c, -1)
        x = int(20 + 50 * (0.5 + 0.5 * np.sin(tl * 0.9)))                                   # o urso andando devagar
        ub = (0.12, 0.28, 0.5); cv2.rectangle(lo, (x, 50), (x + 7, 64), ub, -1); cv2.rectangle(lo, (x + 1, 43), (x + 6, 49), ub, -1)
        cv2.rectangle(lo, (x + 1, 39), (x + 6, 41), (0.05, 0.05, 0.05), -1)
        for _ in range(25):                                                                 # chuva lá fora
            rx, ry = r.integers(107, 160), int((r.integers(0, 90) + t * 40) % 90); lo[ry:ry + 2, rx] = (0.5, 0.45, 0.4)
        cv2.rectangle(lo, (128, 58), (132, 68), (0.55, 0.55, 0.55), -1); cv2.rectangle(lo, (129, 53), (131, 57), (0.55, 0.55, 0.55), -1)  # a menina
        if t >= t_carro:
            k = min(1, (t - t_carro) / 1.5); cx = int(165 - 40 * k)
            cv2.rectangle(lo, (cx, 60), (cx + 24, 70), (0.5, 0.12, 0.42), -1); cv2.rectangle(lo, (cx + 5, 54), (cx + 18, 60), (0.5, 0.12, 0.42), -1)
        im = cv2.resize(lo, (W, H), interpolation=cv2.INTER_NEAREST)
        cab_prova(im, "06-B", "O JOGUINHO DO BOLO (DESENHO NOSSO)", tl)
        return T.grao(T.vinheta(im, 0.4), f, 0.02)
    plano(t0, fn, "chiado")


def ficha(t0, cab, linhas, fundo=None, escuro=0.18, trans="fusao"):
    """cartão do documentário: cabeçalho e linhas datilografadas sobre uma imagem bem escura"""
    base = (cv2.GaussianBlur(img(fundo), (0, 0), 5) * escuro) if fundo else np.zeros((H, W, 3), np.float32)
    rgb, al = texto_rgba(linhas, ELITE, 52, (235, 228, 210, 255), W, 520, 1.35)

    def fn(tl, f, t, d):
        im = T.camera(base, tl / max(d, 4), 1.02, 1.08)
        s = cab[:int(len(cab) * min(1, tl / 1.0))]
        if s: rotulo(im, s, 120, 220, 40, (0.55, 0.8, 0.95), ELITE)
        im[300:820] = sobre(im[300:820], rgb, al, min(1, max(0, tl - 0.5) / 0.8))
        return T.grao(T.vinheta(im, 0.55), f, 0.025)
    plano(t0, fn, trans)


def prova_foto(t0, n, nome_p, img_n, z=(1.0, 1.1), c0=(0.5, 0.5), c1=None, escuro=1.0):
    def fn(tl, f, t, d):
        im = T.camera(img(img_n), tl / max(d, 4), z[0], z[1], c0, c1, treme=0.3, t=t) * escuro
        im = T.grao(T.vinheta(im, 0.55), f, 0.025); return cab_prova(im, n, nome_p, tl)
    plano(t0, fn, "fusao")


def titulo(t0, trans="corte"):
    rgb, al = texto_rgba(["A CONFISSÃO"], ANTON, 170, (215, 205, 190, 255))
    rgb2, al2 = texto_rgba(["O VIGIA · Nº 22"], ELITE, 40, (150, 150, 150, 255), W, 120)

    def fn(tl, f, t, d):
        im = monitor(T.camera(img("F01"), tl / max(d, 4), 1.08, 1.14) * 0.35, t, f, "F01")
        im = sobre(im, rgb, al, min(1, tl / 0.8)); im[700:820] = sobre(im[700:820], rgb2, al2, min(1, max(0, tl - 0.6) / 0.8))
        return im
    plano(t0, fn, trans)


# ---------------------------------------------------------------- SELOS (carimbos por cima do que estiver na tela)
SELOS = []
COR_SELO = {"CONFERIDO": (95, 150, 95), "FALSO": (45, 45, 205), "OMITIDO": (40, 150, 215)}   # BGR


def selo(t0, tipo, nota=None):
    SELOS.append((t0, tipo, nota))


def desenha_selo(tipo, nota):
    k = ("selo", tipo, nota)
    if k not in C:
        cor = COR_SELO[tipo]; w, h = 900, 330 if nota else 250
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); c4 = (cor[2], cor[1], cor[0], 235)
        d.rectangle((8, 8, w - 8, h - 8), outline=c4, width=10); d.rectangle((26, 26, w - 26, h - 26), outline=c4, width=4)
        f = fonte(STENCIL, 150); d.text(((w - d.textlength(tipo, font=f)) / 2, 34), tipo, font=f, fill=c4)
        if nota: f2 = fonte(ELITE, 46); d.text(((w - d.textlength(nota, font=f2)) / 2, 220), nota, font=f2, fill=c4)
        a_ = np.asarray(im.rotate(-7, expand=True, resample=Image.BICUBIC)).astype(np.float32) / 255
        r = np.random.default_rng(len(tipo)).uniform(0.55, 1.0, a_.shape[:2]).astype(np.float32)   # tinta falhada de carimbo
        a_[..., 3] *= cv2.GaussianBlur(r, (0, 0), 1.2)
        C[k] = (a_[..., 2::-1].copy(), a_[..., 3:4].copy())
    return C[k]


def por_selos(im, t):
    for t0, tipo, nota in SELOS:
        if not (t0 <= t < t0 + 3.4): continue
        rgb, al = desenha_selo(tipo, nota); tl = t - t0
        e = 1.25 - 0.25 * T.suave(tl / 0.12); k = min(1, tl / 0.06) * min(1, (3.4 - tl) / 0.5)
        r2 = cv2.resize(rgb, None, fx=e, fy=e); a2 = cv2.resize(al, None, fx=e, fy=e)[..., None]
        h, w = r2.shape[:2]; y, x = (H - h) // 2 + 120, W - w - 120
        reg = im[y:y + h, x:x + w]; reg[:] = reg * (1 - a2 * 0.92 * k) + r2 * a2 * 0.92 * k
    return im


# ---------------------------------------------------------------- envoltória da voz (para a onda do telefone)
_ENV = {}


def ENV_VOZ(ts):
    if "e" not in _ENV:
        n = int(TOTAL * 100); e = np.zeros(n, np.float32)
        for b, _ in ORDEM:
            x, sr = sf.read(str(NF / f"{b}.wav"), dtype="float32")
            k = sr // 100; m = len(x) // k; r = np.sqrt((x[: m * k].reshape(m, k) ** 2).mean(1)); i = int(T0[b] * 100)
            e[i:i + m] = r[: n - i]
        _ENV["e"] = np.clip(e / (np.percentile(e[e > 0], 95) + 1e-6), 0, 1)
    i = np.clip((np.asarray(ts) * 100).astype(int), 0, len(_ENV["e"]) - 1); return _ENV["e"][i]


def montar():
    preto(0)
    letreiro(0.6, ["Baseado nos jogos Five Nights at Freddy's,", "de Scott Cawthon."], 40)
    # ======================= 00h · abertura
    B = "AFTON_00h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    cam(T0[B] - 0.9, "F01", (1.0, 1.06), trans="chiado")
    cam(A("Cada vez que eu encho"), "F12", (1.0, 1.1))
    cam(A("Vão falar muita coisa"), "F05", (1.0, 1.08))
    cam(A("Monstro é a palavra"), "F06", (1.0, 1.15), (0.6, 0.4))
    cam(A("Então eu vou contar"), "F01", (1.0, 1.08))
    cam(A("Meu nome é William"), "F01", (1.06, 1.18), (0.42, 0.5), (0.4, 0.55))
    preto(DURB[B] + T0[B] + 0.1)
    B = "VIGIA_00h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.3, "F36", (1.0, 1.12), trans="corte")
    cam(A("Em ligações gravadas"), "F09", (1.0, 1.08))
    foto(A("Ele nunca escreveu"), "F34", (1.0, 1.1))
    titulo(A("Hoje ele conta"), "fusao")
    foto(A("Uma coisa antes"), "F14", (1.0, 1.12))
    foto(A("Então presta atenção"), "F14", (1.15, 1.3), (0.5, 0.4), escuro=0.85)
    cam(A("Você é o vigia"), "F09", (1.0, 1.1))

    # ======================= 01h · fita 2
    B = "AFTON_01h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    etiqueta(T0[B] - 2.6, 2, 1)
    cam(T0[B] - 0.3, "F02", (1.0, 1.08))
    cam(A("E a melhor ideia"), "F12", (1.05, 1.15), (0.3, 0.4))
    cam(A("De noite, as travas"), "F08", (1.0, 1.1))
    cam(A("Sabe o que é mais bonito"), "F12", (1.15, 1.3), (0.35, 0.45))
    cam(A("seguro desde que ninguém", ant=1.0), "F02", (1.12, 1.22), (0.55, 0.55))
    B = "VIGIA_01h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.4, "F15", (1.0, 1.1), trans="corte")
    prova_treino(A("Certifique-se de que"), 1, [(A("Certifique-se de que"), "“Certifique-se de que as travas de mola estejam bem presas.”"),
                                                (A("Girar a manivela"), "“Girar a manivela recolhe as peças nas laterais.”"),
                                                (A("Lembre-se de sorrir"), "“Lembre-se de sorrir.”")])
    selo(A("O que a fita do William", ant=1.6), "CONFERIDO")
    foto(A("O que a fita do William"), "F16", (1.0, 1.12))
    foto(A("E quando uma trava solta"), "F17", (1.0, 1.1))
    foto(A("e no centro tem uma pessoa"), "F17", (1.15, 1.3), (0.5, 0.55), escuro=0.85)
    foto(A("Agora pensa no que isso"), "F15", (1.1, 1.25), (0.5, 0.45), escuro=0.8)
    foto(A("Respira devagar. Não"), "F16", (1.15, 1.35), (0.5, 0.5), escuro=0.8)
    foto(A("O funcionário passa o dia"), "F20", (1.0, 1.1), escuro=0.9)
    foto(A("Ele chamou isso de seguro"), "F15", (1.1, 1.2), escuro=0.8)
    selo(fim(B, "Ele chamou isso de seguro") + 0.25, "OMITIDO")
    foto(A("Guarda essa regra"), "F16", (1.3, 1.5), (0.5, 0.5), escuro=0.6)

    # ======================= 02h · fita 3
    B = "AFTON_02h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    etiqueta(T0[B] - 2.6, 3, 2)
    cam(T0[B] - 0.3, "F04", (1.0, 1.08))
    cam(A("O mais velho achava"), "F05", (1.0, 1.1))
    cam(A("Eu nunca proibi"), "F05", (1.12, 1.25), (0.5, 0.45))
    cam(A("os meninos maiores levantaram"), "F04", (1.1, 1.25), (0.45, 0.6))
    B = "VIGIA_02h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.4, "F18", (1.0, 1.1), trans="corte")
    foto(A("Se tem alguma coisa respirando"), "F18", (1.15, 1.3), (0.5, 0.45), escuro=0.8)
    foto(A("E entre uma noite e outra"), "F19", (1.0, 1.12))
    foto(A("Ninguém vem quando ele chora"), "F18", (1.2, 1.4), (0.5, 0.4), escuro=0.85)
    foto(A("No último dia"), "F20", (1.0, 1.1))
    prova_foto(A("encostam a cabeça dele", ant=0.4), 2, "A MORDIDA", "F21", (1.0, 1.06))
    preto(A("A boca fecha", ant=-0.55))
    foto(A("Os jogos nunca dizem"), "F19", (1.0, 1.12))
    foto(A("Quase todos chegam"), "F14", (1.05, 1.15))
    selo(A("Agora repara", ant=1.3), "CONFERIDO", "COM RESSALVA")
    foto(A("Agora repara"), "F22", (1.0, 1.1))
    foto(A("E quando a lição termina"), "F21", (1.1, 1.2), escuro=0.7)
    foto(A("Ele não disse que foi"), "F22", (1.1, 1.2))
    foto(A("Ele fala da própria"), "F22", (1.15, 1.3), (0.5, 0.65), escuro=0.85)
    selo(fim(B, "Como uma peça que deu defeito") + 0.25, "OMITIDO")

    # ======================= 03h · fita 4
    B = "AFTON_03h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    etiqueta(T0[B] - 2.6, 4, 3)
    cam(T0[B] - 0.3, "F09", (1.0, 1.08))
    cam(A("E aí começaram os boatos"), "F05", (1.0, 1.1))
    cam(A("Umas crianças sumiram"), "F06", (1.0, 1.1))
    cam(A("Sabe o que as pessoas"), "F04", (1.05, 1.15))
    cam(A("A pizzaria fechou"), "F06", (1.1, 1.2), (0.62, 0.38))
    cam(A("Eu nunca toquei"), "F06", (1.2, 1.4), (0.62, 0.35))
    B = "VIGIA_03h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    cam(T0[B] - 0.4, "F09", (1.0, 1.1), (0.6, 0.35), trans="corte")
    prova_jornais(A("E nele, recortes"), 3, [A("Primeiro: duas crianças"), A("Depois: são cinco"), A("E então o recorte")])
    selo(fim(B, "Os corpos nunca foram encontrados", 1) + 0.3, "FALSO", "“BOATOS”")
    foto(A("Os pais reclamavam"), "F25", (1.0, 1.1))
    foto(A("E que havia sangue"), "F26", (1.0, 1.08))
    foto(A("Os corpos nunca foram encontrados", 2), "F26", (1.1, 1.3), (0.5, 0.42))
    foto(A("E as crianças continuaram"), "F20", (1.0, 1.1), escuro=0.9)
    prova_telefone(A("Agora escuta o que a empresa"), "03-B", ["“...um aviso de pessoa desaparecida será feito em até 90 dias,", "ou assim que o local tiver sido totalmente limpo,", "alvejado, e os carpetes trocados.”"],
                   A("Ao descobrir que houve"), "GRAVAÇÃO DE BOAS-VINDAS · NOITE 1", "MENSAGEM DA EMPRESA AO VIGIA")
    selo(A("Primeiro se troca", ant=1.2), "CONFERIDO")
    foto(A("Primeiro se troca"), "F23", (1.0, 1.1))
    foto(A("O William não estava sozinho"), "F23", (1.12, 1.25), (0.5, 0.45), escuro=0.85)
    foto(A("Ele disse"), "F24", (1.0, 1.1))
    foto(A("Ele não precisou tocar"), "F24", (1.12, 1.25), (0.55, 0.45))
    foto(A("Ele não disse que não sabia"), "F24", (1.25, 1.4), (0.55, 0.45), escuro=0.8)
    selo(fim(B, "onde elas estavam") + 0.25, "OMITIDO")

    # ======================= 04h · fita 5
    B = "AFTON_04h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    etiqueta(T0[B] - 2.6, 5, 4)
    cam(T0[B] - 0.3, "F07", (1.0, 1.1))
    cam(A("Eles andam à noite"), "F03", (1.0, 1.1))
    cam(A("São só máquinas"), "F10", (1.05, 1.2), (0.25, 0.45))
    B = "VIGIA_04h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    cam(T0[B] - 0.4, "F09", (1.0, 1.1), trans="corte")
    cam(A("Os robôs ficam soltos"), "F02", (1.0, 1.1))
    prova_telefone(A("Se um deles te encontrar"), 4, ["“As únicas partes de você que voltariam a ver a luz do dia", "seriam os seus olhos e os seus dentes.”"], A("As únicas partes"))
    selo(A("Na segunda noite", ant=1.0), "CONFERIDO")
    prova_telefone(A("Na segunda noite"), 4, ["“É impressionante como o corpo humano", "consegue viver sem o lobo frontal, né?”"], A("É impressionante"), "LIGAÇÃO GRAVADA · NOITE 2")
    cam(A("Na quarta noite"), "F10", (1.0, 1.1))
    cam(A("As batidas ficam"), "F10", (1.15, 1.35), (0.22, 0.4))
    preto(fim(B, "E a linha cai") + 0.05)
    foto(A("Agora o que o William"), "F23", (1.0, 1.1), trans="corte")
    foto(A("No segundo jogo, tem uma caixinha"), "F33", (1.0, 1.1))
    anim(A("Se a música parar"), "F33_marionete_v2.mp4", vel=0.75)
    prova_8bits(A("Quando um robô te pega"), 5, A("E aparecem duas palavras", ant=-1.8))
    foto(A("Em outro, a marionete"), "F33", (1.05, 1.2), (0.52, 0.35))
    selo(A("Eles não andam à noite", ant=1.2), "FALSO", "“SÓ MÁQUINAS”")
    cam(A("Eles não andam à noite"), "F07", (1.0, 1.12))
    foto(A("E todo adulto"), "F14", (1.05, 1.2), escuro=0.85)
    cam(A("Inclusive você"), "F09", (1.1, 1.3), (0.5, 0.6))
    preto(A("E tem uma parte disso", ant=0.4), "fusao")
    ficha(A("um engenheiro japonês chamado", ant=1.4), "FORA DO JOGO · 1970", ["Masahiro Mori, engenheiro de robôs.", "“O vale da estranheza”:", "quase humano demais, o carinho vira medo."])
    foto(A("Nos anos 80 as pizzarias"), "F02", (1.0, 1.1), escuro=0.85)
    ficha(A("E por volta de 1990 numa"), "FORA DO JOGO · c. 1990", ["Bandas de robôs das pizzarias", "despidas até o esqueleto de metal", "e vestidas com a pele de outros personagens."], "F16", 0.25)
    foto(A("Aconteceu de verdade"), "F16", (1.05, 1.2), (0.5, 0.45))
    cam(A("É exatamente do que"), "F09", (1.0, 1.08))

    # ======================= 05h · fita 6
    B = "AFTON_05h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    etiqueta(T0[B] - 2.6, 6, 5)
    cam(T0[B] - 0.3, "F11", (1.0, 1.08))
    cam(A("Aí a sala ficou fria"), "F07", (1.05, 1.15))
    cam(A("Eu corri pra sala segura"), "F01", (1.0, 1.1))
    cam(A("Eu achei que dava"), "F01", (1.12, 1.3), (0.62, 0.5))
    cam(A("Lá dentro é apertado"), "F01", (1.3, 1.5), (0.64, 0.5))
    B = "VIGIA_05h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.4, "F27", (1.0, 1.1), trans="corte")
    foto(A("Ele veste a fantasia"), "F28", (1.0, 1.1))
    foto(A("E as travas soltam"), "F28", (1.15, 1.3), (0.5, 0.45), escuro=0.85)
    foto(A("O homem que inventou"), "F28", (1.3, 1.45), (0.5, 0.4), escuro=0.7)
    foto(A("Ele não morreu ali"), "F29", (1.0, 1.1), trans="corte")
    cam(A("A sala segura"), "F01", (1.05, 1.12))
    foto(A("Até que uma atração"), "F30", (1.0, 1.1))
    foto(A("quebra a parede"), "F37", (1.0, 1.12))
    foto(A("E encontra um coelho"), "F29", (1.05, 1.15))
    foto(A("Ele estava vivo"), "F29", (1.25, 1.45), (0.52, 0.3))
    selo(A("E agora o vigia", ant=1.2), "CONFERIDO")
    cam(A("E agora o vigia"), "F05", (1.0, 1.1))
    cam(A("Devagar. Pelos dutos"), "F07", (1.05, 1.18))
    foto(A("Ele aprendeu, em trinta"), "F29", (1.3, 1.6), (0.52, 0.28), escuro=0.85)
    foto(A("No fim da última noite"), "F31", (1.0, 1.1))
    foto(A("Ele disse"), "F29", (1.1, 1.2), escuro=0.7)
    foto(A("Ele voltou para destruir"), "F31", (1.1, 1.25), escuro=0.85)
    selo(fim(B, "o que ele fez") + 0.25, "FALSO")

    # ======================= 06h · o fim do turno
    B = "VIGIA_06h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    foto(T0[B] - 0.4, "F30", (1.0, 1.1), escuro=0.8, trans="corte")
    ficha(A("antes, ele tinha aberto", ant=0.6), "OUTRA EMPRESA · OUTROS ROBÔS", ["Um robô feito para atrair crianças", "com sorvete."], "F23", 0.2)
    foto(A("A filha dele foi a primeira"), "F20", (1.15, 1.3), (0.5, 0.45), escuro=0.7)
    foto(A("O filho mais velho"), "F19", (1.05, 1.15))
    ficha(A("No fim, ele diz"), "O FILHO MAIS VELHO", ["“Pai, sou eu.", "Eu vou te encontrar.”"], "F19", 0.2)
    foto(A("E o sócio"), "F34", (1.0, 1.1))
    foto(A("construiu uma pizzaria inteira"), "F34", (1.12, 1.25), (0.4, 0.5))
    anim(A("ia ter o fogo em tudo"), "F35_incendio.mp4")
    prova_foto(A("Na gravação"), 6, "GRAVAÇÃO FINAL", "F36", (1.0, 1.12))
    bolo_8bits(A("No segundo jogo, existe"), A("Um carro roxo"))
    anim(A("Um carro roxo", ant=-0.9), "F32_chuva_v2.mp4", laco=True, z=(1.0, 1.12))
    selo(A("O William nunca diz", ant=1.3), "CONFERIDO")
    preto(DURB[B] + T0[B] + 0.6)
    B = "AFTON_06h"; A = lambda fr, n=1, ant=0.25: a(B, fr, n, ant)
    cam(T0[B] - 1.2, "F01", (1.0, 1.05), trans="chiado")
    cam(A("Só uma coisa"), "F10", (1.0, 1.08), (0.25, 0.45))
    cam(A("Ela tava assim"), "F10", (1.2, 1.45), (0.22, 0.42))
    cam(A("Eu não vou a lugar"), "F01", (1.08, 1.2), (0.62, 0.5))
    preto(DURB[B] + T0[B] + 0.15)
    letreiro(DURB[B] + T0[B] + 0.9, ["FITA 7 — DATA: HOJE."], 54, MAO, (220, 215, 200, 255))
    B = "VIGIA_06h_fim"
    preto(T0[B] - 0.3, "fusao")
    letreiro(FIM_VOZ + 1.2, ["ÚLTIMO ABRIGO"], 110, ANTON, (200, 200, 200, 255))
    preto(FIM_VOZ + 6.5, "fusao")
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
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g


def tom_ocupado(d):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * 425 * tt) * ((tt % 0.5) < 0.25)
    return T.passa(x.astype(np.float32), 300, 3400) * 0.25


def ventilador(d):
    n = int(d * SR); x = T.passa(T.ruido_rosa(n, 11).astype(np.float32), 80, 900)
    return x * (0.85 + 0.15 * np.sin(2 * np.pi * 6.5 * np.arange(n) / SR)).astype(np.float32)


def som():
    n = int(TOTAL * SR); voz = np.zeros(n, np.float32); ef = np.zeros(n, np.float32)
    for b, _ in ORDEM: por(voz, ler(NF / f"{b}.wav"), T0[b])
    voz = voz / (np.abs(voz).max() or 1) * 0.85
    env = np.sqrt(np.maximum(media(voz ** 2, SR // 5), 0)); env = np.clip(env / (env.max() or 1) * 4, 0, 1)
    # ventilador do escritório, bem baixo, o vídeo inteiro (regra: ambiente só de fundo, nunca alto)
    ef += ventilador(TOTAL) * 0.05
    for b, _ in ORDEM:
        if b.startswith("AFTON"):
            por(ef, T.clique_camera(0.8), T0[b] - 1.3, 0.5)                        # o gravador: play
            por(ef, T.chiado_fita(DURB[b] + 1.2, 0.6), T0[b] - 1.0, 0.35)
            por(ef, T.clique_camera(0.6), T0[b] + DURB[b] + 0.1, 0.4)               # stop
    for t0, tipo, _ in SELOS: por(ef, T.batida_madeira(1, 0.5, 0.8), t0, 0.5)       # carimbo
    try:
        por(ef, tom_ocupado(2.2), fim("VIGIA_04h", "E a linha cai") + 0.15, 0.8)
        t_m = a("VIGIA_05h", "E as travas soltam", ant=-1.2)
        for k in range(6): por(ef, T.clique_camera(0.9), t_m + 0.5 * k, 0.45)       # as molas, uma de cada vez
        por(ef, T.chuva(DURB["AFTON_05h"] + 4, 0.6), T0["AFTON_05h"] - 1, 0.09)
        por(ef, T.chuva(8, 0.6), a("VIGIA_06h", "Do lado de fora, na chuva"), 0.12)
    except KeyError as e: print("aviso som:", e)
    tri = V / "Vigia22_trilha.wav"
    if not tri.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(AQUI / "trilha_v22.py"), str(tri)], check=True)
    mus, sr_m = sf.read(str(tri), dtype="float32", always_2d=True); mus = mus.mean(1)
    if sr_m != SR: mus = np.interp(np.arange(n) * sr_m / SR, np.arange(len(mus)), mus).astype(np.float32)
    mus = np.pad(mus, (0, max(0, n - len(mus))))[:n]
    envl = media(env, SR)
    out = voz + ef * (1 - 0.35 * env) + mus * 0.38 * (1 - 0.55 * np.clip(envl * 1.5, 0, 1))
    a_ = int((FIM_VOZ + 5) * SR); out[a_:] *= np.linspace(1, 0.15, n - a_)
    out += T.ruido_rosa(n, 5).astype(np.float32) * 0.0015                            # nunca silêncio digital
    arq = V / "Vigia22_som.wav"; T.salvar_wav(arq, out / (np.abs(out).max() or 1) * 0.89); return arq


def render(k, nparts, baixa=False):
    nq = int(TOTAL * FPS); passo = nq // nparts + 1; i0, i1 = k * passo, min(nq, (k + 1) * passo)
    arq = V / f"_v22_parte{k}{'_baixa' if baixa else ''}.mp4"
    esc = ["-vf", "scale=960:540"] if baixa else ["-vf", "noise=alls=2:allf=t"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *esc,
                          "-c:v", "libx264", "-preset", "veryfast" if baixa else "medium", "-crf", "24" if baixa else "18",
                          *([] if baixa else ["-tune", "grain"]), "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 600 == 0: print(k, f, i1, flush=True)
    p.stdin.close(); p.wait(); print("fim", k, flush=True)


if __name__ == "__main__":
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
