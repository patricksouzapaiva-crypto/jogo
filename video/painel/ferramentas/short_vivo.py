"""Short VIVO (02/12; usuário: "não só recortar o foco, criar algo que chame a atenção… talvez o short não estava dando
visualização porque a gente não estava recortando de forma viva"). Substitui o layout "cena 4:3 numa caixa + fundo
desfocado" (cortar_short.py / shorts.py v1) por um Short nativo vertical:
  - TELA CHEIA 1080×1920, sem barra: a ilustração (16:9) atravessa a tela num pan, ou entra com zoom; nunca parada.
  - GANCHO no 1º segundo: o quadro mais forte do Short (o "final") + 2 linhas grandes no meio, com soco de zoom e estrondo.
    A voz entra por cima do gancho.
  - CORTES no ritmo da fala (~1,5–3 s), corte seco com um "chicote" de 3 quadros (desfoque de movimento) + whoosh baixo.
  - IMPACTO nas palavras-chave: tremida + flash + soco de zoom + boom grave.
  - LEGENDA palavra a palavra no centro-baixo (fora da UI do YouTube): grupo de até 3 palavras, a palavra da vez em
    vermelho e um pouco maior.
  - LOOP: o último plano volta ao quadro do gancho, então o Short reinicia sem emenda (retém replay).
  - Acabamento de nanquim: grão, vinheta, um leve tremor de luz.
Uso (como módulo): from short_vivo import render; render(spec) — ver vigia15-junji-ito/shorts.py para o formato."""
import difflib, json, math, re, subprocess, unicodedata
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

PAINEL = Path(__file__).resolve().parents[1]; SONS = PAINEL / "sons"
ANTON = str(PAINEL / "fontes" / "Anton-400-latin.ttf")
W, H, FPS = 1080, 1920, 30
VERM, BR = (230, 22, 26), (250, 246, 238)
rng = np.random.default_rng(7)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def tempos(txt, ws):
    """o texto do roteiro palavra a palavra nos tempos do Whisper (difflib; o que não casa é interpolado)"""
    rot = txt.split(); A, B = [norm(w) for w in rot], [norm(w[0]) for w in ws]; t = [None] * len(rot)
    for bl in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for u in range(bl.size): t[bl.a + u] = (ws[bl.b + u][1], ws[bl.b + u][2])
    for i in range(len(t)):
        if t[i] is None:
            a = next((t[j][1] for j in range(i - 1, -1, -1) if t[j]), 0.0)
            b = next((t[j][0] for j in range(i + 1, len(t)) if t[j]), a + 0.4)
            t[i] = (a, max(a + 0.15, b))
    return rot, t


def achar(rot, t, frase):
    alvo = [norm(x) for x in frase.split()]; L = len(alvo)
    best = max(range(len(rot)), key=lambda i: (difflib.SequenceMatcher(None, alvo, [norm(x) for x in rot[i:i + L]]).ratio(), -i))
    return t[best][0]


class Fonte:
    """imagem (PNG) ou clipe (MP4); o clipe segura o último quadro"""
    def __init__(self, arq):
        arq = Path(arq); self.video = arq.suffix == ".mp4"
        if self.video:
            self.cap = cv2.VideoCapture(str(arq)); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24; self.ult = None; self.n = 0
        else:
            im = cv2.imread(str(arq)).astype(np.float32) / 255
            e = H * 1.3 / im.shape[0]                    # já na escala da tela vertical (com folga para o zoom)
            self.img = cv2.resize(im, (int(im.shape[1] * e), int(im.shape[0] * e)), interpolation=cv2.INTER_CUBIC)

    def quadro(self, dt):
        if not self.video: return self.img
        while self.n <= int(max(0, dt) * self.fps):
            ok, f = self.cap.read()
            if not ok: break
            self.ult = f.astype(np.float32) / 255; self.n += 1
        return self.ult


