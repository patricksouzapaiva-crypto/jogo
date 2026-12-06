"""Shorts do Contos do Abrigo #1 (Kaidan) — 04/12. Cópia do shorts.py do Sorria, no formato aprovado: 1ª pessoa, voz de
personagem (Gemini), gravura do episódio no meio (Ken Burns lento, grão e névoa), gancho em cima, legenda grande
embaixo, "VÍDEO COMPLETO NO CANAL" só depois da última fala. Roteiros v2: publicacao/SHORTS_ROTEIRO.md
(video/REGRAS_SHORTS.md: 30–40 s, 1ª frase = o perigo, final no ar).
Narração: /tmp/claude-0/kaidan/shorts/sN.wav (+ sN.txt, sN.json). Imagens: /tmp/claude-0/kaidan/drive (k00–k38).
Uso: python3 shorts.py [1 2 ...] → /tmp/claude-0/kaidan/shorts/Kaidan_short_N.mp4"""
import difflib, json, math, re, subprocess, sys, unicodedata
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; KR = Path("/tmp/claude-0/kaidan"); SH = KR / "shorts"
IMG = KR / "drive"
FONTES = AQUI.parents[1] / "painel" / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
W, H, FPS = 1080, 1920, 30
JW, JH, JY = 1080, 1080, 400
VERM, BR = (225, 20, 24), (250, 246, 238)

# (gancho, [(frase onde a cena entra, gravura, cx, zoom0, zoom1)], rótulo do fim)
SHORTS = {
    1: (("ELA CONTA", "ATÉ NOVE."),
        [(None, "k31_poco_castelo", 0.5, 1.0, 1.08), ("Sou eu", "k32_okiku_prato", 0.5, 1.0, 1.1),
         ("Me amarraram", "k33_nevoa_do_poco", 0.5, 1.0, 1.08), ("Dizem que faz", "k35_okiku_e_monge", 0.5, 1.0, 1.06),
         ("Nove", "k36_poco_amanhecer", 0.5, 1.12, 1.0)], "CONTOS DO ABRIGO · KAIDAN"),
    2: (("NUNCA CONTE", "O QUE VIU."),
        [(None, "k08_cabana_nevasca", 0.5, 1.0, 1.08), ("Soprei no velho", "k09_yukionna_soprando", 0.5, 1.0, 1.1),
         ("Dez anos", "k13_lamparina_costura", 0.5, 1.0, 1.06), ("Pra mim", "k14_oyuki_se_revela", 0.5, 1.0, 1.1)],
        "CONTOS DO ABRIGO · KAIDAN"),
    3: (("ELA NÃO", "TINHA ROSTO."),
        [(None, "k01_ladeira_akasaka", 0.5, 1.0, 1.08), ("Ela se virou", "k02_moca_chorando", 0.5, 1.0, 1.08),
         ("Não tinha olho", "k03_sem_rosto", 0.5, 1.0, 1.1), ("Ele sorriu", "k06_vendedor_sem_rosto", 0.5, 1.0, 1.1)],
        "CONTOS DO ABRIGO · KAIDAN"),
    4: (("NÃO", "RESPONDA."),
        [(None, "k24_hoichi_varanda", 0.5, 1.0, 1.08), ("Um dia me seguiram", "k27_cemiterio_chuva", 0.5, 1.0, 1.08),
         ("O monge escreveu", "k28_sutra_no_corpo", 0.5, 1.0, 1.08), ("As minhas orelhas", "k29_orelhas", 0.5, 1.0, 1.1)],
        "CONTOS DO ABRIGO · KAIDAN"),
    5: (("AS CABEÇAS", "VOAM À NOITE."),
        [(None, "k16_monge_montanha", 0.5, 1.0, 1.08), ("Os cinco dormiam", "k18a_corpos_dormindo", 0.5, 1.0, 1.04),
         ("Nenhum deles", "k18_corpos_sem_cabeca", 0.5, 1.04, 1.1),
         ("Lá fora", "k20_cabecas_no_bosque", 0.5, 1.0, 1.1), ("Uma delas", "k21_cabeca_ataca", 0.5, 1.0, 1.12)],
        "CONTOS DO ABRIGO · KAIDAN"),
}
TRILHA_INI = {1: 300, 2: 120, 3: 60, 4: 240, 5: 180}   # o LUGAR de cada conto na trilha só de música (demo v2 aprovada)
TRILHA = KR / "Kaidan_trilha_DEMO_v2_instrumentos.mp3"   # 04/12: t.wav tinha a voz do Vigia junto


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def tempos(n):
    """o texto do roteiro, palavra a palavra, nos tempos do Whisper (casado por difflib; o resto interpolado)"""
    rot = (SH / f"s{n}.txt").read_text().split(); ws = json.load(open(SH / f"s{n}.json"))
    A, B = [norm(w) for w in rot], [norm(w[0]) for w in ws]; t = [None] * len(rot)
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
    best = max(range(len(rot)), key=lambda i: difflib.SequenceMatcher(None, alvo, [norm(x) for x in rot[i:i + L]]).ratio())
    return t[best][0]


class Fonte:
    def __init__(self, nome): self.img = cv2.imread(str(IMG / f"{nome}.png")).astype(np.float32) / 255

    def quadro(self, dt): return self.img


