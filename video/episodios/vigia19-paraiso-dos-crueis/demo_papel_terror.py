"""Demo do papel cortado em chave de TERROR (11/12). Usuário: "não quero perder o ar de terror do vídeo, assim fica
parecendo vídeo de curiosidade, quero usar apenas o estilo, não copiar, adaptar pra ter um estilo de terror".

Mesma cena do gancho (os quatro homens com o caixão, rua de São Luís, madrugada), agora como teatro de sombras de
papel: figuras de cartão quase preto com uma linha de luz do lampião; a sombra delas se estica no chão e treme com a
chama; papel velho, frio, manchado; neblina cor de chumbo; letreiro em retalhos de documento velho que acende como
vela; poeira e risco de película; quadros que às vezes seguram (o movimento "engasga"); no fim a chama falha e apaga.
Saída: previas/vigia19/Demo_papel_terror.mp4"""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "painel" / "ferramentas"))
import papel as P  # noqa

V = Path("/tmp/claude-0/v19"); PAP = Path("/tmp/claude-0/papel"); OUT = Path("/home/user/jogo/previas/vigia19")
W, H, DUR = 1920, 1080, 14.0
ZB = 1.08
LAMP = (0.461, 0.310)                      # posição da chama na imagem E01 (fração)
FONTE = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"


