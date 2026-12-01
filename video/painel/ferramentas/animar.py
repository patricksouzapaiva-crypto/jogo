"""animar.py — motor de ANIMAÇÃO LOCAL de imagem parada (01/12; pedido do usuário: "não existe nenhum motor de animação
que você consegue animar essas coisas básicas automáticas?"). Sem IA paga, sem GPU: só numpy + OpenCV.
Cada efeito mexe UMA região da imagem (caixa em fração da imagem, com borda suave) e o resto fica parado — como um
"cinemagraph". Vários efeitos podem ser somados. A câmera faz um empurrão lento por cima de tudo.

Efeitos (lista em JSON ou na linha de comando):
  fluxo     cabelo, fumaça, água, tecido: o conteúdo escorre devagar numa direção, com ondulação orgânica (ruído)
  espiral   fumaça/cabelo em espiral: gira devagar em volta do centro da caixa
  esticar   a coisa avança na direção da câmera (a parede que se estica, a janela que chega mais perto)
  respirar  a região "respira" (incha e desincha bem pouco) — carne, sombra, coisa viva
  piscar    a luz da região falha (lâmpada, lanterna, vela)
  neblina   neblina rasteira que anda (sobre a imagem toda ou na caixa)
  tremor    tremor nervoso (quase imperceptível) — medo
  sujeito   PERSONAGEM/OBJETO recortado sozinho (rembg) e o fundo atrás dele refeito (LaMa, ONNX): ele "respira"
            parado (modo 'parado') ou ANDA devagar pela cena (modo 'andar', com passo e balanço); a caixa diz onde ele está
            ex.: "sujeito:0.3,0.2,0.6,1:andar,0.12" (anda 12% da largura para a direita; negativo = esquerda)
  luzes     acha SOZINHO as luzes da imagem (lâmpadas, janelas acesas, velas) e faz elas falharem ('piscar') ou
            ACENDEREM no meio do plano ('acender'), com brilho em volta. ex.: "luzes:0,0,1,1:acender"
Modelos (grátis, rodam no processador): rembg isnet-general-use (~180 MB) e LaMa ONNX (~200 MB, Carve/LaMa-ONNX, em
~/.cache/modelos/lama_fp32.onnx).
Uso:
  python3 animar.py IMAGEM SAIDA.mp4 --dur 8 --efeito "fluxo:x0,y0,x1,y1:dx,dy" --efeito "piscar:x0,y0,x1,y1" ...
  (ex.: --efeito "esticar:0.4,0.1,0.75,0.6:0.08" --efeito "neblina:0,0.6,1,1" --zoom 1.0,1.05)"""
import argparse, math, subprocess
import numpy as np, cv2

W, H, FPS = 1920, 1080, 24


def ruido(h, w, escala, seed):
    """ruído suave (valor) entre -1 e 1"""
    rng = np.random.default_rng(seed)
    g = rng.standard_normal((max(2, h // escala + 2), max(2, w // escala + 2))).astype(np.float32)
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) / 1.5


def mascara(caixa, borda=0.06):
    x0, y0, x1, y1 = caixa
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0 * W), int(y0 * H)), (int(x1 * W), int(y1 * H)), 1.0, -1)
    s = max(3.0, borda * W)
    return cv2.GaussianBlur(m, (0, 0), s)


def preparar(img):
    h, w = img.shape[:2]; e = max(W / w, H / h)
    img = cv2.resize(img, (int(w * e + 0.5), int(h * e + 0.5)), interpolation=cv2.INTER_LANCZOS4)
    y0 = (img.shape[0] - H) // 2; x0 = (img.shape[1] - W) // 2
    return img[y0:y0 + H, x0:x0 + W].astype(np.float32) / 255


LAMA = None


