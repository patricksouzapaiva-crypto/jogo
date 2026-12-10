"""Motor de vídeo ilustrado 2.5D.

Pega ilustrações e mapas de profundidade e anima cada plano com câmera 3D
(paralaxe + dolly por profundidade), efeitos de luz e partículas, rótulos,
legenda palavra por palavra e mixagem com narração, trilha e efeitos sonoros.

uso: ilustrada.py plano.py saida.mp4 [--escala 1] [--de 0] [--ate N]
"""
import math, os, random, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from montagem import (Relogio, Legenda, acabamento, ease, glitch, borrao_dir, deslocar, pil_bgra,
                      por_sprite, FONTES, SONS, MIDIA)

FPS = 30


# ------------------------------------------------------------------ câmera 2.5D
class Plano:
    """Um plano: imagem + profundidade, câmera animada de 'cam0' a 'cam1'.
    cam = (cx, cy, zoom, px, py, dolly)
      cx, cy: centro na imagem (0..1); zoom: 1 = enquadra a imagem inteira;
      px, py: deslocamento de paralaxe (fração da largura; objetos perto andam mais);
      dolly: aproxima mais o que está perto (efeito de câmera entrando na cena)."""

    def __init__(self, d, ini, fim, W, H, pasta):
        self.d, self.ini, self.fim = d, ini, fim
        self.W, self.H = W, H
        im = cv2.imread(f"{pasta}/{d['img']}")
        pr = cv2.imread(f"{pasta}/prof/{d['img']}", cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
        Ws = int(W * 1.25)
        Hs = int(Ws * im.shape[0] / im.shape[1])
        self.src = cv2.resize(im, (Ws, Hs), interpolation=cv2.INTER_AREA)
        pr = cv2.resize(pr, (Ws, Hs), interpolation=cv2.INTER_AREA)
        # alarga um pouco o que está perto para a borda dos objetos não rasgar
        pr = cv2.dilate(pr, np.ones((5, 5), np.uint8))
        self.prof = cv2.GaussianBlur(pr, (0, 0), Ws / 900)
        self.dm = float(np.median(self.prof))
        self.Ws, self.Hs = Ws, Hs
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.u = (xx - W / 2) / W
        self.v = (yy - H / 2) / W
        self.efeitos = [Efeito(e, self) for e in d.get("efeitos", [])]

    def cam(self, lt):
        c0, c1 = self.d["cam0"], self.d.get("cam1", self.d["cam0"])
        dur = self.fim - self.ini
        p = ease(lt / max(dur, 0.01), self.d.get("curva", "lin_suave"))
        return [a + (b - a) * p for a, b in zip(c0, c1)]

    def mapa(self, lt):
        cx, cy, z, px, py, k = self.cam(lt)
        # z=1 enquadra a imagem inteira na largura da saída
        Ws, Hs = self.Ws, self.Hs
        d = np.full_like(self.u, self.dm)
        for _ in range(2):                       # ponto fixo: profundidade no lugar certo
            ze = z * (1 + k * (d - self.dm))
            sx = cx * Ws + self.u * Ws / ze - px * Ws * (d - self.dm)
            sy = cy * Hs + self.v * Ws / ze - py * Ws * (d - self.dm)
            d = cv2.remap(self.prof, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return sx, sy, d

    def quadro(self, lt):
        sx, sy, _ = self.mapa(lt)
        fr = cv2.remap(self.src, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        cam = self.cam(lt)
        for e in self.efeitos:
            e.desenhar(fr, lt, cam)
        return fr

    def tela(self, xn, yn, cam):
        """posição na tela de um ponto da imagem (xn, yn em 0..1)."""
        cx, cy, z, px, py, k = cam
        d = float(self.prof[int(min(.999, max(0, yn)) * (self.Hs - 1)), int(min(.999, max(0, xn)) * (self.Ws - 1))])
        ze = z * (1 + k * (d - self.dm))
        u = (xn * self.Ws - cx * self.Ws + px * self.Ws * (d - self.dm)) * ze / self.Ws
        v = (yn * self.Hs - cy * self.Hs + py * self.Ws * (d - self.dm)) * ze / self.Ws
        return self.W / 2 + u * self.W, self.H / 2 + v * self.W, ze


# ------------------------------------------------------------------ efeitos
def blob(fr, x, y, r, cor, forca):
    """soma uma luz suave (gaussiana) em (x, y)."""
    H, W = fr.shape[:2]
    r = max(2, int(r))
    x0, x1 = int(max(0, x - 3 * r)), int(min(W, x + 3 * r))
    y0, y1 = int(max(0, y - 3 * r)), int(min(H, y + 3 * r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[:, :, None]
    sub = fr[y0:y1, x0:x1].astype(np.float32)
    sub += g * np.float32(cor) * forca
    fr[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)


_textura = {}
def textura_neblina(W, H, sem=3):
    if (W, H, sem) not in _textura:
        rng = np.random.default_rng(sem)
        t = np.zeros((H, W * 2), np.float32)
        for esc in (6, 12, 24):
            n = rng.random((H // esc + 2, W * 2 // esc + 2)).astype(np.float32)
            t += cv2.resize(n, (W * 2, H), interpolation=cv2.INTER_CUBIC) / esc ** 0.4
        t = (t - t.min()) / (t.max() - t.min())
        _textura[(W, H, sem)] = cv2.GaussianBlur(t, (0, 0), W / 60)
    return _textura[(W, H, sem)]


class Efeito:
    def __init__(self, e, plano):
        self.e, self.p = e, plano
        rng = random.Random(hash(e["tipo"]) % 1000 + int(e.get("x", .5) * 100))
        n = e.get("n", 60)
        self.parts = [(rng.random(), rng.random(), rng.random(), rng.uniform(.5, 1.5)) for _ in range(n)]

    def desenhar(self, fr, lt, cam):
        e, H, W = self.e, self.p.H, self.p.W
        tipo = e["tipo"]
        k = W / 1920
        if tipo == "brilho":         # luz que pulsa: vela (rápida), lâmpada (lenta), tela
            x, y, ze = self.p.tela(e["x"], e["y"], cam)
            fl = e.get("flicker", 0.3)
            f = 1 + fl * (0.6 * math.sin(lt * e.get("vel", 9)) + 0.4 * math.sin(lt * e.get("vel", 9) * 2.7 + 1))
            blob(fr, x, y, e.get("r", 120) * k * ze, e.get("cor", (60, 150, 255)), e.get("forca", .35) * f)
        elif tipo == "poeira":       # partículas no ar, devagar, brilhando
            x0, y0, x1, y1 = e.get("area", (0, 0, 1, 1))
            for (a, b, c, s) in self.parts:
                xn = x0 + (x1 - x0) * ((a + lt * 0.012 * s + 0.02 * math.sin(lt * s + c * 6)) % 1)
                yn = y0 + (y1 - y0) * ((b - lt * 0.02 * s * e.get("sobe", 1)) % 1)
                x, y, ze = self.p.tela(xn, yn, cam)
                tw = 0.5 + 0.5 * math.sin(lt * 3 * s + c * 9)
                blob(fr, x, y, 3.2 * k * s * ze, e.get("cor", (170, 215, 255)), e.get("forca", .9) * tw)
        elif tipo == "faiscas":      # brilhos dourados subindo
            x0, y0, x1, y1 = e.get("area", (0, 0, 1, 1))
            for (a, b, c, s) in self.parts:
                ciclo = (lt * 0.25 * s + c) % 1
                xn = x0 + (x1 - x0) * a + 0.02 * math.sin(lt * 2 * s + c * 6)
                yn = y1 - (y1 - y0) * ciclo
                x, y, ze = self.p.tela(xn, yn, cam)
                a_ = math.sin(math.pi * ciclo)
                blob(fr, x, y, 5 * k * s * ze, e.get("cor", (90, 200, 255)), 1.1 * a_)
                blob(fr, x, y, 1.6 * k * s * ze, (255, 255, 255), 1.2 * a_)
        elif tipo == "estrelas":
            x0, y0, x1, y1 = e.get("area", (0, 0, 1, .5))
            for (a, b, c, s) in self.parts:
                tw = max(0, math.sin(lt * 2.2 * s + c * 20)) ** 6
                if tw < .05:
                    continue
                x, y, ze = self.p.tela(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, cam)
                r = 9 * k * s * tw
                cv2.line(fr, (int(x - r), int(y)), (int(x + r), int(y)), (230, 245, 255), 1, cv2.LINE_AA)
                cv2.line(fr, (int(x), int(y - r)), (int(x), int(y + r)), (230, 245, 255), 1, cv2.LINE_AA)
                blob(fr, x, y, 3 * k * s, (200, 235, 255), 1.3 * tw)
        elif tipo == "fumaca":       # fumaça subindo de um ponto (cigarro)
            x, y, ze = self.p.tela(e["x"], e["y"], cam)
            for i in range(14):
                ciclo = (lt * 0.28 + i / 14) % 1
                yy = y - ciclo * e.get("alt", 300) * k * ze
                xx = x + math.sin(ciclo * 5 + lt * 0.8 + i) * 22 * k * ciclo * ze
                blob(fr, xx, yy, (6 + 40 * ciclo) * k * ze, (190, 195, 200), 0.18 * math.sin(math.pi * ciclo))
        elif tipo == "chuva":
            rng = np.random.default_rng(int(lt * FPS))
            cam_ = np.zeros((H, W), np.uint8)
            n = int(e.get("n", 260))
            xs = rng.integers(-50, W + 50, n); ys = rng.integers(-50, H, n)
            ln = rng.integers(int(25 * k), int(60 * k), n)
            for x, y, l in zip(xs, ys, ln):
                cv2.line(cam_, (int(x), int(y)), (int(x - l * .18), int(y + l)), 255, 1, cv2.LINE_AA)
            cam_ = cv2.GaussianBlur(cam_, (3, 3), 0).astype(np.float32)[:, :, None] / 255
            fr[:] = np.clip(fr.astype(np.float32) + cam_ * np.float32([210, 205, 190]) * e.get("forca", .35),
                            0, 255).astype(np.uint8)
        elif tipo == "neblina":      # névoa andando devagar numa faixa
            t = textura_neblina(W, H, e.get("sem", 3))
            off = int((lt * e.get("vel", 30) * k) % W)
            m = t[:, off:off + W]
            y0, y1 = e.get("faixa", (.6, 1.0))
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
            faixa = np.clip(np.minimum((yy - y0) / .15, (y1 - yy) / .15 + 1), 0, 1)
            a = (m * faixa * e.get("forca", .25))[:, :, None]
            fr[:] = np.clip(fr.astype(np.float32) * (1 - a) + np.float32(e.get("cor", (200, 205, 200))) * a,
                            0, 255).astype(np.uint8)
        elif tipo == "glitch":       # falha de tela em rajadas
            if (lt % 1.3) < 0.25:
                fr[:] = glitch(fr, lt, e.get("forca", .6))


# ------------------------------------------------------------------ textos
def fonte(nome, tam):
    from PIL import ImageFont
    return ImageFont.truetype(f"{FONTES}/{nome}", tam)


def sprite_rotulo(titulo, sub, W):
    """rótulo de lugar/época: serifa clássica, filete dourado."""
    k = W / 1920
    f1 = fonte("IMFellEnglishSC-400.ttf", int(54 * k))
    f2 = fonte("IMFellEnglish-400-italic.ttf", int(34 * k))
    w = int(max(f1.getbbox(titulo)[2], f2.getbbox(sub)[2] if sub else 0) + 60 * k)
    h = int(130 * k)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((20, 20), titulo, font=f1, fill=(244, 226, 190, 255))
    d.line((20, 20 + 66 * k, 20 + w * .55, 20 + 66 * k), fill=(217, 164, 65, 255), width=max(1, int(2 * k)))
    if sub:
        d.text((20, 20 + 74 * k), sub, font=f2, fill=(230, 210, 170, 255))
    sombra = im.split()[3].filter(ImageFilter.GaussianBlur(6 * k))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.putalpha(sombra.point(lambda a: min(255, int(a * 1.6))))
    base.alpha_composite(im)
    return pil_bgra(base)


def sprite_titulo(texto, W, tam=118, cor=(240, 205, 120)):
    k = W / 1920
    f = fonte("IMFellEnglishSC-400.ttf", int(tam * k))
    bb = f.getbbox(texto)
    im = Image.new("RGBA", (bb[2] + 120, int(tam * k * 1.6) + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((60, 30), texto, font=f, fill=cor + (255,))
    brilho = im.split()[3].filter(ImageFilter.GaussianBlur(14 * k))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    glow = Image.new("RGBA", im.size, (255, 190, 90, 0)); glow.putalpha(brilho.point(lambda a: int(a * .8)))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(brilho)
    base.alpha_composite(sh); base.alpha_composite(glow); base.alpha_composite(im)
    return pil_bgra(base)


class Texto:
    def __init__(self, d, ini, fim, W):
        self.d, self.ini, self.fim = d, ini, fim
        if d["tipo"] == "rotulo":
            self.spr = sprite_rotulo(d["texto"], d.get("sub", ""), W)
        else:
            self.spr = sprite_titulo(d["texto"], W, d.get("tam", 118))

    def desenhar(self, fr, t):
        H, W = fr.shape[:2]
        dt, resta = t - self.ini, self.fim - t
        a = min(1, ease(dt / 0.45, "out"), resta / 0.3)
        if a <= 0:
            return
        if self.d["tipo"] == "rotulo":
            sw = self.spr.shape[1]
            x = W * self.d.get("x", .05) + sw / 2 - 40 * (1 - ease(dt / .6, "out")) * W / 1920
            por_sprite(fr, self.spr, x, H * self.d.get("y", .12), alfa=a, sombra=False)
        else:
            s = 1.12 - 0.12 * ease(dt / 1.2, "out") + 0.02 * dt
            por_sprite(fr, self.spr, W * self.d.get("x", .5), H * self.d.get("y", .42), s=s, alfa=a, sombra=False)


# ------------------------------------------------------------------ áudio
def mixar(mudo, saida, voz_wav, trilha, sfx, amb, de, ate, vol_trilha=0.30):
    ent = ["-i", mudo, "-i", voz_wav, "-i", trilha]
    fl = [f"[1:a]atrim={de}:{ate},asetpts=PTS-STARTPTS,aresample=48000,volume=1.15[voz]",
          f"[2:a]atrim={de}:{ate},asetpts=PTS-STARTPTS,aresample=48000,volume={vol_trilha}[tr]",
          "[voz]asplit=2[v1][v2]",
          "[tr][v2]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350[trd]"]
    rot, i = ["[v1]", "[trd]"], 3
    for t, arq, vol, dur in sfx + amb:
        if not (de <= t < ate):
            continue
        ent += ["-i", f"{SONS}/{arq}"]
        ms = int((t - de) * 1000)
        fo = min(0.6, dur / 3)
        fl.append(f"[{i}:a]atrim=0:{dur},afade=t=in:d=0.04,afade=t=out:st={dur - fo}:d={fo},aresample=48000,"
                  f"volume={vol},adelay={ms}|{ms}[s{i}]")
        rot.append(f"[s{i}]"); i += 1
    fl.append("".join(rot) + f"amix=inputs={len(rot)}:normalize=0,afade=t=out:st={ate - de - 1.0}:d=1.0,"
              "alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(fl),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", saida],
                   check=True)


# ------------------------------------------------------------------ principal
def montar(plano_py, saida, escala=1.0, de=0.0, ate=None):
    ns = {}
    exec(open(plano_py).read(), ns)
    voz = ns.get("VOZ", f"{MIDIA}/narracao/sadaltager")
    rel = Relogio(voz, ns.get("CORRIGE"))
    total = ns.get("FIM", rel.total)
    ate = min(ate or total, total)
    W, H = int(1920 * escala) // 2 * 2, int(1080 * escala) // 2 * 2
    pasta = ns["PASTA"]

    ts = [rel(p["em"]) for p in ns["PLANOS"]] + [total]
    planos = [Plano(d, ts[i], ts[i + 1], W, H, pasta) for i, d in enumerate(ns["PLANOS"])
              if ts[i + 1] > de and ts[i] < ate]
    textos = []
    for d in ns.get("TEXTOS", []):
        ini = rel(d["em"]); fim = rel(d["ate"]) if "ate" in d else ini + d.get("dur", 2.5)
        textos.append(Texto(d, ini, fim, W))
    leg = Legenda(rel)
    # só as palavras até o fim da prévia
    leg.grupos = [g for g in leg.grupos if g[0]["t"] < total - 0.05]

    sfx = [(rel(t), *s) for t, *s in ns.get("SONS", [])]
    for p in planos:
        if p.d.get("trans") in ("chicote", "zoom"):
            sfx.append((p.ini - 0.08, "whoosh.mp3", 0.35, 1.0))
        if p.d.get("trans") == "flash":
            sfx.append((p.ini, "ep10_obturador.mp3", 0.4, 1.0))

    mudo = saida.replace(".mp4", "_mudo.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "21", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    for n in range(int(de * FPS), int(ate * FPS)):
        t = n / FPS
        idx = next((i for i, x in enumerate(planos) if x.ini <= t < x.fim), len(planos) - 1)
        pl = planos[idx]; lt = t - pl.ini
        fr = pl.quadro(lt)
        tr = pl.d.get("trans", "corte")
        if tr == "fundir" and lt < 0.35 and idx > 0:        # dissolve com o plano anterior
            ant = planos[idx - 1]
            a = ease(lt / 0.35, "cub")
            fr = cv2.addWeighted(fr, a, ant.quadro(t - ant.ini), 1 - a, 0)
        elif tr == "chicote" and lt < 0.14:
            p = 1 - ease(lt / 0.14, "out")
            fr = borrao_dir(deslocar(fr, W * 0.3 * p, 0), W * 0.05 * p, 0)
        elif tr == "flash" and lt < 0.15:
            a = 1 - lt / 0.15
            fr = cv2.addWeighted(fr, 1 - a, np.full_like(fr, 255), a, 0)
        elif tr == "zoom" and lt < 0.18:
            p = 1 - ease(lt / 0.18, "out")
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.3 * p)
            fr = borrao_dir(cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT), 0, H * .02 * p)
        if idx + 1 < len(planos) and planos[idx + 1].d.get("trans") == "chicote" and pl.fim - t < 0.1:
            p = ease(1 - (pl.fim - t) / 0.1, "cub")
            fr = borrao_dir(deslocar(fr, -W * 0.3 * p, 0), W * 0.05 * p, 0)
        if t < 0.5:
            fr = (fr * (t / 0.5)).astype(np.uint8)
        fr = acabamento(fr, t)
        for tx in textos:
            if tx.ini <= t < tx.fim:
                tx.desenhar(fr, t)
        if t > total - 1.0:
            fr = (fr * max(0.0, (total - t) / 1.0)).astype(np.uint8)
        leg.desenhar(fr, t)
        ff.stdin.write(fr.tobytes())
        if n % 150 == 0:
            print(f"  {t:5.1f}s / {ate:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    amb = [(rel(t), *s) for t, *s in ns.get("AMBIENTES", [])]
    mixar(mudo, saida, f"{voz}/narracao.wav", ns.get("TRILHA", f"{MIDIA}/trilha_dossie.wav"),
          sfx, amb, de, ate, ns.get("VOL_TRILHA", 0.30))
    os.remove(mudo)
    print("ok", saida)


if __name__ == "__main__":
    a = sys.argv[1:]
    op = {"--escala": 1.0, "--de": 0.0, "--ate": None}
    pos, i = [], 0
    while i < len(a):
        if a[i] in op:
            op[a[i]] = float(a[i + 1]); i += 2
        else:
            pos.append(a[i]); i += 1
    montar(pos[0], pos[1], op["--escala"], op["--de"], op["--ate"])
