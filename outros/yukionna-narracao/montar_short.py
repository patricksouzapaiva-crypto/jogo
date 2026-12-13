"""Monta o Short da Yuki-onna (Ultimo Abrigo) com o mesmo acabamento do short da Rokurokubi
(outros/rokurokubi-narracao/montar_short.py, de onde vêm as ferramentas): gancho em cima, legenda grande embaixo
(até 3 palavras, com "pop"), Ken Burns lento, grão, trocas suaves, neve caindo (nevasca lá fora, flocos
subindo pelo telhado no fim), o frio azul tomando a tela no "Era eu", coração no zoom.
Sem tremor, sem cores separadas, sem cortes secos (pedido do usuário em 12/12).

Entradas (fora do git):
  /tmp/claude-0/outros/yukionna-shorts/imagens/01..12.png   (Drive: Shorts virais / Yuki-onna (gravura))
  /tmp/claude-0/outros/yukionna-shorts/narracao.json          (tempos do Whisper: [palavra, início, fim])
  previas/outros/yukionna-narracao/narracao.wav e trilha_contos_pesada.wav
Uso: python3 montar_short.py  → /tmp/claude-0/outros/yukionna-shorts/YukiOnna_short.mp4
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
TEXTO = TEXTO.replace("Ela parou de costurar.", "Ela parou de costurar.\n\nEra eu.")

TMP = Path("/tmp/claude-0/outros/yukionna-shorts")
IMG = TMP / "imagens"
PREV = RAIZ / "previas" / "outros" / "yukionna-narracao"
DUR = 45.0                 # regra dos shorts: até 45 s (a voz acaba em 43,6 s; o gongo final em 43,8 s)
FIM_VOZ = 43.60
GONGO_FIM = 43.80
GANCHO = ("NUNCA CONTE", "O QUE VIU NA NEVE")
SAI_GANCHO = 4.4

# (início, imagem, (cx0, cy0, z0), (cx1, cy1, z1))   todas as trocas são suaves
PLANOS = [
    (0.00, "01", (0.50, 0.40, 1.25), (0.50, 0.30, 1.05)),    # ela na nevasca (a câmera abre devagar)
    (4.60, "02", (0.45, 0.62, 1.05), (0.50, 0.55, 1.22)),    # os dois lenhadores na nevasca
    (7.50, "03", (0.40, 0.60, 1.20), (0.50, 0.55, 1.02)),    # a cabana, o fogo quase apagado
    (9.70, "04", (0.50, 0.70, 1.02), (0.62, 0.45, 1.35)),    # a porta abre sozinha: chega nela
    (12.50, "05", (0.50, 0.50, 1.05), (0.42, 0.42, 1.30)),   # o sopro no rosto do velho
    (16.80, "06", (0.50, 0.55, 1.05), (0.55, 0.30, 1.30)),   # o dedo nos lábios: sobe até o rosto dela
    (23.20, "07", (0.50, 0.70, 1.05), (0.62, 0.55, 1.25)),   # o encontro na estrada
    (28.40, "08", (0.50, 0.55, 1.15), (0.40, 0.45, 1.30)),   # os filhos; ela igual
    (32.60, "09", (0.50, 0.65, 1.05), (0.40, 0.60, 1.25)),   # a noite de inverno, a costura
    (35.80, "10", (0.45, 0.60, 1.05), (0.42, 0.62, 1.35)),   # as mãos param
    (37.70, "11", (0.50, 0.40, 1.05), (0.50, 0.33, 1.30)),   # "Era eu."
    (40.50, "12", (0.50, 0.75, 1.10), (0.40, 0.18, 1.25)),   # vira neve e sobe pela fresta do telhado
]
POS = []
# coração (o mesmo cálculo da trilha_contos_pesada.py da Yuki-onna): da noite de inverno até "costurar"
def batidas():
    out, tb, iv = [], 32.72 + 0.2, 1.3
    while tb < 36.90:
        out += [(tb, 1.0), (tb + 0.22, 0.55)]
        tb += iv
        iv = max(0.62, iv * 0.90)
    return out
BATIDAS = batidas()
BAIXA = (36.90, 38.95)     # a trilha baixa em "Era eu"; a imagem escurece junto, devagar
FRIO = [(13.88, 16.6, 0.35), (37.70, 45.0, 0.45)]   # o frio azul: o sopro e, de "Era eu" até o fim

LUZES = {"03": [(0.22, 0.56, 0.08)], "09": [(0.17, 0.78, 0.10)]}   # as brasas da cabana, o andon da costura
NEVOA = {"02": 0.10, "04": 0.08, "05": 0.14, "12": 0.12}
# neve: (força, vento, subindo)
NEVE = {"01": (1.0, 70, False), "02": (1.2, 120, False), "04": (0.6, 90, False), "07": (0.35, 15, False),
        "11": (0.30, 10, False), "12": (0.7, 10, True)}
POLEN = set()
POEIRA_P = R.Poeira(n=55, semente=8)


class Neve:
    """flocos em três camadas de profundidade (os de perto maiores, mais rápidos e borrados)"""
    def __init__(self, n=260, semente=4):
        r = np.random.default_rng(semente)
        self.x, self.y = r.uniform(0, W, n), r.uniform(0, H, n)
        self.z = r.choice([0.45, 0.75, 1.3], n, p=[0.5, 0.33, 0.17])
        self.f = r.uniform(0, 6.3, n)

    def camada(self, t, forca, vento, sobe):
        c = np.zeros((H // 2, W // 2), np.float32)
        k = int(len(self.x) * min(1.0, forca))
        vy = (-1 if sobe else 1) * 140 * self.z[:k]
        xs = (self.x[:k] + vento * self.z[:k] * t + 25 * np.sin(t * 0.9 + self.f[:k])) % W
        ys = (self.y[:k] + vy * t) % H
        for x, y, z in zip(xs, ys, self.z[:k]):
            cv2.circle(c, (int(x / 2), int(y / 2)), max(1, int(z * 2.2)), 0.55 + 0.45 * min(1, z), -1, cv2.LINE_AA)
        c = cv2.GaussianBlur(c, (0, 0), 1.3)
        return cv2.resize(c, (W, H))[..., None] * min(1.0, 0.6 + 0.4 * forca)


NEVE_P = Neve()


def frio(tt):
    v = 0.0
    for a, b, f in FRIO:
        if a <= tt < b:
            v = max(v, f * min(1.0, (tt - a) / 1.2) * (1 if b - tt > 1.0 or b >= DUR else (b - tt)))
    return v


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
    chunks = [(tx, a, min(chunks[k + 1][1], b + 1.2) if k + 1 < len(chunks) else b + 1.2,
               VERM if tx.startswith("ERA EU") else c) for k, (tx, a, b, c) in enumerate(chunks)]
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
        if BATIDAS[0][0] <= tt < PLANOS[10][0]:                 # o coração: pulso leve no zoom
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
        if nome in NEVE:
            fz, vt, sb = NEVE[nome]
            img = img + NEVE_P.camada(tt, fz, vt, sb) * np.float32([1.0, 0.97, 0.94]) * 0.85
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
        fr = frio(tt)                                            # o frio: tira a cor quente e puxa para o azul
        if fr > 0:
            cinza = quadro.mean(2, keepdims=True)
            quadro = quadro * (1 - fr) + (cinza * np.float32([1.12, 1.0, 0.86])) * fr
        # "Ela parou de costurar… Era eu": escurece devagar e volta com o golpe (sem corte seco)
        g = float(np.interp(tt, [BAIXA[0], BAIXA[0] + 0.8, BAIXA[1] - 0.2, BAIXA[1] + 0.5], [1, 0.62, 0.62, 1]))
        quadro = quadro * g
        grao = np.random.default_rng(q // 2).normal(0, 0.028, (H // 2, W // 2)).astype(np.float32)
        quadro = quadro + cv2.resize(grao, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        tela = quadro * somb
        if BATIDAS[0][0] <= tt < PLANOS[10][0]:                 # o coração aperta as bordas
            pulso = sum(v * math.exp(-(tt - b) / 0.12) for b, v in BATIDAS if 0 <= tt - b < 0.6)
            tela = tela * (1 - 0.10 * pulso * (1 - somb))
        if tt > GONGO_FIM:                                       # no fim, as bordas fecham devagar sobre ela
            u = min(1.0, (tt - GONGO_FIM) / 1.0)
            tela = tela * (1 - 0.35 * u * (1 - somb))
        sai_gancho = 1.0 - min(1.0, max(0.0, (tt - SAI_GANCHO) / 0.6))   # o gancho sai depois do aviso dito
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
        if tt > FIM_VOZ - 0.4:
            R.por(tela, rotulo, 1760, min(1.0, (tt - FIM_VOZ + 0.4) / 0.5))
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
    saida = TMP / "YukiOnna_short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(som), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(saida)], check=True)
    video.unlink()
    som.unlink()
    print("ok", saida)


if __name__ == "__main__":
    main()
