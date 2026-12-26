"""Motor de "gravura viva" (cinemagraph) para os Contos: só partes da imagem se mexem, a câmera fica travada.

Como funciona (o mesmo princípio dos apps de foto viva e do artigo "Animating Pictures with Eulerian Motion
Fields", Holynski et al. 2021, simplificado para rodar no processador):
  * cada região tem um CAMPO DE FLUXO parado (para onde a textura anda: fumaça sobe, água corre, fogo lambe);
  * o quadro no instante p (0..1 do ciclo) mistura duas cópias da imagem: uma empurrada p·F para a frente e
    outra puxada (1-p)·F para trás, com pesos (1-p) e p. Em p=0 e p=1 as duas viram a imagem original, então o
    ciclo fecha sem emenda e a textura parece escorrer sem nunca "esticar" demais;
  * dois ciclos defasados meio período se misturam (pesos em seno²) para esconder o pulso da mistura;
  * por cima, ruído periódico (o "Turbulent Displace" do After Effects, mas com laço) treme fogo e chamas, e
    partículas finas fazem chuva, goteira do beiral, círculos nas poças e faíscas.
Todo ruído e toda partícula têm período que divide a duração, então o clipe inteiro é um laço perfeito.

uso: python3 vivo.py CONFIG.json SAIDA_DIR [K ...]
CONFIG: {"K00b": {"png": ".../K00b.png", "chuva": 1, "efeitos": [ {"tipo": "agua", "caixa": [x0,y0,x1,y1]}, ...]}}
caixas em % da imagem. Tipos: fogo, chama, agua, fumaca, nevoa, goteira, poca, faiscas, brilho."""
import json, math, os, subprocess, sys
import cv2
import numpy as np

W, H, FPS = 1920, 1080, 30
DUR = float(os.environ.get("VIVO_DUR", 12.0))           # laço perfeito: o montar repete sem dissolve


def ruido(n, escala, seed):
    """ruído suave e PERIÓDICO (tileável) em [-1,1], feito filtrando ruído branco no domínio da frequência"""
    r = np.random.default_rng(seed).standard_normal((n, n))
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    g = np.exp(-f * (n / escala) ** 2)
    v = np.real(np.fft.ifft2(np.fft.fft2(r) * g)).astype(np.float32)
    return v / (np.abs(v).max() + 1e-6)