def retalho(ch, k):
    """letra impressa em retalho de documento velho: papel amarelado escuro, tinta preta, rasgo irregular"""
    r = np.random.default_rng(k + 301); f = ImageFont.truetype(FONTE, int(r.uniform(58, 66)))
    bb = f.getbbox(ch); w, h = bb[2] - bb[0] + 30, bb[3] - bb[1] + 30
    tom = r.uniform(0.70, 0.86); fundo = tuple(int(c * tom) for c in (214, 196, 158))
    tinta = (150, 22, 18) if ch.isdigit() and k % 2 else (22, 18, 14)     # um ou outro número em tinta vermelha
    im = Image.new("RGBA", (w, h), fundo + (255,)); ImageDraw.Draw(im).text((15 - bb[0], 15 - bb[1]), ch, font=f, fill=tinta + (255,))
    a = np.array(im); al = np.zeros(a.shape[:2], np.uint8)
    pts = [[r.uniform(0, 7), r.uniform(0, 7)], [w - r.uniform(0, 7), r.uniform(0, 7)], [w - r.uniform(0, 7), h - r.uniform(0, 7)], [r.uniform(0, 7), h - r.uniform(0, 7)]]
    cv2.fillPoly(al, [np.array(pts, np.int32)], 255); a[..., 3] = al
    corte, franja = P.borda_rasgada(al, k, 2)
    tx = P.textura(*al.shape, k + 40)
    cor = a[..., :3].astype(np.float32) / 255 * tx[..., None] * 0.78
    # beirada queimada/encardida
    d = cv2.distanceTransform((corte > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    cor *= np.clip(0.45 + d / 10, 0, 1)[..., None]
    return np.dstack([np.clip(cor + franja[..., None] * 0.15, 0, 1), corte]).astype(np.float32), r.uniform(-4, 4), r.uniform(-6, 6)


def preparar():
    bg = cv2.cvtColor(cv2.imread(str(V / "imgs/E01.png")), cv2.COLOR_BGR2RGB); bg = cv2.resize(bg, (int(W * ZB), int(H * ZB)), interpolation=cv2.INTER_AREA)
    fundo = P.fundo_velho(bg, seed=3)
    h, w = fundo.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lx, ly = LAMP[0] * w, LAMP[1] * h
    poca = np.exp(-(((xx - lx) / 520) ** 2 + ((yy - ly) / 640) ** 2))      # a área que o lampião ilumina
    rg = np.array(Image.open(PAP / "E02_rgba.png").convert("RGBA"))
    ys, xs = np.where(rg[..., 3] > 20); rg = rg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    homens = P.peca_sombra(rg, seed=5, luz_dir=(-0.8, -1.0))
    letras = [retalho(c, k) for k, c in enumerate("SÃO LUÍS, 1876") if c != " "]
    fum = [P.fumaça(W + 500, H, s, opac=o) for s, o in ((31, 0.38), (32, 0.45))]
    return fundo, poca.astype(np.float32), homens, letras, fum


def sombra_chao(alpha, e, cx, cy, comp, inclina):
    """a sombra que a figura deita no chão, a partir do pé, esticada para longe da luz (para baixo e à direita)"""
    h, w = alpha.shape
    # (u, v) da peça → (x, y): x = cx + (u - w/2)·e + inclina·(h - v)·e ; y = cy + comp·(h - v)·e
    M = np.float32([[e, -inclina * e, cx - e * w / 2 + inclina * e * h], [0, -comp * e, cy + comp * e * h]])
    return cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)


def tempo_engasgado(n):
    """quadros de 12 qps, mas de vez em quando o mesmo quadro fica um tempo a mais (o stop-motion 'engasga')"""
    r = np.random.default_rng(77); seq = [0]
    for i in range(1, n): seq.append(seq[-1] if r.random() < 0.13 and seq[-1] == i - 1 else i)
    return seq[:n]


def chama(t):
    v = P.lampiao(t, 4)
    if t > DUR - 3.4:                                                     # a chama falha e apaga
        s = (t - (DUR - 3.4)) / 3.4
        r = np.random.default_rng(int(t * P.FPS_ANIM) + 999)
        v *= max(0.0, 1 - s ** 1.6) * (0.35 if r.random() < 0.35 * s + 0.1 else 1.0)
    return v


def quadro(n12, fundo, poca, homens, letras, fum):
    t = n12 / P.FPS_ANIM; L = chama(t)
    luz = 0.42 + 0.95 * poca * L                                          # o resto da rua fica no breu azulado
    base = fundo * luz[..., None]
    z = 1.0 + 0.06 * (t / DUR); cw, ch = int(W / z), int(H / z)
    tremor = P.boil(n12, 9, 1.2)                                          # o quadro inteiro "dança" de leve (película)
    x0 = int((base.shape[1] - cw) * (0.5 + 0.03 * t / DUR) + tremor[0]); y0 = int((base.shape[0] - ch) * 0.5 + tremor[1])
    img = cv2.resize(base[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    # os homens: passo pesado, entram na rua até o escuro
    u = np.clip((t - 0.3) / (DUR - 2.6), 0, 1); u = u * u * (3 - 2 * u) * 0.8 + u * 0.2
    esc = 0.64 * (1 - u) + 0.12 * u
    px, py = 930 * (1 - u) + 1300 * u, 1090 * (1 - u) + 772 * u
    passo = t / 0.78
    bob = abs(np.sin(np.pi * passo)) * 10 * esc / 0.64; ang = 1.1 * np.sin(np.pi * passo)
    j = P.boil(n12, 1, 0.9)
    e = esc * H / homens.shape[0]
    som = sombra_chao(homens[..., 3], e, px + j[0], py + j[1], 0.55, 0.9 + 0.5 * u)
    som = cv2.GaussianBlur(som, (0, 0), 3 + 4 * u)
    img *= (1 - som[..., None] * min(1.0, 0.75 * L))[..., :]              # a sombra treme com a chama
    cam = P.transformar(homens, e, ang, px + j[0], py - bob + j[1], W, H)
    cam[..., :3] *= (0.55 + 0.45 * L) * (1 - np.clip((u - 0.5) / 0.5, 0, 1) * 0.7)
    img = P.sobre(img, fum[0][:, 250 + int(t * 7):250 + int(t * 7) + W])
    img = P.sobre(img, cam, sombra=(10 * esc / 0.64, 8 * esc / 0.64, 6, 0.6))
    img = P.sobre(img, fum[1][:, 500 - int(t * 11):500 - int(t * 11) + W])
    img = P.sobre(img, P.chuva(W, H, 900 + n12, n=300, cor=0.55, opac=0.16))
    # letreiro: retalhos que acendem como vela (aparecem piscando), embaixo à esquerda, discretos
    x = 120
    for k, (pc, a, dy) in enumerate(letras):
        t0 = 1.6 + k * 0.23
        if k == 3: x += 26
        if k == 8: x += 22
        if t >= t0:
            vis = 1.0 if t - t0 > 0.35 else (0.0 if int((t - t0) * P.FPS_ANIM) % 2 else 0.8)
            if vis > 0:
                jj = P.boil(n12, 50 + k, 0.4)
                lc = P.transformar(pc, 0.9, a, x + pc.shape[1] * 0.45 + jj[0], 960 + dy + jj[1], W, H)
                lc[..., :3] *= 0.5 + 0.5 * L; lc[..., 3] *= vis
                img = P.sobre(img, lc, sombra=(5, 6, 3, 0.7))
        x += int(pc.shape[1] * 0.82)
    # película: poeira, risco, grão; e o apagar
    cl, es = P.pelicula(H, W, n12, 5)
    img = img * (1 - es[..., None] * 0.8) + cl[..., None] * 0.5
    img += np.random.default_rng(n12 + 5000).standard_normal((H, W, 1)).astype(np.float32) * 0.022
    if t > DUR - 0.6: img *= max(0.0, (DUR - t) / 0.6)
    return np.clip(img, 0, 1)


if __name__ == "__main__":
    pre = preparar(); tmp = V / "_papel_terror.mp4"
    nq = int(DUR * P.FPS_ANIM); seq = tempo_engasgado(nq)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "12", "-i", "-",
                          "-vf", "fps=24", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    cache = {}
    for i, k in enumerate(seq):
        if k not in cache: cache = {k: (quadro(k, *pre) * 255).astype(np.uint8)}
        fr = cache[k]; p.stdin.write(fr.tobytes())
        if i in (30, 90, 150): cv2.imwrite(str(V / f"terror_q{i}.jpg"), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR))
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ss", "0", "-t", str(DUR), "-i", str(V / "Vigia19_som.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={DUR - 1.5}:d=1.5",
                    "-shortest", str(OUT / "Demo_papel_terror.mp4")], check=True)
    tmp.unlink(); print("ok")
