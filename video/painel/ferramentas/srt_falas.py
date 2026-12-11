"""Legenda .srt a partir das falas de uma montagem (tempo de início de cada fala na timeline + texto do roteiro).
Os blocos de texto recebem o tempo real das palavras, medido pelo Whisper no próprio .wav da fala
(o texto vem do roteiro; o Whisper só dá o relógio). Uso como módulo:
  escrever(tempos, pasta_wav, saida)   tempos = [(inicio, duracao, id, texto), ...]"""
import numpy as np
import soundfile as sf

_m = None


def hms(t):
    h, r = divmod(max(0.0, t), 3600); m, s = divmod(r, 60); ms = min(999, int(round((s - int(s)) * 1000)))
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"


def blocos(t):
    out, cur = [], []
    for w in t.split():
        cur.append(w); s = " ".join(cur)
        if w.endswith((".", "?", "!", '."')) or len(s) >= 38 or (w.endswith((",", ":", ";", "…")) and len(cur) >= 3):
            out.append(cur); cur = []
    if cur: out.append(cur)
    m = []
    for b in out:
        if m and (len(" ".join(b)) < 14 or len(" ".join(m[-1])) < 14) and len(" ".join(m[-1] + b)) <= 46: m[-1] = m[-1] + b
        else: m.append(b)
    return m


def palavras(wav):
    global _m
    if _m is None:
        from faster_whisper import WhisperModel
        _m = WhisperModel("small", compute_type="int8")
    a, sr = sf.read(str(wav), dtype="float32", always_2d=True); a = a.mean(1)
    if sr != 16000: a = np.interp(np.arange(int(len(a) * 16000 / sr)) * sr / 16000, np.arange(len(a)), a).astype(np.float32)
    ws = [w for s in _m.transcribe(a, language="pt", word_timestamps=True)[0] for w in s.words]
    return [(w.start, w.end) for w in ws]


def escrever(tempos, pasta, saida):
    srt, n = [], 0
    for t0, d, fid, tx in tempos:
        bs = blocos(tx); nt = sum(len(b) for b in bs)
        try: ws = palavras(f"{pasta}/{fid}.wav")
        except Exception: ws = []
        i = 0
        for b in bs:
            j = i + len(b)
            if len(ws) >= 2:              # posição da palavra no roteiro → palavra ouvida na mesma proporção
                a = ws[min(len(ws) - 1, round(i * len(ws) / nt))][0]
                e = ws[min(len(ws) - 1, max(0, round(j * len(ws) / nt) - 1))][1]
            else:
                a, e = d * i / nt, d * j / nt
            n += 1; srt.append(f"{n}\n{hms(t0 + a)} --> {hms(t0 + max(e, a + 0.6))}\n{' '.join(b)}\n"); i = j
    open(saida, "w").write("\n".join(srt))
    return n
