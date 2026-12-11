"""Demo do estilo papel cortado (11/12): o gancho do Vigia 19 — os quatro homens levando o caixão pela rua de São Luís,
de madrugada, até sumirem na neblina. Usa só imagens que já existem (E01 = a rua vazia; E02 = os homens, recortados).
Saída: previas/vigia19/Demo_papel_cortado.mp4 (com a narração e a trilha do episódio por baixo)."""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "painel" / "ferramentas"))
import papel as P  # noqa

V = Path("/tmp/claude-0/v19"); PAP = Path("/tmp/claude-0/papel"); OUT = Path("/home/user/jogo/previas/vigia19")
W, H, DUR = 1920, 1080, 13.0
FONTES = ["/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
          "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"]


def letra_recortada(ch, k):
    """uma letra recortada de jornal/rótulo: fonte, papel e cor diferentes em cada uma (como bilhete de colagem)"""
    r = np.random.default_rng(k + 11); f = ImageFont.truetype(FONTES[k % len(FONTES)], int(r.uniform(62, 86)))
    fundo = [(232, 224, 205), (30, 28, 26), (214, 200, 170), (150, 30, 26), (236, 232, 222)][int(r.integers(0, 5))]
    tinta = (20, 18, 16) if sum(fundo) > 380 else (236, 230, 214)
    bb = f.getbbox(ch); w, h = bb[2] - bb[0] + 26, bb[3] - bb[1] + 26
    im = Image.new("RGBA", (w, h), fundo + (255,)); ImageDraw.Draw(im).text((13 - bb[0], 13 - bb[1]), ch, font=f, fill=tinta + (255,))
    a = np.array(im); al = np.zeros(a.shape[:2], np.uint8)
    pts = np.array([[r.uniform(0, 6), r.uniform(0, 6)], [w - r.uniform(0, 6), r.uniform(0, 6)], [w - r.uniform(0, 6), h - r.uniform(0, 6)], [r.uniform(0, 6), h - r.uniform(0, 6)]], np.int32)
    cv2.fillPoly(al, [pts], 255); a[..., 3] = al
    pc = P.peca(a, borda=2, cor_borda=fundo, seed=k, niveis=40)
    return pc, r.uniform(-6, 6)


def preparar():
    bg = cv2.cvtColor(cv2.imread(str(V / "imgs/E01.png")), cv2.COLOR_BGR2RGB); bg = cv2.resize(bg, (int(W * 1.08), int(H * 1.08)), interpolation=cv2.INTER_AREA)
    fundo = P.fundo_papel(bg, seed=3)
    rg = np.array(Image.open(PAP / "E02_rgba.png").convert("RGBA"))
    ys, xs = np.where(rg[..., 3] > 20); rg = rg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    homens = P.peca(rg, borda=9, seed=5, luz=(0.80, 0.84, 0.98))
    letras = [letra_recortada(c, k) for k, c in enumerate("SÃO LUÍS, 1876") if c != " "]
    nev = [P.folha_neblina(W + 400, H, s, opac=o) for s, o in ((21, 0.20), (22, 0.26))]
    return fundo, homens, letras, nev


def quadro(n12, fundo, homens, letras, nev):
    t = n12 / P.FPS_ANIM
    # câmera: um empurrão lento, em degraus de 12 qps
    z = 1.0 + 0.05 * (t / DUR); cw, ch = int(W / z * 1.0), int(H / z * 1.0)
    x0 = int((fundo.shape[1] - cw) * (0.5 + 0.03 * t / DUR)); y0 = int((fundo.shape[0] - ch) * 0.5)
    img = cv2.resize(fundo[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    img *= 1 + 0.025 * np.random.default_rng(n12).standard_normal()        # o lampião respira
    # os homens: andam para dentro da rua (perspectiva), balançando como marionete de papel
    u = np.clip((t - 0.4) / (DUR - 0.4), 0, 1); u = u * u * (3 - 2 * u) * 0.85 + u * 0.15
    esc = 0.62 * (1 - u) + 0.11 * u
    px, py = 940 * (1 - u) + 1318 * u, 1085 * (1 - u) + 770 * u
    passo = t / 0.62
    bob = abs(np.sin(np.pi * passo)) * 14 * esc / 0.62; ang = 1.6 * np.sin(np.pi * passo)
    j = P.boil(n12, 1, 0.8)
    e = esc * H / homens.shape[0] * 1.0
    cam = P.transformar(homens, e, ang, px + j[0], py - bob + j[1], W, H)
    escuro = np.clip((u - 0.55) / 0.45, 0, 1) * 0.55                       # some no escuro do fim da rua
    cam[..., :3] *= 1 - escuro
    img = P.sobre(img, nev[0][:, 200 + int(t * 9):200 + int(t * 9) + W] * np.array([1, 1, 1, 0.9 if u > 0.5 else 0.5], np.float32))
    img = P.sobre(img, cam, sombra=(14 * esc / 0.62, 10 * esc / 0.62, 7, 0.55))
    img = P.sobre(img, nev[1][:, 400 - int(t * 14):400 - int(t * 14) + W])
    img = P.sobre(img, P.chuva(W, H, 900 + n12, n=380, opac=0.20))
    # letreiro de colagem: as letras caem uma a uma
    x = 110
    for k, (pc, a) in enumerate(letras):
        t0 = 0.8 + k * 0.17
        if t >= t0:
            s = 1.25 if t - t0 < 1 / P.FPS_ANIM else 1.0                   # entra um quadro maior (bate na mesa)
            if k == 3: x += 34                                             # o espaço entre SÃO e LUÍS
            if k == 8: x += 30
            jj = P.boil(n12, 50 + k, 0.5)
            img = P.sobre(img, P.transformar(pc, s * 0.95, a, x + pc.shape[1] * 0.45 + jj[0], 230 + jj[1] + (k % 2) * 8, W, H), sombra=(6, 7, 3, 0.5))
            x += int(pc.shape[1] * 0.86)
    if t > DUR - 1.2: img *= max(0.0, (DUR - t) / 1.2) ** 1.5
    return np.clip(img, 0, 1)


if __name__ == "__main__":
    pre = preparar(); tmp = V / "_papel_demo.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "12", "-i", "-",
                          "-vf", "fps=24", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for n in range(int(DUR * P.FPS_ANIM)):
        p.stdin.write((quadro(n, *pre) * 255).astype(np.uint8).tobytes())
        if n == 40: cv2.imwrite(str(V / "papel_q40.jpg"), cv2.cvtColor((quadro(n, *pre) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        if n == 110: cv2.imwrite(str(V / "papel_q110.jpg"), cv2.cvtColor((quadro(n, *pre) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ss", "0", "-t", str(DUR), "-i", str(V / "Vigia19_som.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=out:st={DUR - 1.2}:d=1.2",
                    "-shortest", str(OUT / "Demo_papel_cortado.mp4")], check=True)
    tmp.unlink(); print("ok")
