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
    out, pre = [], 0.0
    for l in c.split("\n")[1:]:
        s = l.strip()
        if s.startswith("## "): pre = max(pre, 1.2); continue
        if not s or s.startswith("---"): continue
        if s.startswith("`[pausa longa"): pre = max(pre, 2.4); continue
        if s.startswith("`[pausa"): pre = max(pre, 0.9); continue
        if s.startswith("`"): continue
        out.append({"txt": s, "pre": pre}); pre = 0.0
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
    """29/11 (usuário: "quase uma orquestra… algo bem elaborado, como se fosse uma sinfonia profana que transmite a
    grandeza e a perversidade do personagem ao mesmo tempo").
    Forma: uma VALSA profana em Mi menor (o Juiz dança na última página do livro), 3/4 a 54 bpm, compasso de 3,33 s.
    Progressão de 16 compassos: Mi m – Fá – Mi m – Si♭ – Lá m – Fá – Si – Mi m (o Fá = meio tom "errado"; o Si♭ = trítono).
    HINO DO JUIZ (melodia de 16 compassos) nas trompas; nos ápices, trompetes dobram e o órgão de igreja toca os acordes
    (a religião dele: grandeza de catedral para uma moral podre).
    Camadas por INTENSIDADE (0..4), lida do roteiro: 0 pedal grave · 1 cordas + pizzicato da valsa · 2 trompas, fagote,
    spiccato · 3 trombones/tuba, órgão, tímpano, o hino · 4 tutti: trompetes, violinos agudos em trêmulo, pratos e gongo."""
    def T(frase, fim=False):
        f = norm(frase)
        for l in L:
            if norm(l["txt"]).startswith(f): return l["fim"] if fim else l["ini"]
        for l in L:
            if f in norm(l["txt"]): return l["fim"] if fim else l["ini"]
        raise KeyError(frase)
    MAPA = [("Texas. Mil oitocentos", 0), ("Aí a lona da entrada", 1), ("Ele levanta a mão", 2), ("Alguém grita para enforcar", 3),
            ("Minutos depois", 2), ("E ele responde que nunca", 1), ("Repara. Ele não ganhou", 2), ("Ele entrou numa sala", 3),
            ("Esse é o Juiz Holden", 4), ("O crítico Harold Bloom", 3), ("Mas a pior parte", 2), ("A pior parte é que ele pode", 3),
            ("Boa noite. Eu sou o Vigia", 1),
            ("Em mil oitocentos e quarenta e nove, um jovem", 1), ("E Chamberlain escreveu", 2), ("Perto de uma cidade", 1), ("Cento e trinta anos", 3),
            ("No livro, o bando conhece", 1), ("E, no meio do nada", 2), ("Ele se junta a eles", 3), ("Quem conta essa história", 2),
            ("Ninguém sabe de onde ele veio", 3), ("Repara no que aconteceu", 3),
            ("O Juiz carrega um caderno", 1), ("Um dos homens do bando pergunta", 2), ("Tudo o que existe na criação", 1),
            ("Ele diz que o homem só", 2), ("Pensa nisso", 4), ("E o que não cabe no caderno", 2),
            ("À noite, em volta da fogueira", 2), ("Não faz diferença o que", 3), ("E o McCarthy deixou", 2), ("Trezentos mil anos", 3),
            ("A guerra é Deus", 4), ("E ele completa", 2), ("Repara. Ele não está dizendo", 3), ("Ele não está pregando", 2),
            ("É por isso que o bando segue", 3), ("Ele não é um homem que faz", 4),
            ("Tem uma cena no livro", 0),
            ("O bando de Glanton", 3), ("O Kid, o garoto", 2), ("O Juiz. Sorrindo", 3), ("Mil oitocentos e setenta e oito", 2),
            ("E, encostado no balcão", 3), ("E o Juiz fala com ele", 2), ("Os estudiosos têm três", 1), ("E pra outros… ele é outra", 4),
            ("E é por isso que ele assusta", 3),
            ("Naquela noite, o Kid sai", 1), ("E o Juiz está lá dentro", 4), ("Mais tarde, dois homens", 0), ("A última página", 0),
            ("Ele não foi punido", 3), ("Eu te disse no começo", 2), ("O Juiz Holden não assusta", 3), ("Inclusive você", 4),
            ("Eu sou o Vigia. Boa noite", 1)]
    marcos = sorted((T(f), n) for f, n in MAPA)
    def nivel(x):
        v = 0
        for a, n in marcos:
            if a <= x + 0.5: v = n
        return v
    bat = 60 / 54; barra = 3 * bat
    AC = {"Em": ("E1", ["E2", "B2"], ["G3", "B3", "E4"]), "F": ("F1", ["F2", "C3"], ["A3", "C4", "F4"]),
          "Bb": ("A#0", ["A#1", "F2"], ["D4", "F4", "A#4"]), "Am": ("A0", ["A1", "E2"], ["C4", "E4", "A4"]),
          "B": ("B0", ["B1", "F#2"], ["D#4", "F#4", "B4"])}
    PROG = ["Em", "Em", "F", "F", "Em", "Em", "Bb", "Bb", "Am", "Am", "F", "F", "B", "B", "Em", "Em"]
    # o hino: (nota, tempos) por compasso
    HINO = [[("E4", 2), ("G4", 1)], [("B4", 3)], [("A4", 2), ("G4", 1)], [("F4", 3)], [("G4", 1), ("F4", 1), ("E4", 1)], [("B3", 3)],
            [("A#3", 2), ("D4", 1)], [("F4", 2), ("E4", 1)], [("C5", 2), ("B4", 1)], [("A4", 3)], [("A4", 1), ("G4", 1), ("F4", 1)],
            [("C4", 3)], [("D#4", 2), ("F#4", 1)], [("B4", 2), ("A4", 1)], [("G4", 2), ("F4", 1)], [("E4", 3)]]
    def oit(n, k): m = OQ_midi(n) + 12 * k; return m
    k = 1.0; c = 0; fim = dur - 3.0; t_danca = T("A última página"); t_pun = T("Ele não foi punido")
    while k < fim:
        nv = nivel(k + 0.1)
        if t_danca - 1 < k < t_pun - 1: nv = 0                            # a última página: só o violino do fecho
        ac = AC[PROG[c % 16]]; raiz, baixo, alto = ac; fr = PROG[c % 16] != PROG[(c - 1) % 16]   # mudou de acorde
        d = barra * (2 if fr else 1)
        # 0: pedal grave (órgão de pedal + contrabaixo), sempre
        if fr:
            o.nota("cb", baixo[0], k, barra * 2 + 0.6, vel=0.22 + 0.05 * nv, ataque=0.5, solta=1.2, pan=-0.25)
            o.nota("orgao_ped", baixo[0] if OQ_midi(baixo[0]) >= 36 else baixo[1], k, barra * 2 + 0.4, vel=0.1 + 0.05 * nv, ataque=0.3, solta=1.0)
        if nv >= 1:
            if fr:
                for j, nt in enumerate(baixo[1:] + alto[:1]):
                    o.nota("vc" if j == 0 else "vla", nt, k, barra * 2 + 0.6, vel=0.11 + 0.03 * nv, ataque=0.8, solta=1.4, pan=0.3 - 0.5 * j)
            o.toque("cb_pizz", raiz if OQ_midi(raiz) >= 28 else baixo[0], k, 0.3 + 0.08 * nv, pan=-0.2)
            o.toque("vc_pizz", baixo[1], k + bat, 0.2 + 0.05 * nv, pan=0.25); o.toque("vla_pizz", alto[0], k + bat, 0.16 + 0.04 * nv, pan=-0.3)
            o.toque("vc_pizz", baixo[1], k + 2 * bat, 0.18 + 0.05 * nv, pan=0.25); o.toque("vla_pizz", alto[1], k + 2 * bat, 0.14 + 0.04 * nv, pan=-0.3)
        if nv >= 2:
            if fr:
                o.nota("trompa", alto[0], k, barra * 2, vel=0.1 + 0.04 * nv, ataque=0.6, solta=1.2, pan=-0.35, din="p" if nv < 4 else "f")
                o.nota("trompa", alto[1], k, barra * 2, vel=0.09 + 0.04 * nv, ataque=0.6, solta=1.2, pan=-0.15, din="p" if nv < 4 else "f")
                o.nota("fagote", baixo[0] if OQ_midi(baixo[0]) >= 23 else baixo[1], k, barra * 2, vel=0.12 + 0.03 * nv, ataque=0.3, solta=1.0, pan=0.15)
            for e in range(6):                                             # spiccato em colcheias: o motor da valsa
                nt = baixo[1] if e % 2 == 0 else alto[0]
                o.toque("vc_spic", nt, k + e * bat / 2, (0.13 if e % 2 == 0 else 0.09) + 0.03 * nv, pan=0.35 if e % 2 else 0.1, din="m" if nv >= 3 else "p")
            o.golpe("timp", k, 0.12 + 0.06 * nv, k=c % 3, transp=-7 if raiz.startswith("E") else -6)
        if nv >= 3:
            if fr:
                o.nota("trombone", baixo[1], k, barra * 2, vel=0.1 + 0.05 * nv, ataque=0.5, solta=1.2, pan=0.3)
                o.nota("tuba", baixo[0] if OQ_midi(baixo[0]) >= 28 else baixo[1], k, barra * 2, vel=0.12 + 0.05 * nv, ataque=0.5, solta=1.2)
                for j, nt in enumerate(alto): o.nota("orgao", nt, k, barra * 2, vel=0.05 + 0.025 * nv, ataque=0.25, solta=1.5, pan=-0.4 + 0.4 * j)
            for e in range(6):
                o.toque("vlns_spic", alto[(e + 1) % 3], k + e * bat / 2, 0.07 + 0.025 * nv, pan=-0.45, din="m" if nv >= 4 else "p")
            # o hino nas trompas (uma oitava abaixo), legato
            pos = 0.0
            for nt, b_ in HINO[c % 16]:
                o.nota("trompa", OQ_midi(nt) - 12, k + pos * bat, b_ * bat + 0.15, vel=0.2 + 0.06 * nv, ataque=0.12, solta=0.5, din="f" if nv >= 4 else "m")
                o.nota("clarinete", nt, k + pos * bat, b_ * bat + 0.1, vel=0.08 + 0.03 * nv, ataque=0.1, solta=0.4, pan=0.4)
                pos += b_
        if nv >= 4:
            pos = 0.0
            for nt, b_ in HINO[c % 16]:
                o.nota("trompete", nt, k + pos * bat, b_ * bat + 0.1, vel=0.22, ataque=0.06, solta=0.5, pan=0.15, din="f")
                o.nota("oboe", OQ_midi(nt) + 12 if OQ_midi(nt) + 12 <= 77 else nt, k + pos * bat, b_ * bat, vel=0.08, ataque=0.08, solta=0.4, pan=-0.3)
                pos += b_
            if fr:
                for j, nt in enumerate(alto): o.nota("vlns_trem", OQ_midi(nt) + 12, k, barra * 2, vel=0.13, ataque=0.3, solta=1.0, pan=-0.6 + 0.3 * j)
                o.golpe("prato", k, 0.25, k=c % 5); o.nota("tuba_stac", baixo[0] if OQ_midi(baixo[0]) >= 22 else baixo[1], k, 0.6, vel=0.3)
            o.golpe("bumbo", k, 0.25); o.golpe("timp", k + 2 * bat, 0.2, k=(c + 1) % 3, transp=-7)
        k += barra; c += 1
    # as revelações: subida de cordas (8 s) + golpe de tutti (tímpano, bumbo, gongo, metais, órgão)
    def golpe(a, v=0.6):
        for nt, pn in (("E4", -0.6), ("F4", -0.2), ("A#4", 0.2), ("B4", 0.6)): o.cresc("vlns_trem", nt, a - 7, 7, 0.005, 0.26, pan=pn)
        o.cresc("vc_trem", "F2", a - 7, 7, 0.01, 0.3); o.golpe("rufo", a - 3.5, 0.25, k=1, transp=-6)
        o.golpe("timp", a, v, k=1, transp=-8); o.golpe("bumbo", a, v); o.golpe("gongo", a, v * 0.8, k=1); o.golpe("prato", a, v * 0.6, k=0)
        for g, nt, vv in (("tuba", "E1", 1.0), ("trombone", "E2", 0.9), ("trombone", "A#2", 0.7), ("trompa", "E3", 0.8), ("trompa", "F3", 0.6),
                          ("trompete", "B3", 0.6), ("orgao_ped", "E2", 0.6), ("orgao", "E3", 0.5), ("orgao", "A#3", 0.5), ("orgao", "B3", 0.5)):
            o.nota(g, nt, a, 3.5, vel=v * vv * 0.5, ataque=0.03, solta=2.5, din="f")
    for frase in ("Esse é o Juiz Holden", "Pensa nisso", "A guerra é Deus", "Ele não é um homem que faz", "E pra outros… ele é outra",
                  "E o Juiz está lá dentro", "Inclusive você"):
        golpe(T(frase))
    # os filhotes: quase vazio — piano grave e um harmônico fino
    a5, b5 = T("Tem uma cena no livro"), T("O bando de Glanton")
    for kk in np.arange(a5 + 2, b5 - 4, 9.0):
        for nt in ("E1", "F1"): o.toque("piano", nt, kk, 0.22, din="p")
    o.cresc("vlns", "E6", a5 + 5, b5 - a5 - 6, 0.005, 0.05, pan=-0.6)
    # o coração: bumbo duplo acelerando no linchamento e na porta
    for a, b in ((T("Ele levanta a mão"), T("Alguém grita para enforcar", True) + 1), (T("Naquela noite, o Kid sai"), T("E o Juiz está lá dentro"))):
        kk = a
        while kk < b:
            f = (kk - a) / max(1, b - a); o.golpe("bumbo", kk, 0.14 + 0.25 * f); o.golpe("bumbo", kk + 0.26, (0.14 + 0.25 * f) * 0.6); kk += 1.25 - 0.6 * f


