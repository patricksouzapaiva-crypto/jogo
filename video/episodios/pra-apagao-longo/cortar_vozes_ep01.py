"""corta cada fala alinhando as palavras do roteiro com as ouvidas (difflib): erros do Whisper não quebram o corte"""
import json, re, subprocess, sys, unicodedata, difflib
import numpy as np, soundfile as sf
sys.path.insert(0, "."); src = open("vozes_ep01.py").read().split("def chamar")[0]; ns = {}; exec(src, ns)
D = ns["D"]
nz = lambda t: re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()).split()
from faster_whisper import WhisperModel
M = WhisperModel("small", compute_type="int8")
def ouvir(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    seg, _ = M.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    out = []
    for s in seg:
        for w in s.words:
            for t in nz(w.word) or [""]: out.append((t, w.start, w.end))
    return out
rel = {}
for papel, (voz, _, falas) in ns["PAPEIS"].items():
    x, sr = sf.read(str(D / f"bruto_{papel}.wav")); x = x if x.ndim == 1 else x.mean(1)
    ws = ouvir(D / f"bruto_{papel}.wav"); H = [w[0] for w in ws]
    S, dono = [], []
    for i, f in enumerate(falas):
        for t in nz(f): S.append(t); dono.append(i)
    sm = difflib.SequenceMatcher(None, S, H, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): m[a + k] = b + k
    ini = []
    for i in range(len(falas)):
        idx = [k for k in range(len(S)) if dono[k] == i and k in m]
        prim = dono.index(i)
        ini.append((m[idx[0]], m[idx[-1]], idx[0] == prim) if idx else None)
    rel[papel] = []
    for i, r in enumerate(ini):
        if r is None: print("!!", papel, i + 1); continue
        a = ws[r[0]][1] - 0.15; b = ws[r[1]][2] + 0.3
        prox = next((q for q in ini[i + 1:] if q), None)
        if prox: b = min(b, ws[prox[0]][1] - 0.08)
        ant = ini[i - 1] if i else None
        if ant: a = max(a, ws[ant[1]][2] + 0.05) if r[2] else ws[ant[1]][2] + 0.05
        if not r[2]:   # a 1ª palavra não foi reconhecida: começa logo depois da fala anterior e pula o silêncio
            e = np.abs(x[int(a * sr): int(b * sr)]); thr = e.max() * 0.08; a += max(0, np.argmax(e > thr) / sr - 0.12)
        a = max(0, a); seg = x[int(a * sr): int(b * sr)].copy()
        f = int(.01 * sr); g = int(.06 * sr); seg[:f] *= np.linspace(0, 1, f); seg[-g:] *= np.linspace(1, 0, g)
        sf.write(str(D / f"fala_{papel}_{i + 1:02d}.wav"), seg, sr)
        ouv = " ".join(H[r[0]:r[1] + 1]); cob = len([k for k in range(len(S)) if dono[k] == i and k in m]) / len([k for k in range(len(S)) if dono[k] == i])
        rel[papel].append({"n": i + 1, "dur": round(b - a, 2), "roteiro": falas[i], "ouvido": ouv, "acerto": round(cob, 2)})
        print(f"{papel} {i + 1:02d} {b - a:5.1f}s {cob:4.0%} | {ouv[:95]}")
json.dump(rel, open(D / "conferencia.json", "w"), ensure_ascii=False, indent=1)
