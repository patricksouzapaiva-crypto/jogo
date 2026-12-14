#!/usr/bin/env python3
"""Monta o vídeo relaxante de 1 hora: ciclo da cena em loop + playlist de músicas.

Uso: python3 montar_1h.py CICLO.mp4 PASTA_SAIDA NOME faixa1 faixa2 ... [--min 60]

- Músicas: emendadas com fusão de 4 s (curva suave), já masterizadas a -14 LUFS.
  Se a soma não chegar no tempo-alvo, repete a lista em outra ordem.
- Vídeo: o ciclo é recodificado uma vez (2 passes, 2 Mbps) e repetido sem
  recodificar (cópia) — a qualidade é a mesma do começo ao fim.
- Saída direto em partes < 400 MiB (padrão video/painel/ferramentas/partes.py)
  + zip que junta tudo, e uma versão leve 480p (arquivo único) para conferir.
  Não grava o arquivo inteiro de 1 h em alta (economia de disco).
"""
import math
import subprocess
import sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
alvo_min = 60
if "--min" in sys.argv:
    alvo_min = float(sys.argv[sys.argv.index("--min") + 1])
    args.remove(sys.argv[sys.argv.index("--min") + 1])
CICLO, PASTA, NOME, FAIXAS = args[0], Path(args[1]), args[2], args[3:]
PASTA.mkdir(parents=True, exist_ok=True)
TMP = Path("/tmp/claude-0/outros/relaxante-1h/_montagem")
TMP.mkdir(parents=True, exist_ok=True)
XF = 4.0


def run(c):
    subprocess.run(c, check=True)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(f)], capture_output=True, text=True).stdout)


# 1) ciclo recodificado (2 passes) com quadro-chave a cada 10 s
cic = TMP / "ciclo_2m.mp4"
if not cic.exists():
    base = ["ffmpeg", "-v", "error", "-y", "-i", CICLO, "-c:v", "libx264", "-b:v", "2000k", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-g", "240", "-keyint_min", "240", "-sc_threshold", "0", "-an",
            "-passlogfile", str(TMP / "p2")]
    run(base + ["-pass", "1", "-f", "null", "/dev/null"])
    run(base + ["-maxrate", "3500k", "-bufsize", "7000k", "-pass", "2", "-movflags", "+faststart", str(cic)])
dc = dur(cic)

# 2) playlist até o tempo-alvo
alvo = alvo_min * 60
lista, tot, rodada = [], 0.0, 0
while tot < alvo + XF:
    ordem = FAIXAS if rodada % 2 == 0 else FAIXAS[1::2] + FAIXAS[0::2]
    for f in ordem:
        if tot >= alvo + XF:
            break
        lista.append(f)
        tot += dur(f) - (XF if lista[1:] else 0)
    rodada += 1
print("faixas na playlist:", len(lista), "soma", round(tot / 60, 1), "min")

# 3) áudio: emenda com fusões; corta num número inteiro de ciclos e fecha com fade
n_cic = max(1, math.floor(min(tot, alvo + 0.5 * dc) / dc))
if n_cic * dc > tot:
    n_cic -= 1
T = n_cic * dc
audio = TMP / "trilha.m4a"
ins, fil, prev = [], [], "0:a"
for i, f in enumerate(lista):
    ins += ["-i", f]
for i in range(1, len(lista)):
    out = f"x{i}"
    fil.append(f"[{prev}][{i}:a]acrossfade=d={XF}:c1=qsin:c2=qsin[{out}]")
    prev = out
fil.append(f"[{prev}]atrim=0:{T:.3f},afade=t=out:st={T - 10:.3f}:d=10,aresample=48000[a]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[a]",
     "-c:a", "aac", "-b:a", "192k", str(audio)])
print("duração final:", round(T / 60, 2), "min =", n_cic, "ciclos")

# 4) vídeo = ciclo repetido (cópia) + áudio, cortado direto em partes < 400 MiB
lst = TMP / "lista.txt"
lst.write_text("".join(f"file '{cic}'\n" for _ in range(n_cic)))
tam = cic.stat().st_size * n_cic + audio.stat().st_size
n_partes = max(1, math.ceil(tam / (370 * 2 ** 20)))
seg = T / n_partes
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio),
     "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{T:.3f}", "-f", "segment", "-segment_time", f"{seg:.3f}",
     "-reset_timestamps", "1", "-segment_format_options", "movflags=+faststart", str(PASTA / f"{NOME}_parte%02d.mp4")])
sys.path.insert(0, "/home/user/jogo/video/painel/ferramentas")
for p in sorted(PASTA.glob(f"{NOME}_parte*.mp4")):
    print(p.name, round(p.stat().st_size / 2 ** 20), "MiB", round(dur(p), 1), "s")
run([sys.executable, "/home/user/jogo/video/painel/ferramentas/partes.py", "--so-zip", str(PASTA), NOME])

# 5) versão leve para conferir (arquivo único, 480p)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio),
     "-map", "0:v", "-map", "1:a", "-t", f"{T:.3f}", "-vf", "scale=854:480:flags=lanczos", "-c:v", "libx264",
     "-b:v", "550k", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
     str(PASTA / f"{NOME}_LEVE_480p.mp4")])
print("ok")
