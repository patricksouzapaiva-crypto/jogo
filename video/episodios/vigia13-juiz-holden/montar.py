"""O Vigia #13 — O JUIZ (Juiz Holden). Rascunho 1 (29/11).
Narração: uma chamada só do Gemini (voz Algenib) → /tmp/claude-0/jh/narracao/tudo.{wav,json} (fora do repo).
Imagens: as ilustrações do usuário (Drive "video juiz holden", gravura sépia/vermelha, o mesmo Juiz em todas) em
/tmp/claude-0/jh/novas; algumas da pasta antiga em /tmp/claude-0/jh/imagens.

Linguagem (ROTEIRO v2): o Juiz sempre de baixo para cima e ocupando o quadro; nunca inteiro no gancho (silhueta antes do
rosto); cada aparição dele tem um tremor grave (sub) + o "tema do Juiz" (violino numa nota só que desafina devagar);
quando ele fala (as frases dele em cartão), a música para. Trocas de imagem por fusão (nunca corte seco), cena >= 4 s.
Som: o fundo nunca para (grave em Mi + vento/chuva), abaixa quando o Vigia fala.
Uso: python3 montar.py [--quadros t1,t2,...] [--so-som]"""
import difflib, json, math, os, re, subprocess, sys, unicodedata, wave
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = Path(__file__).parent
PAINEL = AQUI.parents[1] / "painel"
sys.path.insert(0, str(PAINEL / "ferramentas"))
JH = Path(os.environ.get("JH_TMP", "/tmp/claude-0/jh")); NAR = JH / "narracao"; N = JH / "novas"; V = JH / "imagens"
W, H, FPS, SR = 1920, 1080, 24, 48000
AVATAR = PAINEL / "avatares" / "vigia_hd"; ABRIGO = PAINEL / "cenarios" / "abrigo_16x9.png"
FONTE = str(PAINEL / "fontes" / "IMFellEnglish-400.ttf"); FONTE_I = str(PAINEL / "fontes" / "IMFellEnglish-400-italic.ttf")
FONTE_SC = str(PAINEL / "fontes" / "IMFellEnglishSC-400.ttf")
TEMPO = 0.96            # a narração inteira um pouco mais lenta (o Juiz pede peso)
rng = np.random.default_rng(5)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", s)


def suave(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


# ───────────────────────── roteiro → linhas faladas com pausas ─────────────────────────
def linhas_roteiro():
    t = (AQUI / "ROTEIRO.md").read_text()
    c = t.split("## GANCHO", 1)[1].split("## Títulos", 1)[0]
    out, pre, sec = [], 0.0, "GANCHO"
    for l in c.split("\n")[1:]:
        s = l.strip()
        if s.startswith("## "): pre = max(pre, 1.2); sec = s[3:].split(" (")[0]; continue
        if not s or s.startswith("---"): continue
        if s.startswith("`[pausa longa"): pre = max(pre, 2.4); continue
        if s.startswith("`[pausa"): pre = max(pre, 0.9); continue
        if s.startswith("`"): continue
        out.append({"txt": s, "pre": pre, "sec": sec}); sec = None; pre = 0.0
    return out


def alinhar_linhas(linhas, ws):
    tx, dono = [], []
    for i, l in enumerate(linhas):
        for w in l["txt"].split():
            if norm(w): tx.append(norm(w)); dono.append(i)
    tr = [norm(w[0]) for w in ws]
    sm = difflib.SequenceMatcher(None, tx, tr, autojunk=False)
    mapa = {}
    for b in sm.get_matching_blocks():
        for u in range(b.size): mapa[b.a + u] = b.b + u
    for i, l in enumerate(linhas):
        idx = [k for k in range(len(tx)) if dono[k] == i and k in mapa]
        primeiro = min(k for k in range(len(tx)) if dono[k] == i)
        if not idx: l["ini"] = l["fim"] = None; continue
        k0, k1 = idx[0], idx[-1]
        l["ini"] = ws[mapa[k0]][1] - 0.35 * (k0 - primeiro); l["fim"] = ws[mapa[k1]][2]
        l["pal"] = [(ws[mapa[k]][0], ws[mapa[k]][1], ws[mapa[k]][2]) for k in idx]
    for i, l in enumerate(linhas):   # linha sem nada reconhecido: entre as vizinhas
        if l["ini"] is None:
            l["ini"] = linhas[i - 1]["fim"] + 0.2; l["fim"] = linhas[i + 1]["ini"] - 0.2; l["pal"] = []
    return linhas


def ler_wav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def narracao():
    """corta a gravação entre as linhas (no ponto de menor energia) e põe as pausas do roteiro; devolve voz e linhas
    com os tempos novos (já com o TEMPO aplicado)"""
    ws = json.load(open(NAR / "tudo.json")); x = ler_wav(NAR / "tudo.wav")
    L = alinhar_linhas(linhas_roteiro(), ws)
    env = np.convolve(np.abs(x), np.ones(960) / 960, "same")
    cortes = [0.0]
    for a, b in zip(L, L[1:]):
        i, j = int((a["fim"] - 0.03) * SR), int((max(b["ini"], a["fim"]) + 0.05) * SR)
        cortes.append((i + int(np.argmin(env[i:j]))) / SR if j - i > 4 else (a["fim"] + b["ini"]) / 2)
    cortes.append(len(x) / SR)
    pedacos, t = [], 1.0
    pedacos.append(np.zeros(int(1.0 * SR), np.float32))         # 1 s de chuva antes da primeira palavra
    for k, l in enumerate(L):
        if l["pre"]:
            pedacos.append(np.zeros(int(l["pre"] * SR), np.float32)); t += l["pre"]
        a, b = cortes[k], cortes[k + 1]; seg = x[int(a * SR):int(b * SR)].copy()
        r = int(0.006 * SR); seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
        d = t - a
        l["ini"] += d; l["fim"] += d; l["pal"] = [(w, p + d, q + d) for w, p, q in l["pal"]]
        pedacos.append(seg); t += len(seg) / SR
    voz = np.concatenate(pedacos)
    # mais lento sem mudar o tom
    tmp = JH / "_voz_lin.wav"; salvar(tmp, voz)
    out = JH / "_voz.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"atempo={TEMPO}", "-ar", str(SR), str(out)], check=True)
    voz = ler_wav(out)
    for l in L:
        l["ini"] /= TEMPO; l["fim"] /= TEMPO; l["pal"] = [(w, p / TEMPO, q / TEMPO) for w, p, q in l["pal"]]
    return voz, L


def salvar(p, y):
    y = np.asarray(y, np.float32)
    with wave.open(str(p), "wb") as w:
        ch = 1 if y.ndim == 1 else y.shape[1]
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


# ───────────────────────── imagem ─────────────────────────
_cache = {}


L2 = JH / "lote2"


def _ler(nome):
    for d in (L2, N, V):
        if (d / nome).exists(): return cv2.imread(str(d / nome), cv2.IMREAD_COLOR)
    raise FileNotFoundError(nome)


def recorte(nome):
    """objeto em fundo verde → (BGR float, alfa float); tira o verde que vaza na borda"""
    im = _ler(nome).astype(np.float32) / 255
    hsv = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    verde = ((np.abs(hsv[..., 0] - 60) < 22) & (hsv[..., 1] > 90) & (hsv[..., 2] > 70)).astype(np.float32)
    a = cv2.GaussianBlur(1 - verde, (0, 0), 1.2); a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = np.clip((a - 0.15) / 0.7, 0, 1)
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    im[..., 1] = np.minimum(g, (r + b) / 2 + 0.04)         # tira o verde que respinga
    return im, a[..., None]


def evidencia(obj, escala=0.62):
    """o objeto sobre a mesa da câmara escura (luz vermelha à esquerda), com sombra"""
    fundo = _ler("17_mesa_camera_escura.png").astype(np.float32) / 255
    fundo = cv2.resize(fundo, (int(W * 1.12), int(H * 1.12)), interpolation=cv2.INTER_CUBIC)
    fh, fw = fundo.shape[:2]
    im, a = recorte(obj); h, w = im.shape[:2]; s = min(fh * escala / h, fw * 0.62 / w)
    im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (int(w * s), int(h * s)))[..., None]
    h, w = im.shape[:2]; x, y = (fw - w) // 2 + int(fw * 0.02), (fh - h) // 2
    # luz: quente/vermelha vinda do canto superior esquerdo, cai para a direita
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    luz = (1.15 - 0.55 * (xx / w) - 0.25 * (yy / h))[..., None]
    im = im * luz * np.float32([0.78, 0.86, 1.08])
    sombra = cv2.GaussianBlur(a[..., 0], (0, 0), 18)
    out = fundo.copy(); sx, sy = x + 26, y + 34
    out[sy:sy + h, sx:sx + w] *= (1 - 0.7 * sombra[:fh - sy, :fw - sx])[..., None][:out[sy:sy + h, sx:sx + w].shape[0], :out[sy:sy + h, sx:sx + w].shape[1]]
    out[y:y + h, x:x + w] = out[y:y + h, x:x + w] * (1 - a) + im * a
    return out


REAIS = JH / "reais"


def documento(nome):
    """imagem REAL (foto/pintura de época) inteira, sem cortar, sobre uma cópia dela borrada e escura"""
    im = cv2.imread(str(REAIS / nome), cv2.IMREAD_COLOR).astype(np.float32) / 255
    cw, ch = int(W * 1.12), int(H * 1.12); h, w = im.shape[:2]
    s_cob = max(cw / w, ch / h); fundo = cv2.resize(im, (int(w * s_cob) + 2, int(h * s_cob) + 2))
    y0, x0 = (fundo.shape[0] - ch) // 2, (fundo.shape[1] - cw) // 2
    fundo = cv2.GaussianBlur(fundo[y0:y0 + ch, x0:x0 + cw], (0, 0), 25) * 0.25
    s = min(ch * 0.84 / h, cw * 0.84 / w); fig = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    fh, fw = fig.shape[:2]; x, y = (cw - fw) // 2, (ch - fh) // 2 - int(ch * 0.02)
    sombra = np.zeros((ch, cw), np.float32); sombra[y + 14:y + fh + 14, x + 10:x + fw + 10] = 1
    fundo *= (1 - 0.6 * cv2.GaussianBlur(sombra, (0, 0), 16))[..., None]
    g = cv2.cvtColor(fig, cv2.COLOR_BGR2GRAY)[..., None]                       # cor de arquivo antigo
    fig = fig * 0.45 + g * np.float32([0.62, 0.78, 0.95]) * 0.62
    fundo[y:y + fh, x:x + fw] = fig
    return fundo


