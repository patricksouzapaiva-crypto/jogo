"""O Vigia #22 — A Confissão (Freddy). Narração em duas vozes, Gemini TTS (painel/ferramentas/narrar_fluxo.py).

Vozes aprovadas (28/12): VIGIA = Algenib, AFTON = Orus. As duas recebem SÓ o texto (sem instrução de estilo: com
instrução a voz fica teatral, "de IA"). O tom NUNCA é alterado; o filtro de fita do Afton entra só na mixagem.
Cota grátis ~10 pedidos/dia, então os trechos vão agrupados:
  - AFTON: 2 gravações (fitas 1–4 e 5–7);
  - VIGIA: 4 blocos; do 2º em diante o TTS recebe as 3 últimas frases do bloco anterior (QUALIDADE.md › Voz).
Depois o Whisper acha o começo de cada trecho e corta. Saída: previas/vigia22/narracao/<voz>_<hora>.wav (+ .json palavras)
Uso: python3 narrar.py [grupo ...]   grupos: A1 A2 V1 V2 V3 V4 V5 (sem argumento: os que faltam)"""
import difflib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
N = Path(os.environ.get("V22_NARR", AQUI.parents[2] / "previas" / "vigia22" / "narracao")); N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
VOZ = {"AFTON": "Orus", "VIGIA": "Algenib"}
GRUPOS = {"A1": ("AFTON", ["00h", "01h", "02h", "03h"]), "A2": ("AFTON", ["04h", "05h", "06h"]),
          "V1": ("VIGIA", ["00h", "01h"]), "V2": ("VIGIA", ["02h"]), "V3": ("VIGIA", ["03h"]),
          "V4": ("VIGIA", ["04h"]), "V5": ("VIGIA", ["05h", "06h"])}   # v2 (29/12): roteiro maior, blocos menores
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())
TROCAS = {"8 bits": "oito bits"}


def trechos():
    """{(voz, hora): texto} na ordem do roteiro; uma hora pode ter 2 trechos do Vigia (antes/depois da fita 7)"""
    out, voz, hora = {}, None, None
    for l in (AQUI / "ROTEIRO.md").read_text().split("\n"):
        m = re.match(r"## (\d\d)h\d\d", l)
        if m: hora, voz = m.group(1) + "h", None; continue
        if l.startswith("## "): hora = None; continue
        if hora is None: continue
        if l.startswith("**AFTON"): voz = "AFTON"; continue
        if l.startswith("**VIGIA"): voz = "VIGIA"; continue
        s = re.sub(r"`\[[^\]]*\]`\s*", "", l.strip())
        if not voz or not s or s.startswith(("`", "|", "**", "- ", ">", "---")): continue
        for a, b in TROCAS.items(): s = s.replace(a, b)
        k = (voz, hora)
        if voz == "VIGIA" and hora == "06h" and ("AFTON", "06h") in out: k = ("VIGIA", "06h_fim")
        out.setdefault(k, []).append(s)
    return {k: "\n".join(v) for k, v in out.items()}


_M = None
def palavras(wav):
    global _M
    from faster_whisper import WhisperModel
    _M = _M or WhisperModel("small", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    seg, _ = _M.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]


def achar(ws, txt, depois=0.0):
    alvo = " ".join(norm(txt).split()[:6]); melhor = (0, None)
    for i, w in enumerate(ws):
        if w[1] < depois: continue
        r = difflib.SequenceMatcher(None, alvo, " ".join(norm(x[0]).strip() for x in ws[i:i + 6])).ratio()
        if r > melhor[0]: melhor = (r, w[1])
    if melhor[0] < 0.55: raise SystemExit(f"não achei: {alvo} (melhor {melhor[0]:.2f})")
    return melhor[1]


def tom(wav):
    import parselmouth
    p = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=50, pitch_ceiling=350); f0 = p.selected_array["frequency"]
    return float(np.median(12 * np.log2(f0[f0 > 0] / 100)))


def gravar(voz, entrada, saida):
    r = subprocess.run([sys.executable, str(FERR), str(entrada), str(saida)], capture_output=True, text=True,
                       env={**os.environ, "VOZ": VOZ[voz]})
    if r.returncode or not saida.exists():
        print("   falhou:", (r.stdout + r.stderr).strip().splitlines()[-3:], flush=True); return False
    return True


if __name__ == "__main__":
    T = trechos(); nomes = list(GRUPOS)
    for g in sys.argv[1:] or nomes:
        voz, horas = GRUPOS[g]
        chaves = [k for k in T if k[0] == voz and k[1][:3] in horas]
        if all((N / f"{voz}_{k[1]}.wav").exists() for k in chaves): print("já tem", g); continue
        sep = "\n\n...\n\n" if voz == "AFTON" else "\n\n"
        texto = sep.join(T[k] for k in chaves); ctx = ""
        k0 = nomes.index(g)
        if voz == "VIGIA" and g != "V1":
            ant = [k for k in T if k[0] == "VIGIA" and k[1][:3] in GRUPOS[nomes[k0 - 1]][1]]
            ctx = " ".join(re.split(r"(?<=[.?!…])\s+", T[ant[-1]].replace("\n", " "))[-3:])
        entrada = N / f"{g}_entrada.txt"; entrada.write_text((ctx + "\n\n" if ctx else "") + texto + "\n")
        bruto = N / f"{g}_bruto.wav"
        if not bruto.exists() and not gravar(voz, entrada, bruto): print("PAROU (cota?)", g); sys.exit(1)
        ws = palavras(bruto); dur = ws[-1][2] + 0.6
        inis, t0 = [], (achar(ws, texto) if ctx else 0.0)
        for k in chaves: t0 = achar(ws, T[k], t0 if not inis else t0 + 0.5); inis.append(t0)
        for i, k in enumerate(chaves):
            a = max(0, inis[i] - 0.15); b = (inis[i + 1] - 0.2) if i + 1 < len(chaves) else dur
            out = N / f"{voz}_{k[1]}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-to", f"{b:.2f}", "-i", str(bruto),
                            "-af", "afade=t=in:d=0.03,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.3",
                            str(out)], check=True)
            (N / f"{voz}_{k[1]}.json").write_text(json.dumps(palavras(out), ensure_ascii=False))
            (N / f"{voz}_{k[1]}.txt").write_text(T[k])
            print(f"ok {voz}_{k[1]}: {b - a:.1f}s, {len(T[k].split())} palavras, tom {tom(out):+.2f} st", flush=True)
