"""Separa as figuras das folhas (fundo transparente) em PNGs individuais, por componentes conexos do alfa."""
import glob, os
import numpy as np
from PIL import Image
from scipy import ndimage
SRC = "/tmp/claude-0/-home-user-jogo/29b7d777-20bf-579d-a930-3c8999ff33a4/images"
OUT = "/tmp/claude-0/outros/videos-da-lala/abertura/sprites"
folhas = {"folha": 1, "enfeites": 3, "expressoes": 5, "poses": 6}
os.makedirs(OUT, exist_ok=True)
for nome, i in folhas.items():
    im = Image.open(f"{SRC}/{i}.webp").convert("RGBA")
    a = np.array(im)[..., 3]
    mask = ndimage.binary_dilation(a > 20, iterations=12)    # junta pedacinhos (brilhos, fios de cabelo)
    lab, n = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    itens = []
    for k, sl in enumerate(objs, 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h * w < 2500:
            continue
        crop = np.array(im)[sl].copy()
        crop[..., 3] = np.where(lab[sl] == k, crop[..., 3], 0)
        itens.append((sl[0].start // 150, sl[1].start, Image.fromarray(crop)))
    itens.sort(key=lambda t: (t[0], t[1]))                      # ordem de leitura: linha, depois coluna
    for j, (_, _, c) in enumerate(itens, 1):
        c.save(f"{OUT}/{nome}_{j:02d}.png")
    print(nome, len(itens))
