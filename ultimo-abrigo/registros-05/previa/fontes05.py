"""Registros 05 — fontes limpas, cortadas das reportagens: só os trechos de câmera, sem tarja, logo nem legenda de
emissora. Nada é desenhado no lugar da imagem; as legendas em inglês da NBC viram a tradução em português na mesma
faixa (fundo escuro), e a seta vermelha da FOX sai por inpaint (o vídeo é infravermelho, cinza: só a seta é vermelha).
Uso: python3 -I fontes05.py DL SAIDA [nome ...]   (DL = pasta dos downloads, não confiáveis: só lidos pelo ffmpeg)"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

FT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"


def ffm(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def corta(dl, saida, nome, src, trechos, vf, audio=True, tam=None):
    """trechos (a, b) do src, cada um com o filtro vf, emendados; áudio original (ou mudo)"""
    partes = []
    for k, (a, b) in enumerate(trechos):
        p = saida / f"_{nome}_{k}.mp4"; f = vf(k) if callable(vf) else vf
        ffm("-ss", str(a), "-t", str(b - a), "-i", str(dl / src), "-vf", f + ",fps=30,setsar=1", "-af", "aresample=48000",
            "-ac", "2", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-c:a", "pcm_s16le", str(p.with_suffix(".mkv")))
        partes.append(p.with_suffix(".mkv"))
    lst = saida / f"_{nome}.txt"; lst.write_text("".join(f"file '{p}'\n" for p in partes))
    ffm("-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        *([] if audio else ["-af", "volume=0"]), str(saida / f"{nome}.mp4"))
    for p in partes: p.unlink()
    lst.unlink()


def legenda_pt(arq, legs):
    """troca as faixas de legenda em inglês pela tradução: legs = [(t0, t1, (x0, y0, x1, y1) em fração, linhas)]"""
    cap = cv2.VideoCapture(str(arq)); fps = cap.get(5); w, h = int(cap.get(3)), int(cap.get(4))
    tmp = arq.with_name("_leg.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r",
                            f"{fps}", "-i", "-", "-i", str(arq), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf",
                            "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", str(tmp)], stdin=subprocess.PIPE)
    ft = ImageFont.truetype(FT, int(h * 0.056)); n = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        t = n / fps; n += 1
        for t0, t1, (x0, y0, x1, y1), linhas in legs:
            if not (t0 <= t < t1): continue
            X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
            reg = cv2.GaussianBlur(f[Y0:Y1, X0:X1], (0, 0), 18) * 0.35
            f[Y0:Y1, X0:X1] = reg.astype(np.uint8)
            im = Image.fromarray(f[..., ::-1]); d = ImageDraw.Draw(im); lh = int(h * 0.062)
            yc = (Y0 + Y1) / 2 - lh * (len(linhas) - 1) / 2
            for k, s in enumerate(linhas):
                d.text(((X0 + X1) / 2, yc + k * lh), s, font=ft, fill=(245, 245, 245), anchor="mm")
            f = np.asarray(im)[..., ::-1].copy()
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait(); tmp.replace(arq)


def sem_seta(arq):
    """a seta e o texto vermelhos da FOX: máscara de saturação alta (o resto do quadro é cinza) → inpaint"""
    cap = cv2.VideoCapture(str(arq)); fps = cap.get(5); w, h = int(cap.get(3)), int(cap.get(4))
    tmp = arq.with_name("_seta.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r",
                            f"{fps}", "-i", "-", "-i", str(arq), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf",
                            "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", str(tmp)], stdin=subprocess.PIPE)
    while True:
        ok, f = cap.read()
        if not ok: break
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 1] > 90) & ((hsv[..., 0] < 12) | (hsv[..., 0] > 165))).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((9, 9)))
        if m.any():
            pq = cv2.resize(f, (w // 2, h // 2)); mq = cv2.resize(m, (w // 2, h // 2))
            r = cv2.resize(cv2.inpaint(pq, mq, 5, cv2.INPAINT_TELEA), (w, h))
            f = np.where(m[..., None] > 0, r, f)
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait(); tmp.replace(arq)


def faixa_169(dl, src, t):
    """linhas não pretas de um quadro vertical que traz o vídeo 16:9 original no meio"""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(dl / src), "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "gray", "-"], capture_output=True).stdout
    g = np.frombuffer(b, np.uint8).reshape(1920, 1080); lin = g[:, 100:980].mean(1) > 18
    ys = np.where(lin[400:1300])[0] + 400; return ys.min(), ys.max()


def main(dl, saida, nomes):
    saida.mkdir(parents=True, exist_ok=True)
    if "ring" in nomes:   # 4 trechos com a voz da câmera limpa (sem o repórter por cima); tarja da NBC cortada
        tr = [(0.0, 4.5), (9.8, 15.8), (40.0, 45.3), (118.1, 122.3)]
        corta(dl, saida, "ring", "ring.mp4", tr, "crop=1920:852:0:0,scale=1920:852")
        u1, u2 = (0.26, 0.745, 0.74, 0.895), (0.11, 0.705, 0.89, 0.925)   # frações do quadro já sem a tarja (852 px)
        o = [0, 4.5, 10.5, 15.8]
        legenda_pt(saida / "ring.mp4", [
            (0.3, 2.8, u1, ["Quem é?"]), (2.8, 4.5, u1, ["Eu sou o seu melhor amigo."]),
            (o[1] + 0.0, o[1] + 2.5, u1, ["Mamãe!"]),
            (o[1] + 2.5, o[2], u2, ["Eu sou o Papai Noel. Você não quer", "ser minha melhor amiga?"]),
            (o[2] + 0.2, o[3], u2, ["Pode bagunçar o seu quarto. Pode quebrar", "a TV. Pode fazer o que você quiser."]),
            (o[3] + 0.1, o[3] + 2.2, (0.26, 0.355, 0.74, 0.515), ["Eu não sei quem você é."]),
            (o[3] + 2.2, o[3] + 4.2, (0.26, 0.355, 0.74, 0.515), ["Eu sou o Papai Noel."])])
    if "kansas" in nomes:  # sala → escada → quarto; tarja e ticker da KTNV cortados; áudio da reportagem fora
        corta(dl, saida, "kansas", "kansas.mp4", [(27.0, 42.2), (9.4, 17.8), (2.7, 9.2)], "crop=1280:530:0:0", audio=False)
    if "sanb" in nomes:   # câmera Wyze; logo FOX (alto à direita) cortado com folga; seta vermelha fora; vinheta final fora
        corta(dl, saida, "sanb", "sanb.mp4", [(0.0, 23.8)], "crop=1920:960:0:120", audio=False)
        sem_seta(saida / "sanb.mp4")
    if "elisa" in nomes:  # câmera do elevador inteira (o vídeo não tem som)
        corta(dl, saida, "elisa", "elisa.mp4", [(0.0, 176.5)], "scale=960:720", audio=False)
    if "mittank" in nomes:  # só os trechos de câmera real do vídeo alemão (vertical): sem as legendas e os títulos
        vert = "crop=1080:1016:0:310"
        vert_baixo = "crop=1080:1016:0:700"   # o pátio: o título em alemão fica mais alto, fora do recorte
        # a tomada larga: o 16:9 original no meio do quadro vertical (y 616–1244); "joyn" e a marca do programa borradas
        larga = "delogo=x=964:y=636:w=100:h=56,delogo=x=72:y=1118:w=150:h=78,crop=1080:628:0:616,pad=1080:1016:0:194"
        tr = [(48.0, 52.8), (52.8, 54.4), (3.2, 6.0), (0.4, 3.0), (81.0, 82.6), (60.3, 63.0), (6.2, 9.0)]
        corta(dl, saida, "mittank", "mittank_de.mp4", tr, lambda k: larga if k == 5 else (vert_baixo if k == 3 else vert), audio=False)
    if "shaffer" in nomes:  # a câmera da escada; o quadradinho de fotos do canto (de quem postou) recortado
        # 75 min: direto, sem som e com compressão moderada (o arquivo inteiro é usado na passada acelerada)
        ffm("-i", str(dl / "shaffer.mp4"), "-vf", "crop=430:360:40:0,fps=30,setsar=1", "-an", "-c:v", "libx264",
            "-crf", "20", "-preset", "fast", str(saida / "shaffer.mp4"))
    if "anneliese" in nomes:  # só o áudio das fitas (a imagem do vídeo não entra)
        # só os 11 min das sessões mais fortes (69:20–81:00 do vídeo): o tempo 0 deste arquivo = 4100 s do original
        ffm("-ss", "4100", "-t", "700", "-i", str(dl / "anneliese.mp4"), "-vn", "-ac", "1", "-ar", "48000", str(saida / "anneliese.wav"))
    for n in nomes: print("ok", n, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] or ["ring", "kansas", "sanb", "elisa", "mittank", "shaffer",
                                                               "anneliese"])
