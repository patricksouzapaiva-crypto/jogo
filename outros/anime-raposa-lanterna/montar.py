"""Monta "A Raposa e a Lanterna" (Ame no Daidokoro): vídeo HD do usuário + trilha ACE-Step sob medida
+ sininho real (FSD50K CC0 381489) no toque do dedo + marca d'água do canal.

Uso: python3 montar.py TRILHA.wav [atraso_trilha_s]
Saída em /tmp/claude-0/outros/anime-raposa-lanterna/final/.
"""
import subprocess, sys
import numpy as np, soundfile as sf

BASE = "/tmp/claude-0/outros/anime-raposa-lanterna/final"
VIDEO = f"{BASE}/hd.mp4"                      # A_Raposa_e_a_Lanterna.mp4 do Drive (1080x1920, 43 s)
SINO = f"{BASE}/sons/381489.audio"            # sino pequeno, 1 batida, decaimento longo
MARCA = "/tmp/claude-0/outros/ame-no-daidokoro/marca_dagua.png"
SR, DUR = 48000, 43.0
T_SINO = 34.10                                # o dedo toca o sininho (quadro conferido)


def carrega(path, filtro=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if filtro: cmd += ["-af", filtro]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def main(trilha, atraso=0.0):
    n = int(DUR * SR)
    mix = np.zeros((n, 2), np.float32)
    m = carrega(trilha)
    i0 = int(float(atraso) * SR)
    m = m[max(0, -i0):]; i0 = max(0, i0)
    k = min(len(m), n - i0); mix[i0:i0 + k] += m[:k]
    # fade final da trilha nos últimos 3,5 s do vídeo
    f = int(3.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    # sininho: suave, com leve eco do bosque, 2ª batidinha menor quando ele balança
    s = carrega(SINO, "highpass=f=1200,aecho=0.8:0.5:90:0.25")
    s /= np.abs(s).max() + 1e-9
    for t, g in [(T_SINO, 0.22), (T_SINO + 0.62, 0.09)]:
        a = int(t * SR); k = min(len(s), n - a); mix[a:a + k] += s[:k] * g
    sf.write(f"{BASE}/audio_final.wav", mix, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/audio_final.wav", "-af",
                    "alimiter=limit=0.89:level=false", "-c:a", "pcm_s24le", f"{BASE}/audio_lim.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-loop", "1", "-i", MARCA, "-i", f"{BASE}/audio_lim.wav",
                    "-filter_complex", "[1:v]format=rgba[m];[0:v][m]overlay=0:190:eof_action=pass[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-shortest", "-movflags", "+faststart",
                    f"{BASE}/A_Raposa_e_a_Lanterna_AmeNoDaidokoro.mp4"], check=True)
    print("ok")


if __name__ == "__main__":
    main(*sys.argv[1:3])
