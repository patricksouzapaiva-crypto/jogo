"""Contos do Abrigo #4 — fala final do Vigia (Gemini TTS, voz Algenib, a mesma do #1; nunca mexer no tom).
A instrução de estilo é gravada antes e cortada (cortar_estilo do narrar.py do #1). Depois, cada parágrafo ganha
um respiro (PAUSAS, em s) cortando no fim da palavra. Saída: /tmp/claude-0/contos4/narr/fecho.wav + fecho.json
Uso: python3 narrar_fecho.py"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

AQUI = Path(__file__).parent; RAIZ = AQUI.parents[2]
K1 = RAIZ / "video" / "episodios" / "contos01-kaidan"; FERR = RAIZ / "video" / "painel" / "ferramentas"
sys.path.insert(0, str(K1))
from narrar import ESTILO, cortar_estilo  # noqa: E402

N = Path("/tmp/claude-0/contos4/narr"); N.mkdir(parents=True, exist_ok=True)
PAUSAS = [2.2, 2.8, 2.6, 3.4, 3.0, 3.2, 3.6, 3.6]     # depois de cada parágrafo


def paragrafos():
    t = (AQUI / "FECHO.md").read_text().split("\n\n")[2:]
    return [p.strip() for p in t if p.strip()]


if __name__ == "__main__":
    ps = paragrafos(); texto = "\n\n".join(ps)
    (N / "fecho.txt").write_text(ESTILO + "\n\n" + texto)
    bruto, corte = N / "fecho_bruto.wav", N / "fecho_corte.wav"
    if not bruto.exists():
        subprocess.run([sys.executable, str(FERR / "melhor_tomada.py"), str(N / "fecho.txt"), str(bruto),
                        "--alvo", "0.5", "--n", "2", "--tol", "0.6"], check=True)
    ws = cortar_estilo(bruto, corte, texto)
    y, sr = sf.read(str(corte))
    # fim de cada parágrafo = a palavra cuja posição acumulada fecha o parágrafo
    fins, k = [], 0
    for p in ps[:-1]:
        k += len(p.split()); fins.append(min(k, len(ws)) - 1)
    out, pal, ini, desl = [], [], 0, 0.0
    for n, i in enumerate(fins):
        corte_t = (ws[i][2] + ws[i + 1][1]) / 2 if i + 1 < len(ws) else ws[i][2] + 0.3
        seg = y[int(ini * sr):int(corte_t * sr)].copy(); f = int(0.03 * sr)
        if seg.ndim > 1: seg = seg.mean(1)
        seg[-f:] *= np.linspace(1, 0, f)
        out += [seg, np.zeros(int(PAUSAS[n % len(PAUSAS)] * sr))]
        ini = corte_t
    seg = y[int(ini * sr):]; seg = seg.mean(1) if seg.ndim > 1 else seg; out.append(seg)
    # tempos das palavras na linha nova
    pos, t_out = 0, 0.0; tempos = []
    marcos = [0.0] + [(ws[i][2] + ws[i + 1][1]) / 2 for i in fins]
    for j, (w, a, b) in enumerate(ws):
        m = sum(1 for x in marcos[1:] if a >= x)
        d = sum(PAUSAS[q % len(PAUSAS)] for q in range(m))
        tempos.append((w, round(a + d, 2), round(b + d, 2)))
    v = np.concatenate(out).astype(np.float32); sf.write(str(N / "fecho.wav"), v, sr)
    json.dump(tempos, open(N / "fecho.json", "w"), ensure_ascii=False)
    print(f"fecho {len(v) / sr:.1f}s, {len(ws)} palavras")
