"""Recorta pessoas de quadros de vídeo (fundo transparente), uma por instância.

Usa o Mask2Former COCO (instâncias), que já vem na biblioteca transformers:
nada de código remoto. Cada pessoa vira um PNG RGBA separado.

uso: python3 recortar_pessoas.py entrada.jpg pasta_saida [min_area=0.03]
"""
import sys, os, time
import numpy as np
import torch
from PIL import Image, ImageFilter
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation

MODELO = "facebook/mask2former-swin-small-coco-instance"
_proc = _mod = None


def carregar():
    global _proc, _mod
    if _mod is None:
        _proc = AutoImageProcessor.from_pretrained(MODELO)
        _mod = Mask2FormerForUniversalSegmentation.from_pretrained(MODELO).eval()
    return _proc, _mod


def pessoas(im, min_area=0.03, limiar=0.6):
    """Lista de (máscara float 0..1 do tamanho de im, caixa, score), maior primeiro."""
    proc, mod = carregar()
    with torch.no_grad():
        out = mod(**proc(images=im, return_tensors="pt"))
    r = proc.post_process_instance_segmentation(
        out, threshold=limiar, target_sizes=[im.size[::-1]])[0]
    seg = r["segmentation"].numpy()
    res = []
    for info in r["segments_info"]:
        if info["label_id"] != 0:  # 0 = person no COCO
            continue
        m = (seg == info["id"])
        if m.mean() < min_area:
            continue
        ys, xs = np.nonzero(m)
        res.append((m.astype(np.float32), (xs.min(), ys.min(), xs.max(), ys.max()), info["score"]))
    res.sort(key=lambda x: -x[0].sum())
    return res


def recorte(im, mascara, suave=1.5):
    """PNG RGBA recortado na caixa da máscara, com borda suavizada."""
    a = Image.fromarray((mascara * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(suave))
    rgba = im.convert("RGBA")
    rgba.putalpha(a)
    return rgba.crop(rgba.getbbox())


if __name__ == "__main__":
    ent, saida = sys.argv[1], sys.argv[2]
    min_area = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
    os.makedirs(saida, exist_ok=True)
    im = Image.open(ent).convert("RGB")
    t = time.time()
    ps = pessoas(im, min_area)
    print(f"{len(ps)} pessoas em {time.time()-t:.1f}s")
    base = os.path.splitext(os.path.basename(ent))[0]
    for i, (m, cx, sc) in enumerate(ps):
        recorte(im, m).save(os.path.join(saida, f"{base}_p{i}.png"))
        print(i, cx, round(sc, 2))
