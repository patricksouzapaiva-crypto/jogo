#!/usr/bin/env python3
"""Trilha "Dossiê" do canal de curiosidades — investigação curiosa, cativante e discreta sob a narração.

Composta aqui (nada copiado), só com gravações reais CC0 (VSCO-2 + VCSL, ver kawaii.py):
- Ré menor, 100 bpm, progressão de mistério i–VI–iv–V (Dm Bb Gm A) e refrão VI–VII–i (Bb C Dm);
- cravo flamengo em arpejo de colcheias = o "manuscrito antigo";
- pizzicato de contrabaixo/cello andando = o "detetive na ponta dos pés";
- tema na clarineta (A) e gancho de glockenspiel + flauta no refrão (B);
- batida leve (bumbo macio, chocalho, chimbal baixinho) — nada de caixa forte;
- quebras sem bateria (harpa + cordas) para os momentos de revelação;
- melodia na região média e com respiros, para não brigar com a voz.

Uso: python3 trilha_dossie.py saida.mp3
"""
import subprocess, sys
from kawaii import Kawaii

SAIDA = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/outros/canal-curiosidades/trilha_dossie.mp3"
BPM = 100; b = 60 / BPM; c = b / 2; bar = 4 * b

AC = {"Dm": ["D3", "F3", "A3"], "Bb": ["D3", "F3", "Bb3"], "Gm": ["D3", "G3", "Bb3"], "A": ["C#3", "E3", "A3"],
      "C": ["C3", "E3", "G3"]}
RAIZ = {"Dm": "D2", "Bb": "Bb1", "Gm": "G1", "A": "A1", "C": "C2"}
QUINTA = {"Dm": "A2", "Bb": "F2", "Gm": "D2", "A": "E2", "C": "G2"}

# melodias: (colcheia, nota, duração em colcheias)
TA = [[(0, "A4", 2), (2, "D5", 1), (3, "E5", 1), (4, "F5", 3), (7, "E5", 1)],
      [(0, "D5", 2), (2, "F5", 1), (3, "D5", 1), (4, "Bb4", 4)],
      [(0, "G4", 1), (1, "Bb4", 1), (2, "D5", 2), (4, "C5", 1), (5, "Bb4", 1), (6, "A4", 2)],
      [(0, "C#5", 3), (3, "E5", 1), (4, "A4", 4)],
      [(0, "A4", 2), (2, "D5", 1), (3, "E5", 1), (4, "F5", 2), (6, "G5", 1), (7, "F5", 1)],
      [(0, "E5", 2), (2, "D5", 1), (3, "F5", 1), (4, "D5", 4)],
      [(0, "Bb4", 1), (1, "D5", 1), (2, "G5", 2), (4, "F5", 1), (5, "E5", 1), (6, "D5", 2)],
      [(0, "E5", 2), (2, "C#5", 2), (4, "D5", 4)]]
TB = [[(0, "F5", 1), (1, "F5", 1), (2, "G5", 1), (3, "F5", 1), (4, "D5", 2), (6, "F5", 2)],
      [(0, "E5", 1), (1, "E5", 1), (2, "F5", 1), (3, "E5", 1), (4, "C5", 2), (6, "E5", 2)],
      [(0, "D5", 1), (1, "F5", 1), (2, "A5", 2), (4, "G5", 1), (5, "F5", 1), (6, "E5", 1), (7, "F5", 1)],
      [(0, "D5", 6)],
      [(0, "F5", 1), (1, "F5", 1), (2, "G5", 1), (3, "F5", 1), (4, "D5", 2), (6, "F5", 2)],
      [(0, "E5", 1), (1, "E5", 1), (2, "F5", 1), (3, "E5", 1), (4, "G5", 2), (6, "E5", 2)],
      [(0, "E5", 1), (1, "C#5", 1), (2, "E5", 1), (3, "G5", 1), (4, "A5", 2), (6, "G5", 1), (7, "E5", 1)],
      [(0, "C#5", 2), (2, "A4", 2), (4, "E5", 4)]]
CA = ["Dm", "Bb", "Gm", "A"] * 2
CB = ["Bb", "C", "Dm", "Dm", "Bb", "C", "A", "A"]

# (seção, acordes, melodia, instrumento do tema, intensidade 0..3)
PLANO = ([("intro", ["Dm", "Bb", "Gm", "A"], None, None, 0)] +
         [("A", CA, TA, "clarinete", 1), ("B", CB, TB, "glock", 2), ("A", CA, TA, "flauta", 2),
          ("quebra", CA, TA[:4] * 2, "oboe", 0), ("sobe", ["Gm", "Gm", "A", "A"], None, None, 1),
          ("B", CB, TB, "glock", 3), ("A", CA, TA, "clarinete", 2), ("B", CB, TB, "glock", 3),
          ("quebra", CA, None, None, 0), ("A", CA, TA, "flauta", 2), ("B", CB, TB, "glock", 3),
          ("A", CA[:4], TA[:4], "clarinete", 1), ("fim", ["Bb", "A", "Dm", "Dm"], None, None, 0)])


def oit(n, k):
    return n[:-1] + str(int(n[-1]) + k)


