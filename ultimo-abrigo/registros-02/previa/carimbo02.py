"""Carimbo P5 "REGISTRO 02": o P5 "REGISTRO 01" do pacote com o último algarismo trocado. O carimbo é endireitado,
o "1" é apagado, um "2" em fonte black condensada (mesma altura e largura do "0" ao lado) entra com a mesma tinta e
os mesmos falhados de borracha, e tudo volta ao ângulo original. Saída: $ABRIGO_ID/reg02/P5_REGISTRO_02_transparente.png"""
import os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade"))
src = cv2.imread(str(ID / "P5_REGISTRO_01_transparente.png"), cv2.IMREAD_UNCHANGED)
h, w = src.shape[:2]; a = src[..., 3]
# ângulo medido no retângulo da borda (minAreaRect), e os glifos "0" e "1" por colunas vazias no carimbo reto
ang = -5.81
M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
reto = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC)
ar = reto[..., 3]
on = (ar[370:710] > 100).sum(0) > 20; runs, x = [], 0
while x < w:
    if on[x]:
        s0 = x
        while x < w and on[x]: x += 1
        runs.append((s0, x))
    x += 1
runs = [r for r in runs if r[1] - r[0] > 60 and 400 < r[0] < 2700]
(z0, z1), (u0, u1) = runs[-2], runs[-1]
lin = (ar[:, z0:z1] > 100).sum(1) > 20; ys = np.where(lin)[0]; ys = ys[(ys > 280) & (ys < 750)]; y0, y1 = ys.min(), ys.max()
cor = np.median(reto[..., :3][ar > 200], axis=0)
# apaga o "1" (um pouco de folga) e desenha o "2"
reto[y0 - 6:y1 + 8, u0 - 6:u1 + 8, 3] = 0
gw = z1 - z0; gh = y1 - y0
ft = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 400)
im = Image.new("L", (600, 600), 0); ImageDraw.Draw(im).text((50, 20), "2", font=ft, fill=255)
g = np.asarray(im); yy, xx = np.where(g > 0); g = g[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
g = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
# falhados: a mesma textura do "0" (onde a tinta falha dentro do glifo), espelhada para não repetir igual
tex = ar[y0:y1, z0:z1].astype(np.float32) / 255; cheio = cv2.morphologyEx((tex > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31)))
falha = np.where(cheio > 0, tex, 1.0)[:, ::-1]
nx = u0 - 4
alfa = g * falha[:gh, :gw]
reto[y0:y1, nx:nx + gw, 3] = np.maximum(reto[y0:y1, nx:nx + gw, 3], (alfa * 255).astype(np.uint8))
reto[y0:y1, nx:nx + gw, :3][alfa > 0.05] = cor
Mi = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, 1.0)
out = cv2.warpAffine(reto, Mi, (w, h), flags=cv2.INTER_CUBIC)
(ID / "reg02").mkdir(exist_ok=True); cv2.imwrite(str(ID / "reg02" / "P5_REGISTRO_02_transparente.png"), out)
print("ângulo", round(ang, 2), "glifos", runs[-3:])
