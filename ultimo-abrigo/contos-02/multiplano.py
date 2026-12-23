"""Contos do Abrigo — câmera MULTIPLANO (08/12, nível acima do cenas25d).
A ilustração é separada em 3–4 camadas por distância (Depth-Anything V2), o que fica ESCONDIDO atrás de cada
camada é reconstruído (LaMa, ONNX local) e cada camada vira um plano numa distância real. Uma câmera de verdade
anda entre os planos: dá para fazer arco em volta do personagem, atravessar o primeiro plano, subir de grua…
sem esticar nada, porque nada é deformado: as camadas só se deslocam/escalam (o desenho continua o desenho).
Por cima: névoa entre os planos, partículas com profundidade (neve, folhas, chuva, vaga-lumes, poeira),
lanternas tremulando, foco que respira (o plano fora do foco desfoca de leve) e a luz viva.

Uso:  python3 multiplano.py SAIDA.mp4 cena1.json-like...   (ver CENAS_TESTE no fim)
"""
import math, os, subprocess, sys, json
from pathlib import Path
import cv2, numpy as np

W, H, FPS = 1920, 1080, 30
BASE = Path(os.environ.get("CONTOS_MULTI", "/tmp/claude-0/contos2/multi")); BASE.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).parent))
from cenas25d import profundidade  # mesmo mapa (cache), modelo Depth-Anything V2 Small


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)


def ease_s(x):  # mais macio nas pontas, para um plano-sequência
    x = min(1.0, max(0.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)


# ---------------------------------------------------------------- preenchimento (LaMa)
_lama = None
def lama(img, mask):
    """img BGR uint8, mask 0/1 -> img com a área da máscara reconstruída (LaMa 512, em janelas)"""
    global _lama
    if _lama is None:
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download
        _lama = ort.InferenceSession(hf_hub_download("Carve/LaMa-ONNX", "lama_fp32.onnx"), providers=["CPUExecutionProvider"])
    h, w = img.shape[:2]; S = 512
    k = S / h; ws = int(round(w * k))
    im = cv2.resize(img, (ws, S), interpolation=cv2.INTER_AREA)
    mk = (cv2.resize(mask.astype(np.float32), (ws, S), interpolation=cv2.INTER_LINEAR) > 0.01).astype(np.float32)
    out = np.zeros((S, ws, 3), np.float32); pes = np.zeros((S, ws, 1), np.float32)
    xs = list(range(0, max(1, ws - S) + 1, 384))
    if xs[-1] != ws - S: xs.append(ws - S)
    for x0 in xs:
        a = im[:, x0:x0 + S, ::-1].astype(np.float32) / 255; m = mk[:, x0:x0 + S]
        r = _lama.run(None, {"image": a.transpose(2, 0, 1)[None], "mask": m[None, None]})[0][0].transpose(1, 2, 0)
        if r.max() <= 1.5: r = r * 255
        rampa = np.minimum(1, np.minimum(np.arange(S) + 1, S - np.arange(S)) / 64.0).astype(np.float32)[None, :, None]
        out[:, x0:x0 + S] += r[:, :, ::-1] * rampa; pes[:, x0:x0 + S] += rampa
    out /= np.maximum(pes, 1e-6)
    up = cv2.resize(out, (w, h), interpolation=cv2.INTER_CUBIC)
    # o preenchimento é mais macio que o desenho: devolve um pouco do grão do papel
    r = np.random.default_rng(1); grao = cv2.GaussianBlur(r.normal(0, 5, (h, w)).astype(np.float32), (0, 0), 0.7)[..., None]
    m3 = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2)[..., None]
    return (img * (1 - m3) + (up + grao) * m3).clip(0, 255).astype(np.uint8)


