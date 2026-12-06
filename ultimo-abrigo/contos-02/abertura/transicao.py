"""Transição entre contos: última imagem do conto -> volta para a folha do livro -> a página vira -> zoom no próximo conto.
Uso: python3 transicao.py KFIM KPROX N_PROX "Título" SAIDA.mp4   (N_PROX: 0..4)"""
import sys, cv2, numpy as np, math
from motor import *
from livro import Livro, mapa_luz, P, PR, HD, K
from abertura import desenha_chama, Chao

DUR = 17.0


class Transicao(Chao):
    def __init__(s, kfim, kprox, n, titulo):
        super().__init__(("K01", "x"))
        a = cv2.imread(f"{K}/{kfim}.png"); b = cv2.imread(f"{K}/{kprox}.png")
        s.spA = s.livro.impresso(a, None, None)
        s.spB = s.livro.impresso(b, n, titulo)
        s.kA = s.livro.k_alinhada(a); s.kB = s.livro.k_alinhada(b)

    def cam_t(s, t):
        u = ease2(seg(t, 1.5, 6.5)); w = ease2(seg(t, 10.5, 15.5))
        c = (lerp(s.cf[0], 1185, u), lerp(s.cf[1], 600, u)); Z = lerp(s.Zf, 1.42, u)
        c = (lerp(c[0], s.cf[0], w), lerp(c[1], s.cf[1], w)); Z = lerp(Z, s.Zf, w)
        return c, Z

    def quadro_t(s, t):
        if t < 1.2:
            return placa(s.kA, (960, 540), lerp(1.04, 1.0, ease(t / 1.5))).astype(np.float32), 0.0
        if t >= 16.0:
            return placa(s.kB, (960, 540), 1.0 + 0.01 * (t - 16)).astype(np.float32), 0.0
        c, Z = s.cam_t(t); cam = Camera3D(c, Z)
        cb = chama_brilho(t + 50, 7)
        mist = 1 - ease(seg(t, 2.5, 5.5)) + ease(seg(t, 12.5, 15.5))
        fr = placa(s.tex, c, Z).astype(np.float32)
        lt = placa(s.lw8, c, Z).astype(np.float32) / 255
        fr *= (1 + (cb - 1) * 1.8 * lt)[:, :, None]
        p = ease2(seg(t, 6.8, 9.0))
        vir = (p, s.spA, s.spB) if 0 < p < 1 else None
        esq = s.spA if p < 1 else s.spB
        dire = s.spB if p > 0 else s.spA
        s.livro.desenha(fr, cam, 0.32 + 0.9 * lt, 0.32 + 0.9 * s.lw, esq, dire, virar=vir,
                        mistura_luz=mist, ilum=lerp(cb, 1.0, mist))
        px, py = (s.pavio[0] - c[0]) * Z + W / 2, (s.pavio[1] - c[1]) * Z + H / 2
        fr = desenha_chama(fr, s.chama_spr, px, py, 0.5 * Z, t + 50, 7)
        fx, fy = (s.chama[0] - c[0]) * Z + W / 2, (s.chama[1] - c[1]) * Z + H / 2
        fr = brilho(fr, fx, fy, 70 * Z, (70, 160, 255), 0.26 * cb * (1 - mist))
        if mist < 1:
            fr = s.poeira.desenha(fr, t, lambda x, y: ((x - c[0]) * Z + W / 2, (y - c[1]) * Z + H / 2, Z), luz=lt,
                                  cor=(110, 185, 255), forca=0.5 * (1 - mist))
        x = ease(seg(t, 1.2, 2.2))
        if x < 1: fr = fr * x + s.kA.astype(np.float32) * (1 - x)
        y = ease(seg(t, 15.0, 16.0))
        if y > 0: fr = fr * (1 - y) + s.kB.astype(np.float32) * y
        return fr, 1 - mist


if __name__ == "__main__":
    kf, kp, n, tit, saida = sys.argv[1:6]
    tr = Transicao(kf, kp, int(n), tit)
    if saida.endswith(".jpg"):
        ts = [0.5, 2.0, 4.0, 6.6, 7.6, 8.4, 9.5, 12, 14.5, 16.5]
        fs = [cv2.resize(pos(tr.quadro_t(t)[0], t), (640, 360)) for t in ts]
        while len(fs) % 3: fs.append(np.zeros_like(fs[0]))
        cv2.imwrite(saida, np.vstack([np.hstack(fs[i:i + 3]) for i in range(0, len(fs), 3)]))
    else:
        out = Saida(saida)
        for i in range(int(DUR * FPS)):
            fr, q = tr.quadro_t(i / FPS); out.put(pos(fr, i / FPS, quente=0.35 * q))
            if i % 60 == 0: print(f"{i / FPS:.0f}s", flush=True)
        out.fim()