compassos = [(sec, ch, (mel[i] if mel and i < len(mel) else None), inst, nv)
             for sec, chs, mel, inst, nv in PLANO for i, ch in enumerate(chs)]
k = Kawaii(len(compassos) * bar + 6, seed=408)

for n, (sec, ch, mel, inst, nv) in enumerate(compassos):
    t0 = 1.0 + n * bar
    notas = AC[ch]
    ultimo = sec == "fim" and ch == "Dm" and n == len(compassos) - 1
    if ultimo:   # acorde final e sai
        k.acorde("cravo", ["D3", "F3", "A3", "D4"], t0, 0.5, -0.3, arpejo=0.05)
        k.toque("harpa", "D2", t0, 0.6); k.toque("harpa", "D5", t0 + 0.1, 0.35)
        k.nota("vc", "D3", t0, bar * 1.5, 0.35, ataque=0.3, solta=2.0)
        k.toque("glock", "A5", t0 + 0.2, 0.25, 0.3); k.toque("glock", "D6", t0 + 0.5, 0.2, 0.3)
        break

    # cravo: arpejo de colcheias (sobe-desce), sempre presente, à esquerda
    if sec != "quebra":
        arp = [notas[0], notas[1], notas[2], oit(notas[0], 1), notas[2], notas[1], oit(notas[1], 1), notas[2]]
        for i, nt in enumerate(arp):
            k.tocar("cravo", nt, t0 + i * c, (0.42 if i % 2 == 0 else 0.32) * (0.8 if nv == 0 else 1), -0.35)

    # pizzicato andando: raiz no tempo 1 e 3, quinta e oitava "na ponta dos pés"
    if sec != "quebra" or n % 2 == 0:
        r, q = RAIZ[ch], QUINTA[ch]
        padrao = [(0, r, 0.75), (2, q, 0.45), (3, oit(r, 1), 0.4), (4, r, 0.65), (6, q, 0.45), (7, oit(q, 0), 0.3)]
        if sec == "quebra":
            padrao = [(0, r, 0.6)]
        for pos, nt, v in padrao:
            k.tocar("cb_pizz", nt, t0 + pos * c, v, 0.05)
            if nv >= 2 and pos in (2, 6):
                k.tocar("vc_pizz", oit(nt, 1), t0 + pos * c, v * 0.6, 0.2)

    # cama de cordas (nos níveis 2-3 e nas quebras)
    if nv >= 2 or sec in ("quebra", "sobe"):
        v = 0.16 if sec != "quebra" else 0.22
        k.nota("vla", notas[1], t0, bar, v, ataque=0.5, solta=0.8, pan=0.25)
        k.nota("vc", oit(RAIZ[ch], 1), t0, bar, v * 1.1, ataque=0.5, solta=0.8, pan=-0.1)
    if sec == "quebra":   # harpa em arpejo lento no lugar do cravo
        for i, nt in enumerate([notas[0], notas[2], oit(notas[1], 1), oit(notas[2], 1)]):
            k.tocar("harpa", oit(nt, 0), t0 + i * b, 0.42, 0.3)
    if sec == "sobe":     # rufo de tímpano crescendo para o refrão
        if ch == "A" and compassos[n + 1][1] != "A":
            k.cresc("vlns_trem", "A4", t0, bar, 0.05, 0.35, pan=0.3)
        k.golpe("timp", t0, 0.35 + 0.1 * (n % 4))

    # batida leve
    if nv >= 1 and sec not in ("quebra",):
        for bt in range(4):
            tb = t0 + bt * b
            if bt in (0, 2):
                k.bater("bumbo_k", tb, 0.5 if nv >= 2 else 0.38)
            k.bater("chocalho", tb + c, 0.22 if nv >= 2 else 0.15, 0.4)
            k.bater("chimbal", tb, 0.13, -0.4)
            if nv >= 3 and bt in (1, 3):
                k.bater("palma", tb, 0.18, 0.1)
        if n % 8 == 7 and nv >= 2:
            k.bater("pandeiro", t0 + 3.5 * b, 0.25, 0.5)

    # tema
    if mel:
        for pos, nt, dur in mel:
            tm = t0 + pos * c; d = dur * c
            if inst == "glock":   # refrão: glock + flauta dobrando uma oitava abaixo + pizz de violinos
                k.tocar("glock", nt, tm, 0.36, 0.25)
                k.nota("flauta", oit(nt, -1), tm, d * 0.95, 0.30 if nv >= 3 else 0.24, ataque=0.03, solta=0.25, pan=0.15)
                if nv >= 3:
                    k.tocar("vlns_pizz", nt, tm, 0.3, -0.15)
            else:
                v = {"clarinete": 0.34, "flauta": 0.3, "oboe": 0.26}[inst]
                k.nota(inst, oit(nt, -1) if inst == "clarinete" else nt, tm, d * 0.92, v,
                       ataque=0.04, solta=0.3, pan=0.15)

arq = SAIDA.replace(".mp3", ".wav")
k.salvar(arq, rev=0.22, sala=1.3, brilho=11000, fade_out=3.0)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-b:a", "192k", SAIDA], check=True)
print(SAIDA, round(len(compassos) * bar / 60, 2), "min")
