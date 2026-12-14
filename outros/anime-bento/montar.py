"""Monta "O Bentô do Papai" (Ame no Daidokoro): vídeo do usuário (720x1280, 56 s) em 1080x1920
+ trilha ACE-Step sob medida + marca d'água do canal.

Uso: python3 montar.py TRILHA.wav
Saída em /tmp/claude-0/outros/anime-bento/final/.
"""
import subprocess, sys

BASE = "/tmp/claude-0/outros/anime-bento/final"
VIDEO = f"{BASE}/original.mp4"
MARCA = "/tmp/claude-0/outros/ame-no-daidokoro/marca_dagua.png"
DUR = 56.0


def main(trilha):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", trilha, "-t", str(DUR), "-af",
                    f"afade=t=out:st={DUR-4}:d=4:curve=qsin,alimiter=limit=0.89:level=false",
                    "-c:a", "pcm_s24le", f"{BASE}/audio_lim.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-loop", "1", "-i", MARCA, "-i", f"{BASE}/audio_lim.wav",
                    "-filter_complex",
                    "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[b];[1:v]format=rgba[m];"
                    "[b][m]overlay=0:190:eof_action=pass[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-shortest",
                    "-movflags", "+faststart", f"{BASE}/O_Bento_do_Papai_AmeNoDaidokoro.mp4"], check=True)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
