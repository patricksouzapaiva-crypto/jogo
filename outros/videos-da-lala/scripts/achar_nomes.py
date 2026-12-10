"""Acha quem é quem pelas etiquetas de nome das legendas ("모카 | ...").

Lê (OCR coreano) a faixa de baixo dos quadros, a cada PASSO segundos, e
guarda os quadros em que aparece o nome de uma integrante. Depois o
recortes_integrantes.py corta a pessoa desses quadros.

uso: python3 achar_nomes.py PASSO ep1 [ep2 ...]
saída: /tmp/claude-0/outros/videos-da-lala/nomes/<ep>.json e quadros .jpg
"""
import sys, os, json, subprocess, re
import numpy as np
import easyocr

BASE = "/tmp/claude-0/outros/videos-da-lala"
NOMES = {"[윤운융윰][아야이]": "YUNAH", "민[주중즈]": "MINJU", "모[카가]": "MOKA", "원[희히]": "WONHEE", "로하": "IROHA"}
W, H = 960, 540


def quadros(ep, passo):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", f"{BASE}/originais/{ep}.mp4", "-vf",
           f"fps=1/{passo},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    i = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield i * passo + passo / 2, np.frombuffer(b, np.uint8).reshape(H, W, 3)
        i += 1


if __name__ == "__main__":
    passo = float(sys.argv[1])
    leitor = easyocr.Reader(["ko"], gpu=False, verbose=False)
    for ep in sys.argv[2:]:
        pasta = f"{BASE}/nomes/{ep}"
        os.makedirs(pasta, exist_ok=True)
        achados = []
        for t, q in quadros(ep, passo):
            faixa = q[int(H * 0.78):, :]
            txt = " ".join(r[1] for r in leitor.readtext(faixa, detail=1) if r[2] > 0.05)
            for k, nome in NOMES.items():
                # etiqueta de quem fala: nome seguido de barra
                if re.search(k + r"\s*[|│1Il\[\]!]", txt):
                    achados.append({"t": t, "nome": nome, "txt": txt})
                    from PIL import Image
                    Image.fromarray(q).save(f"{pasta}/{t:07.1f}_{nome}.jpg", quality=85)
                    print(ep, t, nome, txt, flush=True)
                    break
        json.dump(achados, open(f"{BASE}/nomes/{ep}.json", "w"), ensure_ascii=False, indent=1)
        print("FIM", ep, len(achados), flush=True)
