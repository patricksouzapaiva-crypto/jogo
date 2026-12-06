"""Narração da prévia (voz do Vigia, Algenib) no modelo mais leve do Gemini (flash-lite-tts): um pedido por bloco,
Whisper dá o tempo de cada palavra e o áudio é cortado em uma fala por arquivo (<id>.wav), alinhando as palavras
do texto com as ouvidas (difflib). Uso: python3 narrar.py [bloco ...]"""
import base64, difflib, io, json, os, re, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np, requests

sys.path.insert(0, str(Path(__file__).parent))
from falas import BLOCOS

# Falas reescritas em blocos já gravados (as transições que citavam os casos trocados) saem num pedido só.
TODAS = {i: t for v in BLOCOS.values() for i, t in v}
BLOCOS = dict(BLOCOS, trocas=[(i, TODAS[i]) for i in ("b11", "e12", "z1")],
              trocas2=[(i, TODAS[i]) for i in ("f6",)],
              trocas3=[(i, TODAS[i]) for i in ("d1",)])

N = Path(os.environ.get("ABRIGO_TMP", "/tmp/claude-0/abrigo/previa")) / "narracao"; N.mkdir(parents=True, exist_ok=True)
MODELO = os.environ.get("MODELO", "gemini-3.8-flash-lite-tts")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"


def tts(texto, saida):
    corpo = {"contents": [{"parts": [{"text": texto}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {
                 "prebuiltVoiceConfig": {"voiceName": os.environ.get("VOZ", "Algenib")}}}}}
    r = requests.post(URL, headers={"x-goog-api-key": "proxy"}, json=corpo, timeout=600)
    if r.status_code != 200:
        print(r.status_code, r.text[:400]); return False
    p = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    b, mt = base64.b64decode(p["data"]), p["mimeType"]
    taxa = int(mt.split("rate=")[1].split(";")[0]) if "rate=" in mt else 24000
    if "wav" in mt:
        w = wave.open(io.BytesIO(b)); taxa = w.getframerate(); b = w.readframes(w.getnframes())
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(b)
    return True


def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def ler(wav):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "24000", "-f", "f32le", "-"],
                          capture_output=True, check=True).stdout


def palavras(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    m = WhisperModel("small", compute_type="int8")
    seg, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]


def cortar(bloco):
    wav = N / f"{bloco}.wav"; ws = palavras(wav)
    (N / f"{bloco}.json").write_text(json.dumps(ws, ensure_ascii=False))
    a = np.frombuffer(ler(wav), np.float32); sr = 24000
    texto, dono = [], []
    for i, (_, t) in enumerate(BLOCOS[bloco]):
        for p in t.split():
            if norm(p): texto.append(norm(p)); dono.append(i)
    ouv = [norm(w[0]) for w in ws]
    mapa = {}
    for blk in difflib.SequenceMatcher(None, texto, ouv, autojunk=False).get_matching_blocks():
        for k in range(blk.size): mapa[blk.a + k] = blk.b + k
    linhas = BLOCOS[bloco]; ini, fim = [], []
    for i in range(len(linhas)):
        idx = [mapa[j] for j in range(len(texto)) if dono[j] == i and j in mapa]
        ini.append(ws[min(idx)][1] if idx else None); fim.append(ws[max(idx)][2] if idx else None)
    for i, (fid, _) in enumerate(linhas):
        s = ini[i] if ini[i] is not None else (fim[i - 1] if i else 0)
        e = fim[i] if fim[i] is not None else (ini[i + 1] if i + 1 < len(linhas) and ini[i + 1] else len(a) / sr)
        s0 = max(0, s - 0.12); e0 = e + 0.25
        if i + 1 < len(linhas) and ini[i + 1] is not None: e0 = min(e0, (e + ini[i + 1]) / 2)
        if i and fim[i - 1] is not None: s0 = max(s0, (fim[i - 1] + s) / 2)
        seg = a[int(s0 * sr):int(e0 * sr)].copy()
        f = int(0.02 * sr); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        with wave.open(str(N / f"{fid}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
        print(f"  {fid}: {e0 - s0:5.1f}s" + ("" if ini[i] is not None else "  (sem alinhamento)"), flush=True)


if __name__ == "__main__":
    for b in sys.argv[1:] or list(BLOCOS):
        wav = N / f"{b}.wav"
        if not wav.exists():
            t = "\n\n".join(x for _, x in BLOCOS[b])
            if not tts(t, wav): print("FALHOU", b, flush=True); continue
        cortar(b); print("ok", b, flush=True)
