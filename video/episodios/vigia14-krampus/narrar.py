"""Ep. 14 Krampus — narração do Vigia por seção do ROTEIRO.md (Gemini TTS, voz Algenib, painel/ferramentas/narrar_fluxo.py).
Direções de cena "*( … )*" viram parágrafo (respiro); "`[ … ]`" no começo da linha é tirado e o resto é lido.
Depois: Whisper (palavras com tempo) → /tmp/claude-0/kr/narracao/<sec>.json. Uso: python3 narrar.py [secao ...]"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
N = Path(os.environ.get("KR_TMP", "/tmp/claude-0/kr")) / "narracao"; N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
SECOES = {"gancho": "## GANCHO", "vigia": "## VIGIA", "c02": "## CARTÃO 2", "c03": "## CARTÃO 3", "c05": "## CARTÃO 5", "c09": "## CARTÃO 9",
          "c12": "## CARTÃO 12", "c16": "## CARTÃO 16", "c20": "## CARTÃO 20", "ultimo": "## O ÚLTIMO CARTÃO", "fecho": "## FECHO"}


def texto(secao):
    linhas = (AQUI / "ROTEIRO.md").read_text().split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith(SECOES[secao]))
    out = []; dentro = False
    for l in linhas[i + 1:]:
        if l.startswith("## ") or l.startswith("---"): break
        s = l.strip()
        if not s: continue
        if s.startswith("*(") or dentro:                       # direção de cena (mesmo quebrada em várias linhas)
            dentro = not s.rstrip().endswith(")*"); out.append(""); continue
        s = re.sub(r"^`\[[^\]]*\]`\s*", "", s)
        if not s or s.startswith(("`", "#", "|", "**", "- ")): continue
        if out and out[-1] and not re.search(r"[.!?:…\"”]$", out[-1]): out[-1] += " " + s   # linha quebrada no meio
        else: out.append(s)
    return re.sub(r"\n{2,}", "\n\n", "\n".join(out)).strip()


def palavras(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    m = WhisperModel("medium", compute_type="int8")
    seg, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]


if __name__ == "__main__":
    for sec in sys.argv[1:] or list(SECOES):
        t = texto(sec); (N / f"{sec}.txt").write_text(t)
        wav = N / f"{sec}.wav"
        if not wav.exists():
            subprocess.run([sys.executable, str(FERR), str(N / f"{sec}.txt"), str(wav)], check=True)
        js = N / f"{sec}.json"
        if not js.exists():
            js.write_text(json.dumps(palavras(wav), ensure_ascii=False))
        print("ok", sec, len(t.split()), "palavras", flush=True)
