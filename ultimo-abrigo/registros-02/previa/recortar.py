"""Recorta as falas dos blocos já gravados com fronteira nas pausas reais do áudio (energia), em vez de só nos tempos
do Whisper, que costumam chegar atrasados no começo da palavra e cortavam sílabas ("Reflexo" virava "...flexo").
Uso: python3 recortar.py [--pula id,id] [bloco ...]"""
import difflib, json, sys, wave
import numpy as np
from narrar import BLOCOS, N, norm, ler

SR = 24000; PASSO = 0.01


def silencios(a):
    f = int(PASSO * SR); n = len(a) // f
    env = np.sqrt((a[:n * f].reshape(n, f) ** 2).mean(1))
    env = np.convolve(env, np.ones(3) / 3, "same")
    return env < env.max() * 0.035


def recortar(bloco, pula=()):
    a = np.frombuffer(ler(N / f"{bloco}.wav"), np.float32); ws = json.loads((N / f"{bloco}.json").read_text())
    sil = silencios(a); nf = len(sil)
    texto, dono = [], []
    for i, (_, t) in enumerate(BLOCOS[bloco]):
        for p in t.split():
            if norm(p): texto.append(norm(p)); dono.append(i)
    ouv = [norm(w[0]) for w in ws]; mapa = {}
    for blk in difflib.SequenceMatcher(None, texto, ouv, autojunk=False).get_matching_blocks():
        for k in range(blk.size): mapa[blk.a + k] = blk.b + k
    linhas = BLOCOS[bloco]; ini, fim = [], []
    for i in range(len(linhas)):
        idx = [mapa[j] for j in range(len(texto)) if dono[j] == i and j in mapa]
        ini.append(ws[min(idx)][1] if idx else None); fim.append(ws[max(idx)][2] if idx else None)
    # fronteiras: a pausa (>=0,22 s de silêncio) mais próxima entre o fim de uma fala e o começo da próxima
    corte = [0.0]
    for i in range(1, len(linhas)):
        e, s = fim[i - 1], ini[i]
        lo, hi = int(e / PASSO), int(s / PASSO)
        if hi <= lo: lo, hi = int((e + s) / 2 / PASSO) - 30, int((e + s) / 2 / PASSO) + 30
        lo = max(0, lo - 40); hi = min(nf, hi + 10)
        # o trecho de silêncio mais longo dentro da janela
        best, run, st = (0, None), 0, None
        for j in range(lo, hi):
            if sil[j]:
                if run == 0: st = j
                run += 1
                if run > best[0]: best = (run, (st, j))
            else: run = 0
        if best[1] is None: corte.append(((e + s) / 2, (e + s) / 2))
        else: corte.append((best[1][0] * PASSO, (best[1][1] + 1) * PASSO))
    corte.append((len(a) / SR, len(a) / SR))
    for i, (fid, _) in enumerate(linhas):
        if fid in pula: continue
        s_sil = corte[i][1] if i else 0.0                      # fim do silêncio antes
        e_sil = corte[i + 1][0]                                # começo do silêncio depois
        s0 = max(0.0, s_sil - 0.06); e0 = min(len(a) / SR, e_sil + 0.30)
        if i + 1 < len(linhas): e0 = min(e0, corte[i + 1][1] - 0.02)
        seg = a[int(s0 * SR):int(e0 * SR)].copy(); k = int(0.015 * SR)
        seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
        with wave.open(str(N / f"{fid}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
        print(f"  {fid}: {s0:6.2f}-{e0:6.2f}  {e0 - s0:4.1f}s", flush=True)


if __name__ == "__main__":
    arg = sys.argv[1:]; pula = ()
    if "--pula" in arg: k = arg.index("--pula"); pula = arg[k + 1].split(","); del arg[k:k + 2]
    for b in arg or ["abertura", "caso1", "caso2", "caso3", "caso4", "caso5", "caso6", "caso7", "fecho",
                     "ajustes", "ajustes2"]:
        print(b, flush=True); recortar(b, pula)
