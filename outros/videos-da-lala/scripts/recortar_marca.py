"""Recorta o coelho e a cereja da marca d'água original (fundo verde).

Coelho: Mask2Former COCO (teddy bear 77 + laço/gravata 27), refinado com
chave de verde para a borda. Cereja: chave de verde, tirando a letra "a"
e a sombra dela (pixels neutros ligados à borda esquerda do recorte).

uso: python3 recortar_marca.py marca.jpeg pasta_saida
Gera marca_coelho.png e marca_cereja.png (RGBA, ampliados 4x).
"""
import sys, os
import numpy as np
import torch
from PIL import Image, ImageFilter
from scipy import ndimage as nd
import recortar_pessoas as R

ESC = 4
CX_COELHO = (0, 140, 200, 330)
CX_CEREJA = (925, 135, 1080, 315)


def verde_ref(im):
    a = np.asarray(im).astype(np.float32)
    canto = np.concatenate([a[:30, :30].reshape(-1, 3), a[-30:, -30:].reshape(-1, 3)])
    return np.median(canto, axis=0)


def alfa_chave(a, verde, d0=28, d1=90):
    """0 no verde, 1 longe dele (distância de cor)."""
    d = np.sqrt(((a - verde) ** 2).sum(-1))
    return np.clip((d - d0) / (d1 - d0), 0, 1)


def despill(a, alfa, verde):
    """Tira o verde que vazou na borda semitransparente."""
    out = a.copy()
    k = (alfa > 0.02) & (alfa < 0.98)
    al = alfa[k][:, None]
    out[k] = np.clip((a[k] - (1 - al) * verde) / np.maximum(al, 0.15), 0, 255)
    g = out[..., 1]; lim = np.maximum(out[..., 0], out[..., 2])
    out[..., 1] = np.where(k, np.minimum(g, lim + 12), g)
    return out


def coelho(im, verde):
    c = im.crop(CX_COELHO).resize(((CX_COELHO[2] - CX_COELHO[0]) * ESC,
                                    (CX_COELHO[3] - CX_COELHO[1]) * ESC), Image.LANCZOS)
    proc, mod = R.carregar()
    with torch.no_grad():
        out = mod(**proc(images=c, return_tensors="pt"))
    r = proc.post_process_instance_segmentation(out, threshold=0.3, target_sizes=[c.size[::-1]])[0]
    seg = r["segmentation"].numpy()
    m = np.zeros(seg.shape, bool)
    for i in r["segments_info"]:
        if i["label_id"] in (77, 27):
            m |= seg == i["id"]
    m = nd.binary_fill_holes(nd.binary_closing(m, iterations=6))
    a = np.asarray(c).astype(np.float32)
    # borda: dentro da máscara (um pouco dilatada), alfa da chave de verde
    dil = nd.binary_dilation(m, iterations=6)
    alfa = np.where(dil, alfa_chave(a, verde), 0.0)
    # dentro do corpo, só some o que é verde mesmo (olhos escuros ficam)
    r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
    eh_verde = (g_ > r_ + 30) & (g_ > b_ + 12)
    ero = nd.binary_erosion(m, iterations=8)
    alfa = np.where(ero & ~eh_verde, 1.0, alfa)
    alfa = np.asarray(Image.fromarray((alfa * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    return a, alfa


def cereja(im, verde):
    c = im.crop(CX_CEREJA).resize(((CX_CEREJA[2] - CX_CEREJA[0]) * ESC,
                                    (CX_CEREJA[3] - CX_CEREJA[1]) * ESC), Image.LANCZOS)
    a = np.asarray(c).astype(np.float32)
    alfa = alfa_chave(a, verde, 18, 80)
    # letra "a" + sombra: branco/preto sem cor, ligados à borda esquerda
    mx, mn = a.max(-1), a.min(-1)
    neutro = ((mx - mn) < 28) & ((mx > 215) | (mx < 70))
    neutro = nd.binary_opening(neutro, iterations=1)
    lab, _ = nd.label(neutro)
    tocam = np.unique(lab[:, :3])
    letra = np.isin(lab, tocam[tocam > 0])
    letra = nd.binary_dilation(letra, iterations=3)
    alfa = np.where(letra, 0.0, alfa)
    # só o maior pedaço (a cereja) e o brilho em volta dele
    lab, n = nd.label(alfa > 0.5)
    if n:
        tam = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
        corpo = lab == (1 + int(np.argmax(tam)))
        perto = nd.binary_dilation(nd.binary_fill_holes(corpo), iterations=40)
        alfa = np.where(perto, alfa, 0.0)
    # a cereja não tem nada escuro: o que é escuro é sombra das letras
    escuro = a.max(-1) < 95
    escuro = nd.binary_dilation(escuro, iterations=2)
    alfa = np.where(escuro, 0.0, alfa)
    return a, alfa


def salvar(a, alfa, verde, caminho):
    rgb = despill(a, alfa, verde)
    rgba = np.dstack([rgb, alfa * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    im.save(caminho)
    print(caminho, im.size)


if __name__ == "__main__":
    ent, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    im = Image.open(ent).convert("RGB")
    v = verde_ref(im)
    print("verde", v)
    salvar(*cereja(im, v), v, os.path.join(saida, "marca_cereja.png"))
    salvar(*coelho(im, v), v, os.path.join(saida, "marca_coelho.png"))
