"""Trilha v4 do short do lámen (pedido: "algo mais bonito").

Mesma duração e andamento da v3 (90 BPM, 11 compassos, ~33,4 s), então os cortes do vídeo continuam na batida.
O que muda:
  * instrumentos gravados de verdade (bancos de som baixados do Hugging Face, ficam fora do git):
      - piano de cauda Yamaha C5 "Salamander" (som do piano: CC-BY),
      - flauta expressiva do Sonatina Symphonic Orchestra,
      - cordas de câmara e violoncelo (Strings 4U),
      - koto, harpa, caixinha de música e sininho de vento do GeneralUser GS;
  * harmonia com sétimas e nonas (Abmaj9, Bbsus2, Gm7, Cm9, Ebmaj9), estilo trilha de anime aconchegante;
  * melodia nova e mais cantada: piano sozinho na primeira volta, flauta na segunda (com as cordas crescendo),
    o koto enfeitando e um final com caixinha de música.
Mixagem em pistas separadas com sala própria, tudo com fade (sem estalo, sem chiado: regra dos shorts).

Uso: python3 trilha_lamen_v4.py PASTA_SAIDA [PASTA_SF2]  → trilha_lamen_v4.wav
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pretty_midi as pm
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SF2_DIR = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/claude-0/outros/anime-lamen/sf2")
BANCOS = {
    "piano": SF2_DIR / "Salamander.sf2",
    "flauta": SF2_DIR / "Expressive Flute SSO-v1.2.sf2",
    "cordas": SF2_DIR / "Strings-4U-v1.0.sf2",
    "gm": SF2_DIR / "GeneralUser-GS.sf2",
}
SR = 48000
BPM = 90.0
B = 60.0 / BPM
COMP = 4 * B
rng = np.random.default_rng(2026)

N = {n: i for i, n in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"])}
def nota(s):
    return 12 * (int(s[-1]) + 1) + N[s[:-1]]


def t_de(c, bt):                       # leve ritardando no último compasso (igual à v3)
    if c >= 10:
        x = bt / 4
        return 10 * COMP + B * 4 * (x + 0.4 * x * x)
    return c * COMP + bt * B


ACORDES = ["Eb", "Ab", "Bb", "Gm", "Cm", "Ab", "Bb", "Gm", "Cm", "AbBb", "Eb"]
# arpejo da mão esquerda (8 colcheias) e acorde das cordas
ARPEJO = {
    "Eb": ["Eb2", "Bb2", "F3", "G3", "Bb3", "G3", "F3", "Bb2"],
    "Ab": ["Ab1", "Eb2", "Bb2", "C3", "G3", "C3", "Bb2", "Eb2"],
    "Bb": ["Bb1", "F2", "C3", "D3", "F3", "D3", "C3", "F2"],
    "Gm": ["G1", "D2", "F2", "Bb2", "D3", "Bb2", "F2", "D2"],
    "Cm": ["C2", "G2", "D3", "Eb3", "G3", "Eb3", "D3", "G2"],
}
CORDAS = {
    "Eb": ["Eb3", "Bb3", "D4", "G4"],
    "Ab": ["Ab2", "Eb3", "C4", "G4"],
    "Bb": ["Bb2", "F3", "C4", "D4"],
    "Gm": ["G2", "D3", "F3", "Bb3"],
    "Cm": ["C3", "G3", "Bb3", "Eb4"],
}
# melodia (compasso, batida, duração, nota)
MELODIA = [
    (1, 0, 1.5, "Eb5"), (1, 1.5, 0.5, "F5"), (1, 2, 1, "G5"), (1, 3, 1, "Eb5"),
    (2, 0, 1.5, "D5"), (2, 1.5, 0.5, "Eb5"), (2, 2, 2, "F5"),
    (3, 0, 1, "Bb5"), (3, 1, 0.5, "Ab5"), (3, 1.5, 0.5, "G5"), (3, 2, 1, "F5"), (3, 3, 1, "G5"),
    (4, 0, 1, "C5"), (4, 1, 1, "D5"), (4, 2, 2, "Eb5"),
    (5, 0, 1, "Eb5"), (5, 1, 1, "Ab5"), (5, 2, 1, "G5"), (5, 3, 1, "Eb5"),
    (6, 0, 1.5, "F5"), (6, 1.5, 0.5, "G5"), (6, 2, 1, "Ab5"), (6, 3, 1, "Bb5"),
    (7, 0, 1.5, "C6"), (7, 1.5, 0.5, "Bb5"), (7, 2, 1, "G5"), (7, 3, 0.5, "F5"), (7, 3.5, 0.5, "G5"),
    (8, 0, 2.5, "Eb5"), (8, 2.5, 0.5, "D5"), (8, 3, 1, "Eb5"),
    (9, 0, 1.5, "F5"), (9, 1.5, 0.5, "Eb5"), (9, 2, 1, "G5"), (9, 3, 1, "Ab5"),
    (10, 0, 4, "G5"),
]


def humano(t, v, jt=0.008, jv=6):
    return max(0.0, t + rng.normal(0, jt)), int(np.clip(v + rng.normal(0, jv), 15, 120))


def inst(prog, nome, vol, pan):
    i = pm.Instrument(program=prog, name=nome)
    i.control_changes = [pm.ControlChange(7, vol, 0), pm.ControlChange(10, pan, 0),
                         pm.ControlChange(91, 0, 0), pm.ControlChange(93, 0, 0)]
    return i


def expressao(ins, t0, t1, a, b, c, passo=0.05):
    """Curva de expressão (CC11) a → b (meio) → c, para notas longas respirarem."""
    for t in np.arange(t0, t1, passo):
        x = (t - t0) / max(t1 - t0, 1e-3)
        v = a + (b - a) * min(1, x * 2) if x < 0.5 else b + (c - b) * (x - 0.5) * 2
        ins.control_changes.append(pm.ControlChange(11, int(np.clip(v, 0, 127)), float(t)))


def compor():
    pistas = {}
    # ---------- piano ----------
    mp = pm.PrettyMIDI(initial_tempo=BPM)
    pia = inst(3, "piano (Mellow Grand)", 110, 64)
    for c, ac in enumerate(ACORDES):
        partes = [(ac, 0, 4)] if ac != "AbBb" else [("Ab", 0, 2), ("Bb", 2, 2)]
        for ac_, b0, nb in partes:
            arp = ARPEJO[ac_][:int(nb * 2)]
            if c == 10:                                       # fim: acorde arpejado e deixado soando
                for k, s in enumerate(["Eb2", "Bb2", "G3", "D4", "F4", "Bb4"]):
                    ini, v = humano(t_de(10, 0) + k * 0.11, 50 - 2 * k, jt=0.004, jv=3)
                    pia.notes.append(pm.Note(v, nota(s), ini, t_de(10, 4) + 2.5))
                continue
            for k, s in enumerate(arp):
                base = 46 if c < 5 else 52
                acento = [10, 0, 2, 0, 5, 0, 2, 0][k]
                ini, v = humano(t_de(c, b0 + k * 0.5), base + acento - (6 if c == 0 else 0))
                alt = 0 if k == 0 else 12                     # só a fundamental fica grave: sem embolar
                pia.notes.append(pm.Note(v if k else v - 8, nota(s) + alt, ini, t_de(c, b0 + nb) + 0.05))
    for c, bt, d, s in MELODIA:                               # piano canta a primeira volta
        if c <= 4:
            ini, v = humano(t_de(c, bt), 78, jt=0.006, jv=4)
            pia.notes.append(pm.Note(v, nota(s), ini, t_de(c, bt + d) + 0.1))
        elif c <= 9:                                          # na segunda, dobra a flauta bem leve, 1 oitava acima
            ini, v = humano(t_de(c, bt), 40, jt=0.006, jv=3)
            pia.notes.append(pm.Note(v, nota(s) + 12, ini, t_de(c, bt + d) + 0.1))
    for c in range(11):                                       # pedal troca a cada acorde
        trocas = [0, 2] if ACORDES[c] == "AbBb" else [0]
        for bt in trocas:
            pia.control_changes += [pm.ControlChange(64, 0, t_de(c, bt) - 0.02), pm.ControlChange(64, 110, t_de(c, bt) + 0.05)]
    pia.control_changes.append(pm.ControlChange(64, 0, t_de(10, 4) + 2.8))
    mp.instruments.append(pia)
    pistas["piano"] = mp

    # ---------- flauta (segunda volta) ----------
    mf = pm.PrettyMIDI(initial_tempo=BPM)
    fl = inst(0, "flauta", 108, 58)
    seg = [m for m in MELODIA if 5 <= m[0] <= 10]
    for i, (c, bt, d, s) in enumerate(seg):
        ini, v = humano(t_de(c, bt), 80, jt=0.006, jv=3)
        fim = t_de(c, bt + d)
        fl.notes.append(pm.Note(v, nota(s), ini, fim + (0.06 if i < len(seg) - 1 else 0.0)))
    # respiração da frase: cresce até o compasso 7, assenta no 8, cresce no 9, some no fim
    expressao(fl, t_de(5, 0) - 0.1, t_de(7, 0), 70, 95, 112)
    expressao(fl, t_de(7, 0), t_de(9, 0), 112, 96, 88)
    expressao(fl, t_de(9, 0), t_de(10, 0), 88, 105, 110)
    expressao(fl, t_de(10, 0), t_de(10, 4) + 0.3, 110, 85, 0)
    fl.control_changes.append(pm.ControlChange(1, 70, 0))
    mf.instruments.append(fl)
    pistas["flauta"] = mf

    # ---------- cordas ----------
    mc = pm.PrettyMIDI(initial_tempo=BPM)
    cam = inst(3, "cordas de câmara", 100, 64)
    cel = inst(2, "violoncelo", 92, 44)
    for c, ac in enumerate(ACORDES):
        if c == 0:
            continue
        partes = [(ac, 0, 4)] if ac != "AbBb" else [("Ab", 0, 2), ("Bb", 2, 2)]
        for ac_, b0, nb in partes:
            fim = t_de(c, b0 + nb) + (2.6 if c == 10 else 0.08)
            for s in CORDAS[ac_]:
                v = 52 if c < 5 else 70
                cam.notes.append(pm.Note(v, nota(s) + (12 if c >= 5 else 0), t_de(c, b0) + 0.03, fim))
            if c >= 5:
                ini, v = humano(t_de(c, b0), 74, jt=0.004, jv=3)
                cel.notes.append(pm.Note(v, nota(ARPEJO[ac_][0]) + 12, ini, fim))
    expressao(cam, t_de(1, 0), t_de(5, 0), 40, 70, 80)        # primeira volta: chega devagar, bem baixo
    expressao(cam, t_de(5, 0), t_de(9, 0), 80, 100, 104)
    expressao(cam, t_de(9, 0), t_de(10, 0), 104, 118, 112)
    expressao(cam, t_de(10, 0), t_de(10, 4) + 2.6, 112, 80, 0)
    expressao(cel, t_de(5, 0), t_de(10, 0), 70, 96, 104)
    expressao(cel, t_de(10, 0), t_de(10, 4) + 2.6, 104, 70, 0)
    mc.instruments += [cam, cel]
    pistas["cordas"] = mc

    # ---------- koto, harpa, caixinha de música, sininho (GeneralUser GS) ----------
    mg = pm.PrettyMIDI(initial_tempo=BPM)
    koto = inst(107, "koto", 96, 36)
    harpa = inst(46, "harpa", 90, 88)
    caixa = inst(10, "caixinha de música", 84, 80)
    sino = inst(112, "sininho de vento", 70, 100)
    # abertura: glissando de koto subindo + caixinha tocando o motivo
    for k, s in enumerate(["Eb4", "F4", "G4", "Bb4", "C5", "Eb5", "F5", "G5", "Bb5"]):
        ini, v = humano(0.05 + k * 0.08, 52 + 3 * k, jt=0.004, jv=3)
        koto.notes.append(pm.Note(v, nota(s), ini, ini + 2.0))
    for bt, d, s in [(1.5, 0.5, "Bb5"), (2, 0.5, "G5"), (2.5, 0.5, "F5"), (3, 1, "G5")]:
        ini, v = humano(t_de(0, bt), 60, jt=0.005, jv=3)
        caixa.notes.append(pm.Note(v, nota(s) + 12, ini, ini + 1.6))
    # koto enfeita o fim de cada frase da melodia (respostas curtas, escala yo)
    for c, bt, notas in [(2, 3, ["Bb5", "C6", "Eb6"]), (4, 3, ["G5", "Bb5", "C6", "Eb6"]),
                         (6, 3.25, ["C6", "Eb6"]), (8, 3.5, ["Bb5", "C6"]), (8, 0.5, ["G5", "Bb5", "C6"])]:
        for k, s in enumerate(notas):
            ini, v = humano(t_de(c, bt) + k * 0.12, 62, jt=0.004, jv=4)
            koto.notes.append(pm.Note(v, nota(s), ini, ini + 1.8))
    # harpa: arpejo subindo na virada para a segunda volta e no clímax
    for c0, ac_ in [(4.5, "Cm"), (8.5, "Cm")]:
        notas = [ARPEJO[ac_][i] for i in (0, 1, 2, 3, 4)] + ["C4", "D4", "Eb4", "G4", "Bb4", "C5"]
        for k, s in enumerate(notas):
            t = c0 * COMP + 1.2 * B + k * 0.075
            ini, v = humano(t, 48 + 2 * k, jt=0.003, jv=3)
            harpa.notes.append(pm.Note(v, nota(s) + 12, ini, ini + 2.2))
    # fim: caixinha de música e sininho de vento sobre o acorde final
    for k, (bt, s) in enumerate([(0.5, "Bb6"), (1.0, "G6"), (1.5, "F6"), (2.0, "Eb6"), (2.8, "G6")]):
        ini, v = humano(t_de(10, bt), 56 - 3 * k, jt=0.004, jv=3)
        caixa.notes.append(pm.Note(v, nota(s), ini, ini + 2.4))
    for t0 in (t_de(0, 2), t_de(5, 0) - 0.3, t_de(10, 1.5)):
        for k, s in enumerate(["Bb6", "Eb7", "C7", "G7"]):
            ini, v = humano(t0 + k * 0.15 + rng.uniform(0, 0.05), 34, jt=0.01, jv=5)
            sino.notes.append(pm.Note(v, nota(s), ini, ini + 2.5))
    mg.instruments += [koto, harpa, caixa, sino]
    pistas["gm"] = mg
    return pistas, t_de(10, 4) + 3.0


def tocar(mid, sf2, pasta, nome):
    m = pasta / f"_{nome}.mid"
    w = pasta / f"_{nome}.wav"
    mid.write(str(m))
    subprocess.run(["fluidsynth", "-ni", "-g", "0.5", "-r", str(SR), "-R", "0", "-C", "0",
                    "-F", str(w), str(sf2), str(m)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    y, sr = sf.read(str(w), always_2d=True)
    assert sr == SR
    m.unlink()
    w.unlink()
    return y


def sala(dur, decai, corte, semente, pre=0.018):
    r = np.random.default_rng(semente)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = r.standard_normal((n, 2)) * np.exp(-t / decai)[:, None]
    ir *= np.minimum(1, t / 0.03)[:, None]                    # ataque macio da sala
    ir = sosfilt(butter(2, corte, fs=SR, output="sos"), ir, axis=0)
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(0))


def main():
    pasta = Path(sys.argv[1])
    pasta.mkdir(parents=True, exist_ok=True)
    pistas, dur = compor()
    n = int(dur * SR)
    ir = sala(3.2, 0.85, 6000, 7)
    # (pista, ganho seco, ganho da sala)
    mix = {"piano": (1.0, 0.40), "flauta": (0.95, 0.45), "cordas": (0.55, 0.45), "gm": (0.70, 0.45)}
    y = np.zeros((n, 2))
    for nome, mid in pistas.items():
        p = tocar(mid, BANCOS[nome], pasta, nome)[:n]
        p = np.pad(p, ((0, n - len(p)), (0, 0)))
        molhado = np.stack([fftconvolve(p[:, k], ir[:, k])[:n] for k in range(2)], 1)
        seco, mo = mix[nome]
        y += seco * p + mo * molhado
        print("pista", nome, "ok")
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    grave = sosfilt(butter(2, 160, fs=SR, output="sos"), y, axis=0)
    y = y - 0.45 * grave                                      # tira o excesso de grave (mais limpo e leve)
    f_in, f_out = int(0.03 * SR), int(2.5 * SR)
    y[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    y[-f_out:] *= (np.linspace(1, 0, f_out) ** 1.5)[:, None]
    y = y / (np.abs(y).max() + 1e-9) * 0.89
    tmp = pasta / "_t.wav"
    sf.write(str(tmp), y, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "48000", str(pasta / "trilha_lamen_v4.wav")], check=True)
    tmp.unlink()
    print("ok", round(n / SR, 1), "s", pasta / "trilha_lamen_v4.wav")


if __name__ == "__main__":
    main()