def amostra(tex, x, y):
    n = tex.shape[0]
    return cv2.remap(tex, (x % n).astype(np.float32), (y % n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def suave(m, r):
    return cv2.GaussianBlur(m, (0, 0), r) if r > 0 else m


class Regiao:
    def __init__(s, img, e, seed):
        s.tipo = e["tipo"]; s.e = e; s.f = float(e.get("forca", 1.0))
        x0, y0, x1, y1 = e["caixa"]
        pad = 40
        s.X0, s.Y0 = max(0, int(x0 / 100 * W) - pad), max(0, int(y0 / 100 * H) - pad)
        s.X1, s.Y1 = min(W, int(x1 / 100 * W) + pad), min(H, int(y1 / 100 * H) + pad)
        h, w = s.Y1 - s.Y0, s.X1 - s.X0
        s.gx, s.gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        sub = img[s.Y0:s.Y1, s.X0:s.X1]
        hsv = cv2.cvtColor(sub.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        caixa = np.zeros((h, w), np.float32)
        caixa[int(y0 / 100 * H) - s.Y0:int(y1 / 100 * H) - s.Y0, int(x0 / 100 * W) - s.X0:int(x1 / 100 * W) - s.X0] = 1
        caixa = suave(caixa, pad / 2.5)
        # cada efeito só mexe no MATERIAL dele dentro da caixa (fumaça, fogo, reflexo), nunca no resto do desenho
        Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        mats = {"quente": ((Hh < 30) | (Hh > 172)) & (S > 110) & (V > 185),
                "chama": ((Hh < 32) | (Hh > 170)) & (S > 60) & (V > 160),
                "fumaca": (V > 165) & (S < 60),
                "reflexo": (V > 150) & (S > 40),
                "luz": (V > 170) & (S < 140),
                "agua": ((Hh > 90) & (Hh < 130) & (S > 35)) | ((V > 195) & (S < 45))}
        padrao = {"fogo": "quente", "faiscas": "quente", "chama": "chama", "fumaca": "fumaca", "brilho": "luz"}
        mat = e.get("mascara", padrao.get(s.tipo, "caixa"))
        if mat == "caixa": m = caixa
        else:
            m = mats[mat].astype(np.float32)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))          # tira pontinhos soltos
            m = suave(cv2.dilate(m, np.ones((7, 7))), 5) * caixa
        s.jan = caixa[..., None]
        s.m = np.clip(m, 0, 1)[..., None]
        s.n1, s.n2, s.n3 = ruido(256, 22, seed), ruido(256, 22, seed + 1), ruido(256, 9, seed + 2)
        # campo de fluxo parado (pixels por ciclo), com variação suave para não andar em bloco
        var = 0.65 + 0.35 * amostra(s.n1, s.gx * 0.35, s.gy * 0.35)
        if s.tipo == "fogo":
            s.F, s.ciclo = None, 2.0
            # peso das pontas: pouca chama acima = ponta (mexe muito); base e miolo mexem pouco
            mm = s.m[..., 0]
            acima = cv2.filter2D(mm, -1, np.vstack([np.ones((90, 1)), np.zeros((89, 1))]) / 90.0, borderType=cv2.BORDER_CONSTANT)
            s.pont = (0.35 + 0.65 * np.clip(1 - acima, 0, 1)) * mm
            # coluna de ar quente logo acima das chamas
            cal = cv2.filter2D(mm, -1, np.vstack([np.zeros((150, 1)), np.ones((151, 1))]) / 151.0, borderType=cv2.BORDER_CONSTANT)
            s.calor = suave(np.clip(cal * 2.5, 0, 1) * (1 - mm), 12)
        elif s.tipo == "fumaca": s.F, s.ciclo = (6 * s.f * var, -42 * s.f * var), 4.0
        elif s.tipo == "agua":
            d = e.get("dir", [1, 0])
            s.F, s.ciclo = (d[0] * 22 * s.f * var, d[1] * 22 * s.f * var), 3.0
        else: s.F, s.ciclo = None, 2.0
        s.ciclo = DUR / max(1, round(DUR / s.ciclo))   # período que divide a duração
        r = np.random.default_rng(seed + 9)
        if s.tipo in ("goteira", "poca", "faiscas", "poeira"):
            q = int(e.get("n", {"goteira": 26, "poca": 14, "faiscas": 18, "poeira": 60}[s.tipo]))
            s.px, s.ph = r.uniform(0, 1, q), r.uniform(0, 1, q)
            s.per = r.choice([DUR / 4, DUR / 3, DUR / 6], q)

    def eul(s, sub, p):
        """fluxo euleriano com laço: duas cópias empurradas pelo campo, misturadas"""
        Fx, Fy = s.F
        a = cv2.remap(sub, s.gx - Fx * p, s.gy - Fy * p, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        b = cv2.remap(sub, s.gx + Fx * (1 - p), s.gy + Fy * (1 - p), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return a * (1 - p) + b * p

    def aplica(s, fr, base, t):
        sub0 = base[s.Y0:s.Y1, s.X0:s.X1]; out = fr[s.Y0:s.Y1, s.X0:s.X1]
        T = DUR; k = 2 * math.pi * t / T
        if s.F is not None:
            p1 = (t / s.ciclo) % 1; p2 = (p1 + 0.5) % 1
            w1 = math.sin(math.pi * p1) ** 2
            v = s.eul(sub0, p1) * w1 + s.eul(sub0, p2) * (1 - w1)
            if s.tipo == "agua":     # brilho dos reflexos cintilando
                lum = 1 + 0.07 * s.f * amostra(s.n3, s.gx * 0.8 + 256 * t / T * 3, s.gy * 2)[..., None]
                v = v * lum
            out[:] = out * (1 - s.m) + v * s.m
        elif s.tipo == "fogo":
            # (Synfig, shaders de fogo): ruído que SOBE usado como deslocamento, preso à forma da chama;
            # ruído periódico com deslocamento inteiro por clipe -> laço perfeito, sem fantasma de mistura
            A = 9.0 * s.f; u = 256 * t / T
            dx = A * s.pont * amostra(s.n1, s.gx * 0.35, s.gy * 0.35 + u * 1)
            dy = A * 0.8 * s.pont * amostra(s.n2, s.gx * 0.30, s.gy * 0.30 + u * 2)
            hx = 2.2 * s.f * s.calor * amostra(s.n3, s.gx * 0.9, s.gy * 0.9 + u * 3)      # ar quente tremendo
            v = cv2.remap(sub0, s.gx + dx + hx, s.gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            quente = amostra(s.n3, s.gx * 0.45, s.gy * 0.45 + u * 3)                      # pontos quentes subindo
            geral = 0.05 * math.sin(k * 7) + 0.03 * math.sin(k * 13 + 1)
            lum = 1 + s.f * (0.16 * quente * s.pont + geral)
            v = v * lum[..., None]
            al = np.clip(s.m[..., 0] + s.calor, 0, 1)[..., None]
            out[:] = out * (1 - al) + v * al
            luz = suave(s.m[..., 0], 45)[..., None] * s.jan * (geral + 0.04 * quente.mean())  # a luz do fogo no entorno
            out[:] += luz * np.array([30, 110, 230], np.float32) * 2.2 * s.f
        elif s.tipo == "nevoa":      # névoa transparente que passa POR CIMA (não entorta o desenho)
            h, w = out.shape[:2]
            a = amostra(s.n1, s.gx * 0.25 + 256 * t / T, s.gy * 0.6) * 0.6 + amostra(s.n2, s.gx * 0.5 - 256 * t / T * 2, s.gy) * 0.4
            a = (np.clip(a * 0.5 + 0.5, 0, 1) ** 1.5)[..., None] * 0.22 * s.f * s.m
            out[:] = out * (1 - a) + np.array([205, 200, 195], np.float32) * a
        elif s.tipo in ("chama", "brilho"):
            j = s.e.get("ritmo", 1.0)
            fl = 1 + (0.09 if s.tipo == "chama" else 0.05) * s.f * (0.6 * math.sin(k * 11 * j) + 0.4 * math.sin(k * 17 * j + 1.3))
            dx = (2.0 * amostra(s.n2, s.gx * 0.6, s.gy * 0.6 + 256 * t / T * 8)) if s.e.get("tremor") else 0   # só chama de vela de verdade
            v = cv2.remap(sub0, s.gx + dx, s.gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) if s.e.get("tremor") else sub0
            out[:] = out * (1 - s.m) + (v * fl) * s.m
            if s.tipo == "chama":    # halo quente que respira
                halo = suave(s.m[..., 0], 30)[..., None] * s.jan
                out[:] += halo * np.array([20, 70, 140], np.float32) * (fl - 1) * 4
        elif s.tipo == "goteira":    # fios que escorrem do beiral (linha de cima da caixa) até o chão
            h, w = out.shape[:2]
            y0, y1 = 40, h - 40
            cam = np.zeros((h, w), np.float32)
            for x, ph, per in zip(s.px, s.ph, s.per):
                u = ((t / per) + ph) % 1
                yy = y0 + (y1 - y0) * u ** 1.6
                xx = 40 + x * (w - 80)
                cv2.line(cam, (int(xx), int(yy - 26)), (int(xx), int(yy)), 1.0, 2, cv2.LINE_AA)
                cv2.line(cam, (int(xx), y0), (int(xx), int(y0 + 10)), 0.5, 2, cv2.LINE_AA)   # gota presa no beiral
            cam = suave(cam, 0.8)[..., None] * 0.55 * s.f
            out[:] = out * (1 - cam) + np.array([225, 225, 215], np.float32) * cam
        elif s.tipo == "poca":       # círculos de chuva nas poças: abrem e somem
            h, w = out.shape[:2]
            cam = np.zeros((h, w), np.float32)
            for x, ph, per in zip(s.px, s.ph, s.per * 0.5):
                u = ((t / per) + ph) % 1
                cx, cy = int(40 + x * (w - 80)), int(40 + ((ph * 7.3) % 1) * (h - 80))
                cv2.ellipse(cam, (cx, cy), (int(4 + 26 * u), int(2 + 8 * u)), 0, 0, 360, (1 - u) ** 1.5, 1, cv2.LINE_AA)
            cam = suave(cam, 0.7)[..., None] * 0.45 * s.f * s.m
            out[:] = out * (1 - cam) + np.array([215, 215, 205], np.float32) * cam
        elif s.tipo == "poeira":     # poeira boiando devagar na luz (laço: cada grão dá voltas inteiras)
            h, w = out.shape[:2]
            cam = np.zeros((h, w), np.float32)
            for j, (x, ph) in enumerate(zip(s.px, s.ph)):
                ang = 2 * math.pi * (t / T + ph); n = 1 + j % 2
                xx = 40 + x * (w - 80) + 30 * math.sin(ang * n)
                yy = 40 + ((ph * 5.7) % 1) * (h - 80) + 22 * math.sin(ang * n * 0.5 + x * 6) * 1.0
                br = 0.5 + 0.5 * math.sin(ang * 2 + j)
                cv2.circle(cam, (int(xx), int(yy)), 1 + j % 2, br, -1, cv2.LINE_AA)
            cam = suave(cam, 0.9)[..., None] * 0.5 * s.f * s.jan
            out[:] += cam * np.array([150, 200, 235], np.float32)
        elif s.tipo == "faiscas":    # faíscas subindo do fogo
            h, w = out.shape[:2]
            cam = np.zeros((h, w), np.float32)
            for x, ph, per in zip(s.px, s.ph, s.per):
                u = ((t / per) + ph) % 1
                xx = 40 + x * (w - 80) + 18 * math.sin(2 * math.pi * (u * 2 + ph))
                yy = (h - 40) - u * (h - 80)
                cv2.circle(cam, (int(xx), int(yy)), 2, math.sin(math.pi * u), -1, cv2.LINE_AA)
            cam = suave(cam, 1.0)[..., None] * s.f
            out[:] += cam * np.array([60, 170, 255], np.float32)


class Vivo:
    def __init__(s, cfg, seed=5):
        im = cv2.imread(cfg["png"])
        h, w = im.shape[:2]; sc = max(W / w, H / h)
        im = cv2.resize(im, (int(round(w * sc)), int(round(h * sc))), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LANCZOS4)
        y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
        s.base = im[y0:y0 + H, x0:x0 + W].astype(np.float32)
        s.orig = s.base.copy()
        # PROTEÇÃO: pessoas, personagens e objetos-chave ficam idênticos à gravura (nem chuva, nem água, nem fogo)
        P = np.zeros((H, W), np.float32)
        for x0p, y0p, x1p, y1p in cfg.get("protege", []):
            P[int(y0p / 100 * H):int(y1p / 100 * H), int(x0p / 100 * W):int(x1p / 100 * W)] = 1
        s.P = suave(P, 10)[..., None] if P.any() else None
        s.chuva = float(cfg.get("chuva", 0))
        s.gota = None
        if s.chuva:
            import chuva_pintada
            limpa, camada, dens, theta = chuva_pintada.separa(s.base, cfg.get("angulo_chuva"))
            if theta is not None:
                # a PRÓPRIA chuva da gravura cai: a camada dos traços pintados anda no ângulo deles; duas cópias
                # defasadas meio ciclo se alternam (pesos sen²/cos², soma 1), então a densidade e o brilho ficam
                # iguais aos da pintura e o laço fecha (ciclos inteiros por clipe)
                s.base = limpa; s.th = math.radians(theta)
                s.camada = camada * float(cfg.get("brilho_chuva", 1.0)) * s.chuva
                s.dens = np.clip(1.4 * dens - 0.1, 0, 1)[..., None].astype(np.float32)   # só onde a chuva estava pintada
                s.ciclo_c = DUR / round(DUR / 0.4); s.passo = 300.0
                s.gota = True
                s.cgx, s.cgy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        s.reg = [Regiao(s.base, e, seed + 10 * i) for i, e in enumerate(cfg.get("efeitos", []))]

    def quadro(s, t):
        fr = s.base.copy()
        for g in s.reg: g.aplica(fr, s.base, t)
        if s.gota is not None:
            fx, fy = -math.sin(s.th), math.cos(s.th)            # cai para baixo e para a esquerda ("/")
            p1 = (t / s.ciclo_c) % 1; acc = 0
            for p, w in ((p1, math.cos(math.pi * (p1 - 0.5)) ** 2), ((p1 + 0.5) % 1, math.sin(math.pi * (p1 - 0.5)) ** 2)):
                d = s.passo * (p - 0.5)
                acc = acc + w * cv2.remap(s.camada, s.cgx - fx * d, s.cgy - fy * d, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            fr = fr + acc * s.dens
        if s.P is not None: fr = fr * (1 - s.P) + s.orig * s.P
        return fr


def render(cfg, saida):
    v = Vivo(cfg)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", str(saida)],
                          stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write(v.quadro(i / FPS).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print("ok", saida, flush=True)


if __name__ == "__main__":
    C = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for k in (sys.argv[3:] or C):
        render(C[k], os.path.join(out, f"{k.lower()}.mp4"))
        open(os.path.join(out, f"{k.lower()}.vivo"), "w").write("motor vivo.py: laço perfeito, sem dissolve\n")
