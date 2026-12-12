"""Monta o Short da Hasshaku-sama (Ultimo Abrigo) com o mesmo acabamento do short da Rokurokubi
(outros/rokurokubi-narracao/montar_short.py, de onde vêm as ferramentas): gancho em cima, legenda grande embaixo
(até 3 palavras, com "pop"), Ken Burns lento, grão, trocas suaves, névoa, poeira na luz, coração no zoom.
Sem tremor, sem cores separadas, sem cortes secos (pedido do usuário em 12/12).

Entradas (fora do git):
  /tmp/claude-0/outros/hasshaku-shorts/imagens/01..12.png   (Drive: Shorts virais / Hasshaku-sama (gravura))
  /tmp/claude-0/outros/hasshaku-shorts/narracao.json          (tempos do Whisper: [palavra, início, fim])
  previas/outros/hasshaku-narracao/narracao.wav e trilha_contos_pesada.wav
Uso: python3 montar_short.py  → /tmp/claude-0/outros/hasshaku-shorts/Hasshaku_short.mp4
     QUADROS="0.5,12,28.5" python3 montar_short.py  → só salva esses quadros em JPG (conferência)
"""
import ast
import importlib.util
import json
import math
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
_spec = importlib.util.spec_from_file_location("roku", AQUI.parent / "rokurokubi-narracao" / "montar_short.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)     # ferramentas do short da Rokurokubi (só leitura)

W, H, FPS, SR = R.W, R.H, R.FPS, R.SR
BR, VERM = R.BR, R.VERM
TEXTO = next(ast.literal_eval(n.value) for n in ast.parse((AQUI / "gerar_narracao.py").read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TEXTO")
TEXTO = TEXTO.replace('"', "").replace("po…", "pô…")

TMP = Path("/tmp/claude-0/outros/hasshaku-shorts")
IMG = TMP / "imagens"
PREV = RAIZ / "previas" / "outros" / "hasshaku-narracao"
DUR = 41.0                 # a trilha tem 41 s (a voz acaba em 38,1 s; o gongo final em 38,25 s)
FIM_VOZ = 38.10
GONGO_FIM = 38.25
GANCHO = ("NUNCA OLHE", "POR CIMA DA CERCA")

# (início, imagem, (cx0, cy0, z0), (cx1, cy1, z1))   todas as trocas são suaves
PLANOS = [
    (0.00, "01", (0.55, 0.42, 1.10), (0.45, 0.30, 1.32)),    # a cerca e o chapéu por cima (pô… pô… pô…)
    (6.20, "02", (0.45, 0.62, 1.05), (0.45, 0.50, 1.22)),    # o garoto olha
    (9.40, "03", (0.50, 0.70, 1.15), (0.50, 0.45, 1.02)),    # a cerca de dois metros (a câmera abre)
    (11.30, "04", (0.50, 0.55, 1.02), (0.50, 0.22, 1.30)),   # o chapéu passando por cima: a câmera sobe até ele
    (13.30, "05", (0.50, 0.55, 1.05), (0.42, 0.50, 1.22)),   # o avô sem cor
    (15.00, "06", (0.50, 0.45, 1.25), (0.50, 0.55, 1.02)),   # o quarto com sal nos cantos (a câmera abre)
    (17.80, "07", (0.40, 0.55, 1.05), (0.42, 0.50, 1.20)),   # a ordem, o relógio
    (21.35, "08", (0.50, 0.55, 1.02), (0.50, 0.35, 1.28)),   # bateram na janela: sobe até o chapéu
    (24.05, "09", (0.45, 0.70, 1.10), (0.36, 0.26, 1.30)),   # "Pode sair": do garoto até o chapéu na janela
    (27.15, "10", (0.50, 0.62, 1.05), (0.50, 0.66, 1.40)),   # o sal preto
    (28.85, "11", (0.55, 0.60, 1.05), (0.55, 0.55, 1.20)),   # de manhã, o avô jura
    (31.65, "12", (0.40, 0.75, 1.10), (0.765, 0.41, 2.10)),  # a estátua quebrada → a estrada → ela, lá longe
]
# o pô… pô… pô…: um leve "aperto" de luz a cada um
POS = [0.68, 1.38, 2.06]
# coração (o mesmo cálculo da trilha_contos_pesada.py da Hasshaku): da uma da manhã até "Pode sair"
def batidas():
    out, tb, iv = [], 21.42 - 0.1, 1.4
    while tb < 26.12:
        out += [(tb, 1.0), (tb + 0.22, 0.55)]
        tb += iv
        iv = max(0.62, iv * 0.92)
    return out
BATIDAS = batidas()
BAIXA = (26.12, 28.22)     # a trilha baixa em "O sal ficou preto"; a imagem escurece junto, devagar

LUZES = {"06": [(0.67, 0.69, 0.10)]}                     # a lamparina do quarto
NEVOA = {"02": 0.10, "03": 0.06, "11": 0.16, "12": 0.14, "08": 0.06}
POLEN = {"01", "02", "03", "04"}                         # poeira de verão na luz do dia
POEIRA_P = R.Poeira(n=55, semente=8)


def mascara_luz(img, nome):
    h, w = img.shape[0] // R.Q, img.shape[1] // R.Q
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.zeros((h, w), np.float32)
    for x, y, r in LUZES.get(nome, []):
        m += np.exp(-(((xx - x * w) ** 2 + (yy - y * h) ** 2) / (2 * (r * w) ** 2)))
    return np.clip(m, 0, 1)


def audio(saida):
    v, sr = sf.read(str(PREV / "narracao.wav"), always_2d=True)
    nar = v.mean(1)
    nar = resample_poly(nar, SR, sr) if sr != SR else nar
    tri, srt = sf.read(str(PREV / "trilha_contos_pesada.wav"), always_2d=True)
    if srt != SR:
        tri = resample_poly(tri, SR, srt, axis=0)
    n = int(DUR * SR)
    voz = np.zeros(n)
    voz[:len(nar)] += nar[:n] / np.abs(nar).max()
    tri = np.pad(tri, ((0, max(0, n - len(tri))), (0, 0)))[:n]
    nivel = np.convolve(np.abs(voz), np.ones(int(0.3 * SR)) / (0.3 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    mix = voz[:, None] * 0.9 + tri * 0.40 * (1 - 0.4 * presenca)[:, None]
    f = int(1.5 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(str(saida), mix / (np.abs(mix).max() + 1e-9) * 0.93, SR)


def main():
    pal = R.alinhar(TEXTO, json.load(open(TMP / "narracao.json")))
    chunks = R.pedacos(pal, BR)
    chunks = [(tx, a, min(chunks[k + 1][1], b + 1.2) if k + 1 < len(chunks) else b + 1.2, c)
              for k, (tx, a, b, c) in enumerate(chunks)]
    fontes = {p[1]: cv2.imread(str(IMG / f"{p[1]}.png")).astype(np.float32) / 255 for p in PLANOS}
    luzes = {n: mascara_luz(im, n) for n, im in fontes.items() if n in LUZES}
    gan = R.texto_rgba(list(GANCHO), 112, W - 110, [BR, VERM])
    rotulo = R.texto_rgba(["ÚLTIMO ABRIGO"], 54, W - 200, [BR], 5)
    somb = R.sombras()
    ini = [p[0] for p in PLANOS]
    cache = {}

    def plano(k, tt, p=None):
        t0, nome, a0, a1 = PLANOS[k]
        prox = ini[k + 1] if k + 1 < len(PLANOS) else DUR
        if p is None:
            p = (tt - t0) / (prox - t0)
        zx = 1.0
        if BATIDAS[0][0] <= tt < PLANOS[9][0]:                  # o coração: pulso leve no zoom
            zx += 0.012 * sum(v * math.exp(-(tt - b) / 0.09) for b, v in BATIDAS if 0 <= tt - b < 0.5)
        img, M = R.janela(fontes[nome], p, a0, a1, zx, matriz=True)
        if nome in luzes:                                        # a chama tremendo no quarto trancado
            fl = R.chama(tt, int(nome))
            luz = R.para_tela(luzes[nome], M)
            img = img * (1 + luz * (0.30 * (fl - 1) + 0.12)) + luz * R.QUENTE * 0.10 * fl
            img = img * (1 + 0.03 * (fl - 1))
            img = img + POEIRA_P.camada(tt, luz) * R.QUENTE * 0.45
        if nome in POLEN:                                        # poeira de verão boiando no sol
            img = img + POEIRA_P.camada(tt, 0.35) * np.float32([0.80, 0.92, 1.0]) * 0.35
        if nome in NEVOA:
            n = R.nevoa(tt, NEVOA[nome])
            img = img * (1 - n) + n * np.float32([0.84, 0.82, 0.78])
        if nome == "01":                                         # pô… pô… pô…: a luz "aperta" de leve a cada um
            img = img * (1 - sum(0.10 * math.exp(-(tt - b) / 0.25) for b in POS if 0 <= tt - b < 1.0))
        return img

    video = TMP / "_video.mp4"
    teste = [float(x) for x in os.environ.get("QUADROS", "").split(",") if x]
    pr = None if teste else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-tune", "grain", "-pix_fmt", "yuv420p",
         str(video)], stdin=subprocess.PIPE)
    for q in ([round(x * FPS) for x in teste] or range(int(DUR * FPS))):
        tt = q / FPS
        k = max(i for i in range(len(PLANOS)) if ini[i] <= tt)
        quadro = plano(k, tt)
        if k > 0 and tt - ini[k] < 0.5:                          # troca suave entre as gravuras
            u = (tt - ini[k]) / 0.5
            quadro = plano(k - 1, tt, 1.0) * (1 - u) + quadro * u
        # "Pode sair… O sal ficou preto": escurece devagar e volta com o golpe (sem corte seco)
        g = float(np.interp(tt, [BAIXA[0], BAIXA[0] + 0.8, BAIXA[1] - 0.2, BAIXA[1] + 0.5], [1, 0.62, 0.62, 1]))
        quadro = quadro * g
        grao = np.random.default_rng(q // 2).normal(0, 0.028, (H // 2, W // 2)).astype(np.float32)
        quadro = quadro + cv2.resize(grao, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        tela = quadro * somb
        if BATIDAS[0][0] <= tt < PLANOS[9][0]:                  # o coração aperta as bordas
            pulso = sum(v * math.exp(-(tt - b) / 0.12) for b, v in BATIDAS if 0 <= tt - b < 0.6)
            tela = tela * (1 - 0.10 * pulso * (1 - somb))
        if tt > GONGO_FIM:                                       # no fim, as bordas fecham devagar sobre ela
            u = min(1.0, (tt - GONGO_FIM) / 2.5)
            tela = tela * (1 - 0.35 * u * (1 - somb))
        sai_gancho = 1.0 - min(1.0, max(0.0, (tt - 5.6) / 0.8))     # o gancho sai depois da regra dita
        if tt < 0.6:
            gg = cv2.resize(gan, None, fx=0.9 + 0.1 * tt / 0.6, fy=0.9 + 0.1 * tt / 0.6)
            cx = np.zeros_like(gan)
            x0 = (W - gg.shape[1]) // 2
            cx[:gg.shape[0], x0:x0 + gg.shape[1]] = gg[:gan.shape[0]]
            R.por(tela, cx, 80 + (gan.shape[0] - gg.shape[0]) // 2, min(1.0, tt / 0.4))
        elif sai_gancho > 0:
            R.por(tela, gan, 80, sai_gancho)
        for tx, a, b, cor in chunks:                             # legenda com "pop"
            if a - 0.05 <= tt < b:
                chave = (tx, cor)
                if chave not in cache:
                    cache[chave] = R.texto_rgba([tx], 108, W - 100, [cor], 9)
                leg = cache[chave]
                e = tt - (a - 0.05)
                if e < 0.14:
                    f = 0.82 + 0.18 * (e / 0.14) + 0.05 * math.sin(math.pi * e / 0.14)
                    gl = cv2.resize(leg, None, fx=f, fy=f)
                    lg = np.zeros_like(leg)
                    hh, ww = min(gl.shape[0], leg.shape[0]), min(gl.shape[1], W)
                    y0, x0 = (leg.shape[0] - hh) // 2, (W - ww) // 2
                    lg[y0:y0 + hh, x0:x0 + ww] = gl[:hh, (gl.shape[1] - ww) // 2:(gl.shape[1] - ww) // 2 + ww]
                    leg = lg
                R.por(tela, leg, 1500)
                break
        if tt > FIM_VOZ + 0.9:
            R.por(tela, rotulo, 1760, min(1.0, (tt - FIM_VOZ - 0.9) / 0.6))
        if tt < 0.3:
            tela = tela * (tt / 0.3)
        if tt > DUR - 1.2:
            tela = tela * ((DUR - tt) / 1.2)
        out = (np.clip(tela, 0, 1) * 255).astype(np.uint8)
        if teste:
            cv2.imwrite(str(TMP / f"teste_{tt:05.2f}.jpg"), out)
            continue
        pr.stdin.write(out.tobytes())
    if teste:
        return
    pr.stdin.close()
    pr.wait()
    som = TMP / "_audio.wav"
    audio(som)
    saida = TMP / "Hasshaku_short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(som), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(saida)], check=True)
    video.unlink()
    som.unlink()
    print("ok", saida)


if __name__ == "__main__":
    main()