def janela(im, p, cx, z0, z1):
    """recorte 4:3 com zoom lento (p 0→1)"""
    h, w = im.shape[:2]; z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * min(1, p)))
    ch = h / z; cw = ch * JW / JH; x = min(max(0, cx * w - cw / 2), w - cw); y = (h - ch) / 2
    M = np.float32([[JW / cw, 0, -x * JW / cw], [0, JH / ch, -y * JH / ch]])
    return cv2.warpAffine(im, M, (JW, JH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def texto_rgba(linhas, tam, larg_max, cores, contorno=9):
    f0 = ImageFont.truetype(ANTON, tam); im = Image.new("RGBA", (W, int(tam * 1.25 * len(linhas)) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); y = 10
    for l, c in zip(linhas, cores):
        t = tam
        while d.textlength(l, font=ImageFont.truetype(ANTON, t)) > larg_max: t -= 4
        f = ImageFont.truetype(ANTON, t); x = (W - d.textlength(l, font=f)) / 2
        d.text((x, y), l, font=f, fill=c + (255,), stroke_width=contorno, stroke_fill=(5, 2, 2, 255)); y += int(t * 1.12)
    return np.asarray(im).astype(np.float32) / 255


def por(tela, rgba, y):
    h = min(rgba.shape[0], H - y); a = rgba[:h, :, 3:4]
    tela[y:y + h] = tela[y:y + h] * (1 - a) + rgba[:h, :, 2::-1] * a     # RGBA (PIL) → BGR


def legenda_chunks(rot, t):
    """pedaços de até 3 palavras (quebra em pontuação), cada um com início/fim"""
    out, cur = [], []
    for i, w in enumerate(rot):
        cur.append(i)
        if len(cur) == 3 or re.search(r"[.,!?…]$", w) or i == len(rot) - 1:
            out.append((cur, t[cur[0]][0], t[cur[-1]][1])); cur = []
    # a legenda fica na tela até a próxima entrar (nada de piscar nas pausas curtas)
    return [(c, a, min(out[k + 1][1], b + 1.2) if k + 1 < len(out) else b + 0.6) for k, (c, a, b) in enumerate(out)]


def fazer(n):
    gancho, planos, rotulo = SHORTS[n]
    rot, t = tempos(n); voz = SH / f"s{n}.wav"
    dv = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voz)],
                              capture_output=True, text=True).stdout); dur = dv + 2.8; t_fim = dv + 0.25   # o cartão final só depois da voz
    ini = [0.0 if f is None else achar(rot, t, f) - 0.1 for f, *_ in planos]
    fontes = [Fonte(p[1]) for p in planos]
    gan = texto_rgba(list(gancho), 118, W - 110, [BR, VERM])
    chunks = legenda_chunks(rot, t); cache_leg = {}
    fim = texto_rgba(["VÍDEO COMPLETO", "NO CANAL"], 86, W - 160, [BR, VERM], 7); rot_ = texto_rgba([rotulo], 50, W - 120, [BR], 5)
    tmp = SH / f"_v{n}.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)],
                          stdin=subprocess.PIPE)
    for q in range(int(dur * FPS)):
        tt = q / FPS; k = max(i for i in range(len(planos)) if ini[i] <= tt)
        prox = ini[k + 1] if k + 1 < len(planos) else dur
        src = fontes[k].quadro(tt - ini[k]); _, _, cx, z0, z1 = planos[k]
        jan = janela(src, (tt - ini[k]) / max(3.0, prox - ini[k]), cx, z0, z1)
        if k > 0 and tt - ini[k] < 0.25 and True:      # troca suave (o sorriso entra seco)
            a_ = (tt - ini[k]) / 0.25; ant = janela(fontes[k - 1].quadro(tt - ini[k - 1]), 1.0, *planos[k - 1][2:])
            jan = ant * (1 - a_) + jan * a_
        jan = jan + np.random.default_rng(q).normal(0, 0.035, jan.shape[:2])[..., None].astype(np.float32)   # grão
        fundo = cv2.GaussianBlur(cv2.resize(jan, (H, H)), (0, 0), 28)
        x0 = (fundo.shape[1] - W) // 2; tela = fundo[:, x0:x0 + W] * 0.33
        tela[JY:JY + JH] = jan
        cv2.rectangle(tela, (0, JY), (W - 1, JY + JH - 1), (0.05, 0.05, 0.05), 3)
        por(tela, gan, 95)
        for idx, a, b in chunks:                                                  # a legenda do momento
            if a - 0.05 <= tt < b and tt < t_fim:
                if idx[0] not in cache_leg:
                    cache_leg[idx[0]] = texto_rgba([" ".join(rot[i] for i in idx).upper()], 112, W - 100, [BR], 9)
                por(tela, cache_leg[idx[0]], 1560); break
        if tt > t_fim:
            a_ = min(1, (tt - t_fim) / 0.35); f2 = fim.copy(); f2[..., 3] *= a_; r2 = rot_.copy(); r2[..., 3] *= a_
            por(tela, f2, 1530); por(tela, r2, 1760)
        if tt < 0.4: tela *= tt / 0.4
        pr.stdin.write((np.clip(tela, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close(); pr.wait()
    out = SH / f"Kaidan_short_{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(voz), "-ss", str(TRILHA_INI[n]), "-t", f"{dur:.2f}",
                    "-i", str(TRILHA), "-filter_complex",
                    f"[1]apad[v];[2]volume=0.22,afade=t=in:d=1.0,afade=t=out:st={dur - 1.5:.2f}:d=1.5[m];"
                    f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{dur:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)],
                   check=True)
    tmp.unlink(); print("ok", out, f"{dur:.1f}s", flush=True)


if __name__ == "__main__":
    for n in (map(int, sys.argv[1:]) if sys.argv[1:] else SHORTS): fazer(n)
