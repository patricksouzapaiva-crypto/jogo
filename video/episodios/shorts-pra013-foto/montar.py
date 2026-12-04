"""PRA-013 · "O homem que nunca saiu da foto" — Short de TESTE, 16 s, 1080×1920, sem narração (04/12, roteiro do usuário).
A pista é a figura sentada: as três fotos de posse (P16 1912, P17 1958, P18 2019, do ZIP 2) com a cadeira no MESMO
ponto da tela; o grupo muda, ele não. Cortes secos, sem vinheta, sem círculo/seta, sem susto sonoro.
  00:00–03  1912 + "Três posses. 107 anos de diferença." no alto, "1912" pequeno embaixo
  00:03–06  1958 (sai a frase)          00:06–09  2019
  00:09–13,5 as três de novo, 1,5 s cada, recorte fechado na figura sentada e em quem está ao lado (anos mantidos)
  00:13,5–16 volta EXATA à abertura de 1912 (mesmo quadro e texto), até o fim, sem preto: o loop emenda.
Som: só o ruído baixo de um projetor de slides + um clique nos dois primeiros cortes.
Alinhamento: as três fotos já vêm com a cadeira no mesmo lugar (encosto ~y400, pináculos x790/x1090, pés ~y990,
medido em 04/12); o script confere por correlação de fase na região da cadeira e corrige o que sobrar.
Teste: comparar a retenção de 9–14 s com os últimos Shorts de duração parecida; se a 2ª passagem perder público,
fazer a versão só com os 3 primeiros cortes + a volta a 1912 (VERSAO=curta), mantendo a abertura igual.
Uso: python3 montar.py [curta] → /tmp/claude-0/pra-longo/PRA-013_foto[_curta].mp4"""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

IM = Path("/tmp/claude-0/pra-longo/imgs/16x9_LONGO")
W, H, FPS, SR = 1080, 1920, 30, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
BR = (238, 236, 228)
FOTOS = {"1912": "P16_A_foto_de_posse_1912_16x9.jpg", "1958": "P17_A_foto_de_posse_1958_16x9.jpg",
         "2019": "P18_A_foto_de_posse_2019_16x9.jpg"}
CADEIRA = (700, 380, 1180, 1010)          # x0, y0, x1, y1 da cadeira (encosto aos pés) na foto 1920×1080
RECORTE = (600, 290, 1320, 1050)          # o recorte fechado: a figura e quem está ao lado
CURTA = sys.argv[1:] == ["curta"]

# (início, fim, ano, recorte?, frase?)
PLANO = [(0.0, 3.0, "1912", False, True), (3.0, 6.0, "1958", False, False), (6.0, 9.0, "2019", False, False)]
if not CURTA:
    PLANO += [(9.0, 10.5, "1912", True, False), (10.5, 12.0, "1958", True, False), (12.0, 13.5, "2019", True, False)]
    FIM = 16.0
else:
    FIM = 11.5
PLANO += [(PLANO[-1][1], FIM, "1912", False, True)]


def alinhar(fotos):
    """translação de cada foto para casar a cadeira com a de 1912 (correlação de fase nas bordas da cadeira)"""
    x0, y0, x1, y1 = CADEIRA
    def bordas(im): g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1].astype(np.float32); return cv2.Canny(g.astype(np.uint8), 40, 120).astype(np.float32)
    ref = bordas(fotos["1912"]); jan = cv2.createHanningWindow(ref.shape[::-1], cv2.CV_32F); out = {}
    for ano, im in fotos.items():
        (dx, dy), r = cv2.phaseCorrelate(ref * jan, bordas(im) * jan)
        if abs(dx) > 25 or abs(dy) > 25: dx = dy = 0.0          # correlação fraca: as fotos já vêm alinhadas
        print(f"  {ano}: desvio da cadeira dx={dx:+.1f} dy={dy:+.1f} (r={r:.2f})")
        out[ano] = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (1920, 1080), borderMode=cv2.BORDER_REPLICATE)
    return out