def lama(img, m):
    """preenche a região m (0/1) da imagem img (float BGR 0..1) com o LaMa, num recorte em volta da máscara"""
    global LAMA
    import onnxruntime as ort, os
    if LAMA is None:
        LAMA = ort.InferenceSession(os.path.expanduser("~/.cache/modelos/lama_fp32.onnx"), providers=["CPUExecutionProvider"])
    ys, xs = np.where(m > 0.5)
    if len(xs) == 0: return img
    pad = int(0.25 * max(xs.max() - xs.min(), ys.max() - ys.min())) + 40
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad); y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad)
    rec = img[y0:y1, x0:x1]; mr = m[y0:y1, x0:x1]
    a = cv2.resize(rec, (512, 512))[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32)
    b = (cv2.resize(mr, (512, 512)) > 0.5).astype(np.float32)[None, None]
    o = LAMA.run(None, {"image": a, "mask": b})[0][0].transpose(1, 2, 0)[..., ::-1]
    o = o / 255 if o.max() > 2 else o
    o = cv2.resize(np.clip(o, 0, 1).astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
    mm = cv2.GaussianBlur(mr, (0, 0), 3)[..., None]
    out = img.copy(); out[y0:y1, x0:x1] = rec * (1 - mm) + o * mm
    return out


def recortar_sujeito(img, caixa):
    """alfa (0..1) do personagem/objeto principal dentro da caixa (rembg isnet)"""
    from rembg import remove, new_session
    from PIL import Image
    mx, my = 0.15 * (caixa[2] - caixa[0]), 0.15 * (caixa[3] - caixa[1])   # folga: a caixa não pode cortar a cabeça
    caixa = (max(0, caixa[0] - mx), max(0, caixa[1] - my), min(1, caixa[2] + mx), min(1, caixa[3] + my))
    x0, y0, x1, y1 = [int(v) for v in (caixa[0] * W, caixa[1] * H, caixa[2] * W, caixa[3] * H)]
    rec = (img[y0:y1, x0:x1, ::-1] * 255).astype(np.uint8)
    a = np.asarray(remove(Image.fromarray(rec), session=new_session("isnet-general-use"), only_mask=True)).astype(np.float32) / 255
    al = np.zeros((H, W), np.float32); al[y0:y1, x0:x1] = a
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0.5).astype(np.uint8))
    if n > 1:                                   # só o maior pedaço (o personagem), sem sujeira
        maior = st[1:, cv2.CC_STAT_AREA].max()     # o personagem e as partes dele (cabeça, mão) — tira só a sujeira
        ok = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] > 0.02 * maior]).astype(np.uint8)
        al *= cv2.dilate(ok, np.ones((9, 9))).astype(np.float32)
    return al


def achar_luzes(img, caixa, limiar=0.985):
    """máscara das fontes de luz: os pontos mais claros da imagem (lâmpada, janela acesa, chama), com halo"""
    g = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = cv2.GaussianBlur(g, (0, 0), 3) * mascara(caixa, 0.0)
    lim = max(0.82, np.quantile(g, limiar))
    m = (g >= lim).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros((H, W), np.float32)
    for k in range(1, n):
        if 30 < st[k, cv2.CC_STAT_AREA] < 0.08 * W * H: keep[lab == k] = 1
    nucleo = cv2.GaussianBlur(keep, (0, 0), 6); halo = cv2.GaussianBlur(keep, (0, 0), 60)
    return np.clip(nucleo, 0, 1), np.clip(halo / max(1e-6, halo.max()), 0, 1)


