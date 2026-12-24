"""Carimbo "EM ABERTO" (Registros 05): o ARQUIVADO da ficha 01-A com as letras trocadas. A tinta é separada do papel
(P4 em branco no mesmo lugar), o carimbo é endireitado, as letras de dentro da moldura são apagadas e "EM ABERTO"
entra na mesma fonte condensada, mesma tinta e com os mesmos falhados (textura das letras originais), e volta ao
ângulo. Saída: $ABRIGO_ID/reg05/carimbo_em_aberto.png (só a região CARIMBO, já sobre o papel em branco) e a máscara."""
import os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade")); OUT = ID / "reg05"; OUT.mkdir(exist_ok=True)
CAR = (slice(660, 1080), slice(1760, 3010))
arq = cv2.imread(str(ID / "01-A_Arquivado_4_Lamparinas.jpg"))[CAR].astype(np.float32)
pap = cv2.imread(str(ID / "P4_Ficha_em_Branco.png"))[CAR].astype(np.float32)
# tinta = onde o vermelho domina e difere do papel
d = np.abs(arq - pap).sum(2); r = arq[..., 2] - (arq[..., 0] + arq[..., 1]) / 2
al = np.clip((d - 40) / 80, 0, 1) * np.clip((r - 20) / 40, 0, 1)
cor = np.median(arq[al > 0.9], axis=0)
ys, xs = np.where(al > 0.5); rect = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
(cx, cy), (rw, rh), ang = rect
if rw < rh: ang -= 90; rw, rh = rh, rw
h, w = al.shape; M = cv2.getRotationMatrix2D((cx, cy), ang, 1.0)
ar = cv2.warpAffine(al, M, (w, h), flags=cv2.INTER_CUBIC)
# moldura: as linhas de borda ocupam ~12 % da altura em cada lado; as letras ficam no miolo
x0, x1 = int(cx - rw / 2), int(cx + rw / 2); y0, y1 = int(cy - rh / 2), int(cy + rh / 2)
mx, my = int(rw * 0.07), int(rh * 0.22)
miolo = ar[y0 + my:y1 - my, x0 + mx:x1 - mx].copy()
cols = np.where((miolo > 0.5).sum(0) > 3)[0]; rows = np.where((miolo > 0.5).sum(1) > 3)[0]
lx0, lx1 = cols.min() + x0 + mx, cols.max() + x0 + mx; ly0, ly1 = rows.min() + y0 + my, rows.max() + y0 + my
tex = ar[ly0:ly1, lx0:lx1].copy()
# falhados: furinhos redondos espalhados como os do original (sem herdar o contorno das letras antigas)
rng = np.random.default_rng(5); furo = np.zeros((ly1 - ly0, lx1 - lx0), np.float32)
for _ in range(int(furo.size / 260)):
    cv2.circle(furo, (int(rng.uniform(0, furo.shape[1])), int(rng.uniform(0, furo.shape[0]))),
               int(rng.choice([1, 2, 2, 3, 3, 4, 5])), float(rng.uniform(0.5, 1.0)), -1, cv2.LINE_AA)
furo = cv2.GaussianBlur(furo, (0, 0), 0.7)
ar[int(y0 + rh * 0.19):int(y1 - rh * 0.15), x0 + mx // 2:x1 - mx // 2] = 0
n_, lab, st, _ = cv2.connectedComponentsWithStats((ar > 0.2).astype(np.uint8))   # restos soltos da letra antiga
for k in range(1, n_):
    bx, by, bw, bh, area = st[k]
    if area < 1500 and by > y0 + rh * 0.12 and by + bh < y1 - rh * 0.08 and bx > x0 + mx // 2 and bx + bw < x1 - mx // 2:
        ar[lab == k] = 0
gw, gh = lx1 - lx0, ly1 - ly0
ft = ImageFont.truetype(os.environ.get("ABRIGO_FONTES", "/tmp/claude-0/abrigo/fontes") + "/Anton.ttf", 300)
im = Image.new("L", (2600, 500), 0); ImageDraw.Draw(im).text((20, 20), "EM ABERTO", font=ft, fill=255)
g = np.asarray(im); yy, xx = np.where(g > 0); g = g[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
g = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
ft2 = 1 - furo * 0.75
ar[ly0:ly1, lx0:lx1] = np.maximum(ar[ly0:ly1, lx0:lx1], g * ft2)
Mi = cv2.getRotationMatrix2D((cx, cy), -ang, 1.0)
al2 = cv2.warpAffine(ar, Mi, (w, h), flags=cv2.INTER_CUBIC)[..., None]
out = pap * (1 - al2) + cor * al2
cv2.imwrite(str(OUT / "carimbo_em_aberto.png"), out.astype(np.uint8))
cv2.imwrite(str(OUT / "carimbo_em_aberto_teste.jpg"), np.vstack([arq, out]).astype(np.uint8))
print("ângulo", round(ang, 2), "letras", (lx0, ly0, lx1, ly1))
