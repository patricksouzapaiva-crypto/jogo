"""Registros 04 — versão tratada de cada gravação (pedido de 20/12: "melhore ao máximo as gravações pra dar pra ver").
Por fonte: redução de ruído temporal (ffmpeg hqdn3d), ampliação das pequenas (lanczos), e por quadro: recuperação
dos brancos estourados (curva), clareamento das sombras (gama), contraste local CLAHE na luminância, menos ruído
de cor e nitidez (unsharp). Só realce: nada é desenhado, apagado ou inventado no quadro.
Uso: python3 melhorar.py ORIG_DIR SAIDA_DIR [--teste t] [nome ...]
  --teste t: só um quadro antes|depois de cada fonte em SAIDA_DIR/teste_<nome>.jpg"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np

# nome: (denoise hqdn3d, escala, gama sombras, compressão de brancos 0..1, clahe clip, nitidez, saturação)
P = {
    "santaluzia": ("4:3:8:6", 1.0, 0.70, 0.0, 2.6, 0.9, 0.85),
    "mexico":     ("6:5:12:10", 1.5, 0.85, 0.0, 2.4, 0.8, 0.6),
    "tennessee":  ("6:5:12:10", 1.0, 0.55, 0.0, 3.0, 0.8, 0.9),
    "quintal":    ("4:4:8:8", 1.0, 0.90, 0.0, 1.8, 0.5, 1.0),
    "mompox1":    ("2:2:4:4", 2.0, 0.90, 0.2, 1.8, 1.0, 1.0),
    "mompox2":    ("2:2:4:4", 2.0, 0.90, 0.3, 1.8, 1.0, 1.0),
    "laplata":    ("2:2:4:4", 1.0, 0.95, 0.3, 1.6, 0.7, 1.0),
    "armenia":    ("2:2:3:3", 1.5, 1.00, 0.45, 2.0, 0.6, 1.0),
}


def trata(f, gama, brancos, clip, nit, sat):
    x = f.astype(np.float32) / 255
    if brancos > 0:                                   # curva que puxa os brancos estourados pra baixo (sem mexer nas sombras)
        x = x - brancos * 0.55 * np.clip((x - 0.45) / 0.55, 0, 1) ** 2
    x = np.clip(x, 0, 1) ** gama
    lab = cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_BGR2LAB)
    L = lab[..., 0]
    lab[..., 0] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(L)
    lab[..., 1:] = cv2.GaussianBlur(lab[..., 1:], (0, 0), 1.6)          # ruído de cor
    if sat != 1.0:
        lab[..., 1:] = np.clip((lab[..., 1:].astype(np.float32) - 128) * sat + 128, 0, 255).astype(np.uint8)
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32)
    bl = cv2.GaussianBlur(out, (0, 0), 1.4)
    out = out + nit * (out - bl)
    return np.clip(out, 0, 255).astype(np.uint8)


def info(arq):
    s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout.strip().split(",")
    n, d = s[2].split("/"); return int(s[0]), int(s[1]), float(n) / float(d)


def processa(orig, saida, nome, teste=None):
    arq = orig / f"{nome}.mp4"; dn, esc, *pp = P[nome]
    w, h, fps = info(arq); W2, H2 = int(w * esc) // 2 * 2, int(h * esc) // 2 * 2
    vf = f"hqdn3d={dn},scale={W2}:{H2}:flags=lanczos"
    ini = ["-ss", str(teste)] if teste is not None else []
    dec = subprocess.Popen(["ffmpeg", "-v", "error", *ini, "-i", str(arq), "-vf", vf] + (["-frames:v", "1"] if teste is not None else [])
                           + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    if teste is not None:
        f = np.frombuffer(dec.stdout.read(W2 * H2 * 3), np.uint8).reshape(H2, W2, 3)
        cru = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(teste), "-i", str(arq), "-frames:v", "1", "-vf",
                              f"scale={W2}:{H2}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        cru = np.frombuffer(cru, np.uint8).reshape(H2, W2, 3)
        cv2.imwrite(str(saida / f"teste_{nome}.jpg"), np.hstack([cru, trata(f, *pp)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        return
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W2}x{H2}",
                            "-r", f"{fps}", "-i", "-", "-i", str(arq), "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                            "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                            str(saida / f"{nome}.mp4")], stdin=subprocess.PIPE)
    k = 0
    while True:
        b = dec.stdout.read(W2 * H2 * 3)
        if len(b) < W2 * H2 * 3: break
        enc.stdin.write(trata(np.frombuffer(b, np.uint8).reshape(H2, W2, 3), *pp).tobytes()); k += 1
    enc.stdin.close(); enc.wait(); print("ok", nome, k, "quadros", flush=True)


if __name__ == "__main__":
    orig, saida = Path(sys.argv[1]), Path(sys.argv[2]); saida.mkdir(parents=True, exist_ok=True)
    arg = sys.argv[3:]; teste = None
    if "--teste" in arg: k = arg.index("--teste"); teste = float(arg[k + 1]); del arg[k:k + 2]
    for nome in arg or list(P):
        processa(orig, saida, nome, teste)
