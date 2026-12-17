"""Monta "A Bicicleta do Vovô" (Ame no Daidokoro): 14 clipes Hailuo (1080x1920, 5.875 s)
+ trilha de koto (ACE-Step, "Koto estilo violão" principal) cortada nos compassos + marca d'água.

Uso: python3 montar.py
Entrada: /dev/shm/bici/clips/01..14.mp4 e previas/outros/musica-violao-japones/Koto_estilo_violao_principal.mp3
Saída: previas/outros/anime-bicicleta/A_Bicicleta_do_Vovo_AmeNoDaidokoro.mp4
"""
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CLIPS = Path("/dev/shm/bici/clips")
TMP = Path("/dev/shm/bici")
MUSICA = RAIZ / "previas/outros/musica-violao-japones/Koto_estilo_violao_principal.mp3"
MARCA = "/tmp/claude-0/outros/ame-no-daidokoro/marca_dagua.png"
SAIDA = RAIZ / "previas/outros/anime-bicicleta/A_Bicicleta_do_Vovo_AmeNoDaidokoro.mp4"

D = 0.4  # dissolve entre cenas (centrado na troca)

# cena: (duração na linha do tempo, início dentro do clipe)
CENAS = [
    ("01", 3.40, 0.0), ("02", 3.20, 0.0), ("03", 3.13, 0.0),      # introdução de koto (música 0–9.73)
    ("04", 2.20, 0.0), ("05", 2.50, 0.0), ("06", 2.50, 0.3),      # trecho calmo que sobe (43.33–50.53)
    ("07", 3.30, 0.0), ("08", 3.00, 0.3), ("09", 3.00, 0.6),      # refrão entra quando a mão solta
    ("10", 2.77, 0.0),                                            # (50.53–62.60)
    ("11", 4.80, 0.0),                                            # oito anos depois: passagem suave (31.35–36.15)
    ("12", 3.40, 0.0), ("13", 3.80, 0.5),                         # refrão final (72.14–79.34)
    ("14", 4.00, 1.4),                                            # final (79.34–83.34, fade)
]

# trechos da música (início, fim) — todos em começo de compasso (99,4 BPM, compasso 2,414 s)
TRECHOS = [(0.0, 9.73), (43.33, 50.53), (50.53, 62.60), (31.35, 36.15), (72.14, 79.34), (79.34, 83.34)]
XA = [0.08, 0.08, 0.7, 0.08, 0.08]  # emendas de áudio (a do "oito anos depois" é longa e suave)


def sh(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def trilha():
    ent, filt = [], []
    for i, (a, b) in enumerate(TRECHOS):
        fim = b + (XA[i] if i < len(TRECHOS) - 1 else 0)
        ent += ["-ss", f"{a}", "-t", f"{fim - a:.3f}", "-i", str(MUSICA)]
        filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    cur = "a0"
    for i in range(1, len(TRECHOS)):
        filt.append(f"[{cur}][a{i}]acrossfade=d={XA[i - 1]}:c1=qsin:c2=qsin[c{i}]")
        cur = f"c{i}"
    total = sum(b - a for a, b in TRECHOS)
    filt.append(f"[{cur}]afade=t=in:d=0.25,afade=t=out:st={total - 2.6:.2f}:d=2.6:curve=qsin[s]")
    sh(*ent, "-filter_complex", ";".join(filt), "-map", "[s]", "-c:a", "pcm_s24le", str(TMP / "trilha_bruta.wav"))
    # nível: mede e leva a -14 LUFS, depois limitador
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "trilha_bruta.wav"), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    sh("-i", str(TMP / "trilha_bruta.wav"), "-af", f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.89:level=false",
       "-c:a", "pcm_s24le", str(TMP / "trilha.wav"))
    print(f"trilha {total:.2f} s, {lufs:.1f} LUFS -> -14")
    return total


def video(total):
    ent, filt = [], []
    n = len(CENAS)
    for i, (c, dur, ss) in enumerate(CENAS):
        extra = D / 2 if i in (0, n - 1) else D
        if i == 0 or i == n - 1:
            extra = D / 2
        ln = dur + extra
        assert ss + ln <= 5.875, (c, ss + ln)
        ent += ["-ss", f"{ss}", "-t", f"{ln:.3f}", "-i", str(CLIPS / f"{c}.mp4")]
        filt.append(f"[{i}:v]fps=24,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,settb=AVTB[v{i}]")
    cur, t = "v0", 0.0
    for i in range(1, n):
        t += CENAS[i - 1][1]
        filt.append(f"[{cur}][v{i}]xfade=transition=fade:duration={D}:offset={t - D / 2:.3f}[x{i}]")
        cur = f"x{i}"
    filt.append(f"[{cur}]fade=t=in:d=0.4,fade=t=out:st={total - 1.2:.2f}:d=1.2[vb]")
    filt.append(f"[{n}:v]format=rgba[m];[vb][m]overlay=0:190:eof_action=pass[v]")
    ent += ["-loop", "1", "-i", MARCA, "-i", str(TMP / "trilha.wav")]
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    sh(*ent, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", f"{n + 1}:a",
       "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(SAIDA))
    print("ok", SAIDA)


if __name__ == "__main__":
    tot = trilha()
    assert abs(tot - sum(c[1] for c in CENAS)) < 0.02, (tot, sum(c[1] for c in CENAS))
    video(tot)
