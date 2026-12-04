"""Fim de curiosidade dos Shorts do analog horror (Arquivos da Custódia / PRA), 04/12.
Pedido: "no fim coloque algo como 'a verdade será revelada em breve!', coisas assim pra despertar curiosidade".
Duas formas:
  cartela   anexa ~4 s de cartela preta digitada (mesma fonte JetBrains Mono e mesmo vermelho dos PRA) depois do
            fim do Short, com chiado de fita e o tique da máquina por baixo (nunca silêncio);
  sobre     para o Short em loop (O homem que nunca saiu da foto): a frase entra digitada POR CIMA da volta a 1912,
            no fim; não tem tela preta, e o loop continua emendando na mesma foto.
Uso: python3 fim_custodia.py cartela entrada.mp4 saida.mp4 "LINHA 1" "LINHA 2"
     python3 fim_custodia.py sobre   entrada.mp4 saida.mp4 "LINHA 1" "LINHA 2" --de 14.2"""
import argparse, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
BR, VERM = (238, 236, 228), (226, 32, 32)
W, H, FPS, SR = 1080, 1920, 30, 48000


def caber(d, s, peso, tam, larg):
    while d.textlength(s, font=ImageFont.truetype(MONO + peso + ".ttf", tam)) > larg: tam -= 2
    return ImageFont.truetype(MONO + peso + ".ttf", tam)


def quadro(l1, l2, p, fundo=True, y0=820):
    """p = 0→1: a linha 1 digita, depois a linha 2 (vermelha); cursor piscando no fim"""
    im = Image.new("RGBA", (W, H), (6, 6, 6, 255) if fundo else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = caber(d, l1, "ExtraBold", 74, W - 120); f2 = caber(d, l2, "Bold", 54, W - 120)
    n = len(l1) + len(l2); k = int(n * min(1, p / 0.4)); a, b = l1[:k], l2[:max(0, k - len(l1))]   # digita em 40% do tempo e fica parada pra ler
    cur = "_" if int(p * 8) % 2 else ""
    if not fundo:                                                       # faixa escura atrás do texto, sobre a foto
        d.rectangle([0, y0 - 40, W, y0 + 210], fill=(0, 0, 0, 175))
    s1 = a + (cur if k < len(l1) else ""); d.text(((W - d.textlength(l1, font=f1)) / 2, y0), s1, font=f1, fill=BR,
                                                 stroke_width=2, stroke_fill=(0, 0, 0))
    if k >= len(l1):
        d.text(((W - d.textlength(l2, font=f2)) / 2, y0 + 110), b + cur, font=f2, fill=VERM, stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def som(d, n_letras, dur_digitar):
    t = np.arange(int(d * SR)) / SR; rng = np.random.default_rng(5)
    x = rng.normal(0, 1, len(t)).astype(np.float32); X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.exp(-((np.log(np.maximum(f, 1)) - np.log(3000)) ** 2) / 2.0); x = np.fft.irfft(X, len(x)).astype(np.float32)
    x = x / np.abs(x).max() * 0.05 + (np.sin(2 * np.pi * 60 * t) * 0.008).astype(np.float32)   # chiado de fita + zumbido
    for i in range(n_letras):                                                                  # o tique de cada letra
        j = int(i / n_letras * dur_digitar * SR); m = int(0.012 * SR)
        x[j:j + m] += (rng.normal(0, 1, m) * np.exp(-np.arange(m) / (0.002 * SR)) * 0.18).astype(np.float32)[: len(x[j:j + m])]
    return np.clip(x, -1, 1)


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("modo", choices=["cartela", "sobre"]); ap.add_argument("ent"); ap.add_argument("sai")
    ap.add_argument("l1"); ap.add_argument("l2"); ap.add_argument("--dur", type=float, default=4.0); ap.add_argument("--de", type=float, default=None)
    a = ap.parse_args(); tmp = Path(tempfile.mkdtemp(dir="/tmp/claude-0")); n = len(a.l1) + len(a.l2)
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    if a.modo == "cartela":
        d = a.dur; q = int(d * FPS)
        for i in range(q): quadro(a.l1, a.l2, i / q).convert("RGB").save(tmp / f"q{i:04d}.png")
        from scipy.io import wavfile; wavfile.write(str(tmp / "s.wav"), SR, (som(d, n, d * 0.4) * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", tmp / "q%04d.png", "-i", tmp / "s.wav", *enc,
                        "-c:a", "aac", "-ar", "48000", "-shortest", tmp / "c.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.ent, "-i", tmp / "c.mp4", "-filter_complex",
                        "[0:v]fps=30,format=yuv420p,setsar=1[v0];[0:a]aresample=48000[a0];[1:v]setsar=1[v1];[1:a]volume=1.0[a1];"
                        "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", *enc,
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.sai], check=True)
    else:
        total = dur(a.ent); de = a.de; d = total - de; q = int(round(d * FPS))
        for i in range(q): quadro(a.l1, a.l2, i / q * 0.8, fundo=False, y0=1560).save(tmp / f"q{i:04d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.ent, "-framerate", str(FPS), "-itsoffset", str(de), "-i", tmp / "q%04d.png",
                        "-filter_complex", f"[0:v][1:v]overlay=0:0:enable='gte(t,{de})':eof_action=pass[v]", "-map", "[v]", "-map", "0:a",
                        *enc, "-c:a", "copy", "-movflags", "+faststart", a.sai], check=True)
    print("ok", a.sai, f"{dur(a.sai):.1f}s")


if __name__ == "__main__":
    main()
