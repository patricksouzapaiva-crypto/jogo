"""A Praga da Dança (O Vigia #21) — narração v4 (15/12). Gemini TTS, voz Algenib, painel/ferramentas/narrar_fluxo.py.

Na v3 a voz mudou umas três vezes (timbre mais brilhante nos blocos 2–3, tom caindo no fim da teoria). Agora:
  - 8 blocos menores (blocos longos "escorregam" no fim);
  - do 2º bloco em diante o TTS recebe as 3 últimas frases do bloco anterior antes do texto (QUALIDADE.md › Voz),
    e o Whisper acha onde o bloco começa de verdade pra cortar o que sobra;
  - até `TOMADAS` gravações por bloco, fica a de tom mediano mais perto de ALVO (semitons sobre 100 Hz, medido no
    gancho da v3). O áudio NUNCA tem o tom alterado.
Saída: /tmp/claude-0/v21/narracao4/<bloco>.wav/.json/.txt
Uso: python3 narrar.py [bloco ...]   (sem argumento: todos os que faltam)"""
import json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
N = Path(os.environ.get("V21_TMP", "/tmp/claude-0/v21")) / "narracao4"; N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
BLOCOS = {"n1_gancho": ["### 1. Gancho"],
          "n1b_cidade": ["### 2. Uma cidade"],
          "n2_troffea": ["### 3. Frau Troffea", "### 4. O contágio"],
          "n3_cura": ["### 5. A cura", "### 6. Quantos"],
          "n4_silencio": ["### 7. O silêncio"],
          "n5_explica": ["### 8. O que foi"],
          "n6_teoria": ["### 9. A nossa teoria"],
          "n7_fecho": ["### 10. Fecho"]}
ALVO, TOL, TOMADAS = 0.44, 0.5, 2          # alvo = tom do gancho escolhido (15/12)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


def secao(cab):
    linhas = (AQUI / "ROTEIRO.md").read_text().split("\n")
    i = next(k for k, l in enumerate(linhas) if l.startswith(cab))
    out = []
    for l in linhas[i + 1:]:
        if l.startswith("#") or l.startswith("---"): break
        s = re.sub(r"`\[[^\]]*\]`\s*", "", l.strip())
        if not s or s.startswith(("*(", "`", "|", "**", "- ", "<!--", ">")): continue
        out.append(s)
    return "\n\n".join(out)


def texto(bloco):
    return "\n\n".join(secao(c) for c in BLOCOS[bloco]).strip()


def tom(wav):
    import parselmouth
    p = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=350); f0 = p.selected_array["frequency"]
    return float(np.median(12 * np.log2(f0[f0 > 0] / 100)))


_M = None


def palavras(wav):
    global _M
    from faster_whisper import WhisperModel
    _M = _M or WhisperModel("small", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    seg, _ = _M.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]


def gravar(entrada, saida):
    for tent in range(3):
        r = subprocess.run([sys.executable, str(FERR), str(entrada), str(saida)], capture_output=True, text=True,
                           env={**os.environ, "VOZ": "Algenib"})
        if not r.returncode and saida.exists(): return True
        print("   falhou:", (r.stdout + r.stderr).strip().splitlines()[-2:], flush=True)
        if "429" in r.stdout + r.stderr or "RESOURCE_EXHAUSTED" in r.stdout + r.stderr: return False
        __import__("time").sleep(20)
    return False


def cortar_contexto(bruto, txt, saida, entrada_ctx=""):
    """acha as 4 primeiras palavras do bloco no áudio e corta o contexto antes delas"""
    import difflib
    ws = palavras(bruto); alvo = norm(txt).split()[:5]; ini = None
    for L in (4, 3, 2):
        ini = next((ws[i][1] for i in range(len(ws) - L + 1) if [norm(w[0]).strip() for w in ws[i:i + L]] == alvo[:L]), None)
        if ini is not None: break
    if ini is None:     # 15/12: o Whisper escreve números ("500") e troca palavras — busca aproximada por letras
        ctx = len(norm(entrada_ctx).split()) if entrada_ctx else 0
        notas = [(difflib.SequenceMatcher(None, " ".join(alvo), " ".join(norm(w[0]).strip() for w in ws[i:i + 5])).ratio(), i)
                 for i in range(max(0, int(ctx * 0.6)), len(ws))]
        r, i = max(notas)
        if r >= 0.55: ini = ws[i][1]; print(f"   começo aproximado ({r:.2f}): {' '.join(w[0] for w in ws[i:i + 6])}", flush=True)
    if ini is None: raise SystemExit(f"não achei o começo ({' '.join(alvo)}): {' '.join(w[0] for w in ws[:40])}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, ini - 0.12):.2f}", "-i", str(bruto),
                    "-af", "afade=t=in:d=0.03", str(saida)], check=True)


if __name__ == "__main__":
    nomes = list(BLOCOS)
    for b in sys.argv[1:] or nomes:
        wav = N / f"{b}.wav"; t = texto(b); (N / f"{b}.txt").write_text(t)
        if not wav.exists():
            k = nomes.index(b); entrada = N / f"{b}_entrada.txt"
            if k:
                ant = re.split(r"(?<=[.?!…])\s+", texto(nomes[k - 1]).replace("\n\n", " "))
                entrada.write_text(" ".join(ant[-3:]) + "\n\n" + t + "\n")
            else: entrada.write_text(t + "\n")
            tomadas = []
            for j in range(1, TOMADAS + 1):
                bruto = N / f"{b}_t{j}_bruto.wav"; tj = N / f"{b}_t{j}.wav"
                if not tj.exists():
                    if not bruto.exists() and not gravar(entrada, bruto): print("PAROU (cota?)", b, flush=True); break
                    if k: cortar_contexto(bruto, t, tj, entrada.read_text().split("\n\n")[0])
                    else: shutil.copy(bruto, tj)
                v = tom(tj); tomadas.append((abs(v - ALVO), v, tj)); print(f"  {b} tomada {j}: {v:+.2f} st", flush=True)
                if abs(v - ALVO) <= TOL: break
            if not tomadas: sys.exit(1)
            d, v, melhor = min(tomadas); shutil.copy(melhor, wav); print(f"  {b}: fica {melhor.name} ({v:+.2f} st)", flush=True)
        js = N / f"{b}.json"
        if not js.exists(): js.write_text(json.dumps(palavras(wav), ensure_ascii=False))
        print("ok", b, len(t.split()), "palavras", flush=True)
