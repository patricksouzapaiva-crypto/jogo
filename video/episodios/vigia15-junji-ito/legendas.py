"""Ep. 15 Junji Ito — legenda pt-BR (.srt), mesmo método do Smile Dog (creepypasta01-smile-dog/legendas.py): o texto é o do
roteiro (narrar.texto), os tempos vêm das palavras reconhecidas na voz final (voz.py → voz_final.json), casadas por
difflib (blocos de 2+ palavras); o que não casa é interpolado. Uma legenda por frase/pedaço, ≤ 84 caracteres, 2 linhas.
Uso: python3 legendas.py → /tmp/claude-0/ji/JunjiIto_pt-BR.srt"""
import difflib, json, re, sys
from pathlib import Path
AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "creepypasta01-smile-dog"))
from legendas import norm, expandir, ts
sys.path.insert(0, str(AQUI)); sys.modules.pop("narrar", None)
import narrar

KR = Path("/tmp/claude-0/ji")


def main():
    rot = []
    for sec in narrar.BLOCOS: rot += narrar.texto(sec).split()
    ws = [(w, a, min(b, a + 1.2)) for w, a, b in expandir([(w, a, b) for w, a, b, s in json.load(open(KR / "voz_final.json"))])]
    A, B = [norm(w) for w in rot], [norm(w[0]) for w in ws]
    blocos = difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks()
    tempo = [None] * len(rot)
    for blk in blocos:
        if blk.size < 2: continue
        for k in range(blk.size): tempo[blk.a + k] = (ws[blk.b + k][1], ws[blk.b + k][2])
    for i in range(len(rot)):
        if tempo[i] is None:
            j = i - 1
            while j >= 0 and tempo[j] is None: j -= 1
            k = i + 1
            while k < len(rot) and tempo[k] is None: k += 1
            t0 = tempo[j][1] if j >= 0 else 0.0; t1 = tempo[k][0] if k < len(rot) else t0 + 0.4
            n = k - j; f = (i - j) / n; tempo[i] = (t0 + (t1 - t0) * f, t0 + (t1 - t0) * (f + 1 / n))
    cues, cur = [], []
    for w, tt in zip(rot, tempo):
        if cur:
            atual = " ".join(x for x, _ in cur); ult = cur[-1][0]
            pausa = tt[0] - cur[-1][1][1]; dur = tt[1] - cur[0][1][0]
            if re.search(r"[.!?…][\"”]?$", ult) or (pausa > 0.7 and len(atual) >= 8) or len(atual) + len(w) + 1 > 84 \
                    or dur > 6.5 or (re.search(r"[,;:]$", ult) and len(atual) > 40):
                cues.append(cur); cur = []
        cur.append((w, tt))
    if cur: cues.append(cur)
    out, fim_ant = [], 0.0
    for n, c in enumerate(cues):
        pal = [w for w, _ in c]; a = c[0][1][0]; b = max(c[-1][1][1] + 0.3, a + 1.2)
        if n + 1 < len(cues): b = min(b, cues[n + 1][0][1][0] - 0.05)
        if out and a < fim_ant + 0.02: a = fim_ant + 0.02
        b = max(b, a + 0.8); fim_ant = b; linha = " ".join(pal)
        if len(linha) > 42:
            meio = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
            linha = " ".join(pal[:meio]) + "\n" + " ".join(pal[meio:])
        out.append(f"{n + 1}\n{ts(a)} --> {ts(b)}\n{linha}\n")
    (KR / "JunjiIto_pt-BR.srt").write_text("\n".join(out), encoding="utf-8")
    print(f"{len(cues)} legendas; {sum(b.size for b in blocos)}/{len(rot)} palavras casadas")


if __name__ == "__main__":
    main()
