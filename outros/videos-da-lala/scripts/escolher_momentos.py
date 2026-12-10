"""Ranqueia os momentos engraçados de cada episódio a partir das pontuações do
detectar_risadas.py e transcreve só esses trechos (faster-whisper).

Pontuação relativa ao próprio episódio (as risadas absolutas são baixas):
  forca = z(risada) + 0.6*z(efeito) + 0.5*z(grito)   (z = pontuação padronizada)
Picos separados por pelo menos 35 s; cada momento vai de pico-8 s a pico+14 s.

uso: python3 escolher_momentos.py [N_por_episodio=14] [ep ...]
saída: momentos/<ep>.json  [{ini, fim, forca, risada, efeito, grito, segs:[{ini,fim,texto}]}]
"""
import sys, os, glob, json, subprocess
import numpy as np

BASE = "/tmp/claude-0/outros/videos-da-lala"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 14
EPS = sys.argv[2:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(f"{BASE}/sons/*.json"))]
os.makedirs(f"{BASE}/momentos", exist_ok=True)


def z(v):
    v = np.asarray(v, float)
    return (v - np.median(v)) / (np.percentile(v, 90) - np.median(v) + 1e-6)


def picos(sons, n, espaco=35.0):
    t = np.array([s["t"] for s in sons]) + 5.0          # centro da janela de 10 s
    f = z([s["risada"] for s in sons]) + 0.6 * z([s["efeito"] for s in sons]) + 0.5 * z([s["grito"] for s in sons])
    f = np.convolve(f, [0.25, 0.5, 0.25], "same")
    ordem, esc = np.argsort(-f), []
    for i in ordem:
        if t[i] < 20 or any(abs(t[i] - t[j]) < espaco for j in esc):
            continue
        esc.append(i)
        if len(esc) >= n:
            break
    return [(float(t[i]), float(f[i]), sons[i]) for i in esc]


if __name__ == "__main__":
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
    for ep in EPS:
        dst = f"{BASE}/momentos/{ep}.json"
        if os.path.exists(dst):
            continue
        sons = json.load(open(f"{BASE}/sons/{ep}.json"))
        res = []
        for tc, forca, s in sorted(picos(sons, N)):
            ini, fim = max(0.0, tc - 8), tc + 14
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(fim - ini), "-i",
                                  f"{BASE}/originais/{ep}.mp4", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                 capture_output=True).stdout
            a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
            segs, _ = m.transcribe(a, language="ko", vad_filter=True,
                                   vad_parameters={"min_silence_duration_ms": 300})
            res.append({"ini": round(ini, 1), "fim": round(fim, 1), "forca": round(forca, 2),
                        "risada": s["risada"], "efeito": s["efeito"], "grito": s["grito"],
                        "segs": [{"ini": round(ini + g.start, 2), "fim": round(ini + g.end, 2),
                                  "texto": g.text.strip()} for g in segs]})
            print(ep, res[-1]["ini"], res[-1]["forca"], " / ".join(x["texto"] for x in res[-1]["segs"])[:120], flush=True)
        json.dump(res, open(dst, "w"), ensure_ascii=False, indent=1)
        print("FIM", ep, len(res), flush=True)