def enquadrar(im, z, cx, cy):
    """recorte vertical em tela cheia: a imagem com altura H*z, centro (cx, cy) em frações dela"""
    h, w = im.shape[:2]; e = H * z / h
    x = min(max(0.0, cx * w * e - W / 2), w * e - W); y = min(max(0.0, cy * h * e - H / 2), h * e - H)
    M = np.float32([[e, 0, -x], [0, e, -y]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ease(p): p = min(1.0, max(0.0, p)); return 0.5 - 0.5 * math.cos(math.pi * p)


MOVS = {   # (z0, z1, cx0, cx1) — cx em frações da largura da ilustração
    "pan_dir": (1.0, 1.04, 0.28, 0.72), "pan_esq": (1.0, 1.04, 0.72, 0.28),
    "entra": (1.0, 1.22, None, None), "sai": (1.22, 1.0, None, None), "lento": (1.02, 1.1, None, None),
}


def texto_rgba(linhas, tam, larg_max, cores, contorno=10):
    im = Image.new("RGBA", (W, int(tam * 1.2 * len(linhas)) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 20
    for l, c in zip(linhas, cores):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > larg_max: t -= 4
        f = ImageFont.truetype(ANTON, t); x = (W - d.textlength(l, font=f)) / 2
        d.text((x, y), l, font=f, fill=c + (255,), stroke_width=contorno, stroke_fill=(5, 2, 2, 255)); y += int(t * 1.1)
    return np.asarray(im).astype(np.float32) / 255


def legenda_rgba(palavras, ativa, tam=118):
    """grupo de palavras numa linha (ou duas); a palavra ativa em vermelho e 12% maior"""
    f = ImageFont.truetype(ANTON, tam); fa = ImageFont.truetype(ANTON, int(tam * 1.12))
    im = Image.new("RGBA", (W, int(tam * 2.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    esp = d.textlength(" ", font=f); larg = [d.textlength(p, font=fa if k == ativa else f) for k, p in enumerate(palavras)]
    linhas, cur, lw = [], [], 0
    for k, L in enumerate(larg):
        if cur and lw + esp + L > W - 90: linhas.append(cur); cur, lw = [], 0
        cur.append(k); lw += (esp if len(cur) > 1 else 0) + L
    linhas.append(cur); y = 10
    for ln in linhas:
        tot = sum(larg[k] for k in ln) + esp * (len(ln) - 1); x = (W - tot) / 2
        for k in ln:
            fo = fa if k == ativa else f; yy = y - (int(tam * 0.12) if k == ativa else 0)
            d.text((x, yy), palavras[k], font=fo, fill=(VERM if k == ativa else BR) + (255,), stroke_width=11, stroke_fill=(5, 2, 2, 255))
            x += larg[k] + esp
        y += int(tam * 1.15)
    return np.asarray(im).astype(np.float32) / 255


def por(tela, rgba, y, alfa=1.0):
    h = min(rgba.shape[0], H - y); a = rgba[:h, :, 3:4] * alfa
    tela[y:y + h] = tela[y:y + h] * (1 - a) + rgba[:h, :, 2::-1] * a


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VINHETA = (1 - 0.6 * np.clip(((XX - W / 2) / (W * 0.75)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2 - 0.15, 0, 1))[..., None]
GRAOS = [rng.normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(5)]


def render(spec):
    """spec: voz, palavras (json do Whisper), texto, saida, gancho {fonte, linhas, cx, cy}, cenas [{em, fonte, mov, cx, cy,
    impacto}], voz_ini, trilha (arquivo, inicio, volume)"""
    ws = json.load(open(spec["palavras"])); rot, t = tempos(spec["texto"], ws)
    vi = spec.get("voz_ini", 0.9); t = [(a + vi, b + vi) for a, b in t]
    dv = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(spec["voz"])],
                              capture_output=True, text=True).stdout)
    fim_voz = vi + dv; dur = fim_voz + 0.9                         # o último plano respira e volta pro gancho (loop)
    g = spec["gancho"]; G_DUR = spec.get("gancho_dur", 1.25)
    planos = [dict(ini=0.0, fonte=g["fonte"], mov="sai", cx=g.get("cx", 0.5), cy=g.get("cy", 0.5), impacto=True, gancho=True)]
    for c in spec["cenas"]:
        ini = G_DUR if c.get("em") is None else max(G_DUR, achar(rot, [x for x in t], c["em"]) - 0.06)
        planos.append(dict(c, ini=ini))
    planos.sort(key=lambda p: p["ini"])
    planos.append(dict(ini=dur - 0.35, fonte=g["fonte"], mov="fixo", cx=g.get("cx", 0.5), cy=g.get("cy", 0.5), loop=True))
    fontes = {p["fonte"]: None for p in planos}
    for k in fontes: fontes[k] = Fonte(k)
    gan = texto_rgba(g["linhas"], 150, W - 90, [BR, VERM], 12)
    grupos, cur = [], []                                            # grupos de até 3 palavras (quebra na pontuação)
    for i, w in enumerate(rot):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?…]$", w) or i == len(rot) - 1: grupos.append(cur); cur = []
    cache = {}; sons = [(0.0, "ep09_sn_horror_boom", -6)]
    for p in planos[1:-1]:
        sons.append((p["ini"], "ep09_sn_horror_boom" if p.get("impacto") else "ep09_sn_horror_whoosh", -7 if p.get("impacto") else -20))
    tmp = Path(spec["saida"]).with_suffix(".v.mp4")
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(tmp)],
                          stdin=subprocess.PIPE)
    for q in range(int(dur * FPS)):
        tt = q / FPS; k = max(i for i in range(len(planos)) if planos[i]["ini"] <= tt); p = planos[k]
        fim = planos[k + 1]["ini"] if k + 1 < len(planos) else dur; dt = tt - p["ini"]; pr_ = dt / max(1.2, fim - p["ini"])
        src = fontes[p["fonte"]].quadro(dt)
        if p.get("mov") == "fixo": z, cx = 1.22, p["cx"]           # o loop: exatamente o 1º quadro do gancho
        else:
            z0, z1, c0, c1 = MOVS[p.get("mov", "lento")]
            cx = p.get("cx", 0.5) if c0 is None else c0 + (c1 - c0) * ease(pr_)
            z = z0 + (z1 - z0) * (1 - (1 - min(1, pr_)) ** 2)
        if p.get("impacto") and dt < 0.35: z *= 1 + 0.14 * (1 - dt / 0.35) ** 2      # soco de zoom
        im = enquadrar(src, z, cx, p.get("cy", 0.5))
        if p.get("impacto") and dt < 0.3:                          # tremida
            a_ = 18 * (1 - dt / 0.3); im = np.roll(im, (int(rng.normal() * a_), int(rng.normal() * a_)), (0, 1))
        if k > 0 and dt < 3 / FPS and not p.get("impacto") and not p.get("loop"):   # chicote no corte
            im = cv2.blur(im, (61, 1))
        g_ = im.mean(2, keepdims=True); im = im * 0.8 + g_ * 0.2   # nanquim
        im = im * VINHETA * (1 + 0.025 * math.sin(tt * 23) * math.sin(tt * 7))
        im = im + GRAOS[q % len(GRAOS)] * 0.028
        if p.get("impacto") and dt < 0.1: im = im + (1 - dt / 0.1) * 0.4               # flash
        if tt < G_DUR + 0.05:                                       # o gancho
            a_ = min(1, tt / 0.15); por(im, gan, int(H * 0.58), a_)   # abaixo do rosto
        else:
            for gi, grp in enumerate(grupos):
                a, b = t[grp[0]][0], t[grp[-1]][1]
                prox = t[grupos[gi + 1][0]][0] if gi + 1 < len(grupos) else b + 0.5
                if a - 0.04 <= tt < min(prox, b + 1.0):
                    at = max([j for j, i in enumerate(grp) if t[i][0] - 0.04 <= tt] or [0])
                    if (gi, at) not in cache: cache[(gi, at)] = legenda_rgba([rot[i].upper() for i in grp], at)
                    por(im, cache[(gi, at)], int(H * 0.62)); break
        pr.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close(); pr.wait()
    # som: voz + trilha baixa + efeitos (boom no gancho/impactos, whoosh baixo nos cortes)
    tr = spec.get("trilha"); ent = ["-i", str(tmp), "-i", str(spec["voz"])]; fil = [f"[1]adelay={int(vi * 1000)}|{int(vi * 1000)},apad[v]"]
    mix = ["[v]"]
    if tr:
        ent += ["-ss", str(tr[1]), "-t", f"{dur:.2f}", "-i", str(tr[0])]
        fil.append(f"[2]volume={tr[2]},afade=t=in:d=0.6,afade=t=out:st={dur - 0.8:.2f}:d=0.8[m]"); mix.append("[m]")
    base = 3 if tr else 2                                          # 0 vídeo, 1 voz, (2 trilha), depois os efeitos
    for j, (ts, nome, db) in enumerate(sons):
        ent += ["-i", str(SONS / f"{nome}.mp3")]; n = base + j
        fil.append(f"[{n}]volume={db}dB,adelay={int(ts * 1000)}|{int(ts * 1000)}[s{j}]"); mix.append(f"[s{j}]")
    fil.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-13:TP=-1.2:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fil), "-map", "0:v", "-map", "[a]",
                    "-t", f"{dur:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(spec["saida"])], check=True)
    tmp.unlink(); print("ok", spec["saida"], f"{dur:.1f}s", flush=True)
