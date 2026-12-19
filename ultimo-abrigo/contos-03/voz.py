"""Contos do Abrigo #3 — a linha do tempo do episódio (19/12; cópia do contos-02/voz.py, aprovado no #2). Mesmo princípio do #1 (contos01-kaidan/voz.py):
NÃO se mexe na voz; a calma vem dos RESPIROS (silêncio a mais depois de cada frase, maior nas reticências e nos
fins de parágrafo; *(pausa)* do roteiro vira +2,5 s).
Entre as falas entram as PEÇAS já aprovadas (vídeo com som próprio):
  inverno → ABERTURA (Vigia, K00a + sala das velas parada) → livro abrindo (abertura, 41,4 s) → conto 1 → transição 1→2 (17 s) → conto 2
  → … → conto 5 → encerramento (17 s) → sala das cem velas 90 → 85 + fecho do Vigia.
Saída em /tmp/claude-0/contos3/ep/: voz.wav (só as falas, silêncio nas peças), palavras.json [(palavra, ini, fim,
seção)], linha.json [{tipo: fala|peca, nome, ini, fim, arquivo?}].
Uso: python3 voz.py"""
import json, re, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

N = Path("/tmp/claude-0/contos3/narr"); SAI = Path("/tmp/claude-0/contos3/ep"); SAI.mkdir(parents=True, exist_ok=True)
PRV = Path("/tmp/claude-0/contos3/pecas")          # peças do #3 (vídeo sem som: o som entra no montar.py)
INICIO = 5.0                                   # inverno antes da 1ª palavra
FRASE, RETIC, PARAGRAFO, PAUSA = 0.75, 1.1, 1.4, 2.5
ANTES, DEPOIS = 2.0, 1.2                       # respiro da voz antes de uma peça / depois dela
CORTE_ABERTURA = "Eu tinha uma estalagem pequena"  # b1 = abertura do Vigia + conto 1: o livro abre entre os dois

PECAS = {"abertura": "Contos03_abertura.mp4", "t12": "Contos03_transicao_conto1_2.mp4", "t23": "Contos03_transicao_conto2_3.mp4",
         "t34": "Contos03_transicao_conto3_4.mp4", "t45": "Contos03_transicao_conto4_5.mp4",
         "encerramento": "Contos03_encerramento_conto5.mp4", "fecho": "Contos03_fecho.mp4"}
# (fala, bloco, da palavra, até a palavra) — índices resolvidos em main()
ORDEM = [("fala", "abertura"), ("peca", "abertura"), ("fala", "conto1"), ("peca", "t12"), ("fala", "conto2"), ("peca", "t23"),
         ("fala", "conto3"), ("peca", "t34"), ("fala", "conto4"), ("peca", "t45"), ("fala", "conto5"), ("peca", "encerramento"),
         ("peca", "fecho")]
BLOCO = {"abertura": "b1_futon", "conto1": "b1_futon", "conto2": "b2_tsurara", "conto3": "b3_cascata",
         "conto4": "b4_jizo", "conto5": "b5_mae"}


def nz(w):
    import unicodedata
    return re.sub(r"[^\w]", "", "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn"))


def acha(ws, frase, de=0):
    import difflib
    alvo = [nz(w) for w in frase.split()]; n = len(alvo)
    return max(range(de, len(ws) - n + 1), key=lambda i: (difflib.SequenceMatcher(None, alvo, [nz(w[0]) for w in ws[i:i + n]]).ratio(), -i))


def pausas_roteiro(bloco, ws):
    """índices (nas palavras do Whisper) das que fecham um parágrafo seguido de *(pausa)* (linha em branco no .txt):
    acha as 4 últimas palavras do parágrafo, em ordem"""
    t = (N / f"{bloco}.txt").read_text().split("\n\n", 1)[1]
    fins, de = set(), 0
    for par in t.split("\n\n")[:-1]:
        fim = " ".join(par.split()[-4:]); i = acha(ws[:de + 400], fim, de) if de < len(ws) - 4 else len(ws) - 4
        fins.add(i + len(fim.split()) - 1); de = i + 1
    return fins


