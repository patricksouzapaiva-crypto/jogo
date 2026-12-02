"""Contos do Abrigo #1 (kaidan) — narração do Vigia, calma e baixa (02/12). Copiado do narrar.py do Junji Ito (O Vigia #15) (Gemini TTS, voz Algenib, painel/ferramentas/narrar_fluxo.py).
Lida em 6 BLOCOS (a cota grátis do Gemini é de ~10 pedidos por dia), cada bloco = algumas seções do ROTEIRO.md.
Tira as marcações: `[CENA…]`/`[REAL…]` (o resto da linha é lido), *(direções)*, ⚠️ e notas; "**PISTA 1 — X**" vira
"Pista um. X." Depois: Whisper (palavras com tempo) → /tmp/claude-0/sorria/narracao/<bloco>.json.
Uso: python3 narrar.py [bloco ...]   (sem argumento: todos os que faltam)"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
N = Path("/tmp/claude-0/kaidan/narracao"); N.mkdir(parents=True, exist_ok=True)
FERR = AQUI.parents[1] / "painel" / "ferramentas" / "narrar_fluxo.py"
BLOCOS = {"b1_mujina": ["## ABERTURA", "## 1. O ROSTO LISO"],
          "b2_yukionna": ["## 2. A MULHER DA NEVE"],
          "b3_rokurokubi": ["## 3. AS CABEÇAS QUE VOAM"],
          "b4_hoichi": ["## 4. O TOCADOR SEM ORELHAS"],
          "b5_okiku": ["## 5. OS NOVE PRATOS", "## FECHO"]}
# a instrução de estilo: gravada ANTES do texto e cortada depois (o Gemini lê em voz alta, mas narra o resto nesse tom)
ESTILO = "Fale como quem conta um segredo antes de dormir: voz baixa, calma, lenta, quase sussurrando, com pausas longas."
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


def cortar_estilo(bruto, saida, texto_bloco):
    """tira a instrução lida em voz alta: acha, nos primeiros 25 s, onde começam as 3 primeiras palavras do bloco
    (por semelhança, a transcrição erra) e corta 0,2 s antes"""
    import difflib, re, unicodedata, soundfile as sf
    nz = lambda w: re.sub(r"[^\w]", "", "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn"))
    alvo = [nz(w) for w in texto_bloco.split()[:4]]
    ws = palavras(bruto); cands = [i for i, w in enumerate(ws) if w[1] < 25]
    k = max(cands, key=lambda i: (difflib.SequenceMatcher(None, alvo, [nz(w[0]) for w in ws[i:i + 4]]).ratio(), -i))
    ini = max(0.0, ws[k][1] - 0.2); y, sr = sf.read(str(bruto)); y = y[int(ini * sr):]
    f = int(0.04 * sr); y[:f] *= np.linspace(0, 1, f) if y.ndim == 1 else np.linspace(0, 1, f)[:, None]
    sf.write(str(saida), y, sr)
    print(f"  corte em {ini:.2f}s: '{' '.join(w[0] for w in ws[k:k + 4])}'", flush=True)
    return [(w, round(a - ini, 2), round(b - ini, 2)) for w, a, b in ws[k:]]


if __name__ == "__main__":
    ALVO = float(os.environ.get("ALVO", "0.5"))     # tom mediano (semitons sobre 100 Hz) da amostra aprovada do Vigia calmo
    for b in sys.argv[1:] or list(BLOCOS):
        t = texto(b); (N / f"{b}.txt").write_text(ESTILO + "\n\n" + t)
        wav, bruto = N / f"{b}.wav", N / f"{b}_bruto.wav"
        if not wav.exists() and not bruto.exists():
            r = subprocess.run([sys.executable, str(FERR.parent / "melhor_tomada.py"), str(N / f"{b}.txt"), str(bruto),
                                "--alvo", str(ALVO), "--n", "2", "--tol", "0.6"])
            if r.returncode or not bruto.exists(): print("FALHOU", b, flush=True); continue
        if not wav.exists():
            (N / f"{b}.json").write_text(json.dumps(cortar_estilo(bruto, wav, t), ensure_ascii=False))
        print("ok", b, len(t.split()), "palavras", flush=True)
