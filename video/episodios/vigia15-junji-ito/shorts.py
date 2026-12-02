"""Shorts do Junji Ito (02/12; roteiro do usuário "Shorts do Junji Ito, 15 a 19/12") — O ESTILO PADRÃO DOS SHORTS DO
CANAL a partir de agora (usuário, 02/12: "gostei daqueles 5… deram bastante identidade, com a voz sem ser do Vigia"):
roteiro próprio em 1ª pessoa, voz de personagem, cenas do episódio — não é recorte do vídeo longo. 5 Shorts em primeira pessoa —
1–3 A Janela do Vizinho (o menino, voz Fenrir), 4–5 a primeira Tomie (a Reiko, voz Leda). Narração nova
(/tmp/claude-0/ji/shorts/sN.wav + sN.json, Whisper), imagens e clipes do episódio.
Layout (o mesmo dos Shorts do Krampus/cortar_short.py): 1080×1920; fundo = a própria cena ampliada, desfocada e escura;
no meio a cena num recorte 4:3 em largura total (câmera lenta); em cima o gancho (Anton branco + vermelho); embaixo a
legenda grande palavra a palavra (o texto do roteiro, nos tempos da voz); nos últimos 3 s, "VÍDEO COMPLETO NO CANAL".
Som: a voz + a trilha do episódio baixinha, entrada e saída suaves.
Uso: python3 shorts.py [1 2 ...] → /tmp/claude-0/ji/shorts/JunjiIto_short_N.mp4"""
import difflib, json, math, re, subprocess, sys, unicodedata
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; KR = Path("/tmp/claude-0/ji"); SH = KR / "shorts"; DRV, ANI = KR / "drive", KR / "anim"
FONTES = AQUI.parents[1] / "painel" / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
W, H, FPS = 1080, 1920, 30
JW, JH, JY = 1080, 1080, 400                # a janela quadrada da cena (02/12: a 4:3 ficava pequena)
VERM, BR = (225, 20, 24), (250, 246, 238)

# (gancho, [(frase onde a cena entra, fonte, cx, zoom0, zoom1)], rótulo do fim)
SHORTS = {
    1: (("A CASA DO LADO", "SÓ TEM UMA JANELA"),
        [(None, "duas_casas", 0.5, 1.0, 1.08), ("Ninguém nunca viu", "rua_janelas", 0.5, 1.0, 1.08),
         ("Essa noite uma voz", "fresta_cortinas", 0.6, 1.0, 1.06), ("Eu olhei", "sorriso_janela_vizinha", 0.68, 1.0, 1.1),
         ("sorrindo", "janela_sorriso_impossivel", 0.5, 1.05, 1.12)], "A JANELA DO VIZINHO · JUNJI ITO"),
    2: (("ELA QUER", "ATRAVESSAR"),
        [(None, "vara_janelas", 0.5, 1.0, 1.1), ("Até a ponta bater", "N06_vara_vidro_dentro", 0.62, 1.0, 1.15),
         ("enquanto ela atravessava", "mao_cortina", 0.5, 1.0, 1.08)], "A JANELA DO VIZINHO · JUNJI ITO"),
    3: (("A CASA DELA", "CRESCEU"),
        [(None, "N07_maos_vao", 0.55, 1.0, 1.06), ("Hoje eu abri a cortina", "N01_menino_cortina_manha", 0.45, 1.0, 1.08),
         ("A parede da casa dela", "parede_esticada", 0.4, 1.0, 1.08)], "A JANELA DO VIZINHO · JUNJI ITO"),
    4: (("42 PEDAÇOS.", "E ELA VOLTOU."),
        [(None, "N11_penhasco_excursao", 0.45, 1.0, 1.08), ("Então a turma cortou", "N12_mochilas_embrulhos", 0.6, 1.0, 1.08),
         ("O meu foi o coração", "N13_embrulho_ponte", 0.5, 1.0, 1.1), ("Aí no meio de uma aula", "sala_aula_entardecer", 0.5, 1.0, 1.06),
         ("E a Tomie entrou", "N14_tomie_porta_sala", 0.8, 1.0, 1.06)], "TOMIE · JUNJI ITO"),
    5: (("O CORAÇÃO DELA", "CRIOU BRAÇOS"),
        [(None, "N16_tomie_ponte", 0.6, 1.0, 1.06), ("Eu quero acreditar", "sala_aula_vazia", 0.5, 1.0, 1.08),
         ("Que ninguém volta", "N12_mochilas_embrulhos", 0.55, 1.05, 1.12), ("Mas o coração", "N17_coracao_praia", 0.5, 1.0, 1.08),
         ("Virando outra Tomie", "N09_tomie_retrato", 0.58, 1.0, 1.1)], "TOMIE · JUNJI ITO"),
}
TRILHA_INI = {1: 30, 2: 200, 3: 420, 4: 640, 5: 900}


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
        v = ANI / f"{nome}.mp4"
        self.cap = cv2.VideoCapture(str(v)) if v.exists() else None
        self.img = None if self.cap else cv2.imread(str(DRV / f"{nome}.png")).astype(np.float32) / 255
        self.ult, self.n = None, 0

    def quadro(self, dt):
        if self.img is not None: return self.img
        fps = self.cap.get(cv2.CAP_PROP_FPS) or 24
        while self.n <= int(dt * fps):
            ok, f = self.cap.read()
            if not ok: break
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
    out = SH / f"JunjiIto_short_{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(voz), "-ss", str(TRILHA_INI[n]), "-t", f"{dur:.2f}",
                    "-i", str(KR / "trilha_musica.wav"), "-filter_complex",
                    f"[1]apad[v];[2]volume=0.22,afade=t=in:d=1.0,afade=t=out:st={dur - 1.5:.2f}:d=1.5[m];"
                    f"[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{dur:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)],
                   check=True)
    tmp.unlink(); print("ok", out, f"{dur:.1f}s", flush=True)


if __name__ == "__main__":
    for n in (map(int, sys.argv[1:]) if sys.argv[1:] else SHORTS): fazer(n)
