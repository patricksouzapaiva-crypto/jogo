"""Smile Dog — legenda pt-BR (.srt) do vídeo final (29/11).
Tempos: palavras da transcrição (faster-whisper) da trilha de voz final (/tmp/claude-0/sd/final/voz_final.json).
Texto: o do roteiro narrado (gancho + seções), alinhado palavra a palavra (difflib), então a grafia é a do roteiro e não a
do reconhecimento. Cada legenda: até 42 caracteres por linha, no máximo 2 linhas; quebra em fim de frase ou pausa > 0,7 s.
Uso: python3 legendas.py → /tmp/claude-0/sd/final/SmileDog_pt-BR.srt"""
import difflib, json, re, unicodedata
from pathlib import Path

SD = Path("/tmp/claude-0/sd"); FIN = SD / "final"
SECOES = ["vigia", "mary", "regra", "versoes", "ataque", "noite4", "smile", "fecho"]


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", w)


def texto_roteiro():
    partes = [p for p in (SD / "gancho.txt").read_text().split("\n\n") if p.strip() and not p.startswith("Leia ")]
    t = "\n".join(partes)
    for s in SECOES: t += "\n" + (SD / "narracao" / f"{s}.txt").read_text()
    return t.split()


def main():
    rot = texto_roteiro(); ws = json.load(open(FIN / "voz_final.json"))
    a, b = [norm(w) for w in rot], [norm(w[0]) for w in ws]
    tempo = [None] * len(rot)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size): tempo[blk.a + k] = (ws[blk.b + k][1], ws[blk.b + k][2])
    # palavras do roteiro sem tempo (o reconhecimento errou): interpola entre as vizinhas
    for i in range(len(rot)):
        if tempo[i] is None:
            j = i - 1
            while j >= 0 and tempo[j] is None: j -= 1
            k = i + 1
            while k < len(rot) and tempo[k] is None: k += 1
            t0 = tempo[j][1] if j >= 0 else 0.0; t1 = tempo[k][0] if k < len(rot) else t0 + 0.4
            n = k - j; f = (i - j) / n; tempo[i] = (t0 + (t1 - t0) * f, t0 + (t1 - t0) * (f + 1 / n) )
    cues, cur = [], []
    def fecha():
        if cur: cues.append(([w for w, _ in cur], cur[0][1][0], cur[-1][1][1]))
    for i, (w, tt) in enumerate(zip(rot, tempo)):
        if cur:
            txt = " ".join(x for x, _ in cur + [(w, tt)])
            pausa = tt[0] - cur[-1][1][1]
            fim_frase = re.search(r"[.!?…:\"]$", cur[-1][0])
            if len(txt) > 84 or pausa > 0.7 or (fim_frase and len(" ".join(x for x, _ in cur)) > 18):
                fecha(); cur = []
        cur.append((w, tt))
    fecha()
    out = []
    for n, (pal, a_, b_) in enumerate(cues, 1):
        b_ = max(b_ + 0.25, a_ + 1.0)
        if n < len(cues): b_ = min(b_, cues[n][1] - 0.05)
        linha = " ".join(pal)
        if len(linha) > 42:   # duas linhas equilibradas
            meio = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
            linha = " ".join(pal[:meio]) + "\n" + " ".join(pal[meio:])
        ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x * 1000)) % 1000:03d}"
        out.append(f"{n}\n{ts(a_)} --> {ts(b_)}\n{linha}\n")
    (FIN / "SmileDog_pt-BR.srt").write_text("\n".join(out), encoding="utf-8")
    casados = sum(blk.size for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    print(f"{len(cues)} legendas; {casados}/{len(rot)} palavras do roteiro casadas com a fala; {len(ws)} reconhecidas")


if __name__ == "__main__":
    main()
