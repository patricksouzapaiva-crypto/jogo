"""Duas trilhas próprias do canal (instrumentos reais, ver kawaii.py), inspiradas só no CLIMA das músicas que a Lala usa:
- chiclete (v2, 09/12: "nesse estilo do lo-fi, menos seco"): K-pop fofo e animado (Ré maior, 128 bpm) — melodia de
  piano Steinway + vibrafone, glockenspiel no refrão, piano com pedal em contratempo, cama de vibrafone, contrabaixo
  pizzicato saltitante, bateria mais macia, sala maior;
- lofi: tranquilo (Sol maior, 88 bpm, swing leve) — piano Steinway macio, vibrafone, contrabaixo, bateria suave
  e uma melodia pequena de glockenspiel. Fica por baixo das falas sem brigar com a legenda.
Melodias e harmonias compostas aqui; nada copiado das músicas de referência.

Uso: python3 trilhas.py [chiclete|lofi|todas] [pasta_saida]
"""
import sys
from kawaii import Kawaii

SAIDA = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-0/outros/videos-da-lala/musicas"
QUAIS = sys.argv[1] if len(sys.argv) > 1 else "todas"


def oit(n, k):  # muda a oitava de uma nota "F#4" -> "F#5"
    return n[:-1] + str(int(n[-1]) + k)


