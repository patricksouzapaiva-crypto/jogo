"""Varre o áudio dos episódios com um classificador de sons (AST AudioSet) e grava, a cada 5 s (janelas de 10 s), a pontuação de
risada, grito, efeitos sonoros de desenho e música — os sinais de "momento engraçado" num programa de variedades."""
import glob, json, os, subprocess, sys
import numpy as np, torch
from transformers import ASTFeatureExtractor, ASTForAudioClassification

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/outros/videos-da-lala/originais"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-0/outros/videos-da-lala/sons"
os.makedirs(OUT, exist_ok=True)
NOME = "MIT/ast-finetuned-audioset-10-10-0.4593"
fe = ASTFeatureExtractor.from_pretrained(NOME); m = ASTForAudioClassification.from_pretrained(NOME).eval()
torch.set_num_threads(4)
rot = m.config.id2label
ALVO = {"risada": ["Laughter", "Giggle", "Chuckle, chortle", "Belly laugh", "Baby laughter", "Snicker"],
        "grito": ["Screaming", "Shout", "Yell", "Children shouting", "Whoop"],
        "efeito": ["Boing", "Cartoon", "Sound effect", "Zing", "Whoosh, swoosh, swish", "Squeak", "Pop", "Ding"],
        "musica": ["Music"], "fala": ["Speech"]}
idx = {k: [i for i, l in rot.items() if l in v] for k, v in ALVO.items()}
JAN, PASSO, SR = 10.0, 5.0, 16000   # o AST sempre olha 10 s (janelas menores custam o mesmo)
for f in sorted(glob.glob(f"{SRC}/*.mp4")):
    nome = os.path.basename(f)[:-4]; dst = f"{OUT}/{nome}.json"
    if os.path.exists(dst):
        continue
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    res = []
    inis = np.arange(0, max(1, len(a) / SR - JAN), PASSO)
    for k in range(0, len(inis), 16):
        lote = [a[int(t * SR): int((t + JAN) * SR)] for t in inis[k:k + 16]]
        x = fe(lote, sampling_rate=SR, return_tensors="pt")
        with torch.no_grad():
            p = torch.sigmoid(m(**x).logits).numpy()
        for t, pp in zip(inis[k:k + 16], p):
            res.append({"t": float(t), **{kk: round(float(pp[v].max()), 3) for kk, v in idx.items()},
                        "rms": round(float(np.sqrt(np.mean(a[int(t * SR): int((t + JAN) * SR)] ** 2))), 4)})
        if k % 160 == 0:
            print(nome, f"{inis[min(k, len(inis) - 1)] / 60:.0f}/{len(a) / SR / 60:.0f} min", flush=True)
    json.dump(res, open(dst, "w"))
    print(nome, len(res), flush=True)
