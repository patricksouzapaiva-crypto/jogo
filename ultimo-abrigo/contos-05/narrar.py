"""Contos do Abrigo #5 — narração do Vigia. Mesmo processo do #1 e do #2 (contos-02/narrar.py):
Gemini TTS, voz Algenib, instrução de estilo gravada antes e cortada, nunca mexer no tom (melhor_tomada escolhe a tomada).
5 blocos (a cota grátis é ~10 pedidos/dia por modelo). O FECHO é gravado à parte (fecho/narrar_fecho.py).
Saída: /tmp/claude-0/contos5/narr/<bloco>.wav + <bloco>.json (palavras com tempo).
Uso: python3 narrar.py [bloco ...]   (sem argumento: todos os que faltam)"""
import json, os, re, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).parent; RAIZ = AQUI.parents[1]
K1 = RAIZ / "video" / "episodios" / "contos01-kaidan"; FERR = RAIZ / "video" / "painel" / "ferramentas"
sys.path.insert(0, str(K1))
import narrar as n1  # noqa: E402

n1.AQUI = AQUI                      # secao() lê AQUI/ROTEIRO.md
N = Path("/tmp/claude-0/contos5/narr"); N.mkdir(parents=True, exist_ok=True)
BLOCOS = {"b1_tsukumogami": ["## ABERTURA", "## 1. OS TSUKUMOGAMI"],
          "b2_espelho": ["## 2. O ESPELHO E O SINO"],
          "b3_furisode": ["## 3. O QUIMONO DAS MANGAS LONGAS"],
          "b4_kwashin": ["## 4. A PINTURA DE KWASHIN KOJI"],
          "b5_sandalias": ["## 5. AS SANDÁLIAS QUE CANTAVAM"]}


def texto(bloco):
    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(n1.secao(c) for c in BLOCOS[bloco])).strip()


if __name__ == "__main__":
    ALVO = float(os.environ.get("ALVO", "0.5"))
    for b in [a for a in sys.argv[1:] if not a.startswith("--")] or list(BLOCOS):
        t = texto(b); (N / f"{b}.txt").write_text(n1.ESTILO + "\n\n" + t)
        wav, bruto = N / f"{b}.wav", N / f"{b}_bruto.wav"
        if "--so-texto" in sys.argv: continue
        if not wav.exists() and not bruto.exists():
            r = subprocess.run([sys.executable, str(FERR / "melhor_tomada.py"), str(N / f"{b}.txt"), str(bruto),
                                "--alvo", str(ALVO), "--n", "2", "--tol", "0.6"])
            if r.returncode or not bruto.exists(): print("FALHOU", b, flush=True); continue
        if not wav.exists():
            (N / f"{b}.json").write_text(json.dumps(n1.cortar_estilo(bruto, wav, t), ensure_ascii=False))
        print("ok", b, len(t.split()), "palavras", flush=True)
