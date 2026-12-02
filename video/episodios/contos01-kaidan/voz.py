"""Contos do Abrigo #1 — a linha do tempo da voz (02/12). O Gemini lê os blocos longos a ~135 palavras/min, rápido
demais para quem vai dormir. NÃO se mexe na voz (01/12: alterar o áudio estragou a qualidade); a calma vem dos
RESPIROS: depois de cada frase (. ? ! …) entra um silêncio a mais, maior nas reticências e nos fins de parágrafo, e as
pausas marcadas no roteiro (*(pausa)*) ganham 2,5 s. Resultado ~110 palavras/min, a voz intacta.
Entre os contos: 7 s de chuva e trilha (o ouvinte que dorme não leva tranco). No fim: 60 s só de chuva.
Corta sempre no fim da palavra, com borda suave. Saída: /tmp/claude-0/kaidan/voz_final.wav + voz_final.json (palavras
com tempo global e bloco) + marcas.json (onde começa cada conto, para a trilha e a montagem).
Uso: python3 voz.py"""
import json, re
from pathlib import Path
import numpy as np
import soundfile as sf

N = Path("/tmp/claude-0/kaidan/narracao"); SAI = Path("/tmp/claude-0/kaidan")
BLOCOS = ["b1_mujina", "b2_yukionna", "b3_rokurokubi", "b4_hoichi", "b5_okiku"]
INICIO, ENTRE, FIM = 6.0, 7.0, 60.0          # a chuva antes da 1ª palavra · entre os contos · depois da última
FRASE, RETIC, PARAGRAFO = 0.75, 1.1, 1.4      # o respiro a mais depois de cada frase


def respiro(palavra, prox):
    if palavra.endswith(("…", "...")): return RETIC
    if re.search(r"[.?!]$", palavra): return PARAGRAFO if (prox and prox[:1].isupper() and prox.startswith("—")) else FRASE
    return 0.0


def main():
    partes, palavras, marcas = [], [], {}; t = INICIO; sr = None
    for k, b in enumerate(BLOCOS):
        if not (N / f"{b}.wav").exists(): print("falta", b); continue
        x, sr = sf.read(str(N / f"{b}.wav"), dtype="float32", always_2d=True); x = x.mean(1)
        ws = json.load(open(N / f"{b}.json"))
        if k: t += ENTRE
        marcas[b] = round(t, 2)
        cortes = []
        for i, (w, a, e) in enumerate(ws):
            r = respiro(w, ws[i + 1][0] if i + 1 < len(ws) else "")
            if r and i + 1 < len(ws):
                meio = min(e + 0.12, (e + ws[i + 1][1]) / 2)              # corta no silêncio depois da palavra
                cortes.append((meio, r))
        pos, desl, segs = 0.0, 0.0, []
        for c, r in cortes:
            segs.append((pos, c, desl)); desl += r; pos = c
        segs.append((pos, len(x) / sr, desl))
        for a, e, d in segs:
            y = x[int(a * sr):int(e * sr)].copy(); f = int(0.025 * sr)
            if len(y) > 2 * f: y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
            partes.append((t + a + d, y))
        for w, a, e in ws:
            d = max([dd for aa, ee, dd in segs if aa <= a] or [0])
            palavras.append((w, round(t + a + d, 3), round(t + e + d, 3), b))
        t += len(x) / sr + desl
    marcas["fim_voz"] = round(t, 2); total = t + FIM
    voz = np.zeros(int(total * sr), np.float32)
    for ini, y in partes:
        i = int(ini * sr); voz[i:i + len(y)] += y
    sf.write(str(SAI / "voz_final.wav"), voz, sr)
    json.dump(palavras, open(SAI / "voz_final.json", "w"), ensure_ascii=False)
    json.dump(marcas, open(SAI / "marcas.json", "w"), ensure_ascii=False, indent=1)
    n = len(palavras); fala = t - INICIO - ENTRE * (len(marcas) - 2)
    print(f"voz {t:.1f}s (+{FIM:.0f}s de chuva) · {n} palavras · {n / fala * 60:.0f} palavras/min"); print(marcas)


if __name__ == "__main__":
    main()
