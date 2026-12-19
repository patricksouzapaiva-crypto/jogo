"""Prepara as peças da abertura do Contos do Abrigo #2.
Entrada: pecas/E01..E07 (vidIQ) e k/Kxx.png (Drive). Saída: prep/ (texturas, sprites, profundidade)."""
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
B = "/tmp/claude-0/contos2"; P = f"{B}/pecas"; O = f"{B}/prep"; os.makedirs(O, exist_ok=True)
MIN = f"{B}/fontes/ShipporiMincho-Bold.ttf"
KANJI = "〇一二三四五六七八九十"

def capa(ep=2):
    # espelhada: a costura fica do lado da dobra (a capa gira em torno da costura)
    c = cv2.flip(cv2.imread(f"{P}/E04_capa.jpg")[21:1129, 614:1435], 1).copy()
    # etiqueta (medida antes de espelhar: x 62..203, y 52..647)
    w, h, y0 = 141, 595, 52; x0 = c.shape[1] - 62 - w
    im = Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    tinta = (28, 26, 34)
    f1 = ImageFont.truetype(MIN, 92); f2 = ImageFont.truetype(MIN, 40)
    y = y0 + 48
    for ch in "百物語":
        bb = d.textbbox((0, 0), ch, font=f1); cw = bb[2] - bb[0]
        d.text((x0 + (w - cw) / 2 - bb[0], y - bb[1]), ch, font=f1, fill=tinta); y += 112
    y += 30
    for ch in "第" + KANJI[ep] + "夜":
        bb = d.textbbox((0, 0), ch, font=f2); cw = bb[2] - bb[0]
        d.text((x0 + (w - cw) / 2 - bb[0], y - bb[1]), ch, font=f2, fill=tinta); y += 50
    c = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    # leve absorção da tinta no papel
    cv2.imwrite(f"{O}/capa.png" if ep == 2 else f"{O}/capa_ep{ep}.png", c)   # #3+: capa própria (第三夜…)

def aberto():
    s = cv2.imread(f"{P}/E05_aberto.jpg")
    g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
    m = (g > 38).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = 1 + np.argmax(st[1:, 4]); m = np.where(lab == i, 255, 0).astype(np.uint8)
    m = cv2.GaussianBlur(m, (5, 5), 0)
    cv2.imwrite(f"{O}/aberto.png", np.dstack([s, m]))

