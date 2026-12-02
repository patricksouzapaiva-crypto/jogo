"""02/12 — tom da narração do Gemini. Cada gravação sai num tom um pouco diferente (no Sorria, o bloco das provas saiu
~2 semitons mais agudo). NÃO mexer no áudio (01/12: baixar o tom com rubberband deixou a voz "extremamente grossa").
Regrava o bloco até `--n` vezes e fica com a tomada cujo tom mediano é o mais perto do `--alvo` (semitons sobre 100 Hz,
o tom "de casa" do episódio, medido nos blocos bons). Para assim que uma tomada cair a menos de `--tol` do alvo.
Uso: python3 melhor_tomada.py bloco.txt saida.wav --alvo 0.9 [--n 3] [--tol 0.5]"""
import argparse, shutil, subprocess, sys
from pathlib import Path
import numpy as np, parselmouth

ap = argparse.ArgumentParser(); ap.add_argument("txt"); ap.add_argument("saida")
ap.add_argument("--alvo", type=float, required=True); ap.add_argument("--n", type=int, default=3); ap.add_argument("--tol", type=float, default=0.5)
a = ap.parse_args(); saida = Path(a.saida); FLUXO = Path(__file__).parent / "narrar_fluxo.py"


def tom(wav):
    p = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=350); f0 = p.selected_array["frequency"]
    return float(np.median(12 * np.log2(f0[f0 > 0] / 100)))


tomadas = []
if saida.exists():
    tomadas.append((abs(tom(saida) - a.alvo), tom(saida), saida.with_name(saida.stem + "_t0.wav"))); shutil.copy(saida, tomadas[-1][2])
    print(f"atual: {tomadas[-1][1]:+.2f} st (alvo {a.alvo:+.2f})", flush=True)
for k in range(1, a.n + 1):
    if tomadas and min(tomadas)[0] <= a.tol: break
    t = saida.with_name(saida.stem + f"_t{k}.wav")
    for tent in range(3):                          # a API falha de vez em quando: tenta de novo
        r = subprocess.run([sys.executable, str(FLUXO), a.txt, str(t)], capture_output=True, text=True)
        if not r.returncode and t.exists(): break
        print(f"tomada {k}: falhou ({(r.stdout + r.stderr).strip().splitlines()[-1:]}), tentando de novo", flush=True)
        __import__("time").sleep(30)
    else:
        print("tomada", k, "falhou 3 vezes (cota?)", flush=True); break
    tomadas.append((abs(tom(t) - a.alvo), tom(t), t)); print(f"tomada {k}: {tomadas[-1][1]:+.2f} st", flush=True)
d, v, melhor = min(tomadas); shutil.copy(melhor, saida)
print(f"fica: {melhor.name} ({v:+.2f} st, {d:.2f} do alvo)")
