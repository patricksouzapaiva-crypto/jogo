"""Shorts do Sorria (02/12) — no formato aprovado nos do Junji (cópia do vigia15-junji-ito/shorts.py): 1ª pessoa, voz
de personagem (Laura=Kore, Rose=Leda, Skye=Aoede, a Coisa=Charon), cena 4:3 no meio, gancho em cima, legenda grande
embaixo, "VÍDEO COMPLETO NO CANAL" no fim. Roteiros: publicacao/SHORTS_ROTEIRO.md. Narração: /tmp/claude-0/sorria/shorts/sN.wav.
Imagens: ilustrações (imagens/), clipes do usuário (clipes/) e no máximo ~2–3 s do filme (filmes_prontos/ recortado,
ou "S2@segundo" direto do Sorria 2) — Content ID.
Uso: python3 shorts.py [1 2 ...] → /tmp/claude-0/sorria/shorts/Sorria_short_N.mp4"""
import difflib, json, math, re, subprocess, sys, unicodedata
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; KR = Path("/tmp/claude-0/sorria"); SH = KR / "shorts"
IMG, CLI, FP = AQUI / "imagens", AQUI / "clipes", AQUI / "filmes_prontos"
FILME = (172, 156, 1588, 984)   # o filme dentro da moldura de arquivo
FONTES = AQUI.parents[1] / "painel" / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
W, H, FPS = 1080, 1920, 30
JW, JH, JY = 1080, 1080, 400                # a janela quadrada da cena (02/12: a 4:3 ficava pequena)
VERM, BR = (225, 20, 24), (250, 246, 238)

# (gancho, [(frase onde a cena entra, fonte, cx, zoom0, zoom1)], rótulo do fim)
SHORTS = {
    1: (("TEM ALGUÉM", "SORRINDO PRA MIM."),
        [(None, "C11_consultorio", 0.5, 1.0, 1.06), ("Agora ela me segue", "45_polaroid_sorriso", 0.5, 1.0, 1.1),
         ("Mas é sempre o mesmo sorriso", "12_corredor_hospital", 0.5, 1.0, 1.08),
         ("Atrás da senhora", "F:p_close", 0.5, 1.0, 1.06)], "SORRIA · O QUE É A CRIATURA?"),
    2: (("SETE DIAS", "PRA MORRER."),
        [(None, "13_arquivo_policia", 0.5, 1.0, 1.08), ("Eu puxei os arquivos", "C02a_polaroids", 0.5, 1.0, 1.05),
         ("Cada um viu alguém morrer", "02_sete_polaroids", 0.5, 1.0, 1.1),
         ("Eu contei os dias", "03_regua_sete_dias", 0.5, 1.0, 1.12)], "SORRIA · O QUE É A CRIATURA?"),
    3: (("ELA NÃO É", "A MINHA MÃE."),
        [(None, "18_casa_infancia", 0.5, 1.0, 1.08), ("Eu fiquei na porta", "C10_casa", 0.5, 1.0, 1.05),
         ("Vinte anos depois", "C12_parede", 0.5, 1.0, 1.05), ("ela estava sorrindo", "F:p_mae", 0.55, 1.0, 1.06)],
        "SORRIA · O QUE É A CRIATURA?"),
    4: (("ELES ESTÃO", "SORRINDO."),
        [(None, "19_palco_pop", 0.5, 1.0, 1.08), ("Eles choram quando me veem", "C05a_palco", 0.5, 1.0, 1.05),
         ("Eles só ficam parados", "C05b_palco", 0.5, 1.0, 1.05), ("Abri a porta do meu quarto", "S2@5030.2", 0.42, 1.0, 1.06)],
        "SORRIA 2 · O QUE É A CRIATURA?"),
    5: (("EU USO O ROSTO", "DE QUEM VOCÊ AMA."),
        [(None, "C09_bocas", 0.5, 1.0, 1.05), ("Eu não tenho rosto", "53_sorriso_espelho", 0.5, 1.0, 1.1),
         ("Eu entro pelos seus olhos", "F:s_olhos", 0.5, 1.0, 1.08), ("Eu me alimento do seu medo", "C03a_formiga", 0.5, 1.0, 1.05),
         ("E agora você me viu", "F:s_boca", 0.5, 1.0, 1.06)], "SORRIA · O QUE É A CRIATURA?"),
}
TRILHA_INI = {1: 20, 2: 300, 3: 430, 4: 690, 5: 920}
TRILHA = AQUI.parents[1] / "painel" / "sons" / "cin03_trilha.mp3"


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
    def __init__(self, nome):
        self.crop = None; self.img = None; self.cap = None
        if nome.startswith("F:"):                                  # trecho do filme: só o filme, sem a moldura
            v = FP / f"{nome[2:]}.mp4"; self.crop = FILME
        elif nome.startswith("S2@"):                               # direto do Sorria 2: 3 s a partir do segundo dado
            v = SH / f"_s2_{nome[3:]}.mp4"
            if not v.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", nome[3:], "-i", str(KR / "filme" / "sorria2.mkv"), "-t", "2.0",
                                "-an", "-vf", "eq=brightness=0.08:contrast=1.15", "-c:v", "libx264", "-crf", "16", str(v)], check=True)
        elif (CLI / f"{nome}.mp4").exists(): v = CLI / f"{nome}.mp4"
        else:
            v = None; self.img = cv2.imread(str(next(IMG.glob(f"{nome}.png")))).astype(np.float32) / 255
        if v is not None: self.cap = cv2.VideoCapture(str(v))
        self.ult, self.n = None, 0

    def quadro(self, dt):
        if self.img is not None: return self.img
        fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
        while self.n <= int(dt * fps):
            ok, f = self.cap.read()
            if not ok: break
            if self.crop: x0, y0, x1, y1 = self.crop; f = f[y0:y1, x0:x1]
            self.ult = f.astype(np.float32) / 255; self.n += 1
        return self.ult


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
        if k > 0 and tt - ini[k] < 0.25 and planos[k][0] != "sorrindo":      # troca suave (o sorriso entra seco)
            a_ = (tt - ini[k]) / 0.25; ant = janela(fontes[k - 1].quadro(tt - ini[k - 1]), 1.0, *planos[k - 1][2:])
            jan = ant * (1 - a_) + jan * a_
        g = jan.mean(2, keepdims=True); jan = jan * 0.85 + g * 0.15               # nanquim: quase sem cor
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
    out = SH / f"Sorria_short_{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(voz), "-ss", str(TRILHA_INI[n]), "-t", f"{dur:.2f}",
                    "-i", str(TRILHA), "-filter_complex",
                    f"[1]apad[v];[2]volume=0.22,afade=t=in:d=1.0,afade=t=out:st={dur - 1.5:.2f}:d=1.5[m];"
                    f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{dur:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)],
                   check=True)
    tmp.unlink(); print("ok", out, f"{dur:.1f}s", flush=True)


if __name__ == "__main__":
    for n in (map(int, sys.argv[1:]) if sys.argv[1:] else SHORTS): fazer(n)