def OQ_midi(n):
    import orquestra as OQ
    return OQ.midi(n)


def trilha_pesada(o, L, dur):
    """29/11 (usuário: "uma trilha sonora bem tensa e pesada representando o personagem").
    Tudo em Mi com as duas notas "erradas" do Juiz: Fá (meio tom acima) e Si bemol (o trítono).
    - A VALSA DO JUIZ: ele dança no fim do livro, então o tema dele é uma valsa lenta (3/4, ~54 bpm) de pizzicato grave
      — contrabaixo no tempo 1, cellos (Fá + Si bemol) no 2 e no 3. Volta em cada bloco, cada vez mais pesada.
    - METAIS: tuba e trombone incham por baixo nos blocos de maior peso; golpe de metal + tímpano nas revelações.
    - CORAÇÃO: bumbo duplo que acelera nas subidas (o linchamento, a guerra, a porta).
    - SUBIDAS: trêmulo de cordas em cluster que cresce 8 s antes de cada revelação e corta seco nela.
    - O bloco dos filhotes fica quase vazio: piano grave e um harmônico agudo (o pavor é o silêncio)."""
    def T(frase, fim=False):
        f = norm(frase)
        for l in L:
            if norm(l["txt"]).startswith(f): return l["fim"] if fim else l["ini"]
        for l in L:
            if f in norm(l["txt"]): return l["fim"] if fim else l["ini"]
        raise KeyError(frase)
    bat = 60 / 54
    def valsa(a, b, peso=1.0, oit=0):
        k, c = a, 0
        while k < b - bat * 3:
            fase = (k - a) / max(1, b - a)
            g = (0.35 + 0.45 * fase) * peso
            o.toque("cb_pizz", "E1" if c % 4 != 3 else "F1", k, g * 1.3, pan=-0.2)
            o.toque("vc_pizz", "F2" if c % 2 == 0 else "A#2", k + bat, g * 0.8, pan=0.25)
            o.toque("vc_pizz", "B2" if c % 2 == 0 else "A#2", k + 2 * bat, g * 0.7, pan=0.3)
            if oit: o.toque("vla_pizz", "E3", k + 2 * bat, g * 0.5, pan=-0.4)
            k += bat * 3; c += 1
    def metal(a, d, v=0.35):
        o.cresc("tuba", "E1", a, d, 0.02, v); o.cresc("trombone", "F2", a + d * 0.3, d * 0.7, 0.01, v * 0.6, pan=0.3)
    def golpe(a, v=0.5):
        o.golpe("timp", a, v, k=1, transp=-8); o.golpe("bumbo", a, v * 0.8)
        o.nota("trombone", "E2", a, 2.2, vel=v * 0.9, ataque=0.03, solta=1.8); o.nota("tuba", "E1", a, 2.6, vel=v, ataque=0.03, solta=2.0)
        o.nota("trombone", "A#2", a, 2.0, vel=v * 0.6, ataque=0.03, solta=1.6, pan=0.4)
    def subida(a, d=8.0, v=0.28):
        for nt, pn in (("E4", -0.6), ("F4", -0.2), ("A#4", 0.2), ("B4", 0.6)):
            o.cresc("vlns_trem", nt, a - d, d, 0.005, v, pan=pn)
        o.cresc("vc_trem", "F2", a - d, d, 0.01, v)
    def coracao(a, b, v0=0.12, v1=0.3, p0=1.25, p1=0.8):
        k = a
        while k < b:
            f = (k - a) / max(1, b - a); v = v0 + (v1 - v0) * f
            o.golpe("bumbo", k, v); o.golpe("bumbo", k + 0.26, v * 0.6); k += p0 + (p1 - p0) * f
    # GANCHO: a valsa entra baixa com a chuva; o coração acelera no linchamento; golpe no nome
    valsa(T("Aí a lona da entrada"), T("Minutos depois"), 0.7)
    coracao(T("Ele levanta a mão"), T("Alguém grita para enforcar", True) + 1, 0.1, 0.32)
    metal(T("Ele entrou numa sala"), T("Esse é o Juiz Holden") - T("Ele entrou numa sala") + 1)
    subida(T("Esse é o Juiz Holden")); golpe(T("Esse é o Juiz Holden"), 0.55)
    golpe(T("A pior parte é que ele pode", True) + 0.4, 0.45)
    # 1: o homem real — só o grave e a valsa bem baixa
    valsa(T("Em mil oitocentos e quarenta e nove, um jovem"), T("No livro, o bando conhece"), 0.45)
    # 2: a pedra — metal por baixo; a valsa volta mais pesada
    metal(T("E, no meio do nada"), 20, 0.3)
    valsa(T("Ele se junta a eles"), T("O Juiz carrega um caderno"), 0.85, oit=1)
    # 3: o caderno — tensão contida (trêmulo baixo), golpe no suserano
    o.cresc("vla_trem", "A#3", T("O Juiz carrega um caderno"), 40, 0.01, 0.12, pan=-0.4)
    subida(T("Pensa nisso")); golpe(T("Pensa nisso"), 0.45)
    # 4: a guerra — coração + metal + valsa no peso máximo; golpe em "A guerra é Deus"
    coracao(T("À noite, em volta da fogueira"), T("A guerra é Deus"), 0.12, 0.38, 1.3, 0.7)
    metal(T("À noite, em volta da fogueira"), T("A guerra é Deus") - T("À noite, em volta da fogueira"), 0.4)
    valsa(T("E o McCarthy deixou"), T("A guerra é Deus"), 1.0, oit=1)
    subida(T("A guerra é Deus"), 10, 0.34); golpe(T("A guerra é Deus"), 0.7)
    valsa(T("É por isso que o bando segue"), T("Tem uma cena no livro"), 1.1, oit=1)
    golpe(T("Ele é a guerra… que aprendeu"), 0.6)
    # 5: os filhotes — quase vazio: piano grave e um harmônico fino
    a5 = T("Tem uma cena no livro")
    for k in np.arange(a5 + 2, T("O bando de Glanton") - 4, 9.0):
        for nt in ("E1", "F1"): o.toque("piano", nt, k, 0.22, din="p")
    o.cresc("vlns", "E6", a5 + 5, T("O bando de Glanton") - a5 - 6, 0.005, 0.05, pan=-0.6)
    golpe(T("No dia seguinte, uma menina"), 0.35)
    # 6: o que ele é — a valsa volta no salão (ele está lá, 30 anos depois); metal no Arconte
    valsa(T("Mil oitocentos e setenta e oito"), T("Os estudiosos têm três"), 0.9, oit=1)
    golpe(T("E, encostado no balcão"), 0.5)
    metal(T("E pra outros… ele é outra"), 18, 0.42); subida(T("E pra outros… ele é outra"), 6); golpe(T("E pra outros… ele é outra") + 0.2, 0.5)
    # 7: a porta — coração acelerando até o trinco; golpe e corte
    coracao(T("Naquela noite, o Kid sai"), T("E passa o trinco", True) if False else T("O Juiz puxa ele contra", True), 0.12, 0.42, 1.3, 0.6)
    subida(T("E o Juiz está lá dentro"), 6, 0.3); golpe(T("E o Juiz está lá dentro"), 0.65)
    # FECHO: metal largo; golpe final no "Inclusive você"
    metal(T("O Juiz Holden não assusta"), 22, 0.32)
    valsa(T("O Juiz Holden não assusta"), T("Inclusive você"), 0.8, oit=1)
    subida(T("Inclusive você"), 7, 0.3); golpe(T("Inclusive você"), 0.7)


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
    sinfonia(o, L, dur)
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
    g = np.where(ev > 0.02, np.minimum(1.0, ev * 0.5 / em), 1.0).astype(np.float32)
    gs = np.empty_like(g); g_ = 1.0
    for i in range(0, n, 64):
        v = g[i:i + 64].min(); c = at if v < g_ else rl; g_ = v + (g_ - v) * c ** 64; gs[i:i + 64] = g_
    tr = tr * gs[:, None]
    mix = fundo * dk[:, None] * 0.8 + tr + vz[:, None]
    mix *= np.clip((dur - t) / 0.8, 0, 1)[:, None]
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    arq = JH / os.environ.get("SOM_ARQ", "_som.wav"); salvar(arq, mix); return arq


def srt(L, arq):
    def ts(x): return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"
    out = []
    for i, l in enumerate(L, 1):
        out.append(f"{i}\n{ts(l['ini'])} --> {ts(l['fim'] + 0.2)}\n{l['txt']}\n")
    Path(arq).write_text("\n".join(out))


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
