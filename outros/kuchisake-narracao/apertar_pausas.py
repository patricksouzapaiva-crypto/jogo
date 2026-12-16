"""Aperta as pausas da narração (Gemini TTS lê devagar demais) sem mexer na velocidade da voz,
e cola a fala dela ("Eu sou bonita?") depois de "Estava de máscara."

Cada pausa entre palavras (tempos do faster-whisper) vira: PONTO depois de ponto final, VIRG depois de vírgula,
e no máximo MIUDA entre palavras; a pausa antes de "Ela se virou." fica longa de propósito (suspense).
Se ainda passar de ALVO, a voz inteira acelera um pouco (atempo do ffmpeg, no máximo 1,15x).
O corte é feito no meio da pausa, no ponto mais quieto, com cruzamento de 30 ms (sem estalo).

uso: python3 apertar_pausas.py NARRACAO.wav FALA_DELA.wav PASTA_SAIDA
saídas: narracao.wav (24 kHz mono) e narracao.json ([palavra, início, fim] já nos tempos novos)
"""
import json
import re
import subprocess
import tempfile
import sys

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

PONTO, VIRG, MIUDA = 0.42, 0.20, 0.12
ALVO = 40.2          # a narração termina aqui; a fala dela entra depois e o susto final fecha em 45 s
PAUSA_VIROU = 0.95  # antes de "Ela se virou."
PAUSA_DELA = 0.55   # entre "Estava de máscara." e "Eu sou bonita?"
CF = 0.03


def palavras(a, sr, m):
    segs, _ = m.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language="pt", word_timestamps=True)
    return [[w.word.strip(), w.start, w.end] for s in segs for w in s.words]


def aparar(a, sr, limiar_db=-45):
    """tira o silêncio/chiado do começo e do fim"""
    j = int(0.01 * sr)
    en = np.array([20 * np.log10(np.sqrt((a[k:k + j] ** 2).mean()) + 1e-9) for k in range(0, len(a) - j, j)])
    pico = en.max()
    vivo = np.where(en > pico - 38)[0]
    i0, i1 = max(0, vivo[0] - 3), min(len(en), vivo[-1] + 8)
    return a[i0 * j:i1 * j]


def apertar(a, sr, ws):
    pedacos, mapa, cur = [], [], 0      # mapa: (t_original, t_novo) nos pontos de corte
    novo = 0.0
    j = int(0.01 * sr)
    for i in range(len(ws) - 1):
        e, s = ws[i][2], ws[i + 1][1]
        gap = s - e
        if ws[i + 1][0].lower().startswith("ela") and ws[i + 2][0].lower().startswith("se") \
                and ws[i + 3][0].lower().startswith("virou"):
            alvo = PAUSA_VIROU
        else:
            w = ws[i][0]
            alvo = min(gap, PONTO if re.search(r"[.…?!]$", w) else VIRG if w.endswith(",") else MIUDA)
        tirar = gap - alvo
        if tirar < 0.04:
            continue
        # o ponto mais quieto da pausa, longe das palavras
        a0, a1 = int((e + 0.06) * sr), int((s - 0.04) * sr)
        if a1 - a0 < int(tirar * sr) + 2 * j:
            tirar = max(0.0, (a1 - a0) / sr - 0.03)
            if tirar < 0.04:
                continue
        n = int(tirar * sr)
        en = np.array([np.sqrt((a[k:k + n] ** 2).mean()) for k in range(a0, a1 - n, j)] or [0])
        c0 = a0 + int(np.argmin(en)) * j
        pedacos.append(a[cur:c0 + int(CF * sr)])   # sobra CF para o cruzamento: o corte tira exatamente n
        novo += (c0 - cur) / sr
        mapa.append((c0 / sr, novo, n / sr))
        cur = c0 + n
    pedacos.append(a[cur:])
    out = pedacos[0]
    f = int(CF * sr)
    for p in pedacos[1:]:
        if len(out) > f and len(p) > f:
            r = np.linspace(0, 1, f)
            out = np.concatenate([out[:-f], out[-f:] * (1 - r) + p[:f] * r, p[f:]])
        else:
            out = np.concatenate([out, p])

    def conv(t):
        tirado = sum(n for c, _, n in mapa if c < t)
        return t - tirado
    ws2 = [[w, round(conv(s), 3), round(conv(e), 3)] for w, s, e in ws]
    return out, ws2


def main():
    nar, dela, pasta = sys.argv[1:4]
    a, sr = sf.read(nar)
    a = a if a.ndim == 1 else a.mean(1)
    m = WhisperModel("small", compute_type="int8")
    ws = palavras(a, sr, m)
    out, ws2 = apertar(a, sr, ws)
    fim = ws2[-1][2]
    out = out[:int((fim + 0.25) * sr)]
    k = min(1.15, max(1.0, fim / ALVO))
    if k > 1.0:
        with tempfile.TemporaryDirectory() as td:
            sf.write(f"{td}/a.wav", out, sr)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{td}/a.wav", "-af", f"atempo={k:.4f}",
                            f"{td}/b.wav"], check=True)
            out, _ = sf.read(f"{td}/b.wav")
        ws2 = [[w, round(s_ / k, 3), round(e / k, 3)] for w, s_, e in ws2]
    print(f"voz acaba em {ws2[-1][2]:.2f} s (era {ws[-1][2]:.2f}); atempo {k:.3f}")
    d, srd = sf.read(dela)
    d = d if d.ndim == 1 else d.mean(1)
    if srd != sr:
        d = resample_poly(d, sr, srd)
    d = aparar(d, sr)
    wd = palavras(d, sr, m)
    print("dela (aparada):", wd)
    t0 = len(out) / sr + PAUSA_DELA - 0.25
    d = d / (np.abs(d).max() + 1e-9) * np.abs(out).max() * 0.85
    out = np.concatenate([out, np.zeros(int((PAUSA_DELA - 0.25) * sr)), d])
    ws2 += [[w, round(t0 + s, 3), round(t0 + e, 3)] for w, s, e in wd]
    print("fala dela:", " ".join(f"{w}@{s}" for w, s, e in ws2[-len(wd):]), f"  total {len(out) / sr:.2f} s")
    sf.write(f"{pasta}/narracao.wav", out.astype(np.float32), sr, subtype="PCM_16")
    json.dump(ws2, open(f"{pasta}/narracao.json", "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