# ============================================================ CHICLETE
def chiclete():
    BPM = 128; b = 60 / BPM; c = b / 2; bar = 4 * b
    A = {"D": ["D4", "F#4", "A4"], "Bm": ["D4", "F#4", "B4"], "G": ["D4", "G4", "B4"], "A": ["C#4", "E4", "A4"],
         "Em": ["E4", "G4", "B4"], "F#m": ["C#4", "F#4", "A4"]}
    RAIZ = {"D": "D2", "Bm": "B1", "G": "G1", "A": "A1", "Em": "E2", "F#m": "F#1"}
    verso = ["D", "Bm", "G", "A"] * 2
    pre = ["Em", "F#m", "G", "A"]
    refrao = ["G", "A", "F#m", "Bm", "G", "A", "D", "D"]
    # melodias: (colcheia, nota, duração em colcheias)
    MV = [[(0, "F#4", 1), (1, "A4", 1), (3, "A4", 1), (4, "B4", 2), (6, "A4", 2)],
          [(0, "F#4", 2), (2, "D4", 1), (3, "F#4", 1), (4, "E4", 4)],
          [(0, "D4", 1), (1, "G4", 1), (3, "G4", 1), (4, "A4", 1), (5, "B4", 1), (6, "A4", 2)],
          [(0, "G4", 1), (1, "F#4", 1), (2, "E4", 2), (4, "C#4", 2), (6, "E4", 2)],
          [(0, "F#4", 1), (1, "A4", 1), (3, "A4", 1), (4, "B4", 2), (6, "D5", 2)],
          [(0, "C#5", 1), (1, "B4", 1), (2, "A4", 1), (3, "F#4", 1), (4, "E4", 4)],
          [(0, "D4", 1), (1, "G4", 1), (3, "G4", 1), (4, "A4", 1), (5, "B4", 1), (6, "A4", 2)],
          [(0, "G4", 1), (1, "F#4", 1), (2, "E4", 1), (3, "C#4", 1), (4, "D4", 4)]]
    MP = [[(0, "E4", 2), (2, "G4", 2), (4, "B4", 4)], [(0, "A4", 2), (2, "F#4", 2), (4, "C#5", 4)],
          [(0, "B4", 1), (1, "A4", 1), (2, "G4", 1), (3, "B4", 1), (4, "D5", 4)], [(0, "C#5", 2), (2, "E4", 1), (3, "A4", 1), (4, "C#5", 4)]]
    MR = [[(0, "B4", 1), (1, "B4", 1), (2, "A4", 1), (3, "B4", 1), (4, "D5", 2), (6, "B4", 2)],
          [(0, "C#5", 1), (1, "B4", 1), (2, "A4", 2), (4, "E4", 2), (6, "A4", 2)],
          [(0, "A4", 1), (1, "A4", 1), (2, "F#4", 1), (3, "A4", 1), (4, "C#5", 2), (6, "A4", 2)],
          [(0, "B4", 3), (3, "A4", 1), (4, "F#4", 4)],
          [(0, "B4", 1), (1, "B4", 1), (2, "A4", 1), (3, "B4", 1), (4, "D5", 2), (6, "D5", 1), (7, "C#5", 1)],
          [(0, "C#5", 2), (2, "B4", 1), (3, "A4", 1), (4, "B4", 2), (6, "C#5", 2)],
          [(0, "D5", 6)], []]

    secoes = ([("intro", ch, None) for ch in ["D", "Bm", "G", "A"]] +
              [("verso", ch, MV[i]) for i, ch in enumerate(verso)] +
              [("pre", ch, MP[i]) for i, ch in enumerate(pre)] +
              [("refrao", ch, MR[i]) for i, ch in enumerate(refrao)] +
              [("pausa", ch, MV[i]) for i, ch in enumerate(["D", "Bm", "G", "A"])] +
              [("verso", ch, MV[i]) for i, ch in enumerate(verso)] +
              [("pre", ch, MP[i]) for i, ch in enumerate(pre)] +
              [("refrao", ch, MR[i]) for i, ch in enumerate(refrao)] * 2 +
              [("fim", ch, None) for ch in ["D", "G", "A", "D"]])
    k = Kawaii(len(secoes) * bar + 4, seed=140)
    for n_bar, (sec, ch, mel) in enumerate(secoes):
        t0 = 0.3 + n_bar * bar
        prox = secoes[n_bar + 1][0] if n_bar + 1 < len(secoes) else None
        cheio = sec == "refrao"
        # ---- bateria
        if sec in ("verso", "pre", "refrao"):
            chutes = [0, 1, 2, 3] if cheio else [0, 3, 4]       # em colcheias de tempo: 0, 1.5, 2 (verso)
            for s in chutes:
                k.bater("bumbo_k", t0 + s * (b if cheio else c), 0.7)
            for s in (1, 3):
                k.bater("palma", t0 + s * b, 0.4, pan=0.1); k.bater("caixa_k", t0 + s * b, 0.25)
            for s in range(8):
                k.bater("chimbal", t0 + s * c, 0.2 if s % 2 else 0.13, pan=0.35)
            if cheio:
                for s in range(8):
                    if s % 2: k.bater("pandeiro", t0 + s * c, 0.25, pan=-0.35)
                k.bater("chimbal_aberto", t0 + 7 * c, 0.25, pan=0.35)
            if sec == "pre":   # caixa acelerando para o refrão
                n = 8 if ch in ("Em", "F#m") else 16
                for s in range(n):
                    k.bater("caixa_k", t0 + s * bar / n, 0.12 + 0.25 * s / n)
        if sec == "pausa":
            for s in (1, 3):
                k.bater("palma", t0 + s * b, 0.45)
        if sec == "fim" and ch == "D" and n_bar == len(secoes) - 1:
            k.golpe("prato", t0, 0.5); k.bater("bumbo_k", t0, 0.9)
        if sec == "refrao" and secoes[n_bar - 1][0] != "refrao" or (sec == "refrao" and n_bar % 8 == 0):
            k.golpe("prato", t0, 0.45, pan=-0.2)
        if prox == "refrao" and sec == "pre":
            k.bater("pandeiro_rolo", t0 + 2 * b, 0.3)
        # ---- baixo saltitante (contrabaixo pizzicato + grave)
        if sec not in ("intro", "pausa"):
            r = RAIZ[ch]
            for s, n in ((0, r), (2, oit(r, 1)), (3, r), (4, r), (6, oit(r, 1)), (7, r)):
                k.tocar("cb_pizz", n, t0 + s * c, 0.75 if s in (0, 4) else 0.55)
                k.sub(n, t0 + s * c, c * 0.9, 0.9 if s in (0, 4) else 0.6)
        # ---- piano em contratempo
        if sec in ("verso", "pre", "refrao", "pausa", "fim"):
            for s in (1, 3, 5, 7):
                k.acorde("piano_k", A[ch], t0 + s * c, 0.24 if sec != "pausa" else 0.17, din="m", dur=c * 1.7, arpejo=0.008)
        if sec in ("pre", "refrao"):
            k.acorde("piano_k", [oit(n, -1) for n in A[ch][:2]] + A[ch], t0, 0.18, din="p", dur=bar * 0.95)
        if sec in ("verso", "pre", "refrao", "pausa"):   # cama de vibrafone (menos seco)
            k.acorde("vibra", A[ch], t0, 0.16, pan=-0.25, arpejo=0.02)
        # ---- arpejo de piano + glockenspiel (intro e pausa)
        if sec in ("intro", "pausa", "fim"):
            arp = A[ch] + [oit(A[ch][0], 1)]
            for s in range(8):
                k.tocar("piano_k", oit(arp[[0, 1, 2, 3, 2, 1, 2, 3][s]], 1), t0 + s * c, 0.22, din="p", pan=-0.2)
            k.tocar("glock_k", oit(A[ch][2], 1), t0, 0.35, din="m")
        # ---- melodia: piano + vibrafone; refrão dobrado pelo glockenspiel uma oitava acima
        if mel:
            for s, n, d in mel:
                tt = t0 + s * c
                if sec == "pausa":
                    k.tocar("glock_k", oit(n, 1), tt, 0.45, din="m")
                    continue
                k.tocar("piano_k", oit(n, 1), tt, 0.36 if cheio else 0.3, din="m", pan=0.05)
                k.tocar("vibra", n, tt, 0.3 if cheio else 0.26, pan=0.1)
                if cheio:
                    k.tocar("glock_k", oit(n, 1), tt, 0.33, din="m", pan=-0.15)
                elif sec == "pre":
                    k.tocar("vibra", n, tt, 0.3, pan=-0.2)
        # ---- virada de glockenspiel no fim de cada frase de 4 compassos
        if n_bar % 4 == 3 and sec in ("verso", "refrao", "pre"):
            for i, n in enumerate(["D5", "E5", "F#5", "A5", "B5", "D6"]):
                k.tocar("glock_k", n if n != "D5" else "G5", t0 + 5 * c + i * c / 2, 0.22, din="p", pan=0.3)
    return k.salvar(f"{SAIDA}/trilha_chiclete.wav", rev=0.27, sala=1.3, brilho=9500)