def velas():
    e = cv2.imread(f"{P}/E07_velas.jpg"); H, W = e.shape[:2]
    def corta(x0, x1, y0, y1):
        r = e[y0:y1, x0:x1]
        mask = np.zeros(r.shape[:2], np.uint8)
        bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
        cv2.grabCut(r, mask, (8, 8, r.shape[1] - 16, r.shape[0] - 16), bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
        a = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(a)
        i = 1 + np.argmax(st[1:, 4]); a = np.where(lab == i, 255, 0).astype(np.uint8)
        a = cv2.GaussianBlur(a, (3, 3), 0)
        return np.dstack([r, a])
    # vela apagada (direita) sem a fumaça: do pavio para baixo
    corpo = corta(1150, 1700, 455, 1090)
    cv2.imwrite(f"{O}/vela_corpo.png", corpo)
    # chama da vela acesa: alfa pela luminância acima do fundo
    ch = e[220:470, 560:720].astype(np.float32)
    bg = np.array([70, 52, 34], np.float32)
    d = np.clip((ch - bg).max(2) / 150.0, 0, 1)
    warm = np.clip((ch[:, :, 2] - ch[:, :, 0]) / 120.0, 0, 1)
    a = np.clip(d * (0.35 + 0.65 * warm) * 1.4, 0, 1)
    a[a < 0.12] = 0
    cv2.imwrite(f"{O}/chama.png", np.dstack([ch.astype(np.uint8), (a * 255).astype(np.uint8)]))
    print("vela", corpo.shape, "chama", ch.shape)

def profundidade(nomes):
    import torch
    from transformers import pipeline
    pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
    for n, cam in nomes:
        im = Image.open(cam).convert("RGB")
        dep = np.array(pipe(im)["predicted_depth"].squeeze().cpu().numpy() if hasattr(pipe(im)["predicted_depth"], "cpu") else pipe(im)["depth"], np.float32)
        dep = cv2.resize(dep, im.size, interpolation=cv2.INTER_CUBIC)
        dep = (dep - np.percentile(dep, 1)) / (np.percentile(dep, 99) - np.percentile(dep, 1) + 1e-6)
        np.save(f"{O}/prof_{n}.npy", np.clip(dep, 0, 1).astype(np.float16))
        cv2.imwrite(f"{O}/prof_{n}.png", (np.clip(dep, 0, 1) * 255).astype(np.uint8))
        print("prof", n)

def sem_chama(src, dst, caixa, linha_pavio=None):
    """06/12 (usuário: "a chama e a vela se duplicam" / "a chama aparece torta"): apaga a chama E o pavio PINTADOS
    (a chama animada traz o próprio pavio e é plantada na cera). caixa = (x0, x1, y0, y1) em 1920x1080.
    Preenchimento linha a linha (interpola entre a borda esquerda e a direita de cada linha: as tábuas e os
    caixilhos horizontais continuam) + a textura fina da vizinhança, em vez do borrão do inpaint."""
    a = cv2.imread(src); s = a.shape[1] / 1920
    x0, x1, y0, y1 = [int(v * s) for v in caixa]
    cr = a[y0:y1, x0:x1].astype(np.float32); L = cr.mean(2)
    m = ((L > 165) | ((cr[:, :, 2] > 175) & (cr[:, :, 2] - cr[:, :, 0] > 70))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    # o topo da cera: abaixo da chama, primeira linha clara e larga na coluna do pavio
    ys, xs = np.nonzero(m); xc = int(np.median(xs)); fundo = ys.max()
    topo = next(y for y in range(fundo + 3, m.shape[0]) if (L[y, max(0, xc - 25):xc + 25] > 150).mean() > 0.6)
    # o pavio: escuro, na coluna do meio, entre a chama e a cera
    pav = np.zeros_like(m); faixa = slice(max(0, xc - int(9 * s)), xc + int(9 * s))
    pav[ys.min():topo - 1, faixa] = (L[ys.min():topo - 1, faixa] < 110)
    m = cv2.morphologyEx(m | pav, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    m[topo - 1:] = 0
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(4 * s), int(4 * s))))
    out = cr.copy(); R = int(5 * s)                 # amostra as bordas FORA do halo laranja da chama
    fria = cr.copy(); quente = (cr[:, :, 2] - cr[:, :, 0]) > 25
    for y in range(m.shape[0]):
        xx = np.nonzero(m[y])[0]
        if not len(xx): continue
        a0, b0 = xx.min(), xx.max()
        def borda(x, passo):
            for k in range(60):
                xk = int(np.clip(x + passo * k, 0, m.shape[1] - 1))
                if not quente[y, xk] or k == 59:
                    seg_ = cr[y, max(0, xk - R // 2 * (passo < 0)):xk + 1 + R // 2 * (passo > 0)] if passo > 0 else cr[y, max(0, xk - R):xk + 1]
                    return seg_.reshape(-1, 3).mean(0) if len(seg_) else cr[y, xk]
        ce, cd = borda(a0 - 2, -1), borda(b0 + 2, +1)
        u = (np.arange(a0, b0 + 1) - a0) / max(1, b0 - a0)
        base = ce[None] * (1 - u[:, None]) + cd[None] * u[:, None]
        viz = cr[y, min(m.shape[1] - 1, b0 + 30):min(m.shape[1], b0 + 31 + (b0 - a0))]
        if len(viz) == b0 - a0 + 1:
            base = base + (viz - cv2.GaussianBlur(viz[None], (0, 0), 6)[0]) * 0.7
        out[y, a0:b0 + 1] = np.where(m[y, a0:b0 + 1, None] > 0, base, cr[y, a0:b0 + 1])
    out = np.where(m[:, :, None] > 0, cv2.GaussianBlur(out, (0, 0), 1.2), out)
    a[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    # costura suave
    mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)
    cv2.imwrite(dst, a); print("ok", dst, "topo da cera (1920):", round((y0 + topo) / s, 1), "pavio x:", round((x0 + xc) / s, 1))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "semchama":
        sem_chama(f"{B}/hd/E02.png", f"{B}/hd/E02_semchama.png", (905, 1005, 470, 660)); sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "capa": capa(int(sys.argv[1])); sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "prof":
        profundidade([("E01", f"{P}/E01_paisagem.jpg"), ("E02", f"{P}/E02_interior.jpg")]); sys.exit()
    capa(int(sys.argv[1]) if len(sys.argv) > 1 else 2); aberto(); velas()
    profundidade([("E01", f"{P}/E01_paisagem.jpg"), ("E02", f"{P}/E02_interior.jpg"),
                  ("K00a", f"{B}/k/K00a.png"), ("E06", f"{P}/E06_salao.jpg")])
