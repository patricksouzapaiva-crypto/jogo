"""Smile Dog — legenda pt-BR (.srt) do vídeo final (29/11).
Tempos: palavras reconhecidas (faster-whisper) na abertura aprovada (0–69 s, /tmp/claude-0/sd/final/voz_gancho.json) e na
trilha de voz do resto (voz_final.json). Texto: o do roteiro narrado, alinhado palavra a palavra (difflib), então a grafia é a
do roteiro e não a do reconhecimento (números por extenso, "ponto jota pê gê"…).
Cada legenda: uma frase (ou pedaço dela), até 84 caracteres em no máximo 2 linhas de ~42, no máximo ~6,5 s; corta em fim
de frase, vírgula longa ou pausa > 0,7 s (não fica texto na tela durante o silêncio).
Uso: python3 legendas.py → /tmp/claude-0/sd/final/SmileDog_pt-BR.srt"""
import difflib, json, re, unicodedata
from pathlib import Path

SD = Path("/tmp/claude-0/sd"); FIN = SD / "final"
SECOES = ["vigia", "mary", "regra", "versoes", "ataque", "noite4", "smile", "fecho"]
ABERTURA = 69.0

UN = ("zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito "
      "dezenove").split()
DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
CEM = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", w)


def extenso(n):
    """números como o narrador fala (o reconhecimento escreve "1992"; o roteiro, "mil novecentos e noventa e dois")"""
    if n < 20: return UN[n]
    if n < 100: return DEZ[n // 10] + ("" if n % 10 == 0 else " e " + UN[n % 10])
    if n == 100: return "cem"
    if n < 1000: return CEM[n // 100] + ("" if n % 100 == 0 else " e " + extenso(n % 100))
    m, r = divmod(n, 1000); pre = "mil" if m == 1 else extenso(m) + " mil"
    if r == 0: return pre
    return pre + (" e " if r < 100 or r % 100 == 0 else " ") + extenso(r)


def expandir(ws):
    out = []
    for w, a, b in ws:
        m = re.fullmatch(r"(\D*?)(\d+)(\D*)", w)
        if m:
            pal = (m.group(1) + extenso(int(m.group(2))) + m.group(3)).split()
        elif ".jpg" in w.lower():
            pal = [x for x in [w[: w.lower().find(".jpg")], "ponto", "jota", "pê", "gê"] if x]
        else:
            pal = [w]
        d = (b - a) / len(pal)
        out += [(x, a + k * d, a + (k + 1) * d) for k, x in enumerate(pal)]
    return out


def texto_roteiro():
    partes = [p for p in (SD / "gancho.txt").read_text().split("\n\n") if p.strip() and not p.startswith("Leia ")]
    t = "\n".join(partes)
    for s in SECOES: t += "\n" + (SD / "narracao" / f"{s}.txt").read_text()
    return t.split()


def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    rot = texto_roteiro()
    # a abertura é a mixagem aprovada (fora da trilha de voz): transcrita à parte
    ws = [w for w in json.load(open(FIN / "voz_gancho.json")) if w[1] < ABERTURA] + \
         [w for w in json.load(open(FIN / "voz_final.json")) if w[1] >= ABERTURA]
    # 30/11: onde a voz distorcida confunde o reconhecimento, uma palavra "engole" 10 s e a seguinte cai grudada no fim
    # dela (2:28–2:45): a grudada é descartada e o trecho inteiro é interpolado
    limpo = []
    for i, w in enumerate(ws):
        if i and ws[i - 1][2] - ws[i - 1][1] > 3.0 and abs(w[1] - ws[i - 1][2]) < 0.05: continue
        limpo.append(w)
    ws = [(w, a, min(b, a + 1.2)) for w, a, b in expandir(limpo)]    # o reconhecimento estica palavras sobre o silêncio
    A, B = [norm(w) for w in rot], [norm(w[0]) for w in ws]
    blocos = difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks()
    tempo = [None] * len(rot)
    for blk in blocos:          # 30/11: casamento de 1 palavra solta não vale (a voz distorcida em 2:28–2:45 casava um
        if blk.size < 2: continue   # "muito" fora do lugar e espremia 15 palavras em 1 s); a run inteira é interpolada
        for k in range(blk.size): tempo[blk.a + k] = (ws[blk.b + k][1], ws[blk.b + k][2])
    for i in range(len(rot)):            # palavras que o reconhecimento errou: interpola entre as vizinhas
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
            fim_frase = re.search(r"[.!?…]\"?$", ult); virgula = re.search(r"[,;:]$", ult)
            if fim_frase or (pausa > 0.7 and len(atual) >= 8) or len(atual) + len(w) + 1 > 84 \
                    or dur > 6.5 or (virgula and len(atual) > 40):
                cues.append(cur); cur = []
        cur.append((w, tt))
    if cur: cues.append(cur)
    out = []; fim_ant = 0.0
    for n, c in enumerate(cues):
        pal = [w for w, _ in c]; a = c[0][1][0]; b = max(c[-1][1][1] + 0.3, a + 1.2)
        if n + 1 < len(cues): b = min(b, cues[n + 1][0][1][0] - 0.05)
        if out and a < fim_ant + 0.02: a = fim_ant + 0.02        # nunca sobrepõe a anterior
        b = max(b, a + 0.8); fim_ant = b
        linha = " ".join(pal)
        if len(linha) > 42:   # duas linhas equilibradas
            meio = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
            linha = " ".join(pal[:meio]) + "\n" + " ".join(pal[meio:])
        out.append(f"{n + 1}\n{ts(a)} --> {ts(b)}\n{linha}\n")
    (FIN / "SmileDog_pt-BR.srt").write_text("\n".join(out), encoding="utf-8")
    casadas = sum(blk.size for blk in blocos)
    print(f"{len(cues)} legendas; {casadas}/{len(rot)} palavras do roteiro casadas com a fala")


if __name__ == "__main__":
    main()