# ============================================================ LO-FI
def lofi():
    """v2 (09/12): a v1 ficou ruim (kalimba africana fora da afinação do piano, strumstick esticado, saturação suja).
    Agora: piano Steinway macio conduzindo, vibrafone de baqueta macia, glockenspiel, contrabaixo e bateria suave."""
    BPM = 88; b = 60 / BPM; bar = 4 * b
    sw = lambda s: (s // 2) * b + (s % 2) * b * 0.56          # colcheia com swing leve
    A = {"Gmaj7": ["B3", "D4", "F#4"], "Em7": ["G3", "B3", "D4"], "Cmaj7": ["E4", "G4", "B4"], "D": ["D4", "F#4", "A4"],
         "Bm7": ["D4", "F#4", "A4"], "Am7": ["C4", "E4", "G4"], "Dsus": ["D4", "G4", "A4"], "C/D": ["C4", "E4", "G4"]}
    RAIZ = {"Gmaj7": "G2", "Em7": "E2", "Cmaj7": "C2", "D": "D2", "Bm7": "B1", "Am7": "A1", "Dsus": "D2", "C/D": "D2"}
    pa = ["Gmaj7", "Em7", "Cmaj7", "Dsus"] * 2
    pb = ["Cmaj7", "D", "Bm7", "Em7", "Am7", "C/D", "Gmaj7", "Gmaj7"]
    MB = [[(0, "E5", 2), (2, "G5", 2), (4, "B5", 3)], [(0, "A5", 2), (2, "F#5", 2), (4, "D5", 4)],
          [(0, "D5", 1), (1, "F#5", 1), (2, "A5", 2), (4, "B5", 4)], [(0, "G5", 2), (2, "E5", 2), (4, "B4", 4)],
          [(0, "C5", 2), (2, "E5", 2), (4, "A5", 3)], [(0, "G5", 2), (2, "E5", 2), (4, "D5", 4)],
          [(0, "B4", 2), (2, "D5", 1), (3, "G5", 1), (4, "F#5", 4)], [(0, "G5", 6)]]
    secoes = ([("intro", ch) for ch in ["Gmaj7", "Em7", "Cmaj7", "Dsus"]] + [("a", ch) for ch in pa] +
              [("b", ch) for ch in pb] + [("a", ch) for ch in pa] +
              [("pausa", ch) for ch in ["Cmaj7", "D", "Bm7", "Em7"]] + [("b", ch) for ch in pb] +
              [("fim", ch) for ch in ["Gmaj7", "Em7", "Cmaj7", "Gmaj7"]])
    k = Kawaii(len(secoes) * bar + 5, seed=88)
    ib = 0
    for n_bar, (sec, ch) in enumerate(secoes):
        t0 = 0.3 + n_bar * bar
        notas = A[ch]; r = RAIZ[ch]
        ultimo = n_bar == len(secoes) - 1
        # piano: baixo + acorde no 1, depois acorde quebrado em colcheias (a mão direita do lo-fi)
        k.tocar("piano_k", oit(r, 1), t0, 0.32, din="p")
        k.acorde("piano_k", notas, t0 + 0.02, 0.22, din="p", arpejo=0.035)
        if not ultimo:
            quebrado = [None, notas[0], notas[1], notas[2], None, notas[1], oit(notas[0], 1), notas[2]]
            for s, n in enumerate(quebrado):
                if n and sec != "intro" or (n and s in (2, 3, 6, 7)):
                    k.tocar("piano_k", n, t0 + sw(s), 0.13 if s % 2 else 0.17, din="p", pan=0.15)
        # vibrafone macio segurando o acorde (cama)
        if sec in ("a", "b", "pausa"):
            k.acorde("vibra", [oit(n, 0) for n in notas], t0, 0.16, pan=-0.25, arpejo=0.02)
        # contrabaixo
        if sec not in ("intro", "pausa") and not ultimo:
            k.tocar("cb_pizz", r, t0, 0.6)
            k.tocar("cb_pizz", r, t0 + sw(5), 0.4)
            k.sub(r, t0, b * 1.2, 0.45)
        # bateria bem suave: bumbo, caixa baixinha, chimbal com swing
        if sec in ("a", "b"):
            for s in (0, 5):
                k.bater("bumbo_k", t0 + sw(s), 0.45)
            for s in (2, 6):
                k.bater("caixa_k", t0 + sw(s), 0.16); k.bater("palma", t0 + sw(s) + 0.01, 0.08)
            for s in range(8):
                k.bater("chimbal", t0 + sw(s), 0.11 if s % 2 else 0.08, pan=0.3)
        # melodia de glockenspiel
        if sec == "b":
            for s, n, d in MB[ib % 8]:
                k.tocar("glock_k", n, t0 + sw(s), 0.26, din="p", pan=0.1)
            ib += 1
        if ultimo:
            k.acorde("piano_k", ["G2", "D3", "B3", "D4", "F#4"], t0, 0.28, din="p", arpejo=0.07)
            k.tocar("glock_k", "B5", t0 + 0.35, 0.22, din="p")
    return k.salvar(f"{SAIDA}/trilha_lofi.wav", rev=0.26, sala=1.1, brilho=7000, fade_in=0.2)


def midi_ok(n):   # kalimba vai de 31 a 85
    from orquestra import midi
    return 31 <= midi(n) <= 85


def midi_ok_strum(n):   # strumstick de 38 a 69
    from orquestra import midi
    return 38 <= midi(n) <= 69


if __name__ == "__main__":
    import os
    os.makedirs(SAIDA, exist_ok=True)
    if QUAIS in ("chiclete", "todas"):
        print("ok", chiclete())
    if QUAIS in ("lofi", "todas"):
        print("ok", lofi())
