"""Smile Dog — narração do Vigia por seção do ROTEIRO.md (Gemini TTS, voz Algenib, via painel/ferramentas/narrar_fluxo.py).
Sem instrução de estilo no texto (o Gemini lê a instrução em voz alta). Cada [pausa] vira parágrafo (respiro maior).
O GANCHO reaproveita a gravação aprovada no exemplo (SD/gancho_bruto.wav).
Depois de gravar: transcreve com o Whisper (palavras com tempo) → SD/narracao/<sec>.json, para a montagem achar
cada frase. Uso: python3 narrar.py [secao ...]"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
SD = Path(os.environ.get("SD_TMP", "/tmp/claude-0/sd")); N = SD / "narracao"; N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
SECOES = {"vigia": "## O VIGIA", "mary": "## ARQUIVO 1", "regra": "## ARQUIVO 2", "versoes": "## ARQUIVO 3",
          "ataque": "## ARQUIVO 4", "noite4": "## NOITE 4", "smile": "## ARQUIVO 5", "fecho": "## FECHO"}


def texto(secao):
    linhas = (AQUI / "ROTEIRO.md").read_text().split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith(SECOES[secao]))
    out = []
    for l in linhas[i + 1:]:
        if l.startswith("## ") or l.startswith("---"): break
        s = l.strip()
        if not s: continue
        if s.startswith("`[pausa") or s.startswith("`TELA") or s.startswith("`["): out.append(""); continue
        if s.startswith(("`", "#", "|", "**", "- ")): continue
        out.append(s)
    t = "\n".join(out)
    t = re.sub(r"\n{2,}", "\n\n", t).strip()
    return t.replace("smile ponto jpg", "smile ponto jota pê gê")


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
