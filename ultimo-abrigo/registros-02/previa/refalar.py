"""Regrava falas avulsas (um pedido de TTS por fala, sem corte por alinhamento): apara o silêncio pelas bordas,
confere com o Whisper e tenta de novo (até 4 vezes) se a fala ouvida não bater com o texto.
Uso: python3 refalar.py id [id ...]"""
import difflib, re, shutil, sys, wave
import numpy as np
from narrar import TODAS, N, norm, tts

NUM = {"um": "1", "uma": "1", "dois": "2", "tres": "3", "quatro": "4", "cinco": "5", "seis": "6", "sete": "7",
       "nove": "9", "quinze": "15", "pra": "para", "pro": "para", "ta": "esta", "to": "estou"}


def toks(s):
    out = []
    for p in s.split():
        n = norm(p)
        if n: out.append(NUM.get(n, n))
    return out


_m = None


def ouvir(a, sr):
    global _m
    from faster_whisper import WhisperModel
    if _m is None: _m = WhisperModel("small", compute_type="int8")
    a16 = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    seg, _ = _m.transcribe(a16, language="pt")
    return " ".join(s.text.strip() for s in seg)


def aparar(a, sr):
    f = int(0.02 * sr); n = len(a) // f
    env = np.sqrt((a[:n * f].reshape(n, f) ** 2).mean(1)); lim = env.max() * 0.03
    on = np.where(env > lim)[0]
    s = max(0, on[0] * f - int(0.12 * sr)); e = min(len(a), (on[-1] + 1) * f + int(0.35 * sr))
    seg = a[s:e].copy(); k = int(0.015 * sr)
    seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
    return seg


def refazer(fid):
    alvo = N / f"{fid}.wav"; tmp = N / f"_{fid}.wav"; melhor = None
    for tent in range(4):
        if not tts(TODAS[fid], tmp): continue
        w = wave.open(str(tmp)); sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; w.close()
        seg = aparar(a, sr); ouv = ouvir(seg, sr)
        r = difflib.SequenceMatcher(None, toks(TODAS[fid]), toks(ouv), autojunk=False).ratio()
        print(f"  {fid} tentativa {tent + 1}: r={r:.2f}  «{ouv}»", flush=True)
        if melhor is None or r > melhor[0]: melhor = (r, seg, sr)
        if r >= 0.95: break
    r, seg, sr = melhor
    if not (N / f"{fid}_v1.wav").exists(): shutil.copy(alvo, N / f"{fid}_v1.wav")
    with wave.open(str(alvo), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    tmp.unlink(missing_ok=True)
    print(f"ok {fid} r={r:.2f} {len(seg) / sr:.1f}s", flush=True)


if __name__ == "__main__":
    for f in sys.argv[1:]: refazer(f)
