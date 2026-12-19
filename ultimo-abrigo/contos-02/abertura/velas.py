"""Sala das 100 velas (fim do episódio). Começam apagadas 5*(ep-1); as 5 do episódio se apagam uma a uma.
Uso: python3 velas.py EP SAIDA.mp4 [DUR T_90] | --quadros EP t1,t2 arquivo.jpg"""
import sys, cv2, numpy as np, math
from motor import *
from livro import P, PR, HD

VP = (963.0, 522.0)          # ponto de fuga no mundo 1920x1080
FH = 498.0                   # f*h: altura de câmera (y_base = VPy + FH/z)
LADO = 1.58
ALT = 175.0                  # altura da vela (com mesinha) na fileira da frente


def desenha_chama_local(fr, spr, px, py, esc, t, seed, apaga=1.0):
    if esc * apaga < 0.02: return fr
    n1 = ruido1(t * 3.1, seed); n2 = ruido1(t * 7.3, seed + 3); sw = ruido1(t * 1.9, seed + 9)
    sy = esc * (1 + 0.10 * n1 + 0.05 * n2) * apaga; sx = esc * (1 - 0.05 * n1) * (0.6 + 0.4 * apaga)
    h, w = spr.shape[:2]
    bw, bh = int(w * sx * 1.4) + 6, int(h * sy * 1.1) + 6
    x0, y0 = int(px - bw / 2), int(py - h * sy - 3)
    M = np.float32([[sx, -0.12 * sw * sy, 0], [0, sy, 0]])
    M[0, 2] = (px - x0) - (80 * sx - 0.12 * sw * sy * 232); M[1, 2] = (py - y0) - 232 * sy
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + bw), min(H, y0 + bh)
    if xb <= xa or yb <= ya: return fr
    out = cv2.warpAffine(spr, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out = out[ya - y0:yb - y0, xa - x0:xb - x0]
    al = out[:, :, 3:4].astype(np.float32) / 255
    reg = fr[ya:yb, xa:xb]
    reg[:] = reg * (1 - al) + out[:, :, :3].astype(np.float32) * (1.05 + 0.05 * n2) * al
    return fr


class Sala:
    def __init__(s, ep=2, dur=27.0, t90=None):
        s.ep = ep; s.dur = dur
        # texto: (entra, cheio, começa a sair, some); no fecho entra na palavra "noventa" e fica até o fim
        s.txt = (20.0, 21.8, 25.0, 26.4) if t90 is None else (t90, t90 + 1.8, dur - 7.0, dur - 5.0)
        s.tex = ler(f"{HD}/E06.png", f"{P}/E06_salao.jpg")
        base = cv2.resize(s.tex, (W, H), interpolation=cv2.INTER_AREA)
        s.noite = s.tex  # o escurecimento é feito por quadro
        corpo = cv2.imread(f"{PR}/vela_corpo.png", cv2.IMREAD_UNCHANGED)
        a = corpo[:, :, 3]; ys, xs = np.where(a > 128)
        topo = ys.min(); s.pav = (float(xs[ys < topo + 6].mean()), float(topo))
        s.corpo = corpo; s.ch = cv2.imread(f"{PR}/chama.png", cv2.IMREAD_UNCHANGED)
        s.base_y = float(ys.max())
        # grade 10x10 em perspectiva (fileira 0 = frente)
        zs = 1 + np.arange(10) * (3.22 / 9)
        r = np.random.default_rng(4)
        s.velas = []
        for i, z in enumerate(zs):
            for j in range(10):
                X = -LADO + j * (2 * LADO / 9) + r.normal(0, 0.03)
                zz = z + r.normal(0, 0.025)
                s.velas.append(dict(z=zz, X=X, seed=int(r.integers(1e6)), linha=i, col=j))
        # ordem de apagar: da frente para o fundo, da esquerda para a direita
        s.ordem = sorted(range(100), key=lambda k: (s.velas[k]["linha"], s.velas[k]["col"]))
        s.antes = 5 * (ep - 1); s.agora = 5
        # VELAS_PARADA=1 (abertura do #3): a sala parada, nenhuma se apaga, sem texto; a câmera passa pelas apagadas
        s.parada = bool(__import__("os").environ.get("VELAS_PARADA"))
        if s.parada: s.agora = 0; s.txt = (dur + 10, dur + 11, dur + 12, dur + 13)
        s.t_apaga = {s.ordem[s.antes + n]: 5.0 + 3.2 * n for n in range(s.agora)}
        s.desenho = sorted(range(100), key=lambda k: -s.velas[k]["z"])
        s.restam = 100 - s.antes - (5 if s.parada else s.agora)

    def estado(s, k, t):
        """1 = acesa, 0 = apagada; e há quanto tempo apagou (para a fumaça)."""
        pos = s.ordem.index(k)
        if pos < s.antes: return 0.0, None
        if k in s.t_apaga:
            ta = s.t_apaga[k]
            if t < ta: return 1.0, None
            return max(0.0, 1 - (t - ta) / 0.45), t - ta
        return 1.0, None

    def cam(s, t):
        if s.parada:                                   # começa baixo, perto das apagadas da frente, e sobe às acesas
            u = ease2(seg(t, 0, min(s.dur, 40.0)))
            return (lerp(900, 963, u), lerp(700, 575, u)), lerp(1.55, 1.08, u) + 0.03 * seg(t, 40.0, max(41.0, s.dur))
        u = ease2(seg(t, 0, s.dur))
        return (lerp(963, 963, u), lerp(560, 600, u)), lerp(1.0, 1.13, u)

    def quadro(s, t):
        c, Z = s.cam(t)
        tela = lambda x, y: ((x - c[0]) * Z + W / 2, (y - c[1]) * Z + H / 2)
        fundo = placa(s.tex, c, Z).astype(np.float32)
        # luz: soma das velas acesas (em 1/4 da resolução)
        luz = np.zeros((H // 4, W // 4), np.float32)
        acesas = 0.0; info = []
        for k in s.desenho:
            v = s.velas[k]; z = v["z"]
            bx = VP[0] + FH * v["X"] / z; by = VP[1] + FH / z
            sx, sy = tela(bx, by); e = Z / z
            ac, dt = s.estado(k, t); acesas += ac
            info.append((k, sx, sy, e, ac, dt))
            if ac > 0:
                cb = chama_brilho(t, v["seed"]) * ac
                cv2.ellipse(luz, (int(sx / 4), int(sy / 4)), (max(1, int(95 * e / 4)), max(1, int(30 * e / 4))), 0, 0, 360, 0.55 * cb, -1)
                cv2.circle(luz, (int(sx / 4), int((sy - ALT * 1.05 * e) / 4)), max(1, int(55 * e / 4)), 0.5 * cb, -1)
        luz = cv2.GaussianBlur(luz, (0, 0), 9) + cv2.GaussianBlur(luz, (0, 0), 30) * 0.8
        luz = cv2.resize(luz, (W, H), interpolation=cv2.INTER_LINEAR)
        geral = acesas / 100.0
        quente = np.array([0.45, 0.78, 1.15], np.float32)
        fr = fundo * (0.26 + 0.10 * geral) * np.array([1.08, 0.95, 0.85], np.float32)
        fr = fr + fundo * (np.clip(luz, 0, 1.6)[:, :, None] * quente) * 0.9 + fundo * 0.10 * geral * quente
        # velas (de trás para frente)
        for k, sx, sy, e, ac, dt in info:
            v = s.velas[k]
            esc = ALT * e / (s.base_y - s.pav[1])
            hh, ww = s.corpo.shape[:2]
            M = np.float32([[esc, 0, sx - s.pav[0] * esc], [0, esc, sy - s.base_y * esc]])
            bw, bh = int(ww * esc) + 4, int(hh * esc) + 4
            x0, y0 = int(sx - s.pav[0] * esc) - 2, int(sy - s.base_y * esc) - 2
            M[0, 2] -= x0; M[1, 2] -= y0
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + bw), min(H, y0 + bh)
            if xb > xa and yb > ya:
                o = cv2.warpAffine(s.corpo, M, (bw, bh), flags=cv2.INTER_AREA if esc < 1 else cv2.INTER_LINEAR)
                o = o[ya - y0:yb - y0, xa - x0:xb - x0]
                al = o[:, :, 3:4].astype(np.float32) / 255
                lv = min(1.4, luz[int(min(H - 1, max(0, sy - 10))), int(min(W - 1, max(0, sx)))])
                ilu = (0.30 + 0.30 * geral + 0.70 * lv) * (0.80 + 0.20 * ac)
                tom = np.array([0.62, 0.80, 1.02], np.float32) * ac + np.array([0.95, 0.92, 0.95], np.float32) * (1 - ac) * 0.9
                reg = fr[ya:yb, xa:xb]
                reg[:] = reg * (1 - al) + o[:, :, :3].astype(np.float32) * ilu * tom * al
            px, py = sx, sy - (s.base_y - s.pav[1]) * esc
            if ac > 0:
                flare = 1 + (0.35 * math.sin(min(1, (dt or 0) / 0.45) * math.pi) if dt is not None else 0)
                fr = desenha_chama_local(fr, s.ch, px, py + 2 * e, 0.42 * e * flare, t, v["seed"], ac ** 0.7)
                fr = brilho(fr, px, py - 28 * e, 26 * e, (70, 165, 255), 0.22 * ac * chama_brilho(t, v["seed"]))
            if dt is not None and dt > 0.2:
                fr = s.fumaca(fr, px, py, e, dt - 0.2, v["seed"])
        # texto final
        a = ease(seg(t, s.txt[0], s.txt[1])) * (1 - ease(seg(t, s.txt[2], s.txt[3])))
        if a > 0:
            tx = texto_img([(f"百物語  ·  第{'〇一二三四五六七八九十'[s.ep]}夜", MIN_R, 32, (200, 214, 226, 255), 4),
                            (f"Restam {s.restam} velas.", MIN_B, 60, (214, 226, 236, 255), 54)], 900, 140)
            al = tx[:, :, 3:4].astype(np.float32) / 255 * a
            y0 = 120; x0 = (W - 900) // 2
            reg = fr[y0:y0 + 140, x0:x0 + 900]
            reg[:] = reg * (1 - al * 0.85) + tx[:, :, :3].astype(np.float32) * al
        fr *= ease(seg(t, 0, 2.5)) * (1 - ease(seg(t, s.dur - 1.6, s.dur)))
        return fr

    def fumaca(s, fr, px, py, e, dt, seed):
        r = np.random.default_rng(seed)
        vida = max(0.0, 1 - dt / 6.0)
        if vida <= 0: return fr
        alt = min(1.0, dt / 2.2) * 260 * e
        n = 40; ys = np.linspace(0, 1, n)
        ph = r.uniform(0, 6.28)
        xs = (np.sin(ys * 7 - dt * 2.2 + ph) * 10 * ys + np.sin(ys * 3.1 - dt * 1.3 + ph * 2) * 22 * ys ** 1.5 + 30 * ys ** 2 * math.sin(ph)) * e
        pts = np.c_[px + xs, py - ys * alt]
        x0, y0 = int(pts[:, 0].min() - 40 * e) - 4, int(pts[:, 1].min() - 20) - 4
        x1, y1 = int(pts[:, 0].max() + 40 * e) + 4, int(py + 6)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0: return fr
        lay = np.zeros((y1 - y0, x1 - x0), np.float32)
        for i in range(n - 1):
            a = vida * (1 - ys[i]) ** 0.8 * min(1.0, dt * 3)
            th = max(2, int((2.5 + ys[i] * 14) * e))
            cv2.line(lay, (int(pts[i, 0] - x0), int(pts[i, 1] - y0)), (int(pts[i + 1, 0] - x0), int(pts[i + 1, 1] - y0)), a, th, cv2.LINE_AA)
        lay = np.clip(cv2.GaussianBlur(lay, (0, 0), 1.5 + 2.5 * e) * 2.2, 0, 1)
        halo = cv2.GaussianBlur(lay, (0, 0), 10 * e) * 0.5
        lay = np.clip(lay + halo, 0, 1)
        reg = fr[y0:y1, x0:x1]
        reg[:] = reg * (1 - lay[:, :, None] * 0.55) + np.array([215, 210, 202], np.float32) * lay[:, :, None] * 0.55
        return fr


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--quadros":
        sl = Sala(int(a[1]), float(a[4]) if len(a) > 4 else 27.0, float(a[5]) if len(a) > 5 else None); ts = [float(x) for x in a[2].split(",")]
        fs = [cv2.resize(pos(sl.quadro(t), t, quente=0.3), (640, 360)) for t in ts]
        while len(fs) % 3: fs.append(np.zeros_like(fs[0]))
        cv2.imwrite(a[3], np.vstack([np.hstack(fs[i:i + 3]) for i in range(0, len(fs), 3)]))
    else:
        # opcional: DUR e T_90 (fecho: a sala fica durante a fala do Vigia)
        dur = float(a[2]) if len(a) > 2 else 27.0; t90 = float(a[3]) if len(a) > 3 else None
        sl = Sala(int(a[0]), dur, t90); out = Saida(a[1], crf=int(__import__("os").environ.get("CRF", 15)))
        for i in range(int(round(dur * FPS))):
            out.put(pos(sl.quadro(i / FPS), i / FPS, quente=0.3))
            if i % 60 == 0: print(f"{i / FPS:.0f}s", flush=True)
        out.fim()
