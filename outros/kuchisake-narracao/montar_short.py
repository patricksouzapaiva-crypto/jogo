"""Monta o Short da Kuchisake-onna (Ultimo Abrigo) com o mesmo acabamento dos shorts da Rokurokubi e da Yuki-onna
(as ferramentas vêm de outros/rokurokubi-narracao/montar_short.py, só leitura): gancho em cima, legenda grande
embaixo (até 3 palavras, com "pop"), Ken Burns lento, grão, trocas suaves, poeira no ar do fim de tarde.
Os dois sustos (as imagens extras 13 e 14, sem máscara) entram com troca rápida (dissolve curto, nunca corte seco),
um empurrão de câmera e um vermelho escuro subindo nas sombras. Sem tremor, sem cores separadas, sem som de falha.

Entradas (fora do git):
  /tmp/claude-0/outros/kuchisake-shorts/imagens/01..14.jpg   (Drive: kuchisake_onna_gravura_completo)
  /tmp/claude-0/outros/kuchisake-shorts/narracao.json          (tempos do Whisper: [palavra, início, fim])
  previas/outros/kuchisake-narracao/narracao_com_trilha_contos.wav  (voz + trilha, -14 LUFS)
Uso: python3 montar_short.py  → /tmp/claude-0/outros/kuchisake-shorts/Kuchisake_short.mp4
     QUADROS="0.5,26.5,43" python3 montar_short.py  → só salva esses quadros em JPG (conferência)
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

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
_spec = importlib.util.spec_from_file_location("roku", AQUI.parent / "rokurokubi-narracao" / "montar_short.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)     # ferramentas do short da Rokurokubi (só leitura)

W, H, FPS = R.W, R.H, R.FPS
BR, VERM = R.BR, R.VERM
TEXTO = next(ast.literal_eval(n.value) for n in ast.parse((AQUI / "gerar_narracao.py").read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TEXTO")
TEXTO = TEXTO.replace("… Ela se virou.", "Ela se virou.") + "\n\nEu sou bonita?"

TMP = Path("/tmp/claude-0/outros/kuchisake-shorts")
IMG = TMP / "imagens"
PREV = RAIZ / "previas" / "outros" / "kuchisake-narracao"
DUR = 45.0                 # regra dos shorts: até 45 s
FIM_VOZ = 42.45            # "Eu sou bonita?" (Aoede) acaba aqui
SUSTO = 42.60              # o golpe final da trilha
GANCHO = ("SE ELA PERGUNTAR,", "NÃO RESPONDA")
SAI_GANCHO = 4.6

# (início, imagem, (cx0, cy0, z0), (cx1, cy1, z1))
PLANOS = [
    (0.00, "01", (0.50, 0.42, 1.02), (0.50, 0.40, 1.28)),    # ela parada na rua, ao anoitecer (a câmera chega)
    (4.85, "02", (0.50, 0.62, 1.22), (0.50, 0.52, 1.04)),    # o menino volta sozinho da escola
    (9.65, "03", (0.50, 0.60, 1.04), (0.58, 0.45, 1.26)),    # na esquina, perto da caixa de correio
    (14.75, "04", (0.50, 0.62, 1.04), (0.52, 0.48, 1.28)),   # ela se abaixa até a altura dele
    (16.90, "05", (0.50, 0.50, 1.04), (0.50, 0.40, 1.34)),   # "eu sou bonita?" (chega nos olhos)
    (21.05, "06", (0.50, 0.40, 1.04), (0.45, 0.76, 1.36)),   # o chapéu e a tesoura no chão
    (24.05, "07", (0.50, 0.60, 1.04), (0.48, 0.45, 1.32)),   # ela tira a máscara (de costas)
    (26.22, "13", (0.50, 0.42, 1.22), (0.50, 0.38, 1.36)),   # SUSTO 1: o sorriso (imagem extra)
    (27.75, "08", (0.45, 0.72, 1.12), (0.42, 0.66, 1.26)),   # a avó ensinando
    (29.00, "09", (0.50, 0.62, 1.04), (0.38, 0.58, 1.26)),   # "mais ou menos"
    (31.60, "10", (0.50, 0.58, 1.04), (0.42, 0.70, 1.22)),   # ela confusa; ele corre
    (34.30, "11", (0.55, 0.55, 1.04), (0.40, 0.50, 1.26)),   # a mãe na cozinha, de costas
    (38.70, "12", (0.55, 0.50, 1.04), (0.58, 0.32, 1.40)),   # ela se virou: estava de máscara
    (SUSTO - 0.05, "14", (0.50, 0.42, 1.00), (0.50, 0.40, 1.22)),   # SUSTO 2: ela avança
]
TROCA = {"13": 0.22, "14": 0.18}          # dissolve curto nos sustos (o resto: 0,5 s)
EMPURRAO = {"13": 0.07, "14": 0.10}       # a câmera é empurrada para dentro no susto
SANGUE = [(26.22, 27.75, 0.30), (SUSTO - 0.05, DUR, 0.38)]   # vermelho escuro subindo nas sombras
POEIRA_EM = {"01", "02", "03", "04", "06", "07", "10"}


def batidas():
    """o coração (o mesmo cálculo da trilha): de "E ele correu." até "de costas" """
    out, tb, iv = [], 33.70, 0.95
    while tb < 37.75:
        out += [(tb, 1.0), (tb + 0.2, 0.55)]
        tb += iv
        iv = max(0.58, iv * 0.92)
    return out


BATIDAS = batidas()
BAIXA = (38.05, SUSTO)     # a trilha baixa em "de costas"; a imagem escurece junto, devagar, e volta no susto
POEIRA_P = R.Poeira(n=70, semente=19)
POEIRA_COR = np.float32([0.78, 0.88, 1.0])


def sangue(tt):
    v = 0.0
    for a, b, f in SANGUE:
        if a <= tt < b:
            v = max(v, f * min(1.0, (tt - a) / 0.35) * (1 if b - tt > 0.4 or b >= DUR else (b - tt) / 0.4))
    return v


def main():
    pal = R.alinhar(TEXTO, json.load(open(TMP / "narracao.json")))
    chunks = R.pedacos(pal, BR)
    chunks = [(tx, a, min(chunks[k + 1][1], b + 1.2) if k + 1 < len(chunks) else b + 1.2,
               VERM if ("BONITA" in tx and "SE ELA" not in tx) or tx.startswith("EU SOU") else c)
              for k, (tx, a, b, c) in enumerate(chunks)]
    fontes = {p[1]: cv2.imread(str(IMG / f"{p[1]}.jpg")).astype(np.float32) / 255 for p in PLANOS}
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
        if nome in EMPURRAO and tt >= t0:
            zx += EMPURRAO[nome] * (1 - math.exp(-(tt - t0) / 0.18)) * math.exp(-(tt - t0) / 1.6)
        if BATIDAS[0][0] <= tt < PLANOS[12][0]:                  # o coração: pulso leve no zoom
            zx += 0.012 * sum(v * math.exp(-(tt - b) / 0.09) for b, v in BATIDAS if 0 <= tt - b < 0.5)
        img = R.janela(fontes[nome], p, a0, a1, zx)
        if nome in POEIRA_EM:                                     # poeira boiando no fim de tarde
            img = img + POEIRA_P.camada(tt, 0.35) * POEIRA_COR * 0.30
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
        tr = TROCA.get(PLANOS[k][1], 0.5)
        if k > 0 and tt - ini[k] < tr:                           # troca suave entre as gravuras
            u = (tt - ini[k]) / tr
            u = u * u * (3 - 2 * u)
            quadro = plano(k - 1, tt, 1.0) * (1 - u) + quadro * u
        sg = sangue(tt)                                          # o vermelho escuro nas sombras
        if sg > 0:
            lum = quadro.mean(2, keepdims=True)
            escuro = np.clip(1.0 - lum * 1.6, 0, 1)
            quadro = quadro * (1 - 0.25 * sg) + (lum * np.float32([0.35, 0.40, 1.15])) * 0.25 * sg
            quadro = quadro * (1 - sg * escuro * np.float32([0.55, 0.60, 0.15]))
        # "de costas… Ela se virou… Eu sou bonita?": escurece devagar e volta com o susto (sem corte seco)
        g = float(np.interp(tt, [BAIXA[0], BAIXA[0] + 0.8, BAIXA[1] - 0.15, BAIXA[1] + 0.3], [1, 0.70, 0.66, 1]))
        quadro = quadro * g
        grao = np.random.default_rng(q // 2).normal(0, 0.028, (H // 2, W // 2)).astype(np.float32)
        quadro = quadro + cv2.resize(grao, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        tela = quadro * somb
        if BATIDAS[0][0] <= tt < PLANOS[12][0]:                  # o coração aperta as bordas
            pulso = sum(v * math.exp(-(tt - b) / 0.12) for b, v in BATIDAS if 0 <= tt - b < 0.6)
            tela = tela * (1 - 0.10 * pulso * (1 - somb))
        if tt > SUSTO + 0.6:                                     # no fim, as bordas fecham devagar sobre ela
            u = min(1.0, (tt - SUSTO - 0.6) / 1.2)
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
            if a - 0.05 <= tt < min(b, SUSTO + 0.6):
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
        if tt > SUSTO + 0.8:
            R.por(tela, rotulo, 1760, min(1.0, (tt - SUSTO - 0.8) / 0.5))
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
    saida = TMP / "Kuchisake_short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(PREV / "narracao_com_trilha_contos.wav"),
                    "-af", f"afade=t=out:st={DUR - 1.5}:d=1.5", "-t", str(DUR), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(saida)], check=True)
    video.unlink()
    print("ok", saida)


if __name__ == "__main__":
    main()
