"""Monta o short do omurice para o canal Ame no Daidokoro (1080x1920, ~31,5 s).

Uso: python3 montar_short.py
Lê clipes em /tmp/claude-0/outros/anime-omurice/clipes/ (01..13, 09b e 11b = melhores versões)
e a trilha em /tmp/claude-0/outros/anime-omurice/trilha_omurice.wav (trilha_omurice.py).
Saída: Omurice_AmeNoDaidokoro.mp4 (com marca d'água) + _leve.mp4.

Regras: sem efeito de falha / glitch, sem corte seco (dissolve curto),
sem som de falha (todo trecho de som entra e sai com fade), <= 45 s.
"""
import os
import subprocess
import sys

BASE = "/tmp/claude-0/outros/anime-omurice"
CLIP = f"{BASE}/clipes"
TMP = f"{BASE}/tmp_montagem"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TRILHA = f"{BASE}/trilha_omurice.wav"
COZINHA = f"{RAIZ}/video/painel/sons/ep09_cozinha.mp3"   # só leitura
SAIDA = f"{BASE}/Omurice_sem_marca.mp4"
LEVE = f"{BASE}/Omurice_leve.mp4"
# marca d'água do canal Ame no Daidokoro (gerada por outros/ame-no-daidokoro/marca.py)
MARCA = "/tmp/claude-0/outros/ame-no-daidokoro/marca_dagua.png"
COM_MARCA = f"{BASE}/Omurice_AmeNoDaidokoro.mp4"

B = 60 / 96          # uma batida da trilha do omurice
DUR = 31.5           # duração da trilha
D = 0.12             # dissolve entre planos
FPS = 30

# (clipe, duração em batidas, ponto de entrada no clipe, velocidade)
PLANOS = [
    ("01", 3, 0.3, 1.0),    # cebola picada
    ("02", 3, 0.0, 1.0),    # frango na manteiga
    ("04", 3, 1.4, 1.0),    # arroz saltando (só o salto, sem as linhas de velocidade)
    ("03", 3, 0.9, 1.0),    # ketchup e o arroz ficando laranja
    ("05", 3, 0.4, 1.0),    # arroz moldado no prato
    ("06", 2.5, 0.2, 1.0),  # ovo quebrando
    ("07", 2.5, 0.5, 1.0),  # ovos batidos
    ("08", 3, 0.0, 1.0),    # ovos na frigideira (começa a 2ª volta da música)
    ("09b", 4, 0.5, 1.0),   # omelete enrolando
    ("10", 6, 0.2, 1.0),    # omelete sobre o arroz (fica mais, assentando)
    ("11b", 3, 0.35, 1.0),  # o corte: só o começo, troca de cena antes de o pedaço sair errado
    ("12", 6, 0.2, 1.0),    # molho e salsinha
    ("13", None, 0.0, 0.74),  # a primeira colherada, até o fim
]
COM_SOM = set()   # clipes do Firefly vêm sem som


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:])
        sys.exit(1)


