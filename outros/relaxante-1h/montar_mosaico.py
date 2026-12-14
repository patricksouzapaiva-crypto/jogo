#!/usr/bin/env python3
"""Junta todos os clipes da cena (código + IA) num ciclo longo em loop perfeito.

Uso: python3 montar_mosaico.py SAIDA.mp4 codigo.mp4 IA1.mp4 [IA2.mp4 ...]

- Todos os clipes de IA começam iguais à imagem original e derivam com o tempo.
- O loop por código (20 s) é a "âncora": fica sempre igual à imagem.
- Ordem: IA1, código, IA2, código, ... e depois a ordem invertida, com o
  código entrando em fases diferentes. Cada clipe de IA é usado inteiro.
- As emendas são fusões de 3 s (curva suave), nos pontos de menor diferença.
- O último trecho funde de volta no primeiro: o arquivo repete sem emenda.
"""
import subprocess
import sys

import cv2
import numpy as np

SAI, COD, IAS = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H, FPS, L = 1920, 1080, 24, 72


def ler(p):
    c = cv2.VideoCapture(p)
    fr = []
    while True:
        ok, f = c.read()
        if not ok:
            break
        if f.shape[1] != W:
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
            bl = cv2.GaussianBlur(f, (0, 0), 1.2)
            f = cv2.addWeighted(f, 1.35, bl, -0.35, 0)  # nitidez leve após ampliar
        fr.append(f)
    return fr


C = ler(COD)
NC = len(C)
IA = [ler(p) for p in IAS]
mini = lambda f: cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA).astype(np.float32)
Cm = np.array([mini(f) for f in C])
IAm = [np.array([mini(f) for f in v]) for v in IA]


def jan_c(p):
    return Cm[np.arange(p, p + L) % NC]


def custo_saida(k, p):   # fim do clipe IA k -> código na fase p
    return float(np.abs(IAm[k][-L:] - jan_c(p)).mean())


def custo_entrada(p, k):  # código na fase p -> começo do clipe IA k
    return float(np.abs(jan_c(p) - IAm[k][:L]).mean())


n = len(IA)
ordem = list(range(n)) + list(range(n - 1, -1, -1)) if n > 1 else [0, 0]
fases = np.arange(0, NC, 4)
SAIDA = {k: np.array([custo_saida(k, p) for p in fases]) for k in range(n)}
ENTRA = {k: np.array([custo_entrada(p, k) for p in fases]) for k in range(n)}

seg = []  # (fonte, início, nº de quadros incluindo a sobreposição final de L)
usadas = set()
for idx, k in enumerate(ordem):
    seg.append(("IA", k, 0, len(IA[k])))
    prox = ordem[(idx + 1) % len(ordem)]
    melhor = None
    for a, pa in enumerate(fases):
        for b, pb in enumerate(fases):
            dur = (pb - pa) % NC + L  # trecho do código: de pa até pb (+ fusão)
            if not (L + 5 * FPS <= dur <= L + 10 * FPS):
                continue
            c = SAIDA[k][a] + ENTRA[prox][b] + (3.0 if (pa, pb) in usadas else 0)
            if melhor is None or c < melhor[0]:
                melhor = (c, pa, dur)
    c, pa, dur = melhor
    usadas.add((pa, (pa + dur - L) % NC))
    seg.append(("C", None, int(pa), int(dur)))
    print(f"IA{k+1} -> código fase {pa} ({dur/FPS:.1f}s) -> IA{prox+1}  custo {c:.2f}")


def quadro(s, i):
    tipo, k, ini, _ = s
    return IA[k][ini + i] if tipo == "IA" else C[(ini + i) % NC]


total = sum(s[3] - L for s in seg)
print("ciclo:", total, "quadros =", round(total / FPS, 1), "s")
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                       "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SAI],
                      stdin=subprocess.PIPE)
for si, s in enumerate(seg):
    nxt = seg[(si + 1) % len(seg)]
    # o começo de cada segmento (L quadros) sai fundido no fim do anterior;
    # o do primeiro sai na fusão final, fechando o loop
    for i in range(L, s[3] - L):
        ff.stdin.write(quadro(s, i).tobytes())
    for i in range(L):
        a = (i + 0.5) / L
        a = a * a * (3 - 2 * a)
        f = quadro(s, s[3] - L + i).astype(np.float32) * (1 - a) + quadro(nxt, i).astype(np.float32) * a
        ff.stdin.write((f + 0.5).astype(np.uint8).tobytes())
ff.stdin.close()
ff.wait()
print("ok", SAI)
