"""Sorria (#3) — junta a narração já gravada (narrar.py, 6 blocos em /tmp/claude-0/sorria/narracao) no formato do #2:
blocos + respiro de 1,4 s + vinheta fixa do canal, limpeza leve → audio/voz_com_vinheta_limpa.wav. Depois: alinhar.py.
(o b1 é o corte de 90,93 s: o Gemini tinha lido o gancho duas vezes; o original ficou em b1_gancho_duplo.wav)"""
import subprocess
from pathlib import Path

AQUI = Path(__file__).parent; A = AQUI / "audio"; A.mkdir(exist_ok=True)
N = Path("/tmp/claude-0/sorria/narracao"); SONS = AQUI.parents[1] / "painel" / "sons"; SR = 24000
BLOCOS = ["b1_gancho", "b2_pistas", "b3_suspeitos", "b4_provas", "b5_spoiler", "b6_julgamento"]
run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
for b in BLOCOS:
    run("-i", str(N / f"{b}.wav"), "-ar", str(SR), "-ac", "1", str(A / f"{b}.wav"))
run("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "1.4", str(A / "silencio.wav"))
run("-i", str(SONS / "vinheta_cta_voz.wav"), "-ar", str(SR), "-ac", "1", str(A / "vinheta.wav"))
(A / "lista.txt").write_text("".join(f"file '{b}.wav'\nfile 'silencio.wav'\n" for b in BLOCOS) + "file 'vinheta.wav'\n")
run("-f", "concat", "-safe", "0", "-i", str(A / "lista.txt"), "-c:a", "pcm_s16le", str(A / "voz_completa.wav"))
run("-i", str(A / "voz_completa.wav"), "-af", "afftdn=nr=12:nf=-50", "-ar", "48000", str(A / "voz_com_vinheta_limpa.wav"))
print("ok")
