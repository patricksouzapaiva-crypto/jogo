"""Monta "A Bicicleta do Vovô" (Ame no Daidokoro): 14 clipes Hailuo (1080x1920, 5.875 s)
+ trilha de koto contínua de 45 s (ACE-Step, mesmo estilo do "Koto estilo violão", sem emendas) + marca d'água.

Uso: python3 montar.py
Entrada: /dev/shm/bici/clips/01..14.mp4 e previas/outros/musica-violao-japones/Koto_estilo_violao_principal.mp3
Saída: previas/outros/anime-bicicleta/A_Bicicleta_do_Vovo_AmeNoDaidokoro.mp4
"""
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CLIPS = Path("/dev/shm/bici/clips")
TMP = Path("/dev/shm/bici")
MARCA = "/tmp/claude-0/outros/ame-no-daidokoro/marca_dagua.png"
SAIDA = RAIZ / "previas/outros/anime-bicicleta/A_Bicicleta_do_Vovo_AmeNoDaidokoro.mp4"

D = 0.4  # dissolve entre cenas (centrado na troca)

# cena: (duração na linha do tempo, início dentro do clipe)
# A música é UMA faixa contínua de 45 s (ACE-Step BC_s1, sem emendas); os cortes é que se encaixam nela:
# introdução de koto 0–10,5 s | refrão 10,52–28 s | respiro em 28 s e parte suave até o fim natural (~42,5 s).
CENAS = [
    ("01", 2.90, 0.0), ("02", 2.60, 0.0), ("03", 2.70, 0.0), ("04", 2.32, 0.0),   # introdução
    ("05", 2.60, 0.0), ("06", 2.80, 0.3), ("07", 3.40, 0.0),                      # refrão entra na fita (10,52 s)
    ("08", 3.00, 0.3), ("09", 3.00, 0.6), ("10", 3.00, 0.0),
    ("11", 4.60, 0.0),                                                            # oito anos depois, no respiro (28,3 s)
    ("12", 3.30, 0.0), ("13", 4.00, 0.5), ("14", 4.78, 0.8),                      # parte suave e final
]

MUSICA_BRUTA = "/dev/shm/erhu/out/BC_s1.flac"
EQ = ("highpass=f=28,lowshelf=f=140:g=-4,equalizer=f=250:t=q:w=1.0:g=-1.5,"
      "equalizer=f=3200:t=q:w=1.2:g=1.0,highshelf=f=9000:g=2.0")


def sh(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def trilha():
    sh("-i", MUSICA_BRUTA, "-t", "45", "-af", f"{EQ},afade=t=in:d=0.15,afade=t=out:st=43.6:d=1.4",
       "-ar", "48000", "-c:a", "pcm_s24le", str(TMP / "trilha_bruta.wav"))
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "trilha_bruta.wav"), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    sh("-i", str(TMP / "trilha_bruta.wav"), "-af", f"volume={-14 - lufs:.2f}dB,alimiter=limit=0.89:level=false",
       "-c:a", "pcm_s24le", str(TMP / "trilha.wav"))
    print(f"trilha contínua 45 s, {lufs:.1f} LUFS -> -14")
    return 45.0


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