def texto_img(linhas, tam, peso="Bold"):
    f = F(peso, tam); im = Image.new("RGBA", (W, int(tam * 1.5 * len(linhas)) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(linhas):
        d.text(((W - d.textlength(l, font=f)) / 2, 10 + i * tam * 1.45), l, font=f, fill=BR + (255,))
    return np.asarray(im).astype(np.float32) / 255


def por(tela, rgba, y):
    a = rgba[..., 3:4]; h = rgba.shape[0]; tela[y:y + h] = tela[y:y + h] * (1 - a) + rgba[..., 2::-1] * a


def tela(foto, recorte):
    """a foto centralizada no quadro vertical, sobre o fundo dela mesma, desfocado e escuro"""
    if recorte:
        x0, y0, x1, y1 = RECORTE; c = foto[y0:y1, x0:x1]; w = W; h = int(c.shape[0] * W / c.shape[1])
    else:
        c = foto; w = W; h = int(1080 * W / 1920)
    c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    fundo = cv2.resize(foto, (int(1920 * H / 1080), H)).astype(np.float32) / 255
    x = (fundo.shape[1] - W) // 2; fundo = cv2.GaussianBlur(fundo[:, x:x + W], (0, 0), 30) * 0.22
    y = (H - h) // 2; fundo[y:y + h] = c
    return fundo, y, h


def som(total, cortes):
    t = np.arange(int(total * SR)) / SR; rng = np.random.default_rng(13)
    # o projetor de slides: o ventilador (ruído grave filtrado) + o zumbido da lâmpada, baixinho e constante (o loop emenda)
    r = rng.normal(0, 1, len(t)).astype(np.float32); X = np.fft.rfft(r); f = np.fft.rfftfreq(len(r), 1 / SR)
    X *= np.exp(-((np.log(np.maximum(f, 1)) - np.log(260)) ** 2) / 1.2); vent = np.fft.irfft(X, len(r)).astype(np.float32)
    vent = vent / np.abs(vent).max() * 0.18 + (np.sin(2 * np.pi * 120 * t) * 0.012).astype(np.float32)
    x = vent.copy()
    for c in cortes:                            # o clique do carrossel trocando o slide: dois tiques mecânicos secos
        for dt, g in ((0.0, 0.55), (0.07, 0.35)):
            i = int((c + dt) * SR); n = int(0.03 * SR)
            k = rng.normal(0, 1, n).astype(np.float32) * np.exp(-np.arange(n) / (0.004 * SR)); k = np.convolve(k, np.ones(6) / 6, "same")
            x[max(0, i - 15): i - 15 + n] += k[: len(x[max(0, i - 15): i - 15 + n])] * g
    return np.clip(x, -1, 1)


def main():
    fotos = alinhar({a: cv2.imread(str(IM / f)) for a, f in FOTOS.items()})
    frase = texto_img(["Três posses.", "107 anos de diferença."], 62)
    anos = {a: texto_img([a], 44, "Regular") for a in FOTOS}
    cache = {}
    nome = "PRA-013_foto_curta" if CURTA else "PRA-013_foto"; saida = Path("/tmp/claude-0/pra-longo") / f"{nome}.mp4"
    tmp = saida.with_suffix(".v.mp4"); wav = saida.with_suffix(".wav")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for q in range(int(round(FIM * FPS))):
        tt = q / FPS; a, b, ano, rec, fr = next(x for x in PLANO if x[0] <= tt + 1e-6 < x[1])
        chave = (ano, rec, fr)
        if chave not in cache:                   # quadro fixo por plano: a volta a 1912 é IDÊNTICA à abertura
            im, y, h = tela(fotos[ano], rec)
            if fr: por(im, frase, y - 260)
            por(im, anos[ano], y + h + 30)
            cache[chave] = (np.clip(im, 0, 1) * 255).astype(np.uint8)
        p.stdin.write(cache[chave].tobytes())
    p.stdin.close(); p.wait()
    from scipy.io import wavfile
    wavfile.write(str(wav), SR, (som(FIM, [3.0, 6.0]) * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-24:TP=-3:LRA=7", "-shortest", "-movflags", "+faststart", str(saida)], check=True)
    tmp.unlink(); wav.unlink(); print("ok", saida, f"{FIM}s")


if __name__ == "__main__":
    main()
