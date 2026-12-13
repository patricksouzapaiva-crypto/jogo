#!/usr/bin/env python3
"""Visual de fita caseira (VHS/Hi8 dos anos 90) para as cenas de "vídeo encontrado" do Vigia 21.

Uso:
  python3 vhs.py entrada.(mp4|png|jpg) saida.mp4 [--dur 6] [--seed 3] [--marca "RECRIAÇÃO"]

- Vídeo: aplica o visual por cima.
- Imagem parada: gera `--dur` segundos com câmera na mão (tremida e deriva lenta).
Saída: 1920x1080, 30 fps, quadro 4:3 no centro com barras pretas, sem áudio (o chiado de fita entra na trilha).
"""
import argparse, subprocess, random

ap = argparse.ArgumentParser()
ap.add_argument("entrada"); ap.add_argument("saida")
ap.add_argument("--dur", type=float, default=6.0)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--marca", default="")
a = ap.parse_args()
r = random.Random(a.seed)
foto = a.entrada.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
f1, f2, f3 = (r.uniform(0.5, 1.3) for _ in range(3))

# câmera na mão: deriva lenta + tremida curta (em pixels do quadro 4:3 de 800x600)
mao = (f"crop=800:600:"
       f"'40+22*sin(t*{f1:.2f})+6*sin(t*{f2*7:.2f})+3*sin(t*{f3*13:.2f})':"
       f"'40+16*sin(t*{f2:.2f}+1)+5*sin(t*{f1*6:.2f})+3*sin(t*{f3*11:.2f})'")
cadeia = [
    "scale=880:660:force_original_aspect_ratio=increase", "crop=880:660",
    mao,
    "scale=352:264:flags=area",              # resolução de fita
    "eq=saturation=0.72:contrast=1.08:brightness=0.02:gamma=1.05",
    "colorbalance=rs=0.04:gs=0.02:bs=-0.05:rh=0.03:bh=-0.04",
    "rgbashift=rh=2:bh=-2",                   # vazamento de cor
    "scale=1440:1080:flags=bicubic", "gblur=sigma=1.6",
    "noise=alls=14:allf=t",
    # linha de tracking que passa de vez em quando
    "drawbox=x=0:y='mod(t*260,1080)':w=1440:h=10:color=white@0.18:t=fill:enable='lt(mod(t+%.1f,9),0.7)'" % r.uniform(0, 9),
    "drawbox=x=0:y=1060:w=1440:h=20:color=black@0.55:t=fill",  # borda inferior suja da fita
    "vignette=PI/5",
    "pad=1920:1080:240:0:black", "fps=30", "format=yuv420p",
]
if a.marca:
    cadeia.insert(-2, "drawtext=text='%s':x=1920-240-tw-36:y=36:fontsize=30:fontcolor=white@0.75"
                  ":fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf" % a.marca)
vf = ",".join(cadeia)
cmd = ["ffmpeg", "-v", "error", "-y"]
cmd += (["-loop", "1", "-t", str(a.dur), "-i", a.entrada] if foto else ["-i", a.entrada])
cmd += ["-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", a.saida]
subprocess.run(cmd, check=True)
print("ok", a.saida)