DUR_PECA = {"Contos03_abertura.mp4": 41.4, "Contos03_fecho.mp4": 127.5}     # enquanto a peça ainda renderiza


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True).stdout.strip()
    return float(r) if r else DUR_PECA.get(Path(p).name, 17.0)


def respiro(palavra, prox):
    if palavra.endswith(("…", "...")): return RETIC
    if re.search(r"[.?!]$", palavra): return PARAGRAFO if prox.startswith("—") else FRASE
    return 0.0


def main():
    cache, sr = {}, None
    for b in set(BLOCO.values()):
        x, sr = sf.read(str(N / f"{b}.wav"), dtype="float32", always_2d=True)
        ws = json.load(open(N / f"{b}.json")); cache[b] = (x.mean(1), ws, pausas_roteiro(b, ws))
    x1, w1, _ = cache["b1_futon"]; k = acha(w1, CORTE_ABERTURA)
    faixa = {"abertura": (0, k), "conto1": (k, len(w1))}
    for c in ("conto2", "conto3", "conto4", "conto5"): faixa[c] = (0, len(cache[BLOCO[c]][1]))
    partes, palavras, linha = [], [], []; t = INICIO
    for tipo, nome in ORDEM:
        if tipo == "peca":
            p = PRV / PECAS[nome]; d = dur(p)
            if linha and linha[-1]["tipo"] == "fala": t += ANTES
            elif linha: t = linha[-1]["fim"] - 1.0                  # peça depois de peça: cruzam 1 s (= montar.XP)
            linha.append(dict(tipo="peca", nome=nome, ini=round(t, 3), fim=round(t + d, 3), arquivo=str(p))); t += d + DEPOIS
            continue
        x, ws, fins = cache[BLOCO[nome]]; i0, i1 = faixa[nome]
        a0 = max(0.0, ws[i0][1] - 0.15) if i0 else 0.0
        a1 = ws[i1 - 1][2] + 0.35 if i1 < len(ws) else len(x) / sr
        cortes = []
        for i in range(i0, i1 - 1):
            w, a, e = ws[i]; r = respiro(w, ws[i + 1][0])
            if i in fins: r = max(r, PAUSA)
            if r: cortes.append((min(e + 0.12, (e + ws[i + 1][1]) / 2), r))
        pos, desl, segs = a0, 0.0, []
        for c, r in cortes:
            segs.append((pos, c, desl)); desl += r; pos = c
        segs.append((pos, a1, desl))
        ini = t
        for a, e, d in segs:
            y = x[int(a * sr):int(e * sr)].copy(); f = int(0.025 * sr)
            if len(y) > 2 * f: y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
            partes.append((t + a - a0 + d, y))
        for w, a, e in ws[i0:i1]:
            d = max([dd for aa, ee, dd in segs if aa <= a + 1e-6] or [0])
            palavras.append((w, round(t + a - a0 + d, 3), round(t + e - a0 + d, 3), nome))
        t += (a1 - a0) + desl
        linha.append(dict(tipo="fala", nome=nome, ini=round(ini, 3), fim=round(t, 3)))
    total = t
    voz = np.zeros(int(total * sr) + sr, np.float32)
    for ini, y in partes:
        i = int(ini * sr); voz[i:i + len(y)] += y
    sf.write(str(SAI / "voz.wav"), voz, sr, subtype="PCM_16")
    json.dump(palavras, open(SAI / "palavras.json", "w"), ensure_ascii=False)
    json.dump(dict(total=round(total, 3), linha=linha), open(SAI / "linha.json", "w"), ensure_ascii=False, indent=1)
    for l in linha: print(f"{l['tipo']:5s} {l['nome']:13s} {l['ini']:7.1f} → {l['fim']:7.1f}  ({l['fim'] - l['ini']:.1f}s)")
    print(f"total {total / 60:.1f} min, {len(palavras)} palavras")


if __name__ == "__main__":
    main()
