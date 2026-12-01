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


class Animador:
    def __init__(self, img, efeitos, dur, zoom=(1.0, 1.05), foco=(0.5, 0.5)):
        self.img = preparar(img); self.ef = efeitos; self.dur = dur; self.zoom = zoom; self.foco = foco
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.xx, self.yy = xx, yy
        self.cache = {}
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
        # câmera: empurrão lento por cima de tudo
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * (0.5 - 0.5 * math.cos(math.pi * p))
        fx, fy = self.foco[0] * W, self.foco[1] * H
        mapx = fx + (self.xx - fx) / z + mx; mapy = fy + (self.yy - fy) / z + my
        out = cv2.remap(self.img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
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
    if len(partes) > 2:
        v = [float(x) for x in partes[2].split(",")]
        if tipo == "fluxo": e["dir"] = (v[0], v[1]) if len(v) > 1 else (0, -1)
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
