#!/usr/bin/env python3
"""Narração do roteiro em poucos blocos grandes (economiza a cota diária do Gemini TTS) e depois corta por cena
usando os tempos de cada palavra (faster-whisper) — assim cada cena continua com sua duração exata.

Uso: MODELO=gemini-3.1-flash-tts-preview narrar_blocos.py roteiro.md pasta VOZ [cenas_por_bloco]
Saída: pasta/bloco_N.wav, pasta/cena_NN.wav, pasta/duracoes.json, pasta/narracao.wav (tudo junto)
"""
import difflib, json, os, re, sys, unicodedata
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, os.path.dirname(__file__))
from narrar import falar, cenas


def norm(p):
    p = unicodedata.normalize("NFD", p.lower())
    p = "".join(c for c in p if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", p)


def palavras(t):
    return [w for w in (norm(x) for x in t.split()) if w]


_modelo = None
def transcrever(wav):
    global _modelo
    from faster_whisper import WhisperModel
    if _modelo is None:
        _modelo = WhisperModel("small", device="cpu", compute_type="int8")
    a, sr = sf.read(wav, dtype="float32")
    a16 = resample_poly(a, 2, 3) if sr == 24000 else a
    segs, _ = _modelo.transcribe(a16, language="pt", word_timestamps=True)
    out = []
    for s in segs:
        for w in s.words:
            n = norm(w.word)
            if n:
                out.append((n, w.start, w.end))
    return out


def silencio_perto(a, sr, t, janela=0.35):
    """ponto mais silencioso perto de t (para cortar sem pegar pedaço de palavra)"""
    i0, i1 = max(0, int((t - janela) * sr)), min(len(a), int((t + janela) * sr))
    if i1 - i0 < 400:
        return t
    pas = int(0.02 * sr)
    en = [np.sqrt(np.mean(a[i:i + pas] ** 2)) for i in range(i0, i1 - pas, pas // 2)]
    return (i0 + int(np.argmin(en)) * (pas // 2) + pas // 2) / sr


if __name__ == "__main__":
    md, pasta, voz = sys.argv[1:4]
    por = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    os.makedirs(pasta, exist_ok=True)
    lista = cenas(md)
    blocos = [lista[i:i + por] for i in range(0, len(lista), por)]
    dur, tudo, sr = {}, [], 24000
    for b, grupo in enumerate(blocos, 1):
        arq = f"{pasta}/bloco_{b}.wav"
        texto = "\n\n".join(t for _, t in grupo)
        if not os.path.exists(arq):
            d = falar(texto, voz, arq)
            print(f"bloco {b}: {d:.1f}s", flush=True)
        a, sr = sf.read(arq, dtype="float32")
        trans = transcrever(arq)
        tw = [w for w, _, _ in trans]
        # palavras do roteiro, marcando onde começa cada cena
        ref, inicio = [], []
        for _, t in grupo:
            inicio.append(len(ref)); ref += palavras(t)
        mapa = {}
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, tw, autojunk=False).get_opcodes():
            if op in ("equal", "replace"):
                for k in range(i2 - i1):
                    mapa[i1 + k] = min(j1 + k, j2 - 1) if j2 > j1 else None
        cortes = [0.0]
        for ini in inicio[1:]:
            k = ini
            while k < len(ref) and mapa.get(k) is None:
                k += 1
            j = mapa.get(k)
            if j is None:
                raise SystemExit(f"não achei início da cena no bloco {b}")
            fim_ant = trans[j - 1][2] if j > 0 else trans[j][1]
            cortes.append(silencio_perto(a, sr, (fim_ant + trans[j][1]) / 2))
        cortes.append(len(a) / sr)
        for (n, t), c0, c1 in zip(grupo, cortes, cortes[1:]):
            pedaco = a[int(c0 * sr):int(c1 * sr)]
            sf.write(f"{pasta}/cena_{n:02d}.wav", pedaco, sr, subtype="PCM_16")
            dur[str(n)] = round(len(pedaco) / sr, 2)
            print(f"  cena {n:2d}: {dur[str(n)]:5.2f}s", flush=True)
        tudo.append(a)
    json.dump(dur, open(f"{pasta}/duracoes.json", "w"), indent=1)
    sf.write(f"{pasta}/narracao.wav", np.concatenate(tudo), sr, subtype="PCM_16")
    print("total", round(sum(dur.values()) / 60, 2), "min")
