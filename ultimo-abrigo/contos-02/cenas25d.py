"""Contos do Abrigo — cenas em 2.5D (08/12).
Cada ilustração ganha um mapa de profundidade (Depth-Anything V2 Small) e a câmera anda devagar DENTRO dela: o que está
perto se move mais que o fundo, como uma câmera de verdade. Movimento calmo (vídeo para ouvir no escuro): nada de
pancada, só um avanço/deslize de ~8–10 % por cena, com a profundidade suavizada para não "rasgar" bordas.

Movimentos (um por cena, escolhidos pela composição):
  avanca   dolly-in no ponto de foco (o fundo fica, o primeiro plano cresce e abre)
  recua    dolly-out (revela a cena)
  desliza  travelling lateral: o primeiro plano passa na frente do fundo
  sobe     travelling vertical (pedestal), bom para céu/telhado/árvore

Uso como módulo:  cena = Cena(png, mov="avanca", foco=(x%, y%)); quadro = cena.quadro(k)   # k = 0..1
Uso direto (prévia): python3 cenas25d.py SAIDA.mp4 img1.png:mov[:fx,fy] img2.png:mov ...
"""
import math, os, subprocess, sys
from pathlib import Path
import cv2, numpy as np

W, H, FPS = 1920, 1080, 30
CACHE = Path(os.environ.get("CONTOS_PROF", "/tmp/claude-0/contos2/prof25d")); CACHE.mkdir(parents=True, exist_ok=True)
_pipe = None


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * x * (x * (6 * x - 15) + 10)


def profundidade(png):
    """mapa 0..1 (1 = perto), no tamanho da imagem; guardado em cache por nome."""
    p = CACHE / (Path(png).stem + ".npy")
    if p.exists(): return np.load(p).astype(np.float32)
    global _pipe
    from PIL import Image
    if _pipe is None:
        from transformers import pipeline
        _pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
    im = Image.open(png).convert("RGB"); r = _pipe(im)["predicted_depth"]
    d = np.array(r.squeeze().cpu().numpy() if hasattr(r, "cpu") else r, np.float32)
    d = cv2.resize(d, im.size, interpolation=cv2.INTER_CUBIC)
    d = np.clip((d - np.percentile(d, 1)) / (np.percentile(d, 99) - np.percentile(d, 1) + 1e-6), 0, 1)
    np.save(p, d.astype(np.float16)); return d


class Cena:
    def __init__(self, png, mov="avanca", foco=(50, 50), forca=1.0, suave=None):
        tex = cv2.imread(str(png))
        # textura em 2x o quadro para o avanço não amolecer; o mundo é sempre 1920x1080
        esc = max(2 * W / tex.shape[1], 2 * H / tex.shape[0], 1.0)
        if esc > 1.01: tex = cv2.resize(tex, None, fx=esc, fy=esc, interpolation=cv2.INTER_LANCZOS4)
        self.tex = tex
        dep = profundidade(png)
        s = suave or max(6, dep.shape[1] // 90)                       # suaviza: deformação macia, sem rasgo
        dep = cv2.GaussianBlur(dep, (0, 0), s)
        self.dep = cv2.resize(dep, (W, H), interpolation=cv2.INTER_AREA)
        self.mov, self.f = mov, forca
        self.foco = (foco[0] / 100 * W, foco[1] / 100 * H)
        self.gx, self.gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

    def quadro(self, k):
        """k de 0 a 1 ao longo da cena (a câmera anda com easing; o começo e o fim são parados)"""
        e = ease(k); f = self.f; fx, fy = self.foco
        Z, a, tx, ty = 1.04, 0.0, 0.0, 0.0                              # margem de 4 % para as bordas nunca aparecerem
        if self.mov == "avanca":  Z += 0.06 * f * e; a = 0.10 * f * e
        elif self.mov == "recua": Z += 0.06 * f * (1 - e); a = 0.10 * f * (1 - e)
        elif self.mov == "desliza": tx = 34 * f * (e - 0.5); Z += 0.02 * f
        elif self.mov == "sobe": ty = 26 * f * (0.5 - e); Z += 0.02 * f
        # tela -> mundo: zoom em torno do foco, depois o deslocamento por profundidade (perto anda mais)
        wx = (self.gx - fx) / Z + fx; wy = (self.gy - fy) / Z + fy
        px, py = wx, wy
        for _ in range(2):                                              # resolve o mapa inverso (2 passos bastam)
            d = cv2.remap(self.dep, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            kk = 1.0 / (1.0 + a * d)
            px = fx + (wx - fx) * kk - tx * (d - 0.35); py = fy + (wy - fy) * kk - ty * (d - 0.35)
        sx = self.tex.shape[1] / W; sy = self.tex.shape[0] / H
        fr = cv2.remap(self.tex, px * sx, py * sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        return self.vida(fr, k)

    def vida(self, fr, k):
        """vida NA FRENTE da imagem, nunca dentro dela: poeira em duas profundidades e a luz respirando bem de leve"""
        if not hasattr(self, "_po"):
            r = np.random.default_rng(abs(hash(self.mov + str(self.foco))) % 2**32)
            self._po = [(r.uniform(0, W, 70), r.uniform(0, H, 70), r.uniform(0, 6.28, 70), 1.2, 9.0, 0.10),
                        (r.uniform(0, W, 14), r.uniform(0, H, 14), r.uniform(0, 6.28, 14), 3.2, 22.0, 0.07)]
        t = k * 9.0
        fr *= 1.0 + 0.025 * math.sin(t * 0.7) + 0.012 * math.sin(t * 1.9 + 1)
        cam = np.zeros((H, W), np.float32)
        for xs, ys, fs, raio, vel, al in self._po:
            x = (xs + vel * t + 6 * np.sin(fs + t * 0.4)) % W; y = (ys - vel * 0.45 * t + 5 * np.cos(fs + t * 0.3)) % H
            for xi, yi, fi in zip(x, y, fs):
                cv2.circle(cam, (int(xi), int(yi)), int(round(raio)), al * (0.6 + 0.4 * math.sin(fi + t)), -1, cv2.LINE_AA)
        cam = cv2.GaussianBlur(cam, (0, 0), 1.6)
        return fr + cam[..., None] * np.array([200, 215, 230], np.float32)


def previa(saida, itens, dur=9.0, xf=2.5):
    """encadeia as cenas com cruzamento longo (como no Contos #1)"""
    cenas = [Cena(p, m, fo) for p, m, fo in itens]
    passo = dur - xf; total = passo * (len(cenas) - 1) + dur; n = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS; j = min(int(t // passo), len(cenas) - 1)
        fr = cenas[j].quadro((t - j * passo) / dur)
        tj = t - (j + 1) * passo
        if j + 1 < len(cenas) and tj > 0:
            a = ease(tj / xf); fr = fr * (1 - a) + cenas[j + 1].quadro(tj / dur) * a
        if t < 1.0: fr *= t
        if t > total - 1.0: fr *= max(0.0, total - t)
        ff.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print("ok", saida, f"{total:.1f}s")


if __name__ == "__main__":
    itens = []
    for a in sys.argv[2:]:
        p = a.split(":"); fo = tuple(float(v) for v in p[2].split(",")) if len(p) > 2 else (50, 50)
        itens.append((p[0], p[1] if len(p) > 1 else "avanca", fo))
    previa(sys.argv[1], itens)
