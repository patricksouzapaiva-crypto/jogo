"""Junji Ito (O Vigia #15) — narração do Vigia (Gemini TTS, voz Algenib, painel/ferramentas/narrar_fluxo.py).
Lida em 6 BLOCOS (a cota grátis do Gemini é de ~10 pedidos por dia), cada bloco = algumas seções do ROTEIRO.md.
Tira as marcações: `[CENA…]`/`[REAL…]` (o resto da linha é lido), *(direções)*, ⚠️ e notas; "**PISTA 1 — X**" vira
"Pista um. X." Depois: Whisper (palavras com tempo) → /tmp/claude-0/sorria/narracao/<bloco>.json.
Uso: python3 narrar.py [bloco ...]   (sem argumento: todos os que faltam)"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
N = Path(os.environ.get("JI_TMP", "/tmp/claude-0/ji")) / "narracao"; N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
BLOCOS = {"b1_abertura": ["## GANCHO", "## VIGIA", "## QUEM É JUNJI ITO"],
          "b2_janela": ["## 1. A JANELA"],
          "b3_montanha": ["## 2. A MONTANHA"],
          "b4_outras": ["## 3. AS OUTRAS", "## O QUE ELE TEM MEDO"],
          "b5_tomie1": ["## 4. A OBSESSÃO", "### A PRIMEIRA MORTE", "### AS REGRAS"],
          "b6_tomie2": ["### O RIM", "### A FOTOGRAFIA", "### O PINTOR", "### ATÉ ONDE VAI"],
          "b7_fecho": ["### O QUE É A TOMIE", "## FECHO"]}
NUM = {"1": "um", "2": "dois", "3": "três", "4": "quatro", "5": "cinco", "6": "seis", "7": "sete"}


def secao(cab):
    linhas = (AQUI / "ROTEIRO.md").read_text().split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith(cab))
    out, dentro, com = [], False, False
    for l in linhas[i + 1:]:
        if l.startswith("#") or l.startswith("---"): break
        s = l.strip()
        if not s: continue
        if s.startswith("<!--") or com:
            com = "-->" not in s; continue
        if s.startswith("*(") or dentro:
            dentro = not s.endswith(")*"); out.append(""); continue
        m = re.fullmatch(r"\*\*PISTA (\d) — (.+)\*\*", s)
        if m: out += ["", f"Pista {NUM[m.group(1)]}. {m.group(2).capitalize()}."]; continue
        s = re.sub(r"`\[[^\]]*\]`\s*", "", s); s = re.sub(r"⚠️.*$", "", s).strip()
        if not s or s.startswith(("`", "|", "**", "- ", "<!--")): continue
        if out and out[-1] and not re.search(r"[.!?:…\"”]$", out[-1]): out[-1] += " " + s
        else: out.append(s)
    return "\n".join(out)


def texto(bloco):
    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(secao(c) for c in BLOCOS[bloco])).strip()


def palavras(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    m = WhisperModel("medium", compute_type="int8")
    seg, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]


if __name__ == "__main__":
    for b in sys.argv[1:] or list(BLOCOS):
        t = texto(b); (N / f"{b}.txt").write_text(t)
        wav = N / f"{b}.wav"
        if not wav.exists():
            r = subprocess.run([sys.executable, str(FERR), str(N / f"{b}.txt"), str(wav)])
            if r.returncode: print("FALHOU", b, flush=True); continue
        js = N / f"{b}.json"
        if not js.exists(): js.write_text(json.dumps(palavras(wav), ensure_ascii=False))
        print("ok", b, len(t.split()), "palavras", flush=True)