def img(nome):
    if nome not in _cache:
        if nome.startswith("ev:"):
            _cache[nome] = evidencia(nome[3:]); return _cache[nome]
        if nome.startswith("doc:"):
            _cache[nome] = documento(nome[4:]); return _cache[nome]
        im = _ler(nome); h, w = im.shape[:2]
        # tira a moldura (daguerreótipos têm borda queimada larga) e corta em 16:9 sem esticar
        DAG = ("32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "43", "44")
        m = int((0.075 if (L2 / nome).exists() and nome[:2] in DAG else 0.025) * w)
        im = im[m:h - m, m:w - m]; h, w = im.shape[:2]
        if w / h > 16 / 9: nw = int(h * 16 / 9); im = im[:, (w - nw) // 2:(w - nw) // 2 + nw]
        else: nh = int(w * 9 / 16); y0 = int((h - nh) * 0.45); im = im[y0:y0 + nh]
        im = cv2.resize(im, (int(W * 1.12), int(H * 1.12)), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        if (L2 / nome).exists() and nome[:2] in ("11", "12", "13", "14", "15", "16"):   # foto realista → sépia do episódio
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
            im = im * 0.35 + g * np.float32([0.55, 0.72, 0.92]) * 0.75
        _cache[nome] = im
    return _cache[nome]


_caps = {}


def quadro_filme(arq, seg_t):
    """quadro do filme de arquivo no tempo seg_t (s); leitura sequencial quando dá (rápido)"""
    if arq not in _caps: _caps[arq] = [cv2.VideoCapture(str(REAIS / arq)), -99.0, None]
    st = _caps[arq]; cap = st[0]; fps = cap.get(cv2.CAP_PROP_FPS) or 24
    if st[2] is None or not (0 <= seg_t - st[1] < 0.6):
        cap.set(cv2.CAP_PROP_POS_MSEC, seg_t * 1000); ok, fr = cap.read(); st[1], st[2] = seg_t, fr if ok else st[2]
    while st[1] + 1 / fps <= seg_t:
        ok, fr = cap.read(); st[1] += 1 / fps
        if not ok: break
        st[2] = fr
    return st[2]


def filme(segs, tl, legenda=None, fonte_txt=None, prog_txt=1.0):
    """segs = [(arquivo, início_s, duração)]: toca um depois do outro (fusão de 0,4 s), em P&B quente, preenchendo 16:9"""
    acc = 0.0
    for k, (arq, ini, dur) in enumerate(segs):
        if tl < acc + dur or k == len(segs) - 1: break
        acc += dur
    fr = quadro_filme(arq, ini + min(tl - acc, dur - 0.05) * 0.85)   # 15 % mais lento: peso
    h, w = fr.shape[:2]; nh = int(w * 9 / 16); y0 = (h - nh) // 2
    fr = cv2.resize(fr[max(0, y0):y0 + nh], (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    g = np.clip((g - 0.06) * 1.15, 0, 1) ** 1.1
    im = g[..., None] * np.float32([0.8, 0.9, 1.02]) * 1.12
    if tl - acc < 0.4 and k > 0: im *= 0.4 + 0.6 * (tl - acc) / 0.4               # respiro entre trechos
    if legenda or fonte_txt: im = legendar(im, legenda, fonte_txt, prog_txt)
    return im


def legendar(im, frase=None, fonte_txt=None, prog=1.0):
    pil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pil)
    if frase:
        ft = fonte(FONTE_I, 62); pal = frase.split(); n = int(round(len(pal) * min(1, prog * 1.05)))
        linhas, cur = [], ""
        for w_ in pal:
            tst = (cur + " " + w_).strip()
            if d.textlength(tst, font=ft) > W * 0.8 and cur: linhas.append(cur); cur = w_
            else: cur = tst
        linhas.append(cur); y = H - 90 - len(linhas) * 66; k = 0
        faixa = np.zeros((H, W), np.float32); faixa[int(y) - 30:] = 1; faixa = cv2.GaussianBlur(faixa, (0, 0), 40)
        im = im * (1 - 0.6 * faixa[..., None])
        for l in linhas:
            vis = " ".join(l.split()[:max(0, n - k)]); k += len(l.split())
            d.text(((W - d.textlength(l, font=ft)) / 2, y), vis, font=ft, fill=(236, 226, 204, 255)); y += 66
    if fonte_txt:
        fa = fonte(FONTE_SC, 34); d.text((W - 80 - d.textlength(fonte_txt, font=fa), 70), fonte_txt, font=fa, fill=(236, 224, 200, 235))
    arr = np.asarray(pil).astype(np.float32) / 255
    return im * (1 - arr[..., 3:4]) + arr[..., 2::-1] * arr[..., 3:4]


def revelar(t, t0, retrato="25_retrato_final.png", dur=7.0):
    """câmara escura: a placa na bandeja, sob a luz vermelha; o rosto do Juiz aparece devagar na placa"""
    if "_rev" not in _cache:
        fundo = img("ev:20_bandeja_revelacao.png").copy(); fh, fw = fundo.shape[:2]
        pl, pa = recorte("21_placa_fotografica.png"); ys, xs = np.where(pa[..., 0] > 0.5)
        pl = pl[ys.min():ys.max(), xs.min():xs.max()]; pa = pa[ys.min():ys.max(), xs.min():xs.max()]
        pw = int(fw * 0.36); ph = int(pw * pl.shape[0] / pl.shape[1])
        pl = cv2.resize(pl, (pw, ph)); pa = cv2.resize(pa, (pw, ph))[..., None]
        x, y = (fw - pw) // 2 + int(fw * 0.02), (fh - ph) // 2 - int(fh * 0.02)
        r = _ler(retrato).astype(np.float32) / 255; rh, rw = r.shape[:2]
        r = r[int(rh * 0.05):int(rh * 0.85), int(rw * 0.2):int(rw * 0.8)]
        r = cv2.resize(r, (int(pw * 0.88), int(ph * 0.84)))
        _cache["_rev"] = (fundo, pl, pa, x, y, r)
    fundo, pl, pa, x, y, r = _cache["_rev"]
    p = suave((t - t0 - 0.8) / dur)
    placa = pl * 0.85
    g = cv2.cvtColor(r, cv2.COLOR_BGR2GRAY)
    imagem = (1 - g) * 0.9                                     # negativo de vidro: escurece onde há luz
    ry, rx = (pl.shape[0] - r.shape[0]) // 2, (pl.shape[1] - r.shape[1]) // 2
    placa[ry:ry + r.shape[0], rx:rx + r.shape[1]] *= (1 - p * imagem[..., None] * 0.92)
    # ondinha do líquido
    off = int(2 * math.sin(t * 2.3)); out = fundo.copy(); ph_, pw_ = placa.shape[:2]
    out[y + off:y + off + ph_, x:x + pw_] = out[y + off:y + off + ph_, x:x + pw_] * (1 - pa) + placa * np.float32([0.62, 0.7, 1.0]) * pa
    fh, fw = out.shape[:2]; z = 1.0 + 0.18 * suave((t - t0) / (dur + 3))
    vw, vh = fw / 1.12 / z, fh / 1.12 / z; cx, cy = x + pw_ / 2, y + ph_ / 2; s = W / vw
    M = np.float32([[s, 0, -(cx - vw / 2) * s], [0, s, -(cy - vh / 2) * s]])
    return cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def camera(nome, p, z0, z1, c0, c1, tremor=0.0, t=0.0):
    """p 0..1 ao longo do plano; z = zoom; c = centro (x, y) normalizado; tremor = mão na câmera"""
    src = img(nome); sh, sw = src.shape[:2]
    # 29/11 (1ª folha): os movimentos escritos no PLANO cortavam o rosto (só o queixo, só o casaco). Aqui eles são
    # amaciados: o zoom e o deslocamento valem 45 % do escrito, e o quadro nunca perde o rosto inteiro.
    z0, z1 = 1 + (z0 - 1) * 0.45, 1 + (z1 - 1) * 0.45
    c0 = (0.5 + (c0[0] - 0.5) * 0.45, 0.5 + (c0[1] - 0.5) * 0.45); c1 = (0.5 + (c1[0] - 0.5) * 0.45, 0.5 + (c1[1] - 0.5) * 0.45)
    e = suave(p) * 0.85 + p * 0.15
    z = z0 + (z1 - z0) * e
    cx = (c0[0] + (c1[0] - c0[0]) * e) * sw; cy = (c0[1] + (c1[1] - c0[1]) * e) * sh
    cx += math.sin(t * 0.7) * 3 + tremor * rng.normal(0, 1); cy += math.cos(t * 0.53) * 2 + tremor * rng.normal(0, 1)
    vw, vh = sw / 1.12 / z, sh / 1.12 / z
    cx = min(max(cx, vw / 2), sw - vw / 2); cy = min(max(cy, vh / 2), sh - vh / 2)
    s = W / vw
    M = np.float32([[s, 0, -(cx - vw / 2) * s], [0, s, -(cy - vh / 2) * s]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# grão de filme (pré-calculado), vinheta, poeira
GRAO = [cv2.GaussianBlur(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 0.7) for _ in range(12)]
yy, xx = np.mgrid[0:H, 0:W]
VINHETA = (1 - 0.62 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).clip(0.15, 1).astype(np.float32)[..., None]
del yy, xx


def pos(im, f, t, flick=1.0):
    g = cv2.resize(GRAO[f % 12], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    im = im * VINHETA * (1 + 0.025 * flick * math.sin(t * 13.7) * math.sin(t * 5.3)) + g * 0.035
    if rng.random() < 0.06:   # risco/poeira de película
        x = int(rng.integers(0, W)); cv2.line(im, (x, 0), (x + int(rng.integers(-30, 30)), H), (0.85, 0.82, 0.75), 1)
    return im


def chuva(im, t, forca=1.0):
    lay = np.zeros((H, W), np.float32); r = np.random.default_rng(int(t * 24))
    for _ in range(int(260 * forca)):
        x, y = r.integers(-200, W), r.integers(-100, H); L = r.integers(30, 90)
        cv2.line(lay, (int(x), int(y)), (int(x + L * 0.25), int(y + L)), 0.5, 1)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8)
    return im + lay[..., None] * 0.35 * forca


def brasas(im, t, n=60):
    out = im.copy(); r = np.random.default_rng(7)
    for k in range(n):
        x0, v, f = r.uniform(0, W), r.uniform(40, 120), r.uniform(0, 10)
        y = H - ((t * v + f * 200) % (H + 100)); x = x0 + 30 * math.sin(t * 1.3 + k)
        cv2.circle(out, (int(x), int(y)), int(r.integers(1, 3)), (0.25, 0.55, 1.0), -1)
    return out * 0.85 + cv2.GaussianBlur(out, (0, 0), 3) * 0.25


_fontes = {}


def fonte(p, tam):
    if (p, tam) not in _fontes: _fontes[(p, tam)] = ImageFont.truetype(p, tam)
    return _fontes[(p, tam)]


def cartao(linhas_txt, prog, fundo=None, tam=62, autor=None, ital=True, cor=(232, 222, 200), centro=True):
    """frase em cartão: as palavras aparecem conforme prog (0..1); fundo = imagem escurecida e desfocada"""
    base = np.zeros((H, W, 3), np.float32) + np.float32([0.03, 0.035, 0.05]) if fundo is None else \
        cv2.GaussianBlur(fundo, (0, 0), 7) * 0.32
    pil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pil)
    ft = fonte(FONTE_I if ital else FONTE, tam)
    # quebra
    todas = []
    for bloco in linhas_txt:
        pal = bloco.split(); cur = ""
        for w in pal:
            tst = (cur + " " + w).strip()
            if d.textlength(tst, font=ft) > W * 0.72 and cur: todas.append(cur); cur = w
            else: cur = tst
        todas.append(cur); todas.append("")
    todas = todas[:-1]
    total = sum(len(l.split()) for l in todas); mostrar = int(round(total * min(1, prog * 1.05))) if prog < 1 else total
    alt = len(todas) * tam * 1.35; y = H / 2 - alt / 2 - (30 if autor else 0); k = 0
    for l in todas:
        ws_ = l.split(); vis = []
        for w in ws_:
            if k < mostrar: vis.append(w)
            k += 1
        txt = " ".join(vis)
        x = (W - d.textlength(l, font=ft)) / 2 if centro else W * 0.14
        d.text((x, y), txt, font=ft, fill=cor + (255,)); y += tam * 1.35
    if autor and prog > 0.6:
        fa = fonte(FONTE_SC, 44); a = int(255 * suave((prog - 0.6) / 0.3))
        d.text(((W - d.textlength(autor, font=fa)) / 2, y + 30), autor, font=fa, fill=(176, 60, 48, a))
    arr = np.asarray(pil).astype(np.float32) / 255
    al = arr[..., 3:4]; rgb = arr[..., 2::-1]
    return base * (1 - al) + rgb * al


def titulo(im, txt, p):
    if p <= 0: return im
    pil = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pil); ft = fonte(FONTE_SC, 150)
    a = int(255 * suave(p / 0.25) * (1 - suave((p - 0.8) / 0.2)))
    sp = 6 + 10 * p; x = W / 2 - (d.textlength(txt, font=ft) + sp * (len(txt) - 1)) / 2
    for ch in txt:
        d.text((x, H * 0.70), ch, font=ft, fill=(236, 226, 204, a)); x += d.textlength(ch, font=ft) + sp
    arr = np.asarray(pil).astype(np.float32) / 255
    return im * (1 - arr[..., 3:4]) + arr[..., 2::-1] * arr[..., 3:4]


# o Vigia no abrigo
_ab = None; _pose = {}


def vigia(t, pose, t0):
    global _ab
    if _ab is None:
        a = cv2.imread(str(ABRIGO)); _ab = cv2.resize(a, (int(W * 1.1), int(H * 1.1))).astype(np.float32) / 255
    if pose not in _pose:
        p = Image.open(AVATAR / f"{pose}.png").convert("RGBA"); s = 980 / p.height
        p = p.resize((int(p.width * s), 980), Image.LANCZOS); _pose[pose] = np.asarray(p).astype(np.float32) / 255
    z = 1.0 + 0.05 * suave((t - t0) / 14)
    ah, aw = _ab.shape[:2]; vw, vh = W / z, H / z; x0, y0 = (aw - vw) / 2, (ah - vh) / 2
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    fundo = cv2.warpAffine(_ab, M, (W, H), flags=cv2.INTER_LINEAR) * (0.55 + 0.05 * math.sin(t * 7.1) * math.sin(t * 3.3))
    av = _pose[pose]; ph, pw = av.shape[:2]; resp = 1 + 0.005 * math.sin((t - t0) * 1.7)
    av2 = cv2.resize(av, (int(pw * resp), int(ph * resp))); ph, pw = av2.shape[:2]
    x, y = W // 2 - pw // 2, H - ph + 40
    im = fundo.copy(); ys, xs = max(0, y), max(0, x); ye, xe = min(H, y + ph), min(W, x + pw)
    a = av2[ys - y:ye - y, xs - x:xe - x]; al = a[..., 3:4]
    im[ys:ye, xs:xe] = im[ys:ye, xs:xe] * (1 - al) + a[..., 2::-1] * al * 0.92
    return im


# ───────────────────────── o plano do episódio ─────────────────────────
# (frase-âncora, tipo, parâmetros). Tipos: "img" (nome, z0, z1, (cx,cy) início, (cx,cy) fim, extras),
# "vigia" (pose), "cartao" (linhas, autor, fundo), "preto". extras: juiz (tremor + tema), chuva, brasas, escuro
# (abre do escuro), mudo (a música para nesta linha), titulo.
J = {"juiz": True}
PLANO = [
    # GANCHO
    ("Texas. Mil oitocentos", "img", ("02_tenda_na_tempestade.png", 1.0, 1.18, (0.5, 0.5), (0.56, 0.6), {"chuva": 1.0})),
    ("Aí a lona da entrada", "img", ("15_entrada_tenda_v4.png", 1.0, 1.3, (0.5, 0.55), (0.66, 0.35), {"chuva": 0.4, "escuro": 5.0, **J})),
    ("Enorme. Mais de dois", "img", ("14_estatura_juiz.png", 1.0, 1.25, (0.55, 0.55), (0.62, 0.12), J)),
    ("Ele levanta a mão", "img", ("12_entrada_tenda_v2.png", 1.0, 1.15, (0.6, 0.5), (0.45, 0.45), {})),
    ("Alguém grita para enforcar", "img", ("05_multidao_na_tenda.png", 1.25, 1.45, (0.75, 0.4), (0.65, 0.35), {"tremor": 3.0})),
    ("Minutos depois", "img", ("07_juiz_no_salao.png", 1.1, 1.25, (0.5, 0.65), (0.55, 0.35), J)),
    ("E ele responde que nunca", "img", ("23_sorriso_do_juiz.png", 1.0, 1.4, (0.5, 0.6), (0.55, 0.5), {"mudo": True, **J})),
    ("Repara. Ele não ganhou", "img", ("36_pulpito_abandonado.png", 1.0, 1.2, (0.5, 0.55), (0.52, 0.5), {})),
    ("Ele entrou numa sala", "img", ("11_entrada_tenda_v1.png", 1.15, 1.0, (0.35, 0.5), (0.5, 0.5), {})),
    ("Esse é o Juiz Holden", "img", ("25_retrato_final.png", 1.0, 1.2, (0.5, 0.7), (0.5, 0.42), {"titulo": "JUIZ HOLDEN", **J})),
    ("O crítico Harold Bloom", "cartao", (["“A figura mais assustadora de toda a literatura americana.”"], "HAROLD BLOOM", "10_meridiano_de_sangue.png")),
    ("E, até o fim deste", "img", ("15_arconte_no_trono.png", 1.0, 1.2, (0.5, 0.65), (0.5, 0.3), {})),
    ("Mas a pior parte", "revelar", ("25_retrato_final.png",)),
    # O VIGIA
    ("Boa noite. Eu sou o Vigia", "vigia", ("c_falando",)),
    ("Hoje é sobre uma coisa", "vigia", ("s_encarando",)),
    # 1
    ("Em mil oitocentos e quarenta e nove, um jovem", "img", ("07_mapa_fronteira.png", 1.0, 1.25, (0.6, 0.5), (0.45, 0.55), {})),
    ("Anos depois, ele escreveu", "img", ("02_my_confession.png", 1.0, 1.25, (0.5, 0.5), (0.52, 0.4), {})),
    ("Um homem de tamanho gigantesco", "cartao", (["“a man of gigantic size… destitute of hair and all expression”",
                                                    "um homem de tamanho gigantesco… sem pelo e sem expressão nenhuma"], "SAMUEL CHAMBERLAIN, MY CONFESSION", "02_my_confession.png")),
    ("De longe, o homem mais instruído", "img", ("doc:Judge_Holden_Chamberlain.webp", 1.0, 1.3, (0.5, 0.5), (0.42, 0.4), {"legenda": "O JUIZ HOLDEN, AQUARELA DE SAMUEL CHAMBERLAIN, QUE ESTEVE NO BANDO", **J})),
    ("E Chamberlain escreveu", "img", ("14_retrato_sem_chapeu.png", 1.1, 1.3, (0.5, 0.45), (0.5, 0.33), J)),
    ("E tem mais uma coisa no relato", "img", ("06_lanterna.png", 1.25, 1.05, (0.6, 0.5), (0.55, 0.45), {})),
    ("Perto de uma cidade chamada", "img", ("42_mapa_alfinetes_adaga.png", 1.0, 1.3, (0.5, 0.5), (0.4, 0.42), {})),
    ("Essa é a única fonte", "img", ("01_deserto_fogueira.png", 1.0, 1.15, (0.45, 0.5), (0.4, 0.4), {})),
    ("Cento e trinta anos", "img", ("10_meridiano_de_sangue.png", 1.0, 1.2, (0.5, 0.5), (0.5, 0.6), {})),
    # 2
    ("No livro, o bando conhece", "img", ("13_pegadas_no_deserto.png", 1.0, 1.15, (0.3, 0.6), (0.6, 0.4), {})),
    ("E, no meio do nada", "img", ("43_rocha_deserto.png", 1.0, 1.25, (0.5, 0.5), (0.5, 0.55), {})),
    ("Sem cavalo. Sem água", "img", ("33_juiz_sentado_rocha.png", 1.0, 1.5, (0.5, 0.5), (0.55, 0.45), J)),
    ("Ele se junta a eles", "img", ("10_encontro_com_cavaleiros.png", 1.25, 1.05, (0.3, 0.5), (0.5, 0.5), {})),
    ("E ali, no meio do deserto", "img", ("11_desfiladeiro_vulcanico.png", 1.0, 1.2, (0.5, 0.55), (0.45, 0.4), {"brasas": 30})),
    ("E com essa pólvora", "img", ("ev:27_esfera_chumbo_enxofre.png", 1.0, 1.25, (0.5, 0.5), (0.45, 0.5), {})),
    ("Quem conta essa história", "img", ("16_fossil_na_fogueira.png", 1.2, 1.05, (0.25, 0.75), (0.5, 0.6), {"brasas": 40})),
    ("Ninguém sabe de onde ele veio", "img", ("32_juiz_de_costas_deserto.png", 1.0, 1.35, (0.5, 0.55), (0.55, 0.35), J)),
    ("Repara no que aconteceu", "img", ("25_retrato_final.png", 1.0, 1.25, (0.5, 0.6), (0.5, 0.42), {})),
    # 3
    ("O Juiz carrega um caderno", "img", ("18_caderno_e_passaro.png", 1.0, 1.2, (0.35, 0.4), (0.3, 0.35), {})),
    ("Ele copia com uma precisão", "img", ("Cena_18B_Caderno_Artefato.jpg", 1.0, 1.25, (0.5, 0.5), (0.68, 0.4), {})),
    ("Um dos homens do bando pergunta", "img", ("34_juiz_fogueira.png", 1.0, 1.15, (0.5, 0.6), (0.5, 0.45), {"brasas": 40})),
    ("Tudo o que existe na criação", "cartao", (["“Tudo o que existe na criação sem o meu conhecimento… existe sem o meu consentimento.”"], "O JUIZ", "14_retrato_sem_chapeu.png", {"mudo": True, **J})),
    ("Lê de novo", "img", ("14_retrato_sem_chapeu.png", 1.3, 1.65, (0.5, 0.33), (0.5, 0.3), {})),
    ("A liberdade dos pássaros", "cartao", (["“A liberdade dos pássaros é um insulto para mim.”"], "O JUIZ", "18_caderno_e_passaro.png", {"mudo": True})),
    ("Ele diz que o homem só", "img", ("15_arconte_no_trono.png", 1.0, 1.25, (0.5, 0.8), (0.5, 0.35), {})),
    ("Pensa nisso", "img", ("24_juiz_na_cidade_em_chamas.png", 1.0, 1.3, (0.5, 0.45), (0.5, 0.0), {"brasas": 70, **J})),
    ("E o que não cabe no caderno", "img", ("18_caderno_e_passaro.png", 1.4, 1.6, (0.55, 0.65), (0.55, 0.62), {})),
    # 4
    ("À noite, em volta da fogueira", "img", ("34_juiz_fogueira.png", 1.15, 1.4, (0.5, 0.55), (0.55, 0.4), {"brasas": 60, **J})),
    ("Não faz diferença o que", "filme", ([("somme.mp4", 1520.0, 5.5), ("SanPietroRawCameraFootage.mp4", 706.0, 6.0)],
        "“Não faz diferença o que os homens pensam da guerra. A guerra perdura. É o mesmo que perguntar o que os homens pensam da pedra.”",
        "BATALHA DO SOMME, 1916  ·  SAN PIETRO, 1943", {"mudo": True, "guerra": True})),
    ("A guerra sempre esteve aqui", "filme", ([("SanPietroRawCameraFootage.mp4", 580.0, 4.0), ("SanPietroRawCameraFootage.mp4", 585.0, 6.0)],
        "“A guerra sempre esteve aqui. Antes do homem existir, a guerra já esperava por ele.”", "SAN PIETRO, ITÁLIA, 1943", {"mudo": True, "guerra": True})),
    ("E o McCarthy deixou", "img", ("17_cranio_fossil.png", 1.0, 1.15, (0.45, 0.5), (0.4, 0.5), {})),
    ("Antes da história começar", "img", ("doc:Bodo_NMNH.jpg", 1.0, 1.25, (0.5, 0.5), (0.5, 0.45), {"legenda": "CRÂNIO DE BODO, ETIÓPIA (RÉPLICA, SMITHSONIAN)"})),
    ("Trezentos mil anos. Antes", "img", ("09_cranio.png", 1.0, 1.35, (0.55, 0.5), (0.6, 0.45), {})),
    ("E então o Juiz diz", "img", ("15_arconte_no_trono.png", 1.0, 1.1, (0.5, 0.6), (0.5, 0.5), {})),
    ("A guerra é Deus", "cartao", (["A GUERRA É DEUS."], None, "15_arconte_no_trono.png", {"mudo": True, "grande": True, **J})),
    ("E ele completa", "img", ("37_balanca_quebrada.png", 1.0, 1.25, (0.5, 0.55), (0.48, 0.5), {})),
    ("Repara. Ele não está dizendo", "filme", ([("SanPietroRawCameraFootage.mp4", 1448.0, 7.0), ("SanPietroRawCameraFootage.mp4", 1466.0, 6.0),
        ("SanPietroRawCameraFootage.mp4", 920.0, 8.0)], None, "SAN PIETRO, ITÁLIA, 1944", {})),
    ("Ele não está pregando", "img", ("08_martelo_e_biblia.png", 1.0, 1.25, (0.45, 0.5), (0.5, 0.55), {})),
    ("E quem sabe ler esses ossos", "img", ("04_montagem_cranio_v2.png", 1.0, 1.25, (0.5, 0.5), (0.6, 0.4), {})),
    ("É por isso que o bando segue", "img", ("09_vila_em_chamas.png", 1.25, 1.05, (0.25, 0.4), (0.4, 0.45), {"brasas": 50})),
    ("Ele não é um homem que faz", "img", ("24_juiz_na_cidade_em_chamas.png", 1.0, 1.4, (0.5, 0.5), (0.5, 0.0), {"brasas": 90, **J})),
    # 5
    ("Tem uma cena no livro", "img", ("12_ponte_na_neblina.png", 1.0, 1.15, (0.5, 0.5), (0.6, 0.45), {})),
    ("Numa cidade do México", "img", ("Cena_12A_Ponte_Silhueta.jpg", 1.0, 1.2, (0.5, 0.5), (0.55, 0.45), {})),
    ("Paga mais do que valem", "img", ("ev:28_sapato_moeda.png", 1.05, 1.3, (0.6, 0.5), (0.68, 0.55), {})),
    ("Aí o Juiz caminha", "img", ("12_ponte_na_neblina.png", 1.2, 1.5, (0.65, 0.5), (0.3, 0.7), {})),
    ("Ele não ganha nada com isso", "img", ("23_sorriso_do_juiz.png", 1.2, 1.5, (0.52, 0.4), (0.52, 0.32), J)),
    ("E, nessa mesma cidade", "img", ("13_pegadas_no_deserto.png", 1.0, 1.2, (0.4, 0.6), (0.3, 0.75), {})),
    ("No dia seguinte, uma menina", "img", ("41_sapato_rio.png", 1.0, 1.3, (0.5, 0.5), (0.6, 0.6), {})),
    # 6
    ("O bando de Glanton", "img", ("40_campo_batalha_v3.png", 1.0, 1.2, (0.5, 0.55), (0.45, 0.5), {})),
    ("O Juiz… sobrevive", "img", ("19_campo_de_batalha.png", 1.4, 2.0, (0.5, 0.5), (0.505, 0.48), J)),
    ("E ele vai atrás dos que restaram", "img", ("42_mapa_alfinetes_adaga.png", 1.2, 1.0, (0.6, 0.55), (0.5, 0.5), {})),
    ("O Kid, o garoto", "img", ("01_silhueta_no_deserto.png", 1.2, 1.0, (0.3, 0.55), (0.45, 0.5), {})),
    ("Mais tarde, o Kid acaba preso", "img", ("06_lanterna.png", 1.0, 1.2, (0.5, 0.5), (0.58, 0.5), {})),
    ("O Juiz. Sorrindo", "img", ("23_sorriso_do_juiz.png", 1.0, 1.25, (0.5, 0.65), (0.5, 0.45), J)),
    ("Mil oitocentos e setenta e oito", "img", ("20_salao_porta_entreaberta.png", 1.0, 1.15, (0.5, 0.5), (0.5, 0.45), {})),
    ("E, encostado no balcão", "img", ("07_juiz_no_salao.png", 1.0, 1.3, (0.5, 0.7), (0.55, 0.3), J)),
    ("O Kid envelheceu trinta", "img", ("ev:30_relogio_ampulheta.png", 1.0, 1.3, (0.5, 0.5), (0.62, 0.5), {})),
    ("E o Juiz fala com ele", "img", ("21_danca_do_juiz.png", 1.0, 1.15, (0.5, 0.5), (0.5, 0.42), {})),
    ("E aqui o livro empilha", "img", ("ev:31_violino_garrafa.png", 1.0, 1.25, (0.45, 0.5), (0.4, 0.45), {})),
    ("Os estudiosos têm três", "img", ("04_rosto_do_juiz_na_tenda.png", 1.0, 1.15, (0.5, 0.6), (0.5, 0.45), {})),
    ("Pra outros, ele é uma ideia", "img", ("doc:Bison_skull_pile_edit.jpg", 1.0, 1.2, (0.5, 0.5), (0.5, 0.42), {"legenda": "CRÂNIOS DE BISÃO EMPILHADOS, EUA, SÉC. XIX"})),
    ("E pra outros… ele é outra", "img", ("15_arconte_no_trono.png", 1.0, 1.6, (0.5, 0.7), (0.5, 0.18), J)),
    ("E é por isso que ele assusta", "img", ("24_juiz_na_cidade_em_chamas.png", 1.2, 1.0, (0.5, 0.3), (0.5, 0.5), {"brasas": 60})),
    # 7
    ("Naquela noite, o Kid sai", "img", ("44_porta_meteoro.png", 1.0, 1.3, (0.45, 0.5), (0.38, 0.5), {})),
    ("E o Juiz está lá dentro", "img", ("04_rosto_do_juiz_na_tenda.png", 1.15, 1.35, (0.5, 0.5), (0.53, 0.3), {"escuro": 3.0, **J})),
    ("Mais tarde, dois homens", "img", ("44_porta_meteoro.png", 1.15, 1.5, (0.42, 0.5), (0.42, 0.5), {})),
    ("A última página", "img", ("35_juiz_dancando.png", 1.0, 1.25, (0.5, 0.5), (0.55, 0.42), {"tema": True})),
    ("Ele nunca dorme, ele diz", "cartao", (["“Ele nunca dorme, ele diz. Ele diz que nunca vai morrer.",
                                            "Ele dança na luz e na sombra, e é um grande favorito.”"], "CORMAC McCARTHY, MERIDIANO DE SANGUE", "35_juiz_dancando.png", {"mudo": True})),
    ("Ele não foi punido", "img", ("21_danca_do_juiz.png", 1.0, 1.2, (0.5, 0.55), (0.5, 0.5), J)),
    # FECHO
    ("Eu te disse no começo", "vigia", ("s_encarando",)),
    ("Mas o relato do Chamberlain", "img", ("02_my_confession.png", 1.1, 1.35, (0.5, 0.45), (0.55, 0.42), {})),
    ("O livro só deu a ele", "img", ("25_retrato_final.png", 1.0, 1.25, (0.5, 0.65), (0.5, 0.4), J)),
    ("O Juiz Holden não assusta", "vigia", ("c_falando",)),
    ("Tudo o que existe sem o conhecimento", "img", ("06_montagem_mapa_v4.png", 1.0, 1.2, (0.5, 0.5), (0.45, 0.45), {})),
    ("Inclusive você", "img", ("14_retrato_sem_chapeu.png", 1.6, 2.4, (0.5, 0.31), (0.5, 0.3), {"mudo": True, **J})),
    ("Eu sou o Vigia. Boa noite", "vigia", ("s_sorriso_sombrio",)),
]
FUSAO = 0.8


def construir():
    voz, L = narracao()
    txts = [norm(l["txt"]) for l in L]
    planos = []
    for frase, tipo, par in PLANO:
        alvo = norm(frase); k = next((i for i, t in enumerate(txts) if t.startswith(alvo)), None)
        if k is None: k = next(i for i, t in enumerate(txts) if alvo in t)
        l = L[k]; t0 = l["ini"] - 0.35
        if not l["txt"].startswith(frase.split()[0]):   # âncora no meio da linha: a palavra
            ws = [w for w in l["pal"] if norm(w[0]) == norm(frase.split()[0])]
            if ws: t0 = ws[0][1] - 0.25
        planos.append({"t": t0, "tipo": tipo, "par": par, "linha": k})
    planos.sort(key=lambda p: p["t"])
    # cena >= 4 s: se um plano duraria menos, o próximo espera
    for a, b in zip(planos, planos[1:]):
        if b["t"] - a["t"] < 4.0: b["t"] = a["t"] + 4.0
    dur = len(voz) / SR + 4.5
    for i, p in enumerate(planos): p["fim"] = planos[i + 1]["t"] + FUSAO if i + 1 < len(planos) else dur
    # cartões: a frase dita (com tempos) e o fim da linha
    for p in planos:
        l = L[p["linha"]]; p["l_ini"], p["l_fim"] = l["ini"], l["fim"]
    return voz, L, planos, dur


def render_plano(p, t, f):
    tl = t - p["t"]; d = p["fim"] - p["t"]; prog = min(1.0, max(0.0, tl / d))
    tipo, par = p["tipo"], p["par"]
    if tipo == "img":
        nome, z0, z1, c0, c1, ex = par
        im = camera(nome, prog, z0, z1, c0, c1, ex.get("tremor", 0.0) + (2.5 * math.exp(-tl * 2.2) if ex.get("juiz") else 0), t)
        if ex.get("escuro"): im = im * (0.08 + 0.92 * suave(tl / ex["escuro"]))
        if ex.get("chuva"): im = chuva(im, t, ex["chuva"])
        if ex.get("brasas"): im = brasas(im, t, ex["brasas"])
        if ex.get("titulo"): im = titulo(im, ex["titulo"], (tl - 1.5) / 5.0)
        if ex.get("legenda"): im = legendar(im, None, ex["legenda"])
        return im
    if tipo == "filme":
        segs, frase, fonte_txt, ex = par
        pr = (t - p["l_ini"]) / max(0.5, p["l_fim"] - p["l_ini"])
        return filme(segs, tl, frase, fonte_txt, pr)
    if tipo == "vigia":
        return vigia(t, par[0], p["t"])
    if tipo == "revelar":
        return revelar(t, p["t"], par[0])
    if tipo == "cartao":
        linhas, autor, fundo = par[:3]; ex = par[3] if len(par) > 3 else {}
        pr = (t - p["l_ini"]) / max(0.5, p["l_fim"] - p["l_ini"])
        fim_img = camera(fundo, prog, 1.05, 1.15, (0.5, 0.5), (0.5, 0.45), 0, t) if fundo else None
        if ex.get("grande"):
            return cartao(linhas, 1.0 if pr > 0 else 0, fim_img, tam=150, ital=False, cor=(214, 70, 52))
        return cartao(linhas, pr, fim_img, tam=84 if sum(len(x) for x in linhas) < 90 else 68, autor=autor)
    return np.zeros((H, W, 3), np.float32)


def quadro(t, f):
    ativos = [p for p in PLS if p["t"] <= t < p["fim"]]
    if not ativos: return np.zeros((H, W, 3), np.float32)
    im = render_plano(ativos[-1], t, f)
    if len(ativos) > 1:   # fusão
        a = suave((t - ativos[-1]["t"]) / FUSAO)
        if a < 1: im = render_plano(ativos[-2], t, f) * (1 - a) + im * a
    im = pos(im, f, t)
    im *= min(1.0, t / 1.5) * min(1.0, max(0.0, (DUR - 2.8 - t) / 1.2))   # entra do preto; sai para o preto
    return im


def render_trecho(args):
    a, b, arq = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(arq)],
                         stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write((np.clip(quadro(f / FPS, f), 0, 1) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return arq


# ───────────────────────── som ─────────────────────────
def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], "bp", fs=SR, output="sos"), x).astype(np.float32)


def sinfonia(o, L, dur):
    """30/11 (usuário, sobre o rascunho 4: "é igual o tempo todo, está muito feliz… começa sinistra, começa tensa, sons
    pesados, e pro fim, quando elevamos o tom do Holden pra algo inumano, ela cresce… e nas frases marcantes o som tem que
    ser condizente"). Um ARCO em quatro atos, não um loop:
      I  SINISTRO (gancho → pedra): pedal de Mi no fundo do contrabaixo, tuba e órgão; um ostinato grave de meio tom
         (Mi–Fá) nas cordas em spiccato, 4/4, 66 bpm, como passos; trombones e trompas em cluster por cima. Nada de melodia.
      II TENSÃO → GUERRA (caderno → "a guerra que aprendeu a andar"): o mesmo ostinato vira marcha: caixa, tímpano, bumbo,
         metais em golpes, e um lamento cromático descendo nas trompas. É o pico do meio.
      III VAZIO (os filhotes): quase nada.
      IV INUMANO (o salão em 1878 → fim): só aqui nasce a VALSA PROFANA, em Mi menor com acordes de fora (Dó menor, Fá
         menor: sombrios, nunca maiores alegres), pesada (tutti no 1, spiccato e metais no 2 e no 3), e cresce até o
         "Inclusive você" com o órgão pleno. Depois sobra o violino.
    Por cima, cada FRASE MARCANTE tem o seu som: impacto (subida + tutti + gongo, com a música "puxando o ar" antes),
    grave (metais graves + tímpano), arrepio (cluster agudo e fino), órgão (acorde de catedral sob as falas dele).
    Devolve as marcas de impacto para o som() abrir espaço (respiro antes, teto mais alto logo depois)."""
    def T(frase, fim=False):
        f = norm(frase)
        for l in L:
            if norm(l["txt"]).startswith(f): return l["fim"] if fim else l["ini"]
        for l in L:
            if f in norm(l["txt"]): return l["fim"] if fim else l["ini"]
        raise KeyError(frase)
    def W(frase, palavra):                       # o tempo de uma palavra dentro da linha
        f = norm(frase)
        for l in L:
            if f in norm(l["txt"]):
                for w, p, q in l["pal"]:
                    if norm(palavra) in norm(w): return p
        return T(frase)
    M = OQ_midi
    # ───────── o mapa: (início, modo, nível) ─────────
    ROT = [("Texas. Mil", "os", 1), ("Aí a lona", "os", 2), ("Ele levanta a mão", "os", 3), ("Minutos depois", "os", 1),
           ("Repara. Ele não ganhou", "os", 2), ("Ele entrou numa sala", "os", 3), ("O crítico Harold", "os", 2),
           ("Mas a pior parte", "os", 1), ("Boa noite. Eu sou o Vigia", "os", 0),
           ("Em mil oitocentos e quarenta e nove, um jovem", "os", 1), ("Um homem de tamanho", "os", 2), ("E tem mais uma coisa", "os", 0),
           ("Essa é a única fonte", "os", 1), ("Cento e trinta anos", "os", 2), ("No livro, o bando", "os", 1), ("E, no meio do nada", "os", 0),
           ("Ele se junta a eles", "os", 2), ("E com essa pólvora", "os", 3), ("Quem conta", "os", 1), ("Ninguém sabe", "os", 2),
           ("Repara no que aconteceu", "os", 3),
           ("O Juiz carrega", "os", 1), ("Um dos homens do bando pergunta", "os", 2), ("Lê de novo", "os", 2), ("Ele diz que o homem só", "os", 3),
           ("Um suserano", "os", 2), ("Pensa nisso", "os", 3), ("E o que não cabe", "os", 2),
           ("À noite, em volta", "os", 2), ("Não faz diferença", "os", 3), ("E o McCarthy", "os", 2), ("Trezentos mil", "os", 3),
           ("E então o Juiz diz", "os", 4), ("E ele completa", "os", 3), ("Repara. Ele não está dizendo", "os", 3), ("Ele não está pregando", "os", 4),
           ("É por isso que o bando segue", "os", 4), ("Ele não é um homem que faz", "os", 2),
           ("Tem uma cena no livro", "vazio", 0),
           ("O bando de Glanton", "os", 1), ("O Kid, o garoto", "os", 2), ("Mais tarde, o Kid acaba", "os", 2), ("O Juiz. Sorrindo", "os", 3),
           ("E, encostado nas grades", "os", 1),
           ("Mil oitocentos e setenta e oito", "valsa", 1), ("O Kid agora", "valsa", 2), ("E, encostado no balcão", "valsa", 3),
           ("E o Juiz fala com ele", "valsa", 2), ("E aqui o livro empilha", "valsa", 3), ("Os estudiosos", "valsa", 2),
           ("Pra outros, ele é uma ideia", "valsa", 3), ("E pra outros", "valsa", 4), ("O livro não escolhe", "valsa", 3),
           ("Naquela noite, o Kid sai", "os", 1), ("E o Juiz está lá dentro", "os", 4), ("O Juiz puxa", "os", 3), ("Mais tarde, dois homens", "vazio", 0),
           ("A última página", "valsa", 3), ("E a frase final", "valsa", 2), ("Ele não foi punido", "valsa", 4), ("Eu te disse no começo", "valsa", 3),
           ("Um homem nasce", "valsa", 4), ("Mas o relato do Chamberlain", "valsa", 3), ("O livro só deu", "valsa", 4),
           ("O Juiz Holden não assusta", "valsa", 4), ("Ele assusta porque convence", "valsa", 5), ("Tudo o que existe sem o conhecimento dele", "valsa", 3),
           ("Inclusive você", "valsa", 5), ("E ele nunca dorme", "fim", 0)]
    marcos = sorted((T(f), m, n) for f, m, n in ROT)
    def estado(x):
        e = ("os", 0)
        for a, m, n in marcos:
            if a <= x + 0.3: e = (m, n)
        return e
    fim_mus = T("E ele nunca dorme")
    # regiões contínuas do mesmo modo
    regs = []
    for i, (a, m, n) in enumerate(marcos):
        if regs and regs[-1][2] == m: continue
        regs.append([a, None, m])
    for i in range(len(regs) - 1): regs[i][1] = regs[i + 1][0]
    regs[-1][1] = dur

    # ───────── 0. o chão: pedal de Mi que nunca para (do primeiro segundo ao último) ─────────
    k = 0.5; i = 0
    while k < dur - 2:
        m_, n_ = estado(k + 10)
        o.cresc("cb", "E1", k, 22, 0.14, 0.30 if i % 2 else 0.22, pan=-0.2)
        o.cresc("orgao_ped", "E2", k + 4, 22, 0.04, 0.10 + 0.02 * n_)
        if n_ >= 2: o.cresc("tuba", "E1", k + 8, 20, 0.04, 0.10 + 0.03 * n_, pan=0.1)
        k += 16; i += 1

    # ───────── I e II: o ostinato (4/4, 66 bpm) ─────────
    bat = 60 / 66; barra = 4 * bat; col = bat / 2
    OST = ["E2", "E2", "F2", "E2", "E2", "E2", "G2", "F2"]
    HARM = {"Em": (["E2", "B2"], ["G3", "B3", "E4"]), "F": (["F2", "C3"], ["A3", "C4", "F4"]),     # o Fá sobre o pedal de Mi
            "Bb": (["A#1", "F2"], ["D4", "F4", "A#4"]), "Cm": (["C2", "G2"], ["D#3", "G3", "C4"])}
    CIC = ["Em", "Em", "F", "F", "Em", "Em", "Bb", "Bb", "Em", "Em", "Cm", "Cm", "F", "F", "Em", "Em"]
    LAMENTO = ["E4", "D#4", "D4", "C#4", "C4", "B3", "A#3", "B3"]        # trompas, uma nota por compasso (guerra)
    def ostinato(a, b):
        k, c = a, 0
        while k < b - 0.5:
            m_, nv = estado(k + 0.1)
            if m_ != "os": k += barra; c += 1; continue
            ac = CIC[c % 16]; baixo, alto = HARM[ac]; novo = c % 2 == 0
            if nv >= 1:
                for e in range(8):
                    if nv == 1 and e % 2: continue
                    o.toque("vc_spic", OST[e], k + e * col, (0.16 if e % 2 == 0 else 0.10) + 0.035 * nv, pan=0.25, din="m" if nv >= 3 else "p")
                if novo:
                    o.nota("vc", baixo[1] if ac != "Em" else "B2", k, barra * 2 + 0.5, vel=0.07 + 0.02 * nv, ataque=1.2, solta=1.5, pan=0.35)
                    o.nota("vla", alto[0], k, barra * 2 + 0.5, vel=0.05 + 0.02 * nv, ataque=1.5, solta=1.5, pan=-0.35)
            if nv >= 2:
                o.toque("cb_spic", "E1", k, 0.22 + 0.05 * nv, pan=-0.2, din="f" if nv >= 3 else "p")
                o.toque("cb_spic", "E1", k + 2 * bat, 0.16 + 0.05 * nv, pan=-0.2)
                o.golpe("timp", k, 0.10 + 0.05 * nv, k=c % 3, transp=-7)
                if novo:   # cluster grave nos trombones: Mi + a nota "errada" do acorde
                    o.nota("trombone", "E2", k, barra * 2, vel=0.05 + 0.03 * nv, ataque=1.0, solta=1.2, pan=0.3)
                    o.nota("trombone", baixo[0] if M(baixo[0]) > 30 else baixo[1], k + bat, barra * 2 - bat, vel=0.04 + 0.03 * nv, ataque=1.0, solta=1.2, pan=-0.3)
            if nv >= 3:
                for e in range(8):
                    o.toque("vla_spic", M(OST[e]) + 12, k + e * col, 0.07 + 0.03 * nv, pan=-0.4, din="m" if nv >= 4 else "p")
                o.golpe("timp", k + 2 * bat, 0.12 + 0.04 * nv, k=(c + 1) % 3, transp=-7)
                o.golpe("bumbo", k, 0.12 + 0.05 * nv)
                if novo:
                    for j, nt in enumerate(alto):
                        o.nota("trompa", M(nt) - 12, k, barra * 2, vel=0.05 + 0.025 * nv, ataque=0.8, solta=1.2, pan=-0.4 + 0.3 * j, din="m" if nv < 4 else "f")
                    o.nota("tuba", baixo[0] if M(baixo[0]) >= 28 else baixo[1], k, barra * 2, vel=0.08 + 0.03 * nv, ataque=0.6, solta=1.2)
            if nv >= 4:   # a guerra: marcha
                for e in range(8):
                    o.golpe("caixa", k + e * col, (0.10 if e % 2 else 0.16) * (1.3 if e in (0, 4) else 1), k=e)
                    o.toque("vlns_spic", M(OST[e]) + 24, k + e * col, 0.09, pan=0.5, din="m")
                for q in (0, 2):
                    o.nota("trombone_stac", "E2", k + q * bat, 0.4, vel=0.22, din="f", pan=0.3); o.nota("tuba_stac", "E1" if M("E1") >= 22 else "E2", k + q * bat, 0.5, vel=0.25, din="m")
                o.nota("trompa", LAMENTO[c % 8], k, barra + 0.2, vel=0.22, ataque=0.15, solta=0.8, pan=-0.2, din="f")
                o.nota("trompa", M(LAMENTO[c % 8]) - 12, k, barra + 0.2, vel=0.16, ataque=0.15, solta=0.8, pan=0.2, din="f")
                if c % 4 == 0: o.golpe("prato", k, 0.16, k=c % 5)
            k += barra; c += 1

    # ───────── IV: a valsa profana (3/4, 54 bpm) ─────────
    vb = 60 / 54; vbar = 3 * vb
    AC = {"Em": ("E1", ["E2", "B2"], ["G3", "B3", "E4"]), "Cm": ("C1", ["C2", "G2"], ["G3", "C4", "D#4"]),
          "Fm": ("F1", ["F2", "C3"], ["G#3", "C4", "F4"]), "Am": ("A0", ["A1", "E2"], ["C4", "E4", "A4"]),
          "B": ("B0", ["B1", "F#2"], ["D#4", "F#4", "B4"])}
    PROG = ["Em", "Em", "Cm", "Cm", "Em", "Em", "Fm", "Fm", "Am", "Am", "Fm", "Fm", "B", "B", "Em", "Em"]
    HINO = [[("E4", 2), ("G4", 1)], [("B4", 3)], [("C5", 2), ("G4", 1)], [("D#4", 3)], [("E4", 1), ("G4", 1), ("B4", 1)], [("E5", 3)],
            [("C5", 2), ("G#4", 1)], [("F4", 3)], [("A4", 2), ("C5", 1)], [("E5", 2), ("D#5", 1)], [("C5", 2), ("G#4", 1)], [("F4", 3)],
            [("F#4", 2), ("D#4", 1)], [("B3", 2), ("A#3", 1)], [("B3", 1), ("G4", 1), ("F4", 1)], [("E4", 3)]]
    def valsa(a, b):
        k, c = a, 0
        while k < b - 0.5:
            m_, nv = estado(k + 0.1)
            if m_ != "valsa": k += vbar; c += 1; continue
            ac = PROG[c % 16]; raiz, baixo, alto = AC[ac]; fr = ac != PROG[(c - 1) % 16]
            # 1: o chão da valsa + cordas sombrias sustentando o acorde
            if fr:
                o.nota("cb", baixo[0], k, vbar * 2 + 0.5, vel=0.2 + 0.04 * nv, ataque=0.4, solta=1.2, pan=-0.25)
                for j, nt in enumerate(baixo[1:] + alto[:2]):
                    o.nota("vc" if j == 0 else "vla", nt, k, vbar * 2 + 0.5, vel=0.09 + 0.025 * nv, ataque=0.8, solta=1.4, pan=0.3 - 0.4 * j)
            o.toque("cb_spic", baixo[0], k, 0.24 + 0.05 * nv, pan=-0.2, din="f" if nv >= 3 else "p")
            o.golpe("timp", k, 0.08 + 0.05 * nv, k=c % 3, transp=-7 if ac == "Em" else -6)
            for q in (1, 2):   # o 2 e o 3: acordes pesados em spiccato (não o pizzicato saltitante)
                for nt in alto[:2]: o.toque("vla_spic", nt, k + q * vb, 0.08 + 0.03 * nv, pan=-0.3, din="m" if nv >= 3 else "p")
                o.toque("vc_spic", baixo[1], k + q * vb, 0.09 + 0.03 * nv, pan=0.3, din="m" if nv >= 3 else "p")
            if nv >= 2:
                if fr:
                    for j, nt in enumerate(alto[:2]): o.nota("trompa", nt, k, vbar * 2, vel=0.07 + 0.03 * nv, ataque=0.7, solta=1.2, pan=-0.3 + 0.2 * j, din="m" if nv < 4 else "f")
                    o.nota("fagote", baixo[0] if M(baixo[0]) >= 23 else baixo[1], k, vbar * 2, vel=0.1 + 0.03 * nv, ataque=0.3, solta=1.0, pan=0.15)
                for q in (1, 2): o.nota("trompa_stac", alto[0], k + q * vb, 0.35, vel=0.08 + 0.03 * nv, pan=-0.4, din="m")
            if nv >= 3:
                if fr:
                    o.nota("tuba", baixo[0] if M(baixo[0]) >= 22 else baixo[1], k, vbar * 2, vel=0.12 + 0.04 * nv, ataque=0.5, solta=1.2)
                    o.nota("trombone", baixo[1], k, vbar * 2, vel=0.09 + 0.04 * nv, ataque=0.5, solta=1.2, pan=0.3)
                    for j, nt in enumerate(alto): o.nota("orgao", nt, k, vbar * 2, vel=0.05 + 0.025 * nv, ataque=0.3, solta=1.5, pan=-0.4 + 0.4 * j)
                o.nota("tuba_stac", baixo[0] if M(baixo[0]) >= 22 else baixo[1], k, 0.5, vel=0.18 + 0.04 * nv, din="m")
                for q in (1, 2): o.nota("trombone_stac", baixo[1], k + q * vb, 0.35, vel=0.1 + 0.04 * nv, pan=0.35, din="m")
                pos = 0.0    # o hino nas trompas e trombones (oitava de baixo), legato
                for nt, b_ in HINO[c % 16]:
                    o.nota("trompa", M(nt) - 12, k + pos * vb, b_ * vb + 0.15, vel=0.2 + 0.06 * nv, ataque=0.12, solta=0.5, din="f" if nv >= 4 else "m")
                    if M(nt) - 24 >= 34: o.nota("trombone", M(nt) - 24, k + pos * vb, b_ * vb + 0.15, vel=0.08 + 0.04 * nv, ataque=0.12, solta=0.5, pan=0.3)
                    o.nota("clarinete", nt, k + pos * vb, b_ * vb + 0.1, vel=0.06 + 0.02 * nv, ataque=0.1, solta=0.4, pan=0.4)
                    pos += b_
            if nv >= 4:
                pos = 0.0
                for nt, b_ in HINO[c % 16]:
                    o.nota("trompete", nt, k + pos * vb, b_ * vb + 0.1, vel=0.16 + 0.04 * (nv - 4), ataque=0.06, solta=0.5, pan=0.15, din="f")
                    pos += b_
                if fr:
                    for j, nt in enumerate(alto): o.nota("vlns_trem", min(M(nt) + 12, 76), k, vbar * 2, vel=0.11, ataque=0.3, solta=1.0, pan=-0.6 + 0.3 * j)
                    o.golpe("prato", k, 0.18, k=c % 5)
                o.golpe("bumbo", k, 0.22)
            if nv >= 5:   # o inumano: órgão pleno uma oitava acima, madeiras agudas, gongo nas viradas
                pos = 0.0
                for nt, b_ in HINO[c % 16]:
                    o.nota("oboe", M(nt) + 12 if M(nt) + 12 <= 77 else nt, k + pos * vb, b_ * vb, vel=0.08, ataque=0.08, solta=0.4, pan=-0.3)
                    o.nota("orgao", M(nt), k + pos * vb, b_ * vb + 0.1, vel=0.07, ataque=0.05, solta=0.6, pan=0.0)
                    pos += b_
                if fr:
                    for nt in alto: o.nota("orgao", M(nt) + 12, k, vbar * 2, vel=0.06, ataque=0.3, solta=1.5, pan=0.2)
                    o.nota("orgao_ped", baixo[1] if M(baixo[1]) >= 36 else M(baixo[1]) + 12, k, vbar * 2, vel=0.14, ataque=0.2, solta=1.2)
                if c % 4 == 0: o.golpe("gongo", k, 0.22, k=c % 2)
                o.golpe("timp", k + 2 * vb, 0.18, k=(c + 1) % 3, transp=-7)
            k += vbar; c += 1

    # ───────── III: o vazio ─────────
    def vazio(a, b):
        for kk in np.arange(a + 2, b - 4, 9.0):
            for nt in ("E1", "F1"): o.toque("piano", nt, kk, 0.22, din="p")
        o.cresc("vln", "E6", a + 4, max(6, b - a - 5), 0.005, 0.05, pan=-0.6)
        o.cresc("vc_trem", "E2", a + 1, max(6, b - a - 2), 0.02, 0.10, pan=0.3)

    for a, b, m in regs:
        if m == "os": ostinato(a, b)
        elif m == "valsa": valsa(a, b)
        elif m == "vazio": vazio(a, b)
    # o fim: depois do "Inclusive você", sobra o Mi grave e o órgão morrendo (o violino entra no som())
    o.cresc("orgao_ped", "E2", fim_mus - 1, dur - fim_mus - 1, 0.16, 0.02); o.cresc("vc", "E2", fim_mus, dur - fim_mus - 1, 0.14, 0.02)

    # ───────── as frases marcantes ─────────
    impactos = []
    def impacto(a, v=0.6, subida=6.0, orgao=False):
        impactos.append((a, v))
        if subida:
            for nt, pn in (("E4", -0.6), ("F4", -0.2), ("A#4", 0.2), ("B4", 0.6)): o.cresc("vlns_trem", nt, a - subida, subida, 0.005, 0.22 * v / 0.6, pan=pn)
            o.cresc("vc_trem", "F2", a - subida, subida, 0.01, 0.28 * v / 0.6); o.golpe("rufo", a - 3.2, 0.22 * v / 0.6, k=1, transp=-6)
        o.golpe("timp", a, v, k=1, transp=-8); o.golpe("bumbo", a, v); o.golpe("prato", a, v * 0.5, k=0)
        if v >= 0.55: o.golpe("gongo", a, v * 0.8, k=1)
        for g, nt, vv in (("tuba", "E1", 1.0), ("trombone", "E2", 0.9), ("trombone", "A#2", 0.7), ("trompa", "E3", 0.8), ("trompa", "F3", 0.6),
                          ("trompete", "B3", 0.5 if v >= 0.55 else 0.0)):
            if vv: o.nota(g, nt, a, 3.0, vel=v * vv * 0.5, ataque=0.03, solta=2.5, din="f")
        if orgao:
            for nt in ("E2",): o.nota("orgao_ped", nt, a, 4.0, vel=v * 0.4, ataque=0.05, solta=3.0)
            for nt in ("E3", "A#3", "B3", "F4"): o.nota("orgao", nt, a, 4.0, vel=v * 0.25, ataque=0.05, solta=3.0)
    def grave(a, v=0.4):
        o.golpe("timp", a, v * 0.9, k=2, transp=-9); o.golpe("bumbo", a, v * 0.6)
        for g, nt, vv in (("tuba", "E1", 1.0), ("trombone", "F2", 0.8), ("trombone", "E2", 0.7), ("fagote", "E2", 0.5)):
            o.nota(g, nt, a, 2.6, vel=v * vv * 0.5, ataque=0.05, solta=2.2, din="f" if v > 0.45 else "m")
    def arrepio(a, v=0.3, d=4.0):
        for nt, pn in (("D#5", -0.5), ("E5", 0.5)): o.cresc("vlns_trem", nt, a - 0.5, d, 0.005, v * 0.5, pan=pn)
        o.cresc("vln", "A#6", a, d + 1, 0.005, v * 0.18, pan=0.3)
        o.toque("glock", "F6", a + 0.2, v * 0.4, desafina=-0.35, pan=-0.3)
    def orgao(a, d, v=0.3):   # acorde de catedral, torto, sob as falas dele
        o.cresc("orgao_ped", "E2", a - 0.6, d + 1.2, 0.02, v * 0.6)
        for nt, pn in (("E3", -0.3), ("G3", 0.0), ("A#3", 0.3), ("B3", 0.1)): o.cresc("orgao", nt, a - 0.6, d + 1.2, 0.01, v * 0.35, pan=pn)
    # I
    grave(T("Enorme. Mais de dois"), 0.45)
    impacto(T("Alguém grita para enforcar"), 0.45, subida=4.0)
    arrepio(T("Ele inventou tudo"), 0.3)
    grave(T("E o bar inteiro"), 0.35)
    impacto(T("Esse é o Juiz Holden"), 0.7, orgao=True)
    grave(W("E, até o fim deste vídeo", "erro"), 0.4)
    grave(T("A pior parte é que ele pode"), 0.5); orgao(T("A pior parte é que ele pode"), 4.0, 0.25)
    arrepio(W("Hoje é sobre uma coisa", "dorme"), 0.3)
    arrepio(W("E Chamberlain escreveu", "gela"), 0.32)
    arrepio(T("Perto de uma cidade chamada"), 0.22, 6.0)
    grave(W("Cento e trinta anos", "arrancou"), 0.4)
    arrepio(T("E, no meio do nada"), 0.28, 6.0)
    arrepio(W("E ele conta mais uma coisa", "jura"), 0.3)
    grave(T("Ninguém sabe de onde"), 0.45)
    impacto(T("É isso que o Juiz faz"), 0.5, subida=5.0)
    # II
    grave(W("Ele copia com uma precisão", "destrói"), 0.4)
    orgao(T("\"Tudo o que existe na criação"), T("\"Tudo o que existe na criação", True) - T("\"Tudo o que existe na criação"), 0.35)
    arrepio(T("\"A liberdade dos pássaros"), 0.32, 5.0)
    impacto(T("E aí ele vai ser o suserano"), 0.5, subida=4.0, orgao=True)
    impacto(T("Pensa nisso"), 0.6)
    grave(W("E o que não cabe no caderno", "direito"), 0.45)
    orgao(T("\"Não faz diferença"), T("\"A guerra sempre esteve", True) - T("\"Não faz diferença"), 0.3)
    grave(T("Trezentos mil anos"), 0.45)
    impacto(T("Já tinha alguém arrancando"), 0.5, subida=4.0)
    impacto(T("\"A guerra é Deus"), 0.85, subida=8.0, orgao=True)
    grave(W("E que só uma coisa é real", "sobrevive"), 0.45)
    impacto(W("E quem sabe ler esses ossos", "ele"), 0.55, subida=4.0, orgao=True)
    impacto(T("Ele é a guerra"), 0.8, subida=3.0, orgao=True)
    # III
    o.toque("piano", "E1", T("Aí o Juiz caminha até uma ponte") + 0.2, 0.3, din="m"); grave(W("Aí o Juiz caminha", "joga"), 0.3)
    arrepio(T("Elas sabem. Os adultos"), 0.25, 5.0)
    grave(T("No dia seguinte, uma menina"), 0.3)
    # IV: o inumano
    grave(W("O Juiz… sobrevive", "sobrevive"), 0.45)
    grave(T("O Juiz. Sorrindo"), 0.45); arrepio(T("O Juiz. Sorrindo") + 0.8, 0.3)
    arrepio(W("E, encostado nas grades", "filho"), 0.28)
    impacto(T("E, encostado no balcão"), 0.55, subida=5.0)
    orgao(T("O mesmo corpo"), 8.0, 0.3)
    impacto(W("E pra outros", "Arconte"), 0.75, subida=6.0, orgao=True)
    grave(T("E é por isso que ele assusta"), 0.45)
    impacto(T("E o Juiz está lá dentro"), 0.85, subida=6.0, orgao=True)
    grave(W("O Juiz puxa", "trinco"), 0.55)
    arrepio(T("E o livro não diz o que eles viram"), 0.3, 5.0)
    orgao(T("\"Ele nunca dorme, ele diz"), T("\"Ele nunca dorme, ele diz", True) - T("\"Ele nunca dorme, ele diz"), 0.4)
    impacto(T("Ele venceu. E continua"), 0.6, subida=3.0)
    for p in ("passado", "idade", "fim"): grave(W("Ele não tem passado", p), 0.5)
    impacto(W("O livro só deu a ele", "eternidade"), 0.6, subida=4.0, orgao=True)
    orgao(T("Tudo o que existe sem o conhecimento dele"), T("Tudo o que existe sem o conhecimento dele", True) - T("Tudo o que existe sem o conhecimento dele"), 0.45)
    impacto(T("Inclusive você"), 1.0, subida=8.0, orgao=True)
    arrepio(T("E ele nunca dorme"), 0.32, 5.0)
    # o coração: bumbo duplo acelerando no linchamento e na porta
    for a, b in ((T("Ele levanta a mão"), T("Alguém grita para enforcar")), (T("Naquela noite, o Kid sai"), T("E o Juiz está lá dentro"))):
        kk = a
        while kk < b - 0.3:
            f = (kk - a) / max(1, b - a); o.golpe("bumbo", kk, 0.14 + 0.25 * f); o.golpe("bumbo", kk + 0.26, (0.14 + 0.25 * f) * 0.6); kk += 1.25 - 0.6 * f
    return impactos


def OQ_midi(n):
    import orquestra as OQ
    return OQ.midi(n)


def exs(p):
    if p["tipo"] == "img": return p["par"][5]
    if p["tipo"] in ("cartao", "filme") and len(p["par"]) > 3: return p["par"][3]
    return {}


def som(voz, L, planos, dur):
    import orquestra as OQ
    n = int(dur * SR); t = np.arange(n) / SR
    # 1) fundo sintetizado: grave em Mi1 com batimento + vento que anda
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / 13.0)
    grave = (np.sin(2 * np.pi * 41.2 * t) + 0.6 * np.sin(2 * np.pi * 41.6 * t) + 0.2 * np.sin(2 * np.pi * 82.4 * t)) * lfo * 0.12
    ruido = np.cumsum(rng.standard_normal(n).astype(np.float32)); ruido -= np.convolve(ruido, np.ones(4800) / 4800, "same")
    ruido /= np.abs(ruido).max()
    m = 0.5 + 0.5 * np.sin(2 * np.pi * t / 17.0)
    vento = (bp(ruido, 150, 500) * (1 - m) + bp(ruido, 400, 1200) * m) * 3.0
    vento = vento / (np.abs(vento).max() + 1e-9) * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 6.1))
    fundo = np.stack([grave + vento, grave + np.roll(vento, 9000)], 1).astype(np.float32)
    # chuva no gancho (até o Vigia)
    t_vig = next(p["t"] for p in planos if p["tipo"] == "vigia")
    ch = bp(rng.standard_normal(n).astype(np.float32), 1500, 9000) * 0.05
    gotas = (rng.random(n) < 0.0009) * rng.normal(0, 1, n) * 0.4; ch += bp(gotas.astype(np.float32), 800, 5000)
    env = np.clip((t_vig + 1.0 - t) / 3.0, 0, 1) * np.clip(t / 1.0, 0, 1)
    fundo += np.stack([ch * env, np.roll(ch, 3000) * env], 1)
    # 2) orquestra: cama de contrabaixo/cellos em Mi; o tema do Juiz (violino numa nota) e o golpe grave a cada aparição
    o = OQ.Orquestra(dur + 10)
    juiz = [p["t"] for p in planos if (p["tipo"] == "img" and p["par"][5].get("juiz")) or
            (p["tipo"] == "cartao" and len(p["par"]) > 3 and p["par"][3].get("juiz"))]
    impactos = sinfonia(o, L, dur)
    # a dança (a última página): violino sozinho, desafinado, até depois do preto
    t_danca = next(p["t"] for p in planos if p["tipo"] == "img" and p["par"][5].get("tema"))
    for q in range(6):
        o.toque("vln", ["E5", "F5", "E5", "D#5", "E5", "F5"][q], t_danca + 2 + q * 1.6, 0.12, din="p")
    o.nota("vln", "E4", dur - 5.5, 4.5, vel=0.2, ataque=0.4, solta=1.5)
    arq = JH / "_orq.wav"; o.salvar(str(arq), rev=0.36, corte=dur)
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ar", str(SR), "-f", "f32le", "-ac", "2", "-"],
                       capture_output=True, check=True).stdout
    orq = np.frombuffer(x, np.float32).reshape(-1, 2).copy(); tr = np.zeros((n, 2), np.float32); tr[:min(n, len(orq))] = orq[:n] / (np.sqrt((orq[int(80 * SR):] ** 2).mean()) + 1e-9) * 0.11
    # o tremor grave (sub) em cada aparição
    for tj in juiz:
        m_ = int(2.5 * SR); tt = np.arange(m_) / SR
        sub = np.sin(2 * np.pi * (38 - 6 * tt) * tt) * np.exp(-tt * 1.4) * 0.35
        i0 = int(tj * SR); kk = min(m_, n - i0); tr[i0:i0 + kk] += sub[:kk, None]
    # trechos reais de guerra: artilharia distante (grave, abafada) em cada corte
    for p in planos:
        if p["tipo"] == "filme" and exs(p).get("guerra"):
            acc = p["t"]
            for _, _, d in p["par"][0]:
                for k_ in range(2):
                    m_ = int(3.0 * SR); tt = np.arange(m_) / SR
                    b = bp(rng.standard_normal(m_).astype(np.float32), 30, 260) * np.exp(-tt * 1.8) * 1.6
                    b += np.sin(2 * np.pi * 34 * tt) * np.exp(-tt * 2.5) * 0.4
                    i0 = int((acc + 0.3 + k_ * d * 0.55) * SR); kk = min(m_, n - i0)
                    if kk > 0: fundo[i0:i0 + kk] += np.stack([b[:kk] * (0.8 + 0.2 * k_), b[:kk]], 1) * 0.7
                acc += d
    # 3) quando ele fala (cartões "mudo"), a música some: fica só o vento
    for p in planos:
        ex = exs(p)
        if ex.get("mudo"):
            a, b = int((p["l_ini"] - 0.6) * SR), int((p["l_fim"] + 0.8) * SR); f = int(0.6 * SR)
            g = np.ones(n, np.float32); g[a:b] = 0.4; g[a:a + f] = np.linspace(1, 0.4, f); g[b - f:b] = np.linspace(0.4, 1, f)
            tr *= g[:, None]
    # 30/11: antes de cada impacto a música "puxa o ar" (0,4 s quase sem nada) e o golpe entra cheio
    for a_, v_ in impactos:
        i, j = int((a_ - 0.42) * SR), int((a_ - 0.03) * SR); f = int(0.15 * SR)
        g = np.ones(n, np.float32); g[i:j] = 0.25; g[i:i + f] = np.linspace(1, 0.25, f); g[j - int(0.02 * SR):j] = np.linspace(0.25, 1, int(0.02 * SR))
        tr *= g[:, None]
    # voz e abaixamento suave do fundo sob a voz
    vz = np.zeros(n, np.float32); vz[:min(n, len(voz))] = voz[:n]; vz = vz / (np.abs(vz).max() + 1e-9) * 0.75
    e = np.convolve(np.abs(vz), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    alvo = 1 - 0.7 * np.clip(e / 0.05, 0, 1); dk = np.empty_like(alvo); g_ = 1.0
    at, rl = math.exp(-1 / (0.05 * SR)), math.exp(-1 / (1.2 * SR))
    for i in range(0, n, 64):
        v = alvo[i:i + 64].min(); c = at if v < g_ else rl; g_ = v + (g_ - v) * c ** 64; dk[i:i + 64] = g_
    # a música abaixa menos (é uma sinfonia), mas abre espaço na faixa da voz
    from scipy.signal import butter, sosfilt
    faixa = sosfilt(butter(2, [700, 3800], "bp", fs=SR, output="sos"), tr, axis=0).astype(np.float32)
    dk_m = 1 - (1 - dk) * (0.55 / 0.7); dk_f = 1 - (1 - dk) * (0.85 / 0.7)
    tr = (tr - faixa) * dk_m[:, None] + faixa * dk_f[:, None]
    # teto: enquanto o Vigia fala, a orquestra nunca passa de 6 dB abaixo da voz (os golpes e o tutti iam por cima)
    jan = int(0.4 * SR); ker = np.ones(jan) / jan
    ev = np.sqrt(np.convolve(vz ** 2, ker, "same")) + 1e-6; em = np.sqrt(np.convolve(tr.mean(1) ** 2, ker, "same")) + 1e-6
    rat = np.full(n, 0.5, np.float32)                                   # logo depois de um impacto o teto sobe (o golpe pesa)
    for a_, v_ in impactos: rat[max(0, int((a_ - 0.05) * SR)):int((a_ + 2.2) * SR)] = 0.5 + 0.45 * min(1.0, v_)
    g = np.where(ev > 0.02, np.minimum(1.0, ev * rat / em), 1.0).astype(np.float32)
    gs = np.empty_like(g); g_ = 1.0
    for i in range(0, n, 64):
        v = g[i:i + 64].min(); c = at if v < g_ else rl; g_ = v + (g_ - v) * c ** 64; gs[i:i + 64] = g_
    tr = tr * gs[:, None]
    mix = fundo * dk[:, None] * 0.8 + tr + vz[:, None]
    mix *= np.clip((dur - t) / 0.8, 0, 1)[:, None]
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    arq = JH / os.environ.get("SOM_ARQ", "_som.wav"); salvar(arq, mix); return arq


def _tempos(ws, pal, ini, fim):
    """tempo de cada palavra do roteiro: casa com as reconhecidas (números por extenso, como a legenda do Smile Dog);
    as que não casam são interpoladas entre as vizinhas"""
    sys.path.insert(0, str(AQUI.parent / "creepypasta01-smile-dog")); import legendas as LG
    pe = LG.expandir([p for p in pal if p[0]]) or [("", ini, fim)]
    A, B = [LG.norm(w) for w in ws], [LG.norm(p[0]) for p in pe]
    t = [None] * len(ws)
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(blk.size): t[blk.a + k] = (pe[blk.b + k][1], pe[blk.b + k][2])
    for i in range(len(ws)):
        if t[i] is None:
            j = i - 1
            while j >= 0 and t[j] is None: j -= 1
            k = i + 1
            while k < len(ws) and t[k] is None: k += 1
            t0 = t[j][1] if j >= 0 else ini; t1 = t[k][0] if k < len(ws) else fim
            n = k - j; f = (i - j) / n; t[i] = (t0 + (t1 - t0) * f, t0 + (t1 - t0) * (f + 1 / n))
    return t


def srt(L, arq):
    """30/11: legenda por frase (não por linha do roteiro): até 84 caracteres em 2 linhas de ~42, corta em fim de frase,
    vírgula longa ou pausa; o tempo de cada palavra vem das palavras reconhecidas da linha (l["pal"])"""
    def ts(x):
        ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    cues = []
    for l in L:
        ws = l["txt"].split(); pal = l["pal"] or [("", l["ini"], l["fim"])]
        tw = _tempos(ws, pal, l["ini"], l["fim"])
        cur = []
        for w, tt in zip(ws, tw):
            if cur:
                at = " ".join(x for x, _ in cur); ult = cur[-1][0]
                if re.search(r"[.!?…][\"\u201d]?$", ult) or len(at) + len(w) + 1 > 84 or (re.search(r"[,;:]$", ult) and len(at) > 40) \
                        or tt[0] - cur[-1][1][1] > 0.7 or tt[1] - cur[0][1][0] > 6.5:
                    cues.append(cur); cur = []
            cur.append((w, tt))
        if cur: cues.append(cur)
    out, fim_ant = [], 0.0
    for n, c in enumerate(cues):
        pal = [w for w, _ in c]; a = max(c[0][1][0], fim_ant + 0.02); b = max(c[-1][1][1] + 0.3, a + 1.2)
        if n + 1 < len(cues): b = min(b, cues[n + 1][0][1][0] - 0.05)
        b = max(b, a + 0.8); fim_ant = b
        linha = " ".join(pal)
        if len(linha) > 42:
            meio = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
            linha = " ".join(pal[:meio]) + "\n" + " ".join(pal[meio:])
        out.append(f"{n + 1}\n{ts(a)} --> {ts(b)}\n{linha}\n")
    Path(arq).write_text("\n".join(out), encoding="utf-8")
    for l in L:                                            # capítulos (para a descrição)
        if l.get("sec"): print(f"CAP {int(l['ini'] // 60):02d}:{int(l['ini'] % 60):02d} {l['sec']}")


if "--srt" in sys.argv and __name__ == "__main__":
    _V, _L, _P, _D = construir(); srt(_L, JH / "JuizHolden.srt"); print("srt ok"); sys.exit()


if __name__ == "__main__":
    VOZ, LIN, PLS, DUR = construir()
    print(f"duração {DUR:.1f}s ({int(DUR // 60)}:{int(DUR % 60):02d}), {len(PLS)} planos", flush=True)
    if "--planos" in sys.argv:
        for p in PLS: print(f"{p['t']:7.1f} {p['fim'] - p['t']:5.1f}s {p['tipo']:6s} {str(p['par'][0])[:50]}")
        sys.exit()
    if "--quadros" in sys.argv:
        ts_ = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((np.clip(quadro(t, int(t * FPS)), 0, 1) * 255).astype(np.uint8), (480, 270)) for t in ts_]
        for im, t in zip(ims, ts_): cv2.putText(im, f"{t:.0f}", (8, 24), 0, 0.7, (0, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(JH / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    wav = som(VOZ, LIN, PLS, DUR); srt(LIN, JH / "JuizHolden.srt"); print("som ok", flush=True)
    if "--so-som" in sys.argv: sys.exit()
    nq = int(DUR * FPS); partes = 4; passo = nq // partes + 1
    args = [(k * passo, min(nq, (k + 1) * passo), JH / f"_parte{k}.mp4") for k in range(partes)]
    with Pool(partes) as pool: feitos = pool.map(render_trecho, args)
    (JH / "_partes.txt").write_text("".join(f"file '{a}'\n" for a in feitos))
    saida = JH / "JuizHolden_rascunho3.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(JH / "_partes.txt"), "-i", str(wav),
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(saida)], check=True)
    print("FIM", saida)