def lama_hd(img, mask):
    """LaMa em recortes perto da resolução nativa, um por região, + correção do tom pela borda em volta"""
    h, w = img.shape[:2]; out = img.copy()
    junta = cv2.dilate(mask.astype(np.uint8), np.ones((41, 41), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(junta)
    for j in range(1, n):
        x, y, bw, bh = st[j, :4]
        if bw * bh > 0.45 * w * h:                                              # região enorme: imagem inteira
            out = lama(out, mask * (lab == j)); continue
        lado = int(max(bw, bh) * 1.6 + 96); cx, cy = x + bw / 2, y + bh / 2
        x0 = int(max(0, min(w - lado, cx - lado / 2))) if lado < w else 0; y0 = int(max(0, min(h - lado, cy - lado / 2))) if lado < h else 0
        x1, y1 = min(w, x0 + lado), min(h, y0 + lado)
        cr = out[y0:y1, x0:x1]; mk = (mask[y0:y1, x0:x1] * (lab[y0:y1, x0:x1] == j)).astype(np.uint8)
        ch, cw = cr.shape[:2]
        a = cv2.resize(cr, (512, 512), interpolation=cv2.INTER_AREA if max(ch, cw) > 512 else cv2.INTER_CUBIC)
        m = (cv2.resize(mk.astype(np.float32), (512, 512)) > 0.01).astype(np.float32)
        global _lama
        if _lama is None: lama(img[:8, :8], np.zeros((8, 8), np.uint8))
        r = _lama.run(None, {"image": (a[:, :, ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None], "mask": m[None, None]})[0][0].transpose(1, 2, 0)
        if r.max() <= 1.5: r = r * 255
        r = cv2.resize(r[:, :, ::-1].astype(np.float32), (cw, ch), interpolation=cv2.INTER_CUBIC)
        # tom: a diferença média original-preenchimento num anel em volta, espalhada para dentro (baixa frequência)
        anel = (cv2.dilate(mk, np.ones((15, 15), np.uint8)) - mk).astype(np.float32)
        dif = (cr.astype(np.float32) - r) * anel[..., None]
        sg = max(12, max(bw, bh) / 6)
        corr = cv2.GaussianBlur(dif, (0, 0), sg) / np.maximum(cv2.GaussianBlur(anel, (0, 0), sg)[..., None], 1e-3)
        r = r + corr
        m3 = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 1.5)[..., None]
        out[y0:y1, x0:x1] = (cr * (1 - m3) + r * m3).clip(0, 255).astype(np.uint8)
    return out


def guiado(guia, p, r=10, eps=2e-3):
    """filtro guiado (He et al.): borda do mapa de profundidade gruda na borda real do desenho"""
    I = guia.astype(np.float32) / 255
    bx = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mI, mp = bx(I), bx(p); cov = bx(I * p) - mI * mp; var = bx(I * I) - mI * mI
    a = cov / (var + eps); b = mp - a * mI
    return bx(a) * I + bx(b)


# ---------------------------------------------------------------- camadas
def camadas(png, n=4, anel=0.09):
    """-> dict(rgb=[...], alpha=[...], D=[...]) do fundo (0) para a frente. anel = fração da largura reconstruída
    atrás de cada camada (o quanto a câmera pode revelar)."""
    nome = Path(png).stem; cache = BASE / f"{nome}_n{n}_v2.npz"
    if cache.exists():
        z = np.load(cache); return dict(rgb=list(z["rgb"]), alpha=list(z["alpha"]), D=list(z["D"]), prof=list(z["prof"]))
    img = cv2.imread(str(png)); h, w = img.shape[:2]
    d = profundidade(png)
    d = guiado(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), d.astype(np.float32), r=6, eps=1e-3).clip(0, 1)
    from skimage.filters import threshold_multiotsu
    th = list(threshold_multiotsu(d, classes=n))
    banda = np.digitize(d, th)                                                 # 0 = longe ... n-1 = perto
    # limpa ilhas pequenas (manchas soltas viram parte da camada de trás)
    for i in range(n - 1, 0, -1):
        m = (banda == i).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        q, lab, st, _ = cv2.connectedComponentsWithStats(m)
        for j in range(1, q):
            if st[j, 4] < 0.004 * h * w: m[lab == j] = 0
        banda[(banda == i) & (m == 0)] = i - 1
    M = int(anel * w); rgb, alpha, D, prof = [], [], [], []
    for i in range(n):
        bi = (banda == i).astype(np.uint8)
        if bi.sum() < 0.01 * h * w and 0 < i: continue
        perto = (banda > i).astype(np.uint8)
        cheio = lama(img, cv2.dilate(perto, np.ones((9, 9), np.uint8))) if perto.any() else img
        # profundidade desta camada: a dela + a de trás; por cima do que está na frente, estende a própria
        # (convolução normalizada em várias escalas), assim o fundo reconstruído "continua" o plano dela
        guarda = (banda <= i).astype(np.float32); dl = d * guarda
        ext = np.zeros_like(d); peso = np.zeros_like(d)
        for sg in (8, 24, 70, 200):
            ext += cv2.GaussianBlur(dl, (0, 0), sg); peso += cv2.GaussianBlur(guarda, (0, 0), sg)
        ext = ext / np.maximum(peso, 1e-6)
        dl = np.where(guarda > 0, d, np.minimum(ext, d)).astype(np.float32)
        dl = cv2.GaussianBlur(dl, (0, 0), 3)
        if not rgb:
            a = np.ones((h, w), np.float32)                                    # o plano do fundo é inteiro
        else:
            dist = cv2.distanceTransform((1 - bi).astype(np.uint8), cv2.DIST_L2, 5)
            anel_a = np.clip((M - dist) / (0.35 * M), 0, 1) * perto              # opaco perto da camada, some no fim do anel
            a = np.maximum(cv2.GaussianBlur(bi.astype(np.float32), (0, 0), 1.0), anel_a)
        rgb.append(cheio); alpha.append(a.astype(np.float16)); prof.append(dl.astype(np.float16))
        D.append(1.0 / (0.25 + 0.75 * float(np.median(d[banda == i]))))
    np.savez_compressed(cache, rgb=np.array(rgb), alpha=np.array(alpha), D=np.array(D), prof=np.array(prof))
    return dict(rgb=rgb, alpha=alpha, D=D, prof=prof)


# ---------------------------------------------------------------- camadas com objetos RÍGIDOS (v3, 08/12)
# usuário: "o personagem da cena e o edifício principal não pode deformar". Então:
#   pessoa -> cartão plano (profundidade constante): só desliza e cresce, nunca ondula
#   plano  -> prédio/muro/portão/parapeito/assoalho: profundidade de um PLANO ajustado (1/D linear em x,y).
#            Com o modelo da câmera isso é uma homografia: linha reta continua reta, só muda a perspectiva.
#   o resto (céu, montanha, mato, chão) fica orgânico, em 2 faixas com relevo bem suavizado.
_sam = None
def sam_mascara(img, caixa, todas=False):
    """caixa (x0,y0,x1,y1) em % -> máscara 0/1 do objeto (SlimSAM)"""
    global _sam
    import torch
    from transformers import SamModel, SamProcessor
    from PIL import Image
    if _sam is None:
        R = "Zigeng/SlimSAM-uniform-50"
        _sam = (SamModel.from_pretrained(R).eval(), SamProcessor.from_pretrained(R))
    m, pr = _sam; h, w = img.shape[:2]
    bx = [[caixa[0] / 100 * w, caixa[1] / 100 * h, caixa[2] / 100 * w, caixa[3] / 100 * h]]
    ent = pr(Image.fromarray(img[:, :, ::-1]), input_boxes=[bx], return_tensors="pt")
    with torch.no_grad(): o = m(**ent, multimask_output=True)
    ms = pr.image_processor.post_process_masks(o.pred_masks, ent["original_sizes"], ent["reshaped_input_sizes"])[0][0]
    sc = o.iou_scores[0, 0].numpy(); k = int(np.argmax(sc))
    if todas: return [(ms[i].numpy().astype(np.uint8), float(sc[i])) for i in range(ms.shape[0])]
    mk = ms[k].numpy().astype(np.uint8)
    # fica só dentro da caixa (com folga) e sem ilhas
    x0, y0, x1, y1 = [int(v) for v in bx[0]]; f = 6
    lim = np.zeros_like(mk); lim[max(0, y0 - f):y1 + f, max(0, x0 - f):x1 + f] = 1; mk &= lim
    q, lab, st, _ = cv2.connectedComponentsWithStats(mk)
    if q > 1:
        maior = st[1:, 4].max()
        for j in range(1, q):
            if st[j, 4] < 0.08 * maior: mk[lab == j] = 0
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return mk, float(sc[k])


def _estende(val, guarda, escalas=(8, 24, 70, 200)):
    ext = np.zeros_like(val); peso = np.zeros_like(val)
    for sg in escalas:
        ext += cv2.GaussianBlur(val * guarda, (0, 0), sg); peso += cv2.GaussianBlur(guarda, (0, 0), sg)
    return ext / np.maximum(peso, 1e-6)


def camadas_rigidas(png, rigidos, anel=0.09, chave="", fundo="organico"):
    """fundo="plano": cada faixa do fundo vira um plano (homografia) — linhas retas de janelas/paredes não entortam"""
    nome = Path(png).stem; cache = BASE / f"{nome}_rig8_{chave}.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        return dict(rgb=list(z["rgb"]), alpha=list(z["alpha"]), D=list(z["D"]), prof=list(z["prof"]), tipo=list(z["tipo"]))
    img = cv2.imread(str(png)); h, w = img.shape[:2]
    d = profundidade(png)
    d = guiado(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), d.astype(np.float32), r=6, eps=1e-3).clip(0, 1)
    q = (0.25 + 0.75 * d).astype(np.float32)                                    # q = 1/D
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # 1) objetos
    objs = []
    for r in rigidos:
        cxs = r["caixas"] if "caixas" in r else [r["caixa"]]
        mk, sc = sam_mascara(img, cxs[0])
        for cx in cxs[1:]:
            m2, _ = sam_mascara(img, cx); mk |= m2
        if r["tipo"] == "pessoa":                                                # cabeça/cabelo: o SAM costuma deixar de fora
            x0, y0, x1, y1 = cxs[0]; cab = (x0, y0 - 1.5, x1, y0 + (y1 - y0) * 0.32)
            jun = cv2.dilate(mk, np.ones((15, 15), np.uint8))
            hx0, hy0 = int(cab[0] / 100 * w), int(max(0, cab[1]) / 100 * h); hx1, hy1 = int(cab[2] / 100 * w), int(cab[3] / 100 * h)
            area_cx = max(1, (hx1 - hx0) * (hy1 - hy0)); melhor = None
            for m2, sc2 in sam_mascara(img, cab, todas=True):
                lim = np.zeros_like(m2); lim[hy0:hy1, hx0:hx1] = 1; m2 = m2 & lim
                ar = int(m2.sum())
                if sc2 < 0.5 or ar == 0 or ar > 0.45 * area_cx or not (m2 & (jun > 0)).any(): continue
                if melhor is None or ar < melhor[0]: melhor = (ar, m2)
            if melhor is not None:
                ab = cv2.morphologyEx(melhor[1], cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
                nq2, lb2 = cv2.connectedComponents(ab)
                for j in range(1, nq2):
                    cj = (lb2 == j)
                    if (cj & (jun > 0)).any(): mk |= cj.astype(np.uint8)
        objs.append(dict(m=mk, tipo=r["tipo"], nome=r.get("nome", r["tipo"]), sc=sc))
        print(f"  {nome} {r.get('nome', r['tipo'])}: área {mk.mean() * 100:.1f}% iou {sc:.2f}", flush=True)
    # pessoas têm prioridade sobre planos; entre iguais, o mais perto fica com o pixel
    for o in objs: o["qm"] = float(np.median(q[o["m"] > 0])) if o["m"].any() else 0.5
    dono = np.full((h, w), -1, np.int32); pri = np.full((h, w), -1e9, np.float32)
    for k, o in enumerate(objs):
        p = o["qm"] + (10 if o["tipo"] == "pessoa" else 0)
        sel = (o["m"] > 0) & (p > pri); dono[sel] = k; pri[sel] = p
    for k, o in enumerate(objs):
        o["m"] = (dono == k).astype(np.uint8)
        sel = o["m"] > 0
        if not sel.any(): continue
        if o["tipo"] == "pessoa":
            o["qmap"] = np.full((h, w), float(np.median(q[sel])), np.float32)
        else:                                                                    # plano robusto (2 passadas)
            X = np.c_[xx[sel] / w, yy[sel] / h, np.ones(sel.sum(), np.float32)]; y = q[sel]; wt = np.ones_like(y)
            for _ in range(3):
                coef = np.linalg.lstsq(X * wt[:, None], y * wt, rcond=None)[0]
                res = np.abs(X @ coef - y); wt = 1.0 / (1.0 + (res / (np.median(res) + 1e-4)) ** 2)
            lo, hi = np.percentile(y, 3), np.percentile(y, 97)
            o["qmap"] = np.clip(coef[0] * xx / w + coef[1] * yy / h + coef[2], lo, hi).astype(np.float32)
        o["qm"] = float(np.median(o["qmap"][sel]))
    objs = [o for o in objs if o["m"].any()]
    todos = np.zeros((h, w), np.uint8)
    for o in objs: todos |= o["m"]
    # 2) fundo orgânico: 2 faixas, profundidade sem os objetos (estendida por baixo deles) e bem suave
    livre = (1 - todos).astype(np.float32)
    qb = np.where(todos > 0, _estende(q, livre), q).astype(np.float32)
    from skimage.filters import threshold_otsu
    t = threshold_otsu(qb[todos == 0]) if (todos == 0).sum() > 100 else 0.6
    banda = (qb > t).astype(np.int32)
    m1 = cv2.morphologyEx(((banda == 1) & (todos == 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    nq, lab, st, _ = cv2.connectedComponentsWithStats(m1)
    for j in range(1, nq):
        if st[j, 4] < 0.004 * h * w: m1[lab == j] = 0
    # 3) lista de camadas (pintor: do longe para o perto)
    cams = []
    far = ((todos == 0) & (m1 == 0)).astype(np.uint8)
    if far.any(): cams.append(dict(tipo="fundo", m=far, qmap=None, qm=float(np.median(qb[far > 0]))))
    if m1.sum() > 0.01 * h * w: cams.append(dict(tipo="fundo", m=m1, qmap=None, qm=float(np.median(qb[m1 > 0]))))
    for o in objs: cams.append(dict(tipo=o["tipo"], m=o["m"], qmap=o["qmap"], qm=o["qm"], nome=o["nome"]))
    cams.sort(key=lambda c: c["qm"])
    if cams[0]["tipo"] != "fundo":                                               # o primeiro tem de ser o fundo inteiro
        k = next(i for i, c in enumerate(cams) if c["tipo"] == "fundo"); cams.insert(0, cams.pop(k))
    M = int(anel * w); rgb, alpha, D, prof, tipo = [], [], [], [], []
    for i, c in enumerate(cams):
        mi = c["m"]; perto = np.zeros((h, w), np.uint8); apaga = np.zeros((h, w), np.uint8)
        for c2 in cams[i + 1:]:
            perto |= c2["m"]
            # o contorno de tinta fica fora do recorte do SAM: apaga com folga, senão vira sombra fantasma
            apaga |= cv2.dilate(c2["m"], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)) if c2["tipo"] != "fundo" else np.ones((9, 9), np.uint8))
        if i == 0:
            perto = (1 - mi).astype(np.uint8)                                    # o fundo reconstrói tudo
            apaga = cv2.dilate(perto, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
        perto &= (1 - mi); apaga &= (1 - cv2.erode(mi, np.ones((3, 3), np.uint8))) if c["tipo"] == "fundo" else (1 - mi)
        cheio = lama_hd(img, apaga) if apaga.any() else img
        if c["qmap"] is None:                                                    # orgânico: relevo suave e contido
            guarda = mi.astype(np.float32)
            for c2 in cams[:i]: guarda = np.maximum(guarda, c2["m"].astype(np.float32))
            if i == 0: guarda = mi.astype(np.float32)
            qm = np.where(guarda > 0, qb, _estende(qb, guarda)).astype(np.float32)
            qm = cv2.GaussianBlur(qm, (0, 0), 10)
            qm = c["qm"] + np.clip(qm - c["qm"], -0.12, 0.12)                    # relevo limitado: nada estica demais
            if fundo == "plano":                                                 # interiores: plano robusto, sem ondas
                sel = mi > 0
                X = np.c_[xx[sel] / w, yy[sel] / h, np.ones(sel.sum(), np.float32)]; y = qm[sel]; wt = np.ones_like(y)
                for _ in range(3):
                    coef = np.linalg.lstsq(X * wt[:, None], y * wt, rcond=None)[0]
                    res = np.abs(X @ coef - y); wt = 1.0 / (1.0 + (res / (np.median(res) + 1e-4)) ** 2)
                qm = np.clip(coef[0] * xx / w + coef[1] * yy / h + coef[2], c["qm"] - 0.12, c["qm"] + 0.12).astype(np.float32)
        else:
            qm = c["qmap"]
        if i == 0:
            a = np.ones((h, w), np.float32)
        elif c["tipo"] == "fundo":
            dist = cv2.distanceTransform((1 - mi).astype(np.uint8), cv2.DIST_L2, 5)
            a = np.maximum(cv2.GaussianBlur(mi.astype(np.float32), (0, 0), 1.0), np.clip((M - dist) / (0.35 * M), 0, 1) * perto)
        else:                                                                    # objeto: recorte + buracos tapados
            # buracos deixados por quem está na frente: tapa dentro do contorno convexo do objeto
            casco = np.zeros_like(mi)
            nn, lb, stt, _ = cv2.connectedComponentsWithStats(mi)
            for j in range(1, nn):
                if stt[j, 4] < 0.02 * stt[1:, 4].max(): continue
                pts = cv2.findNonZero((lb == j).astype(np.uint8))
                cv2.fillConvexPoly(casco, cv2.convexHull(pts), 1)
            a = np.maximum(mi, casco & apaga).astype(np.float32)
            a = cv2.GaussianBlur(a, (0, 0), 0.9)
        rgb.append(cheio); alpha.append(a.astype(np.float16)); prof.append(((qm - 0.25) / 0.75).astype(np.float16))
        D.append(1.0 / c["qm"]); tipo.append(c["tipo"])
        print(f"  camada {i}: {c['tipo']} {c.get('nome', '')} D={1 / c['qm']:.2f}", flush=True)
    np.savez_compressed(cache, rgb=np.array(rgb), alpha=np.array(alpha), D=np.array(D), prof=np.array(prof), tipo=np.array(tipo))
    return dict(rgb=rgb, alpha=alpha, D=D, prof=prof, tipo=tipo)


# ---------------------------------------------------------------- a cena
MOVS = {
    # tx/ty em px de tela para um plano a D=1; tz = quanto a câmera anda para dentro (em unidades de D)
    "orbita":    lambda u: dict(tx=lerp(-1, 1, u) * 150, ty=0.0, tz=0.10 * u),
    "orbita_inv": lambda u: dict(tx=lerp(1, -1, u) * 150, ty=0.0, tz=0.10 * u),
    "atravessa": lambda u: dict(tx=lerp(-30, 30, u), ty=lerp(10, -10, u), tz=0.36 * u),
    "grua":      lambda u: dict(tx=lerp(-25, 25, u), ty=lerp(110, -110, u), tz=0.08 * u),
    "revela":    lambda u: dict(tx=lerp(90, -90, u), ty=lerp(-20, 10, u), tz=0.22 * (1 - u)),
}


def lerp(a, b, u): return a + (b - a) * u


def textura_nevoa(w, h, seed):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for oc, amp in [(5, 1.0), (11, 0.5), (24, 0.25), (50, 0.12)]:
        n = r.random((max(2, oc * h // w + 2), oc + 2)).astype(np.float32)
        acc += amp * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    m = np.linspace(0, 1, w // 5, dtype=np.float32)                       # emenda horizontal invisível
    acc[:, -w // 5:] = acc[:, -w // 5:] * (1 - m) + acc[:, :w // 5] * m
    return acc


class Cena:
    """png, mov (MOVS), foco (x%,y%), efeitos: lista de 'neve','folhas','chuva','vagalumes','poeira','nevoa',
    luzes: [(x%,y%)] lanternas/velas que tremulam, cor_nevoa BGR"""
    def __init__(s, png, mov="orbita", foco=(50, 50), efeitos=("poeira", "nevoa"), luzes=(), cor_nevoa=(215, 205, 195),
                 forca=1.0, dur=10.0, seed=7, rigidos=None, fundo="organico", plana=False):
        # plana=True (Contos #4, 23/12: o usuário viu "sombras e erros" nos recortes): a gravura inteira é UM plano;
        # a câmera passeia por ela (pan + aproximação), névoa, luzes e partículas por cima. Sem recorte, sem fantasma.
        if plana:
            im0 = cv2.imread(str(png)); h0, w0 = im0.shape[:2]
            c = dict(rgb=[im0], alpha=[np.ones((h0, w0), np.float16)], D=[1.0], prof=[np.ones((h0, w0), np.float16)])
        elif rigidos:
            import hashlib
            k = json.dumps(rigidos, sort_keys=True) + ("" if fundo == "organico" else fundo)
            c = camadas_rigidas(png, rigidos, chave=hashlib.md5(k.encode()).hexdigest()[:8], fundo=fundo)
        else:
            c = camadas(png)
        s.tipo = c.get("tipo", ["fundo"] * len(c["D"])); s._alpha = c["alpha"]
        s.D = c["D"]; s.n = len(s.D); s.dur = dur
        h, w = c["rgb"][0].shape[:2]; s.k0 = W / w                              # escala imagem -> tela (cobre 1920)
        s.esc = 1.6                                                            # textura em 1.6x para não amolecer
        s.tex = []
        for rgb, a in zip(c["rgb"], c["alpha"]):
            t = np.dstack([rgb, (a.astype(np.float32) * 255).clip(0, 255).astype(np.uint8)])
            s.tex.append(cv2.resize(t, None, fx=s.k0 * s.esc, fy=s.k0 * s.esc, interpolation=cv2.INTER_LANCZOS4))
        s.hh = h * s.k0                                                        # altura da imagem na tela
        s.Dmap = [cv2.resize(1.0 / (0.25 + 0.75 * p.astype(np.float32)), (W, int(round(s.hh))), interpolation=cv2.INTER_LINEAR)
                  for p in c["prof"]]
        s.gx, s.gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        s.mov, s.forca = MOVS[mov], forca
        s.fp = np.array([foco[0] / 100 * W, foco[1] / 100 * s.hh], np.float32)
        dep = profundidade(png); fx, fy = int(foco[0] / 100 * w), int(foco[1] / 100 * h)
        dfoco = float(np.median(dep[max(0, fy - 15):fy + 15, max(0, fx - 15):fx + 15]))
        s.Dt = 1.0 / (0.25 + 0.75 * dfoco)                                     # o plano que fica parado (pivô)
        s.plana = plana
        if plana: s.Dt = 3.0                                                   # pivô atrás da gravura: ela desliza e cresce
        def prof_topo(x, y):
            px, py = int(x / 100 * w), int(y / 100 * h)
            for a, p in zip(c["alpha"][::-1], c["prof"][::-1]):
                if float(a[py, px]) > 0.5: return 1.0 / (0.25 + 0.75 * float(p[py, px]))
            return 1.0 / (0.25 + 0.75 * float(dep[py, px]))
        s.efeitos, s.luzes = set(efeitos), [(x / 100 * W, y / 100 * s.hh, prof_topo(x, y)) for x, y in luzes]
        r = np.random.default_rng(seed); s.r = r
        s.nev = [textura_nevoa(1200, 400, seed + 1), textura_nevoa(1200, 400, seed + 2)]
        s.cor_nevoa = np.array(cor_nevoa, np.float32)
        N = {"neve": 260, "folhas": 46, "chuva": 380, "vagalumes": 40, "poeira": 120}
        s.part = {}
        for e in s.efeitos & set(N):
            q = N[e]; Dp = r.uniform(0.75, max(s.D) * 1.05, q)
            s.part[e] = dict(x=r.uniform(-300, W + 300, q), y=r.uniform(-200, H + 200, q), D=Dp,
                             ph=r.uniform(0, 6.28, q), v=r.uniform(0.6, 1.4, q))
        # zoom base: o suficiente para nenhuma camada mostrar a borda em nenhum momento
        mx = 0
        for u in np.linspace(0, 1, 21):
            m = s.mov(u)
            for Di in s.D:
                o = np.abs(s.offset(Di, m)); mx = max(mx, o[0] / W * 2, o[1] / H * 2)
        s.Zb = max(1.0, H / s.hh) * (1.0 + mx * 1.05 + 0.015)

    def offset(s, Di, m):
        f = s.forca
        return np.array([(-m["tx"] / Di + m["tx"] / s.Dt) * f, (-m["ty"] / Di + m["ty"] / s.Dt) * f], np.float32)

    def escala(s, Di, m):
        tz = m["tz"] * s.forca
        return (Di / max(0.3, Di - tz)) / (s.Dt / max(0.3, s.Dt - tz)) ** 0.35   # o pivô cresce pouco; a frente cresce muito

    def M(s, Di, m):
        """matriz textura -> tela (mesma fórmula de proj)"""
        sc = s.escala(Di, m) * s.Zb; off = s.offset(Di, m) * s.Zb
        tx = W / 2 - s.fp[0] * sc + (s.fp[0] - W / 2) * s.Zb + off[0]
        ty = H / 2 - s.fp[1] * sc + (s.fp[1] - s.hh / 2) * s.Zb + off[1]
        return np.float32([[sc / s.esc, 0, tx], [0, sc / s.esc, ty]]), sc, off

    def desenha(s, i, m):
        """camada i na tela: inverte  tela = C + (p - fp)*sc(D) + (fp - Cimg)*Zb + off(D)  com D = D(p) por pixel"""
        f = s.forca; tz = m["tz"] * f; kt = (s.Dt / max(0.3, s.Dt - tz)) ** 0.35
        bx = W / 2 + (s.fp[0] - W / 2) * s.Zb; by = H / 2 + (s.fp[1] - s.hh / 2) * s.Zb
        Dm = s.Dmap[i]
        px = np.full((H, W), s.fp[0], np.float32); py = np.full((H, W), s.fp[1], np.float32)
        Dp = np.full((H, W), s.D[i], np.float32)
        for _ in range(3):
            sc = (Dp / np.maximum(0.3, Dp - tz)) / kt * s.Zb
            ox = (-m["tx"] / Dp + m["tx"] / s.Dt) * f * s.Zb; oy = (-m["ty"] / Dp + m["ty"] / s.Dt) * f * s.Zb
            px = s.fp[0] + (s.gx - bx - ox) / sc; py = s.fp[1] + (s.gy - by - oy) / sc
            Dp = cv2.remap(Dm, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.remap(s.tex[i], px * s.esc, py * s.esc, cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REPLICATE if i == 0 else cv2.BORDER_CONSTANT)

    def proj(s, x, y, Di, m):
        """ponto da imagem (coords da imagem já em largura 1920) num plano a distância Di -> tela"""
        sc = s.escala(Di, m) * s.Zb; off = s.offset(Di, m) * s.Zb
        return (W / 2 + (x - s.fp[0]) * sc + (s.fp[0] - W / 2) * s.Zb + off[0],
                H / 2 + (y - s.fp[1]) * sc + (s.fp[1] - s.hh / 2) * s.Zb + off[1]), sc

    def quadro(s, t):
        u = ease_s(t / s.dur); m = s.mov(u)
        fr = np.zeros((H, W, 3), np.float32)
        # foco: começa no primeiro plano e assenta no pivô no primeiro segundo e meio (rack focus suave)
        Df = lerp(min(s.D), s.Dt, ease(t / 1.6)) if t < 1.6 else s.Dt
        for i, (tex, Di) in enumerate(zip(s.tex, s.D)):
            cam = s.desenha(i, m)
            sig = 3.2 * abs(1 / Di - 1 / Df) * (1.0 if Di < Df else 0.6)
            if sig > 0.35 and not s.plana: cam = cv2.GaussianBlur(cam, (0, 0), sig)
            a = cam[..., 3:].astype(np.float32) / 255
            fr = fr * (1 - a) + cam[..., :3].astype(np.float32) * a
            if i == 0 and "nevoa" in s.efeitos and (s.n > 1 or s.plana): fr = s.nevoa(fr, t, m, ((Di + s.D[1]) / 2 if s.n > 1 else Di * 0.9), 0.22 if s.n > 1 else 0.12)
            if i == 1 and "nevoa" in s.efeitos and s.n > 2: fr = s.nevoa(fr, t, m, (Di + s.D[2]) / 2, 0.12)
        fr = s.luz(fr, t, m)
        fr = s.particulas(fr, t, m)
        # luz viva + vinheta suave
        fr *= 1.0 + 0.022 * math.sin(t * 0.8) + 0.01 * math.sin(t * 2.3 + 1)
        return fr * VIN[..., None]

    def nevoa(s, fr, t, m, Dn, forca):
        tx = s.nev[int(Dn > 2)]; hh, ww = tx.shape
        o = s.offset(Dn, m) * s.Zb; dx = (t * 26 / Dn + o[0] * 0.5) % ww
        faixa = np.roll(tx, -int(dx), axis=1)
        faixa = cv2.resize(faixa, (W, int(H * 0.55)), interpolation=cv2.INTER_CUBIC)
        faixa = faixa * np.sin(np.linspace(0, math.pi, faixa.shape[0]))[:, None].astype(np.float32) ** 0.8   # sem borda reta
        y0 = int(H * 0.40 + o[1]); camada = np.zeros((H, W), np.float32)
        a0, a1 = max(0, y0), min(H, y0 + faixa.shape[0])
        if a1 > a0: camada[a0:a1] = faixa[a0 - y0:a1 - y0]
        grad = np.clip(np.sin(np.linspace(0, math.pi, H)), 0, 1).astype(np.float32)[:, None]
        al = (camada * grad * forca * (0.85 + 0.15 * math.sin(t * 0.3)))[..., None]
        return fr * (1 - al) + s.cor_nevoa * al

    def luz(s, fr, t, m):
        if not s.luzes: return fr
        cam = np.zeros((H // 2, W // 2), np.float32)
        for j, (x, y, Dl) in enumerate(s.luzes):
            (sx, sy), sc = s.proj(x, y, Dl, m)
            fl = 0.75 + 0.15 * math.sin(t * 7.3 + j * 2) + 0.1 * math.sin(t * 13.1 + j)
            cv2.circle(cam, (int(sx / 2), int(sy / 2)), int(26 * sc), fl, -1, cv2.LINE_AA)
        cam = cv2.GaussianBlur(cam, (0, 0), 22)
        cam = cv2.resize(cam, (W, H))[..., None]
        return fr + cam * np.array([40, 120, 230], np.float32) * 0.55

    def particulas(s, fr, t, m):
        if not s.part: return fr
        cam = np.zeros((H, W, 3), np.float32); alfa = np.zeros((H, W), np.float32)
        for e, p in s.part.items():
            q = len(p["x"])
            if e == "neve":    vx, vy, cor, r0 = 14 * np.sin(t * 0.6 + p["ph"]), 55 * p["v"], (245, 245, 250), 2.4
            elif e == "chuva": vx, vy, cor, r0 = -60 * np.ones(q), 900 * p["v"], (215, 210, 205), 1.0
            elif e == "folhas": vx, vy, cor, r0 = 40 + 30 * np.sin(t * 0.9 + p["ph"]), 70 * p["v"], None, 7
            elif e == "vagalumes": vx, vy, cor, r0 = 18 * np.sin(t * 0.5 + p["ph"]), 10 * np.cos(t * 0.4 + p["ph"]), (120, 235, 255), 2.6
            else:              vx, vy, cor, r0 = 9 * np.sin(t * 0.3 + p["ph"]) + 8, -6 * p["v"], (205, 215, 230), 1.3
            if e in ("neve", "chuva", "folhas"):
                x = p["x"] + (vx if e == "neve" else vx * t); y = (p["y"] + vy * t) % (H + 400) - 200
            elif e == "vagalumes":
                x = p["x"] + vx; y = p["y"] + vy
            else:
                x = p["x"] + vx * t; y = p["y"] + vy * t
            x = (x + 300) % (W + 600) - 300
            for i in range(q):
                Dp = p["D"][i]
                (px, py), sc = s.proj(x[i], y[i] * s.hh / H, Dp, m)
                if not (-20 < px < W + 20 and -40 < py < H + 40): continue
                rr = r0 * sc / Dp ** 0.6
                if e == "chuva":
                    cv2.line(alfa, (int(px), int(py)), (int(px - 4 * sc), int(py + 34 * sc / Dp)), 0.22, 1, cv2.LINE_AA); continue
                if e == "folhas":
                    ang = (t * 90 * p["v"][i] + p["ph"][i] * 57) % 360
                    cf = [(40, 80, 200), (30, 110, 215), (35, 60, 170)][i % 3]
                    cv2.ellipse(cam, (int(px), int(py)), (max(2, int(rr)), max(1, int(rr * 0.45 * abs(math.sin(math.radians(ang)) + 0.3)))),
                                ang, 0, 360, cf, -1, cv2.LINE_AA)
                    cv2.ellipse(alfa, (int(px), int(py)), (max(2, int(rr)), max(1, int(rr * 0.45 * abs(math.sin(math.radians(ang)) + 0.3)))),
                                ang, 0, 360, 0.92, -1, cv2.LINE_AA); continue
                b = 0.9 if e != "vagalumes" else 0.5 + 0.5 * math.sin(t * 2.1 + p["ph"][i] * 3)
                b *= 0.55 if e == "poeira" else 1.0
                cv2.circle(cam, (int(px), int(py)), max(1, int(round(rr))), [c * b for c in cor], -1, cv2.LINE_AA)
                cv2.circle(alfa, (int(px), int(py)), max(1, int(round(rr))), b, -1, cv2.LINE_AA)
            if e == "chuva": cam += alfa[..., None] * np.array([215, 210, 205], np.float32) - 0;
        if "chuva" in s.part: cam += alfa[..., None] * np.array([215, 210, 205], np.float32) * (cam.sum(-1, keepdims=True) == 0)
        alfa = cv2.GaussianBlur(alfa, (0, 0), 0.9)[..., None]; cam = cv2.GaussianBlur(cam, (0, 0), 0.9)
        if "vagalumes" in s.part: fr = fr + cv2.GaussianBlur(cam, (0, 0), 6) * 0.9
        return fr * (1 - alfa.clip(0, 1)) + cam


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIN = (1 - 0.30 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)).clip(0.55, 1).astype(np.float32)


def render_cena(saida, cena):
    """uma cena sozinha, sem fades (o cruzamento é feito na junção)"""
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("MP_CRF", "16"),
                           "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
    gr = np.random.default_rng(3)
    for i in range(int(cena.dur * FPS)):
        fr = cena.quadro(i / FPS)
        fr += gr.normal(0, 2.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        ff.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print("ok", saida, flush=True)


def juntar(saida, partes, dur, xf=2.0):
    """cruzamento longo entre as cenas (xfade) + fade de entrada/saída"""
    ent = sum([["-i", p] for p in partes], []); f = []; ant = "0:v"; off = 0.0
    for j in range(1, len(partes)):
        off += dur - xf; f.append(f"[{ant}][{j}:v]xfade=transition=fade:duration={xf}:offset={off:.3f}[v{j}]"); ant = f"v{j}"
    tot = off + dur
    f.append(f"[{ant}]fade=t=in:d=1,fade=t=out:st={tot - 1.2:.2f}:d=1.2[vo]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", ";".join(f), "-map", "[vo]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", saida], check=True)
    return tot


def render(saida, cenas, xf=2.0):
    passo = [c.dur - xf for c in cenas]; ini = np.cumsum([0] + passo[:-1]); total = ini[-1] + cenas[-1].dur
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
    gr = np.random.default_rng(3)
    for i in range(int(total * FPS)):
        t = i / FPS; fr = None
        for j, c in enumerate(cenas):
            tl = t - ini[j]
            if 0 <= tl < c.dur:
                q = c.quadro(tl); a = 1.0
                if j > 0 and tl < xf: a = ease(tl / xf)
                fr = q if fr is None else fr * (1 - a) + q * a
        fr *= min(1.0, t / 1.0, (total - t) / 1.2)
        fr += gr.normal(0, 2.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)   # grão de filme
        ff.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
        if i % 150 == 0: print(f"{t:.0f}/{total:.0f}s", flush=True)
    ff.stdin.close(); ff.wait(); print("ok", saida, f"{total:.1f}s", flush=True)


K = "/tmp/claude-0/contos2/k/"
P = lambda *c, n="pessoa": dict(tipo="pessoa", caixa=c, nome=n)
Q = lambda *c, n="plano": dict(tipo="plano", caixa=c, nome=n)
QV = lambda *cs, n="plano": dict(tipo="plano", caixas=list(cs), nome=n)          # um objeto, várias caixas
CENAS_TESTE = [
    dict(png=K + "K07.png", mov="orbita", foco=(70, 55), efeitos=("poeira", "nevoa"), luzes=[(19.3, 45), (44.8, 46)], cor_nevoa=(200, 185, 165),
         rigidos=[QV((8, 11, 54, 92), (17, 31, 24, 53), (43, 34, 48, 54), n="portão"), Q(47, 42, 100, 84, n="muro"), Q(0, 37, 17, 90, n="muro esq"),
                  P(49, 50, 63, 97), P(61, 52, 75, 94), P(74, 51, 87, 90)]),
    dict(png=K + "K01.png", mov="atravessa", foco=(62, 45), efeitos=("neve", "nevoa"),
         rigidos=[Q(0, 8, 68, 78, n="casas"), Q(2, 28, 15, 73, n="kadomatsu"), Q(50, 40, 58, 66, n="kadomatsu2"),
                  P(11, 40, 43, 100), P(37, 44, 59, 100), P(54, 50, 71, 100), P(65, 48, 78, 100), P(76, 40, 92, 99)]),
    dict(png=K + "K22.png", mov="orbita_inv", foco=(72, 52), efeitos=("folhas", "nevoa"), cor_nevoa=(215, 210, 205),
         rigidos=[QV((4, 10, 49, 34), (10, 27, 20, 86), (35, 30, 39.5, 81), (36, 33, 48.5, 82), n="portão"), Q(47, 40, 100, 63, n="muro"), P(68, 31, 80, 96)]),
    dict(png=K + "K29.png", mov="revela", foco=(30, 60), efeitos=("poeira", "nevoa"),
         rigidos=[Q(0, 0, 20, 82, n="pilares"), Q(18, 0, 75, 20, n="beiral"), Q(0, 78, 100, 100, n="assoalho"),
                  Q(33, 58, 100, 92, n="parapeito"), Q(44, 79, 54, 92, n="incensário"), P(9, 37, 40, 93, n="monge")]),
    dict(png=K + "K30.png", mov="orbita", foco=(55, 62), efeitos=("vagalumes", "poeira"), forca=0.75,
         rigidos=[Q(0, 0, 47, 86, n="tronco"), P(18, 52, 38, 97), P(43, 47, 67, 96), P(64, 53, 87, 98), P(50, 84, 54.5, 96, n="garrafa")]),
    dict(png=K + "K23.png", mov="grua", foco=(55, 50), efeitos=("chuva", "nevoa"), cor_nevoa=(200, 195, 190),
         rigidos=[Q(15, 25, 41, 62, n="templo"), Q(40, 35, 63, 76, n="campanário"), Q(35, 69, 64, 86, n="base"),
                  Q(15, 60, 37, 100, n="escada"), Q(0, 0, 8, 69, n="tronco1"), Q(9, 0, 15, 66, n="tronco2")]),
]

if __name__ == "__main__":
    if sys.argv[1] == "--cena":                       # python3 multiplano.py --cena I SAIDA.mp4
        render_cena(sys.argv[3], Cena(**CENAS_TESTE[int(sys.argv[2])])); sys.exit()
    so = [a for a in sys.argv[2:]]
    cs = [Cena(**c) for c in CENAS_TESTE if not so or Path(c["png"]).stem in so]
    render(sys.argv[1], cs)