def inicios():
    t, out = 0.0, []
    for _, bat, _, _ in PLANOS:
        out.append(t)
        if bat:
            t += bat * B
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    ts = inicios()
    fins = ts[1:] + [DUR]
    segs = []
    video = f"{TMP}/video.mp4"
    so_audio = os.path.exists(video) and not os.environ.get("REFAZER_VIDEO")
    for i, (n, _, ent, vel) in enumerate(PLANOS):
        ultimo = i == len(PLANOS) - 1
        dur = fins[i] - ts[i] + (0 if ultimo else D)
        fonte = dur * vel + 0.1
        vf = (f"setpts=(PTS-STARTPTS)/{vel},"
              "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
              "crop=1080:1920")
        if vel < 1:
            vf += f",minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"
        else:
            vf += f",fps={FPS}"
        if ultimo:  # empurrão lento de câmera no lámen pronto
            fr = int(dur * FPS) + 2
            vf += (f",zoompan=z='1+0.06*on/{fr}':x='iw/2-(iw/zoom/2)'"
                   f":y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}")
        vf += f",trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p"
        seg = f"{TMP}/p{i:02d}.mp4"
        if so_audio:  # vídeo já montado: só troca o som (REFAZER_VIDEO=1 refaz tudo)
            segs.append(seg)
            continue
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent}", "-t", f"{fonte:.3f}",
             "-i", f"{CLIP}/{n}.mp4", "-an", "-vf", vf,
             "-c:v", "libx264", "-crf", "14", "-preset", "medium", seg])
        segs.append(seg)
        print("plano", n, f"{ts[i]:.2f}s +{dur:.2f}s")

    # vídeo: cadeia de dissolves curtos, fade de entrada e saída suave
    ent = []
    for s in segs:
        ent += ["-i", s]
    fc, ant = [], "[0:v]"
    for i in range(1, len(segs)):
        sai = f"[x{i}]"
        fc.append(f"{ant}[{i}:v]xfade=transition=fade:duration={D}:offset={ts[i]:.3f}{sai}")
        ant = sai
    fc.append(f"{ant}fade=t=in:st=0:d=0.4,fade=t=out:st={DUR-1.4:.2f}:d=1.4[v]")
    if not so_audio:
        run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", ";".join(fc),
             "-map", "[v]", "-t", f"{DUR}", "-c:v", "libx264", "-crf", "15",
             "-preset", "slow", video])

    # áudio: trilha + leito de cozinha baixo + som próprio de 04/05/07
    ai = ["-i", TRILHA, "-stream_loop", "-1", "-i", COZINHA]
    af = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[m]",
          f"[1:a]atrim=5:{5+DUR},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:"
          "channel_layouts=stereo,highpass=f=120,lowpass=f=7000,volume=-27dB,"
          f"afade=t=in:d=1.5,afade=t=out:st={DUR-3}:d=3[amb]"]
    mix = ["[m]", "[amb]"]
    k = 2
    for i, (n, _, e, _) in enumerate(PLANOS):
        if n not in COM_SOM:
            continue
        d = fins[i] - ts[i] + 0.35
        atraso = int(ts[i] * 1000)
        ai += ["-i", f"{CLIP}/{n}.mp4"]
        af.append(f"[{k}:a]atrim={e}:{e+d:.3f},asetpts=PTS-STARTPTS,"
                  "aformat=sample_rates=48000:channel_layouts=stereo,"
                  "highpass=f=90,lowpass=f=9000,loudnorm=I=-30:TP=-6,"
                  f"afade=t=in:d=0.12,afade=t=out:st={d-0.3:.3f}:d=0.3,"
                  f"adelay={atraso}|{atraso}[s{k}]")
        mix.append(f"[s{k}]")
        k += 1
    af.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,"
              f"atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    audio = f"{TMP}/audio.wav"
    run(["ffmpeg", "-v", "error", "-y", *ai, "-filter_complex", ";".join(af),
         "-map", "[a]", "-ar", "48000", audio])

    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-map", "0:v",
         "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
         "-movflags", "+faststart", "-shortest", SAIDA])
    if os.path.exists(MARCA):
        # canto de cima à esquerda, abaixo do cabeçalho do Reels; entra devagar (sem salto)
        run(["ffmpeg", "-v", "error", "-y", "-i", SAIDA, "-loop", "1", "-i", MARCA, "-filter_complex",
             "[1:v]scale=760:-1,format=rgba,fade=t=in:st=0.3:d=0.8:alpha=1[m];"
             "[0:v][m]overlay=0:190:shortest=1[v]", "-map", "[v]", "-map", "0:a",
             "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-c:a", "copy",
             "-movflags", "+faststart", COM_MARCA])
    run(["ffmpeg", "-v", "error", "-y", "-i", COM_MARCA if os.path.exists(MARCA) else SAIDA, "-vf", "scale=540:960",
         "-c:v", "libx264", "-crf", "26", "-preset", "slow", "-c:a", "aac",
         "-b:a", "128k", "-movflags", "+faststart", LEVE])
    print("ok", COM_MARCA)


if __name__ == "__main__":
    main()
