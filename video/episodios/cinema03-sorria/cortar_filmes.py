"""Cenas de Sorria (2022) e Sorria 2 (2024) → filmes_prontos/<nome>.mp4 (+ .wav), 01/12. Molde do cortar_filmes.py do #2:
- Content ID: o filme entra SÓ em trechos curtos (2–10 s), para comentário; nunca rolando atrás da narração.
- Moldura de arquivo: o quadro no centro, o fundo com ele mesmo desfocado, "TRECHO DE FILME" + crédito em cima.
- Os filmes (fora do git) estão em /tmp/claude-0/sorria/filme/sorria{1,2}.mkv (1920×960, áudio PT-BR dublado).
- Cuidado (tema suicídio): nada do método. No sorriso da Laura o caco de louça fica FORA do quadro (recorte "x0..1230").
- Sem fala amarela: os trechos são de imagem; o som da cena entra baixo (dublagem), em fade.
Uso: python3 cortar_filmes.py [nome ...]"""
import json, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).parent; SAI = AQUI / "filmes_prontos"; SAI.mkdir(exist_ok=True)
F = {1: "/tmp/claude-0/sorria/filme/sorria1.mkv", 2: "/tmp/claude-0/sorria/filme/sorria2.mkv"}
CRED = {1: "SORRIA (2022) · DIR. PARKER FINN", 2: "SORRIA 2 (2024) · DIR. PARKER FINN"}
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
# nome: (filme, início, fim, som, luz, recorte "w:h:x:y" ou None)
TRECHOS = {
    "g_laura":     (1, 722.4, 727.2, False, 1.1, "1230:820:0:40"),  # 12:02 o sorriso da Laura (sem o caco)
    "g_rose":      (1, 754.0, 761.0, True, 1.1, None),    # 12:34 a Rose congelada, olhando
    "g_rosto":     (1, 1569.2, 1571.6, False, 1.1, None),  # 26:08 o Carl sorrindo, de perto
    "p_arquivos":  (1, 1456.0, 1463.0, False, 1.0, None),  # 24:16 o depoimento da Laura na tela ("Muñoz sorriu pra ela")
    "p_carl":      (1, 1554.0, 1566.0, True, 1.1, None),   # 25:54 a Rose e o Carl no quarto; ele sorri
    "p_mae":       (1, 6050.0, 6058.0, False, 1.5, None),  # 100:50 a "mãe" sorrindo no escuro
    "p_talley":    (1, 4560.0, 4570.0, True, 1.0, None),   # 76:00 a prisão, as cabines de vidro
    "p_close":     (1, 729.0, 730.8, False, 1.1, "1230:820:0:40"),  # 12:09 close do sorriso, olhos parados
    "s_boca":      (1, 6604.5, 6608.0, True, 1.3, None),   # 110:02 a Rose sorrindo (já é a coisa)
    "s_skye":      (2, 7149.0, 7152.8, True, 1.0, None),   # 119:09 o braço gigante no palco
    "s_carro":     (1, 5400.0, 5413.0, False, 1.1, None),  # 90:00 a Rose no carro, chorando
    "s_olhos":     (1, 6620.0, 6622.1, True, 1.1, None),   # 110:18 o olho com o fogo
    "s_casa":      (1, 5472.0, 5475.8, False, 1.0, None),  # 91:12 a casa da infância
    "s_forma":     (1, 6520.0, 6528.0, True, 1.6, None),   # 108:40 a forma verdadeira, sem pele (escuro)
    "s_palco":     (2, 7050.0, 7057.0, True, 1.0, None),   # 117:30 a arena, as luzes, a multidão
    "s_palco2":    (2, 7093.0, 7099.0, True, 1.0, None),   # 118:10 a Skye sozinha no palco
    "s_rose_joel": (1, 6603.0, 6609.0, True, 1.3, None),   # 110:03 a Rose sorrindo pro Joel
    "s_fim":       (1, 724.0, 726.0, False, 1.1, "1230:820:0:40"),  # corte seco: o sorriso
}


def esc(t):
    return t.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%").replace(",", "\\,")


arq_info = SAI / "trechos.json"; info = json.loads(arq_info.read_text()) if arq_info.exists() else {}
for nome in sys.argv[1:] or list(TRECHOS):
    fl, a, b, som, luz, rec = TRECHOS[nome]; d = b - a
    fh = 840; fw = 1680 if not rec else int(fh * int(rec.split(":")[0]) / int(rec.split(":")[1])) // 2 * 2
    fx, fy = (1920 - fw) // 2, 150
    cor = f"eq=gamma={1.05 * luz:.2f}:brightness={0.01 * luz:.3f}:saturation=0.9:contrast=1.04,noise=alls=4:allf=t"
    fc = (f"[0:v:0]setpts=PTS-STARTPTS,{'crop=' + rec + ',' if rec else ''}{cor},split[a][b];"
          f"[a]scale=480:270,boxblur=12:3,eq=brightness=-0.26:saturation=0.6,scale=1920:1080,setsar=1[fundo];"
          f"[b]scale={fw}:{fh},pad={fw + 4}:{fh + 4}:2:2:color=0xb8b0a4@0.55[quadro];"
          f"[fundo][quadro]overlay={fx - 2}:{fy - 2},"
          f"drawtext=fontfile={FONTE}:text='TRECHO DE FILME':fontsize=24:fontcolor=0xc8302c:x={fx}:y={fy - 46},"
          f"drawtext=fontfile={FONTE}:text='{esc(CRED[fl])}':fontsize=24:fontcolor=0xd8d0c4:x={fx + 250}:y={fy - 46},"
          "fps=24,format=yuv420p[v]")
    saida = SAI / f"{nome}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", F[fl],
                    "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-preset", "medium", str(saida)], check=True)
    if som:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", F[fl], "-map", "0:a:0",
                        "-af", f"loudnorm=I=-20:TP=-2:LRA=11,afade=t=in:d=0.4,afade=t=out:st={d - 0.7:.2f}:d=0.7",
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(SAI / f"{nome}.wav")], check=True)
    info[nome] = {"dur": round(d, 2), "video_dur": round(d, 2), "som": som, "falas": []}
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(saida), "-vf", f"fps=1/{max(0.5, d / 6):.2f},scale=320:-2,tile=6x1",
                    "-frames:v", "1", str(SAI / f"{nome}_conferir.jpg")], check=True)
    print(f"ok {nome}: {d:.1f}s", flush=True)
    arq_info.write_text(json.dumps(info, ensure_ascii=False, indent=1))
