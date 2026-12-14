#!/usr/bin/env python3
"""Anima por código uma cena parada (Lua Silenciosa) em loop perfeito.

Uso: python3 animar_cena.py IMAGEM SAIDA.mp4 [SEGUNDOS_LOOP=20] [FPS=24]

Tudo que se move tem período que divide o loop, então o último quadro
emenda no primeiro sem corte. A câmera fica parada.
Elementos: ondulação da água, brilho do reflexo da lua, lanternas
tremulando, estrelas piscando, névoa deslizando, salgueiro e juncos
balançando, vaga-lumes flutuando.
Coordenadas pensadas para a imagem 2000x1125 do pavilhão (escalam).
"""
import subprocess
import sys

import cv2
import numpy as np

ENT, SAI = sys.argv[1], sys.argv[2]
T = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 24
W, H = 1920, 1080
N = int(round(T * FPS))
rng = np.random.default_rng(7)

img = cv2.imread(ENT, cv2.IMREAD_COLOR)
img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
S = W / 2000.0  # escala das coordenadas originais
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def P(v):
    return v * S


def suave(m, k):
    k = int(k) | 1
    return cv2.GaussianBlur(m.astype(np.float32), (k, k), 0)


def faixa(v, a, b):
    """0 antes de a, 1 depois de b (rampa suave)."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


b_, g_, r_ = img[..., 0], img[..., 1], img[..., 2]
luma = 0.114 * b_ + 0.587 * g_ + 0.299 * r_

# ---------- máscaras ----------
# pavilhão + píer (não podem deformar)
pav = np.zeros((H, W), np.float32)
cv2.fillPoly(pav, [np.int32(np.array([[285, 250], [935, 250], [935, 800], [880, 800],
                                       [880, 700], [0, 700], [0, 690], [285, 690]]) * S)], 1)
cv2.fillPoly(pav, [np.int32(np.array([[0, 670], [540, 670], [540, 860], [0, 860]]) * S)], 1)
pav = suave(pav, 15)

# água: abaixo do horizonte, azulada
agua = faixa(yy, P(640), P(665)) * (1 - pav)
agua *= np.clip((b_ - r_ - 0.02) * 12, 0, 1)
agua = suave(agua, 9)

# salgueiro (canto superior esquerdo), mais solto na ponta dos galhos
salg = np.zeros((H, W), np.float32)
cv2.fillPoly(salg, [np.int32(np.array([[0, 0], [680, 0], [680, 650], [0, 650]]) * S)], 1)
salg = suave(salg * (1 - pav), 41) * faixa(yy, P(40), P(500)) * faixa(xx, P(60), P(220))

# juncos e capim da frente: balançam mais nas pontas (em cima)
junco = np.zeros((H, W), np.float32)
for poly in ([[1500, 690], [2000, 690], [2000, 1125], [1500, 1125]],
             [[0, 780], [520, 780], [520, 1125], [0, 1125]],
             [[940, 940], [1220, 940], [1220, 1125], [940, 1125]]):
    cv2.fillPoly(junco, [np.int32(np.array(poly) * S)], 1)
verde = np.clip((g_ - b_ * 0.85) * 8 + (0.35 - luma) * 2, 0, 1)
junco = suave(junco * verde, 7) * (1 - faixa(yy, P(1000), P(1125)) * 0.85)

# reflexo da lua (coluna) e reflexo das lanternas
col_lua = np.exp(-((xx - P(1360)) / P(120)) ** 2) * faixa(yy, P(645), P(680)) * (1 - faixa(yy, P(950), P(1060)))
col_lan = (np.exp(-((xx - P(652)) / P(40)) ** 2) + np.exp(-((xx - P(855)) / P(35)) ** 2)) \
    * faixa(yy, P(800), P(830)) * (1 - faixa(yy, P(960), P(1010)))
brilho_ref = np.clip((luma - 0.42) * 4, 0, 1)

# estrelas: pontinhos claros no céu, longe da lua
fundo = cv2.GaussianBlur(luma, (0, 0), 3)
pico = (luma - fundo) > 0.10
lua_d = np.hypot(xx - P(1362), yy - P(255))
ceu = (yy < P(470)) & (lua_d > P(150)) & (xx > P(620))
n_est, lab = cv2.connectedComponents((pico & ceu).astype(np.uint8))
fase_est = rng.uniform(0, 2 * np.pi, n_est).astype(np.float32)
freq_est = rng.integers(1, 4, n_est).astype(np.float32)
est_mask = suave((lab > 0).astype(np.float32), 5) * 1.6

# névoa: textura de ruído suave sobre a linha d'água
def ruido(w, h, esc):
    r = rng.random((max(2, h // esc), max(2, w // esc))).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)


nev_tex = (0.6 * ruido(W + 400, H, 120) + 0.4 * ruido(W + 400, H, 50))
nev_tex = cv2.GaussianBlur(nev_tex, (0, 0), 25)
nev_tex = (nev_tex - nev_tex.min()) / (nev_tex.max() - nev_tex.min())
nev_band = np.exp(-((yy - P(625)) / P(38)) ** 2) * faixa(xx, P(900), P(1150))
nev_cor = np.array([0.80, 0.70, 0.58], np.float32)  # BGR azulado

# lanternas
lanternas = [(P(652), P(512), P(75), 0.0), (P(855), P(528), P(62), 1.7)]
cor_lan = np.array([0.45, 0.75, 1.0], np.float32)  # BGR laranja quente

# vaga-lumes: caminhos fechados (Lissajous com frequências inteiras)
NV = 28
zonas = [(80, 520, 780, 1080), (1500, 1950, 760, 1060), (1000, 1480, 820, 1000), (60, 400, 600, 760)]
vag = []
for i in range(NV):
    x0, x1, y0, y1 = zonas[i % len(zonas)]
    vag.append(dict(cx=P(rng.uniform(x0, x1)), cy=P(rng.uniform(y0, y1)),
                    ax=P(rng.uniform(15, 45)), ay=P(rng.uniform(8, 25)),
                    fx=int(rng.integers(1, 3)), fy=int(rng.integers(1, 3)),
                    px=rng.uniform(0, 6.28), py=rng.uniform(0, 6.28),
                    fb=int(rng.integers(2, 5)), pb=rng.uniform(0, 6.28),
                    r=P(rng.uniform(2.2, 3.4))))
cor_vag = np.array([0.45, 1.0, 0.85], np.float32)  # BGR amarelo-esverdeado
KR = int(P(28)) | 1


def brilho(cx, cy, raio, inten, cor, out):
    x0, x1 = int(max(0, cx - KR)), int(min(W, cx + KR))
    y0, y1 = int(max(0, cy - KR)), int(min(H, cy + KR))
    if x1 <= x0 or y1 <= y0:
        return
    d2 = (xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2
    g = np.exp(-d2 / (2 * raio ** 2)) + 0.35 * np.exp(-d2 / (2 * (raio * 4) ** 2))
    out[y0:y1, x0:x1] += (g * inten)[..., None] * cor


ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                       "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                       "-movflags", "+faststart", SAI], stdin=subprocess.PIPE)

TAU = 2 * np.pi
for f in range(N):
    t = f / N  # 0..1, loop perfeito
    w = TAU * t

    # deslocamento: água (linhas ondulando, mais forte perto da câmera)
    prof = faixa(yy, P(650), P(1100))
    dx = agua * (0.6 + 3.2 * prof) * (np.sin(yy * 0.21 / S + 3 * w) * 0.6
                                       + np.sin(yy * 0.057 / S - 2 * w + xx * 0.004) * 0.4)
    dy = agua * (0.3 + 0.9 * prof) * np.sin(xx * 0.011 / S + yy * 0.05 / S + 2 * w)
    # salgueiro: balanço lento, defasado pela altura
    dx += salg * P(4.0) * (np.sin(w + yy * 0.004 / S) * 0.8 + 0.2 * np.sin(2 * w + xx * 0.01 / S))
    # juncos: pontas balançam mais
    alt = 1 - faixa(yy, P(760), P(1110))
    dx += junco * P(3.0) * (0.3 + alt) * np.sin(w + xx * 0.006 / S + 1.3)

    quadro = cv2.remap(img, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    # reflexo da lua cintilando (manchas que correm pela coluna)
    cint = 0.5 + 0.5 * np.sin(yy * 0.35 / S + xx * 0.03 / S - 4 * w) * np.sin(yy * 0.09 / S + 2 * w)
    quadro *= (1 + (col_lua * brilho_ref * (cint - 0.45) * 0.55))[..., None]
    # reflexo das lanternas tremulando
    tremo = 0.5 + 0.5 * np.sin(yy * 0.3 / S - 3 * w)
    quadro *= (1 + col_lan * brilho_ref * (tremo - 0.5) * 0.5 * (1 + 0.3 * np.sin(5 * w)))[..., None]

    # estrelas piscando
    tw = 0.5 + 0.5 * np.sin(freq_est[lab] * w + fase_est[lab])
    quadro *= (1 + est_mask * (tw - 0.5) * 0.7)[..., None]

    # névoa deslizando (vai e volta devagar)
    off = int(200 + 180 * np.sin(w))
    nev = nev_tex[:, off:off + W] * nev_band
    quadro = quadro * (1 - (nev * 0.22)[..., None]) + (nev * 0.22)[..., None] * nev_cor

    # lanternas: halo tremulando
    add = np.zeros_like(quadro)
    for cx, cy, rr, ph in lanternas:
        fl = 0.16 + 0.05 * np.sin(3 * w + ph) + 0.03 * np.sin(7 * w + 2 * ph) + 0.02 * np.sin(11 * w + ph)
        d2 = (xx - cx) ** 2 + (yy - cy) ** 2
        add += (np.exp(-d2 / (2 * rr ** 2)) * fl)[..., None] * cor_lan
    # vaga-lumes
    for v in vag:
        cx = v["cx"] + v["ax"] * np.sin(v["fx"] * w + v["px"])
        cy = v["cy"] + v["ay"] * np.sin(v["fy"] * w + v["py"])
        bl = max(0.0, np.sin(v["fb"] * w + v["pb"])) ** 1.5
        brilho(cx, cy, v["r"], 0.9 * bl, cor_vag, add)
    quadro = 1 - (1 - quadro) * (1 - np.clip(add, 0, 1))  # tela

    ff.stdin.write((np.clip(quadro, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    if f % 48 == 0:
        print(f"{f}/{N}", flush=True)

ff.stdin.close()
ff.wait()
print("ok", SAI)
