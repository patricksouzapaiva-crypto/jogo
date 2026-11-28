# Capítulos do YouTube a partir das palavras do render final (procura a 1ª frase de cada parte do roteiro)
import json, re, unicodedata, sys
from pathlib import Path
T = json.load(open(Path(__file__).parent.parent / "previas/O_Que_E_A_Criatura_02_Obsessao_1080p.mp4.tempos.json"))
n = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
P = [n(w) for w, *_ in T["palavras"]]
PARTES = [("Boa noite, Obsessão", None),
          ("As pistas (sem spoiler)", "um desejo por pessoa"),
          ("Suspeito 1 — O gênio", "o primeiro suspeito"),
          ("Suspeito 2 — A amarração", "o segundo suspeito"),
          ("Suspeito 3 — O dybbuk", "s ansky percorreu"),
          ("Suspeito 4 — A pata do macaco", "o ultimo suspeito"),
          ("A ciência — erotomania", "a primeira prova vem"),
          ("O caso real — Mary Blandy, 1752", "a segunda prova"),
          ("⚠️ Spoiler — o final explicado", "a partir daqui eu conto"),
          ("O julgamento", "agora com tudo na mesa"),
          ("O veredito", "o meu veredito"),
          ("Por que é o pior dos quatro", "pensa nos outros tres"),
          ("A boneca do Louvre", "no museu do louvre"),
          ("A pessoa amarrada continua lá dentro", "e agora voce entende o que tem de pior"),
          ("Por que um salgueiro?", "por que um salgueiro"),
          ("Fecho", "obsessao e a amarracao vista")]
for nome, frase in PARTES:
    if frase is None: print("00:00", nome); continue
    f = frase.split(); i = next((i for i in range(len(P)) if P[i:i+len(f)] == f), None)
    if i is None: print("NÃO ACHEI", frase, file=sys.stderr); continue
    t = int(T["palavras"][i][1]); print(f"{t//60:02d}:{t%60:02d}", nome)
