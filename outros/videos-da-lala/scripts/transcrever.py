"""Transcreve o coreano dos clipes do Drive com faster-whisper e grava JSON com segmentos e palavras."""
import glob, json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
# uso: transcrever.py [modelo] [pasta_videos] [pasta_saida] [padrão]
modelo = sys.argv[1] if len(sys.argv) > 1 else "large-v3-turbo"
SRC = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-0/outros/videos-da-lala/drive"
OUT = sys.argv[3] if len(sys.argv) > 3 else "/tmp/claude-0/outros/videos-da-lala/trans"
PADRAO = sys.argv[4] if len(sys.argv) > 4 else "screen-*.mp4"
os.makedirs(OUT, exist_ok=True)
m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=4)
for f in sorted(glob.glob(f"{SRC}/{PADRAO}")):
    nome = os.path.basename(f)[:-4]
    destino = f"{OUT}/{nome}.json"
    if os.path.exists(destino):
        continue
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(audio, language="ko", vad_filter=True, word_timestamps=True,
                              vad_parameters={"min_silence_duration_ms": 300})
    dados = [{"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(),
              "palavras": [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]} for s in segs]
    json.dump(dados, open(destino, "w"), ensure_ascii=False, indent=1)
    print(nome, len(dados), "segmentos", flush=True)
