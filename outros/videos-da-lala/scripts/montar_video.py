"""Monta um vídeo "ILLIT sendo puro conteúdo" a partir de um roteiro JSON.

Roteiro:
{"titulo": "...", "trilha": "caminho.mp3", "itens": [
  {"tipo": "abertura"},                                   # abertura do grupo (sem som: a Lala põe depois)
  {"tipo": "cartao", "linhas": ["..."], "cor": "rosa", "dur": 2.4, "mascote": "poses_02"},
  {"tipo": "clip", "ep": "odigassyu_ep1_fukuoka", "ini": 767, "fim": 789,
   "leg": [[767.5, 770, "texto em português", "MOKA"], ...]}   # tempos do episódio; quem é opcional
]}

uso: python3 montar_video.py roteiro.json saida.mp4 [--previa]
--previa: 854x480, rápido (vídeos de 10+ min vão primeiro em versão baixa).
"""
import sys, os, json, subprocess, hashlib
sys.path.insert(0, os.path.dirname(__file__))

BASE = "/tmp/claude-0/outros/videos-da-lala"
W, H, FPS = 1920, 1080, 30
FAIXA = 0.80          # daqui pra baixo ficam as legendas coreanas: desfoca quando tem legenda em português
PREVIA = "--previa" in sys.argv
TMP = f"{BASE}/montagem"
os.makedirs(TMP, exist_ok=True)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


AUD = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
VID = ["-c:v", "libx264", "-preset", "veryfast" if PREVIA else "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def chave(item):
    return hashlib.md5(json.dumps(item, sort_keys=True).encode()).hexdigest()[:10]


def seg_abertura(dst):
    ff("-i", f"{BASE}/grupo/abertura_grupo_sem_som.mp4", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-shortest", "-map", "0:v", "-map", "1:a", *VID, *AUD, dst)


def seg_cartao(it, dst):
    import estilo_lala as E
    c = E.Cartao(it["linhas"], dur=it.get("dur", 2.4), cor=it.get("cor", "amarelo"), mascote=it.get("mascote"),
                 brilhos=it.get("brilhos", True), tam=it.get("tam", 96))
    tmp = dst + ".v.mp4"
    E.render_cartoes([c], tmp)
    ff("-i", tmp, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-map", "0:v", "-map", "1:a", *VID, *AUD, dst)
    os.remove(tmp)


def seg_clip(it, dst):
    import estilo_lala as E
    ini, fim = float(it["ini"]), float(it["fim"])
    pngs = []
    for k, l in enumerate(it.get("leg", [])):
        p = f"{dst}.leg{k}.png"
        E.legenda_png(l[2], quem=l[3] if len(l) > 3 else None).save(p)
        pngs.append((max(0, l[0] - ini), min(fim, l[1]) - ini, p))
    ent = ["-ss", str(ini), "-t", str(fim - ini), "-i", f"{BASE}/originais/{it['ep']}.mp4"]
    for _, _, p in pngs:
        ent += ["-i", p]
    yb = int(H * FAIXA)
    tem = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b, _ in pngs) or "0"
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},setsar=1,split[a][b];"
          f"[b]crop={W}:{H - yb}:0:{yb},boxblur=18:2,eq=brightness=-0.06[bl];"
          f"[a][bl]overlay=0:{yb}:enable='{tem}'[v0]")
    for k, (a, b, _) in enumerate(pngs):
        fc += f";[v{k}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{k + 1}]"
    d = fim - ini
    fc += f";[0:a]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:d=0.06,afade=t=out:st={d - 0.12:.2f}:d=0.12[au]"
    ff(*ent, "-filter_complex", fc, "-map", f"[v{len(pngs)}]", "-map", "[au]", *VID, *AUD, dst)
    for _, _, p in pngs:
        os.remove(p)


def montar(rot, saida):
    segs = []
    for i, it in enumerate(rot["itens"]):
        dst = f"{TMP}/{it['tipo']}_{chave(it)}.mp4"
        if not os.path.exists(dst):
            {"abertura": lambda: seg_abertura(dst), "cartao": lambda: seg_cartao(it, dst),
             "clip": lambda: seg_clip(it, dst)}[it["tipo"]]()
        segs.append(dst)
        print(f"{i + 1}/{len(rot['itens'])}", it["tipo"], it.get("ep", ""), it.get("ini", ""), flush=True)
    lista = f"{TMP}/lista.txt"
    open(lista, "w").write("".join(f"file '{s}'\n" for s in segs))
    junto = f"{TMP}/junto.mp4"
    ff("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", junto)
    # trilha baixinha depois da abertura (a abertura fica muda)
    t_ab = 0.0
    if rot["itens"] and rot["itens"][0]["tipo"] == "abertura":
        t_ab = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", segs[0]],
                                    capture_output=True, text=True).stdout)
    trilha = rot.get("trilha")
    escala = ["-vf", "scale=854:480", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26"] if PREVIA else ["-c:v", "copy"]
    if trilha:
        vol = rot.get("volume_trilha", 0.07)
        ms = int(t_ab * 1000)
        fc = (f"[1:a]volume={vol},afade=t=in:d=1.5,adelay={ms}|{ms}[m];"
              f"[0:a][m]amix=inputs=2:duration=first:normalize=0[a]")
        ff("-i", junto, "-stream_loop", "-1", "-i", trilha, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           *escala, *AUD, "-movflags", "+faststart", saida)
    else:
        ff("-i", junto, *escala, "-c:a", "copy", "-movflags", "+faststart", saida)
    print(saida)


if __name__ == "__main__":
    montar(json.load(open(sys.argv[1])), sys.argv[2])