class Animador:
    def __init__(self, img, efeitos, dur, zoom=(1.0, 1.05), foco=(0.5, 0.5)):
        self.img = preparar(img); self.ef = efeitos; self.dur = dur; self.zoom = zoom; self.foco = foco
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        self.cache = {}
        self.suj = []
        for e in efeitos:
            if e["tipo"] == "sujeito":            # recorta, refaz o fundo e guarda o personagem como camada
                al = recortar_sujeito(self.img, e["caixa"])
                e["rgba"] = np.dstack([self.img, al]); self.suj.append(e)
                buraco = cv2.dilate((al > 0.04).astype(np.uint8), np.ones((31, 31))).astype(np.float32)   # folga: nada do original fica de "fantasma"
                self.img = lama(self.img, buraco)
            elif e["tipo"] == "luzes":
                e["nucleo"], e["halo"] = achar_luzes(self.img, e["caixa"])
                if e.get("modo") == "acender":       # a imagem começa com as luzes APAGADAS
                    e["base_apagada"] = self.img * 0.5 * (1 - 0.85 * e["nucleo"][..., None]) * (1 - 0.4 * e["halo"][..., None])
        for k, e in enumerate(efeitos):
            e["m"] = mascara(e["caixa"], e.get("borda", 0.06))
            e["n1"] = ruido(H, W, 90, 11 + k); e["n2"] = ruido(H, W, 90, 23 + k)

    def quadro(self, t):
        p = t / self.dur
        mx = np.zeros((H, W), np.float32); my = np.zeros((H, W), np.float32)
        luz = np.ones((H, W), np.float32); nevoa = np.zeros((H, W), np.float32)
        for e in self.ef:
            m = e["m"]; tipo = e["tipo"]; f = e.get("forca", 1.0)
            if tipo == "fluxo":           # o conteúdo escorre (loop: duas camadas defasadas trocam por fusão)
                dx, dy = e.get("dir", (0.0, -1.0))
                ond = 6 * f * (e["n1"] * math.sin(t * 1.3) + e["n2"] * math.cos(t * 0.9))
                desl = 14 * f * math.sin(2 * math.pi * p)
                mx += m * (dx * desl + ond); my += m * (dy * desl + 0.6 * ond)
            elif tipo == "espiral":
                x0, y0, x1, y1 = e["caixa"]; cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
                a = math.radians(5 * f) * math.sin(2 * math.pi * p * 0.5)
                rx, ry = self.xx - cx, self.yy - cy
                mx += m * (rx * math.cos(a) - ry * math.sin(a) - rx); my += m * (rx * math.sin(a) + ry * math.cos(a) - ry)
            elif tipo == "esticar":       # a região cresce (vem na direção da câmera), sempre para a frente
                x0, y0, x1, y1 = e["caixa"]; cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
                s = e.get("quanto", 0.08) * f * (0.5 - 0.5 * math.cos(math.pi * p))
                mx += m * (-(self.xx - cx) * s / (1 + s)); my += m * (-(self.yy - cy) * s / (1 + s))
            elif tipo == "respirar":
                x0, y0, x1, y1 = e["caixa"]; cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
                s = 0.012 * f * math.sin(2 * math.pi * t / 3.2)
                mx += m * (-(self.xx - cx) * s); my += m * (-(self.yy - cy) * s)
            elif tipo == "piscar":        # falhas irregulares (duas por ciclo) + zumbido leve
                c = (t * e.get("ritmo", 1.0)) % 3.7
                falha = 0.55 * f if (0.20 < c < 0.27 or 0.40 < c < 0.48 or (2.1 < c < 2.16)) else 0.0
                luz *= 1 - m * (falha + 0.04 * f * math.sin(t * 50))
            elif tipo == "neblina":
                n = ruido(H // 4, W // 4, 30, 7)
                M = np.float32([[1, 0, -40 * t * f], [0, 1, 0]])
                n = cv2.warpAffine(n, M, (W // 4, H // 4), borderMode=cv2.BORDER_WRAP)
                nevoa = np.maximum(nevoa, m * np.clip(cv2.resize(n, (W, H)) * 0.5 + 0.35, 0, 1) * 0.45 * f)
            elif tipo == "tremor":
                mx += m * 1.2 * f * math.sin(t * 37); my += m * 1.0 * f * math.cos(t * 41)
            elif tipo == "luzes":
                pass                                  # aplicado depois do remap (abaixo)
        # câmera: empurrão lento por cima de tudo
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * (0.5 - 0.5 * math.cos(math.pi * p))
        fx, fy = self.foco[0] * W, self.foco[1] * H
        mapx = fx + (self.xx - fx) / z + mx; mapy = fy + (self.yy - fy) / z + my
        base = self.img
        for e in self.ef:
            if e["tipo"] == "luzes" and e.get("modo") == "acender":   # acende aos 35% do plano (com 2 falhas antes)
                ta = 0.35 * self.dur; k = 1.0 if t > ta + 0.5 else (0.0 if t < ta else (1.0 if int((t - ta) * 14) % 3 else 0.2))
                base = e["base_apagada"] * (1 - k) + self.img * k
        out = cv2.remap(base, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        for e in self.ef:
            if e["tipo"] == "luzes":
                ciclo = (t * 1.0) % 3.3
                if e.get("modo") == "acender":
                    ta = 0.35 * self.dur; k = 0.0 if t < ta else min(1.0, (t - ta) / 0.6)
                else:
                    k = 0.25 if (0.20 < ciclo < 0.27 or 0.40 < ciclo < 0.46 or 2.0 < ciclo < 2.05) else 1.0
                k *= 1 + 0.05 * math.sin(t * 47)
                halo = cv2.remap(e["halo"], mapx, mapy, cv2.INTER_LINEAR)
                out = out + halo[..., None] * 0.22 * k * e.get("forca", 1.0)        # o brilho em volta
                if e.get("modo") != "acender":
                    nuc = cv2.remap(e["nucleo"], mapx, mapy, cv2.INTER_LINEAR)
                    out = out * (1 - (1 - k) * 0.7 * nuc[..., None])
        for e in self.suj:                    # o personagem por cima do fundo refeito
            modo = e.get("modo", "parado"); x0, y0, x1, y1 = e["caixa"]
            pe = ((x0 + x1) / 2 * W, y1 * H)    # o ponto dos pés (âncora)
            if modo == "andar":
                desl = e.get("quanto", 0.1) * W * p; passo = abs(math.sin(math.pi * t * 1.7))
                tx, ty = desl, -5 * passo; ang = 1.2 * math.sin(math.pi * t * 1.7); esc = 1.0 + 0.004 * passo
            else:
                tx, ty = 0.6 * math.sin(t * 0.7), 0.0; ang = 0.35 * math.sin(t * 0.9); esc = 1.0 + 0.007 * math.sin(2 * math.pi * t / 3.4)
            M = cv2.getRotationMatrix2D(pe, ang, 1.0); M[1] = M[1] * 1.0
            A = np.vstack([M, [0, 0, 1]]) @ np.array([[1, 0, 0], [0, esc, pe[1] * (1 - esc)], [0, 0, 1]], np.float32)
            A[0, 2] += tx; A[1, 2] += ty
            cam = np.array([[1 / z, 0, fx - fx / z], [0, 1 / z, fy - fy / z], [0, 0, 1]], np.float32)   # mapa da câmera
            Mfin = np.linalg.inv(cam) @ A                 # tela ← personagem
            camada = cv2.warpAffine(e["rgba"], Mfin[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            al = camada[..., 3:4]
            sombra = cv2.GaussianBlur(al[..., 0], (0, 0), 12)[..., None] * 0.25
            out = out * (1 - sombra); out = out * (1 - al) + camada[..., :3] * al
        out = out * luz[..., None]
        if nevoa.any():
            out = out * (1 - nevoa[..., None]) + 0.78 * nevoa[..., None]
        return (np.clip(out, 0, 1) * 255).astype(np.uint8)

    def gravar(self, saida):
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", saida],
                              stdin=subprocess.PIPE)
        for q in range(int(self.dur * FPS)):
            pr.stdin.write(self.quadro(q / FPS).tobytes())
        pr.stdin.close(); pr.wait(); print("ok", saida)


def ler_efeito(s):
    partes = s.split(":"); tipo = partes[0]
    e = {"tipo": tipo, "caixa": tuple(float(x) for x in partes[1].split(",")) if len(partes) > 1 else (0, 0, 1, 1)}
    if tipo in ("sujeito", "luzes") and len(partes) > 2:
        op = partes[2].split(","); e["modo"] = op[0]
        if len(op) > 1: e["quanto"] = float(op[1])
        return e
    if len(partes) > 2:
        v = [float(x) for x in partes[2].split(",")]
        if tipo == "fluxo": e["dir"] = (v[0], v[1]) if len(v) > 1 else (0, -1)
        elif tipo in ("sujeito", "luzes"): pass
        elif tipo == "esticar": e["quanto"] = v[0]
        else: e["forca"] = v[0]
    return e


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("imagem"); ap.add_argument("saida"); ap.add_argument("--dur", type=float, default=8.0)
    ap.add_argument("--efeito", action="append", default=[]); ap.add_argument("--zoom", default="1.0,1.05")
    ap.add_argument("--foco", default="0.5,0.5")
    a = ap.parse_args()
    img = cv2.imread(a.imagem, cv2.IMREAD_COLOR)
    Animador(img, [ler_efeito(x) for x in a.efeito], a.dur, tuple(float(x) for x in a.zoom.split(",")),
             tuple(float(x) for x in a.foco.split(","))).gravar(a.saida)
