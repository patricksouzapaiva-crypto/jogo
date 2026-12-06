"""Fim do último conto -> encerramento: última imagem do conto 5 volta para a folha do livro, a capa se fecha
devagar, a câmera fica na vela do livro e tudo escurece; depois entra a sala das cem velas (velas.py).
Uso: python3 encerramento.py KFIM SAIDA.mp4|.jpg"""
import sys, cv2, numpy as np, math
from motor import *
from livro import K
from abertura import desenha_chama, Chao

DUR = 17.0


class Encerramento(Chao):
    def __init__(s, kfim):
        super().__init__(("K01", "x"))
        a = cv2.imread(f"{K}/{kfim}.png")
        s.spA = s.livro.impresso(a, None, None)
        s.kA = s.livro.k_alinhada(a)

    def cam_t(s, t):
        # sai da folha cheia até ver o livro inteiro com a vela; depois aproxima devagar da vela
        u = ease2(seg(t, 1.5, 7.5))
        c = (lerp(s.cf[0], 960, u), lerp(s.cf[1], 560, u)); Z = lerp(s.Zf, 1.08, u)
        w = ease2(seg(t, 10.8, 17.0))
        c = (lerp(c[0], 560, w), lerp(c[1], 330, w)); Z = lerp(Z, 1.75, w)
        return c, Z

    def quadro_t(s, t):
        if t < 1.2:
            return placa(s.kA, (960, 540), lerp(1.04, 1.0, ease(t / 1.5))).astype(np.float32), 0.0
        c, Z = s.cam_t(t); cam = Camera3D(c, Z)
        cb = chama_brilho(t + 80, 7)
        mist = 1 - ease(seg(t, 2.5, 5.5))
        fr = placa(s.tex, c, Z).astype(np.float32)
        lt = placa(s.lw8, c, Z).astype(np.float32) / 255
        fr *= (1 + (cb - 1) * 1.8 * lt)[:, :, None]
        p = ease2(seg(t, 7.6, 10.6))                   # a capa fecha: pi (aberta) -> 0 (fechada)
        th = math.pi * (1 - p) if p > 0 else None
        esq = s.spA if p == 0 else None
        s.livro.desenha(fr, cam, 0.32 + 0.9 * lt, 0.32 + 0.9 * s.lw, esq, s.spA,
                        capa_th=th if p < 1 else 0.0, capa_verso=s.spA, mistura_luz=mist, ilum=lerp(cb, 1.0, mist))
        # tudo escurece, a chama da vela fica por último
        esc = 1 - ease(seg(t, 12.0, 16.2))
        fr *= (0.06 + 0.94 * esc)
        px, py = (s.pavio[0] - c[0]) * Z + W / 2, (s.pavio[1] - c[1]) * Z + H / 2
        fr = desenha_chama(fr, s.chama_spr, px, py, 0.5 * Z, t + 80, 7)
        fx, fy = (s.chama[0] - c[0]) * Z + W / 2, (s.chama[1] - c[1]) * Z + H / 2
        fr = brilho(fr, fx, fy, 70 * Z, (70, 160, 255), 0.26 * cb * (1 - mist))
        if mist < 1:
            fr = s.poeira.desenha(fr, t, lambda x, y: ((x - c[0]) * Z + W / 2, (y - c[1]) * Z + H / 2, Z), luz=lt,
                                  cor=(110, 185, 255), forca=0.5 * (1 - mist) * esc)
        x = ease(seg(t, 1.2, 2.2))
        if x < 1: fr = fr * x + s.kA.astype(np.float32) * (1 - x)
        fr *= 1 - ease(seg(t, 15.6, 17.0))             # a chama também some no preto (a sala abre do preto)
        return fr, 1 - mist


if __name__ == "__main__":
    kf, saida = sys.argv[1:3]
    en = Encerramento(kf)
    if saida.endswith(".jpg"):
        ts = [0.5, 2.0, 4.5, 7.5, 8.6, 9.6, 10.8, 12.5, 14.5, 16.0]
        fs = [cv2.resize(pos(en.quadro_t(t)[0], t), (640, 360)) for t in ts]
        while len(fs) % 3: fs.append(np.zeros_like(fs[0]))
        cv2.imwrite(saida, np.vstack([np.hstack(fs[i:i + 3]) for i in range(0, len(fs), 3)]))
    else:
        out = Saida(saida)
        for i in range(int(DUR * FPS)):
            fr, q = en.quadro_t(i / FPS); out.put(pos(fr, i / FPS, quente=0.35 * q))
            if i % 60 == 0: print(f"{i / FPS:.0f}s", flush=True)
        out.fim()
