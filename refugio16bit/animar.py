"""Refúgio 16-Bit — anima uma imagem em pixel art num LOOP PERFEITO (o último quadro emenda no primeiro).
Tudo que se mexe é periódico com período = duração do loop, então o vídeo pode repetir sem corte.

Uso: python3 animar.py cenas/<cena>.py saida.mp4 [--segundos=12] [--previa]
A cena é um arquivo Python com IMAGEM e uma lista EFEITOS (ver cenas/04_canal_barco.py).
Coordenadas sempre em % da imagem (x, y de 0 a 100)."""
import math, random, runpy, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

W, H, FPS = 1080, 1920, 30
PX = 6  # tamanho do "pixel" dos efeitos (a arte original tem blocos de ~6–8 px nessa escala)
TAU = 2 * math.pi


def pct(x, y):
    return x / 100 * W, y / 100 * H


def mascara_poligono(pontos, menos=()):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.polygon([pct(x, y) for x, y in pontos], fill=255)
    for p in menos:
        d.polygon([pct(x, y) for x, y in p], fill=0)
    return np.asarray(m) > 127


def bloco(v):
    return int(round(v / PX) * PX)


class Cena:
    def __init__(self, cfg, segundos):
        self.cfg = cfg
        img = Image.open(cfg["IMAGEM"]).convert("RGB").resize((W, H), Image.LANCZOS)
        self.base = np.asarray(img).astype(np.float32)
        self.L = segundos
        self.n = int(segundos * FPS)
        self.rng = random.Random(cfg.get("SEMENTE", 7))
        self.prep = [self.preparar(e) for e in cfg["EFEITOS"]]

    # ---------------------------------------------------------------- preparação (uma vez)
    def preparar(self, e):
        e = dict(e)
        r = self.rng
        if e["tipo"] == "agua":
            e["_m"] = mascara_poligono(e["area"], e.get("menos", ()))
            ys = np.nonzero(e["_m"].any(1))[0]
            e["_y0"], e["_y1"] = ys.min(), ys.max() + 1
            lum = self.base.mean(2)
            cand = np.argwhere(e["_m"] & (lum > e.get("brilho_min", 175)))
            idx = [r.randrange(len(cand)) for _ in range(e.get("brilhos", 60))] if len(cand) else []
            e["_br"] = [(cand[i][1] // PX * PX, cand[i][0] // PX * PX, r.random(), r.choice([1, 2, 3])) for i in idx]
        elif e["tipo"] == "cascata":
            e["_m"] = mascara_poligono(e["area"])
            ys, xs = np.nonzero(e["_m"])
            e["_box"] = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
            lum = self.base.mean(2)
            e["_espuma"] = (e["_m"] & (lum > e.get("limiar", 165))).astype(np.float32)
        elif e["tipo"] == "particulas":
            e["_p"] = [dict(f=r.random(), x=r.uniform(*e["x"]), y=r.uniform(*e["y"]),
                            v=r.choice(e.get("voltas", [1, 2])), s=r.uniform(0, TAU),
                            cor=r.choice(e["cores"]), t=r.choice(e.get("tam", [1, 1, 2])))
                       for _ in range(e["n"])]
        elif e["tipo"] == "vagalumes":
            e["_p"] = [dict(x=r.uniform(*e["x"]), y=r.uniform(*e["y"]), f=r.random(), a=r.uniform(1, 3),
                            v=r.choice([1, 2, 3]), b=r.choice([2, 3, 4])) for _ in range(e["n"])]
        elif e["tipo"] == "passaros":
            e["_p"] = [dict(f=i / e["n"] + r.uniform(-0.04, 0.04), y=r.uniform(*e["y"]), dy=r.uniform(-1, 1),
                            fase=r.uniform(0, TAU)) for i in range(e["n"])]
        elif e["tipo"] == "borboletas":
            e["_p"] = [dict(x=r.uniform(*e["x"]), y=r.uniform(*e["y"]), ax=r.uniform(3, 7), ay=r.uniform(1.5, 3.5),
                            f=r.random(), v=r.choice([1, 2]), cor=r.choice(e["cores"])) for _ in range(e["n"])]
        elif e["tipo"] == "fumaca":
            e["_p"] = [dict(f=i / e.get("n", 14), dx=r.uniform(-0.3, 0.3), t=r.choice([2, 2, 3])) for i in range(e.get("n", 14))]
        return e

    # ---------------------------------------------------------------- um quadro
    def quadro(self, k):
        t = k / self.n  # 0..1 no loop
        img = self.base.copy()
        luz = np.zeros_like(img)
        for e in self.prep:
            getattr(self, "fx_" + e["tipo"])(e, t, img, luz)
        out = img + luz
        return np.clip(out, 0, 255).astype(np.uint8)

    # água: cada linha desliza alguns "pixels" de lado, em onda; brilhos piscam
    def fx_agua(self, e, t, img, luz):
        m, y0, y1 = e["_m"], e["_y0"], e["_y1"]
        amp, onda, vel = e.get("amp", 2), e.get("onda", 9.0), e.get("vel", 2)
        src = self.base
        for y in range(y0, y1, PX // 2):
            yy = (y - y0) / (y1 - y0)
            dx = amp * math.sin(TAU * (yy * onda - vel * t)) + 0.6 * amp * math.sin(TAU * (yy * onda * 2.3 + 3 * t))
            dx = int(round(dx)) * (PX // 2)
            if not dx:
                continue
            rows = slice(y, min(y + PX // 2, y1))
            mm = m[rows]
            rolled = np.roll(src[rows], dx, axis=1)
            img[rows][mm] = rolled[mm]
        for (x, y, f, v) in e["_br"]:
            a = max(0.0, math.sin(TAU * (v * t + f))) ** 6
            if a > 0.02:
                luz[y:y + PX // 2, x:x + PX] += np.array(e.get("cor_brilho", [255, 235, 190])) * a * 0.9

    def fx_cascata(self, e, t, img, luz):  # queda d'água: faixas de brilho descendo só na espuma (pixels claros)
        y0, y1, x0, x1 = e["_box"]
        yy = np.arange(y0, y1)[:, None]
        per = e.get("periodo", 5) * PX
        fase = (yy - y0) / per - e.get("voltas", 6) * t
        faixa = np.floor((np.sin(2 * np.pi * fase) + 1) * 1.5) / 3  # 0, 1/3, 2/3, 1: degraus de pixel
        m = e["_espuma"][y0:y1, x0:x1]
        luz[y0:y1, x0:x1] += (m * (faixa * e.get("forca", 55) - 18))[..., None]

    def fx_brilho(self, e, t, img, luz):  # lampião / janela / sol: brilho que respira e tremula
        cx, cy = pct(*e["pos"])
        r = e["raio"] / 100 * W
        fl = 0.0
        for (c, a, ph) in e.get("tremor", [(3, 0.5, 0.0), (11, 0.3, 1.7), (23, 0.2, 4.1)]):
            fl += a * math.sin(TAU * c * t + ph + e.get("fase", 0))
        forca = e.get("forca", 0.35) * (1 + 0.25 * fl)
        x0, x1 = int(max(0, cx - r)), int(min(W, cx + r))
        y0, y1 = int(max(0, cy - r)), int(min(H, cy + r))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        g = np.clip(1 - d, 0, 1) ** 2
        g = np.round(g * 6) / 6  # degraus: brilho "em pixel"
        luz[y0:y1, x0:x1] += (g * forca)[..., None] * np.array(e.get("cor", [255, 190, 90]))

    def fx_particulas(self, e, t, img, luz):  # pétalas, folhas, neve
        sx, sy = e.get("deriva", (18, 100))
        for p in e["_p"]:
            u = (p["f"] + p["v"] * t) % 1.0
            x = p["x"] + sx * u + e.get("balanco", 2.5) * math.sin(TAU * (2 * u) + p["s"])
            y = p["y"] + sy * u
            if not (0 <= x <= 100 and 0 <= y <= 100):
                continue
            X, Y = bloco(x / 100 * W), bloco(y / 100 * H)
            tam = PX * p["t"]
            alfa = min(1.0, 6 * u, 6 * (1 - u))
            reg = img[Y:Y + tam, X:X + tam]
            reg[:] = reg * (1 - alfa) + np.array(p["cor"]) * alfa

    def fx_vagalumes(self, e, t, img, luz):
        for p in e["_p"]:
            x = p["x"] + p["a"] * math.sin(TAU * (p["v"] * t + p["f"]))
            y = p["y"] + p["a"] * 0.6 * math.sin(TAU * (p["v"] * t * 2 + p["f"] * 3))
            a = max(0.0, math.sin(TAU * (p["b"] * t + p["f"]))) ** 3
            if a < 0.05:
                continue
            X, Y = bloco(x / 100 * W), bloco(y / 100 * H)
            cor = np.array(e.get("cor", [255, 240, 140]))
            luz[Y:Y + PX, X:X + PX] += cor * a
            luz[max(0, Y - PX):Y + 2 * PX, max(0, X - PX):X + 2 * PX] += cor * a * 0.25

    def fx_passaros(self, e, t, img, luz):  # bando atravessando o céu, batendo asas (sprite de 2 quadros)
        cor = np.array(e.get("cor", [70, 40, 55]))
        for p in e["_p"]:
            u = (p["f"] + t * e.get("voltas", 1)) % 1.0
            x = -8 + 116 * u if e.get("sentido", 1) > 0 else 108 - 116 * u
            y = p["y"] + p["dy"] * math.sin(TAU * u * 2)
            X, Y = bloco(x / 100 * W), bloco(y / 100 * H)
            s = PX // 2
            asa_alta = math.sin(TAU * 14 * t + p["fase"]) > 0
            pts = [(-3, -1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, -1)] if asa_alta else \
                  [(-3, 1), (-2, 0), (-1, 0), (0, 1), (1, 0), (2, 0), (3, 1)]
            for (a, b) in pts:
                xa, yb = X + a * s, Y + b * s
                if 0 <= xa < W - s and 0 <= yb < H - s:
                    img[yb:yb + s, xa:xa + s] = cor

    def fx_borboletas(self, e, t, img, luz):  # voo em "oito", asas abrindo e fechando (sprite de 2 quadros)
        s = e.get("tam", 5)
        ABERTA = {(-3, -2): 2, (-2, -2): 1, (2, -2): 1, (3, -2): 2, (-3, -1): 1, (-2, -1): 1, (-1, -1): 1,
                  (1, -1): 1, (2, -1): 1, (3, -1): 1, (-2, 0): 1, (-1, 0): 1, (1, 0): 1, (2, 0): 1,
                  (-2, 1): 2, (-1, 1): 1, (1, 1): 1, (2, 1): 2}
        FECHADA = {(-1, -3): 1, (1, -3): 1, (-1, -2): 1, (1, -2): 1, (-1, -1): 1, (1, -1): 1, (-1, 0): 2, (1, 0): 2}
        for p in e["_p"]:
            u = TAU * (p["v"] * t + p["f"])
            x = p["x"] + p["ax"] * math.sin(u)
            y = p["y"] + p["ay"] * math.sin(2 * u)
            X, Y = bloco(x / 100 * W), bloco(y / 100 * H)
            sprite = ABERTA if math.sin(TAU * 18 * t + p["f"] * 9) > 0 else FECHADA
            cor = np.array(p["cor"], np.float32)
            for (a, b), tipo in sprite.items():
                c = cor if tipo == 1 else cor * 0.55
                img[Y + b * s:Y + (b + 1) * s, X + a * s:X + (a + 1) * s] = c
            img[Y - 2 * s:Y + 2 * s, X:X + s] = [70, 45, 35]  # corpo

    def fx_fumaca(self, e, t, img, luz):  # fumaça de chaminé: blocos subindo e sumindo
        x0, y0 = e["pos"]
        for p in e["_p"]:
            u = (p["f"] + e.get("voltas", 2) * t) % 1.0
            x = x0 + e.get("vento", 3) * u + p["dx"] + 0.8 * math.sin(TAU * (u * 1.5 + p["f"]))
            y = y0 - e.get("altura", 8) * u
            alfa = e.get("opac", 0.55) * min(1.0, 5 * u) * (1 - u)
            tam = PX * (p["t"] + int(u * 2))
            X, Y = bloco(x / 100 * W), bloco(y / 100 * H)
            reg = img[Y:Y + tam, X:X + tam]
            reg[:] = reg * (1 - alfa) + np.array(e.get("cor", [235, 220, 225])) * alfa

    def fx_respira(self, e, t, img, luz):  # leve variação de luz geral (pôr do sol "vivo")
        a = e.get("forca", 0.03) * math.sin(TAU * t)
        img *= (1 + a)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    seg = float(next((x.split("=")[1] for x in sys.argv if x.startswith("--segundos=")), 12))
    previa = "--previa" in sys.argv
    cfg = runpy.run_path(a[0])
    cfg["IMAGEM"] = str((Path(a[0]).parent.parent / cfg["IMAGEM"]).resolve())
    cena = Cena(cfg, seg)
    if previa:  # 4 quadros soltos para conferir
        for i, k in enumerate([0, cena.n // 4, cena.n // 2, 3 * cena.n // 4]):
            Image.fromarray(cena.quadro(k)).save(a[1].replace(".mp4", f"_q{i}.png"))
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", a[1]], stdin=subprocess.PIPE)
    for k in range(cena.n):
        ff.stdin.write(cena.quadro(k).tobytes())
        if k % 60 == 0:
            print(f"  quadro {k}/{cena.n}", flush=True)
    ff.stdin.close(); ff.wait()
    print("pronto:", a[1])


if __name__ == "__main__":
    main()
