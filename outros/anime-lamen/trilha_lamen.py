"""Trilha original do short do lámen em anime, no clima da música do vídeo real de referência
(violão dedilhado, piano, cordas suaves e uma flauta; nostálgica, ~86 bpm, dó menor abrindo para mi bemol maior).
Melodia e harmonia próprias: nada copiado da música do vídeo.

Partitura escrita aqui → MIDI (pretty_midi) → tocada com o banco de sons FluidR3 GM (fluidsynth) → acabamento.
Sem estalos, sem chiado de vinil, sem cortes secos (regra dos shorts: nenhum som de falha).

Uso: python3 trilha_lamen.py PASTA_SAIDA  → trilha_lamen.wav (e trilha_lamen.mid)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pretty_midi as pm
import soundfile as sf
from scipy.signal import butter, sosfilt

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM = 86.0
B = 60.0 / BPM                 # uma batida
COMP = 4 * B                   # um compasso (4/4) ≈ 2,79 s
rng = np.random.default_rng(86)

# notas
N = {n: i for i, n in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"])}
def nota(s):                   # "Eb5" → número MIDI
    nome, oit = (s[:-1], int(s[-1]))
    return 12 * (oit + 1) + N[nome]

# acordes por compasso (ciclo vi–IV–I–V em mi bemol, fim em I)
ACORDES = ["Cm", "Ab", "Eb", "Bb", "Cm", "Ab", "Eb", "Bb", "Ab", "Eb"]
FORMA = {  # baixo, quinta, oitava, terça (para o dedilhado)
    "Cm": ("C2", "G2", "C3", "Eb3", "G3"),
    "Ab": ("Ab1", "Eb2", "Ab2", "C3", "Eb3"),
    "Eb": ("Eb2", "Bb2", "Eb3", "G3", "Bb3"),
    "Bb": ("Bb1", "F2", "Bb2", "D3", "F3"),
}

# melodia do piano: (compasso, batida, duração em batidas, nota)
MELODIA = [
    (2, 0, 1.5, "G5"), (2, 1.5, 0.5, "F5"), (2, 2, 1, "Eb5"), (2, 3, 1, "Bb4"),
    (3, 0, 1, "D5"), (3, 1, 1, "Eb5"), (3, 2, 2, "F5"),
    (4, 0, 1, "G5"), (4, 1, 0.5, "Ab5"), (4, 1.5, 0.5, "G5"), (4, 2, 1, "F5"), (4, 3, 1, "Eb5"),
    (5, 0, 1.5, "C5"), (5, 1.5, 0.5, "Eb5"), (5, 2, 2, "Bb4"),
    (6, 0, 1, "G5"), (6, 1, 2, "Bb5"), (6, 3, 0.5, "Ab5"), (6, 3.5, 0.5, "G5"),
    (7, 0, 2, "F5"), (7, 2, 0.5, "D5"), (7, 2.5, 0.5, "Eb5"), (7, 3, 1, "F5"),
    (8, 0, 1, "Eb5"), (8, 1, 0.5, "C5"), (8, 1.5, 0.5, "Bb4"), (8, 2, 1, "Ab4"), (8, 3, 1, "Bb4"),
    (9, 0, 4, "Eb5"),
]
# a flauta responde nas pausas do piano, na segunda metade
FLAUTA = [
    (6, 2.5, 1.5, "Eb6"), (7, 1.0, 1.0, "D6"), (7, 2.0, 2.0, "Bb5"),
    (8, 2.0, 2.0, "C6"), (9, 0.0, 3.5, "Bb5"),
]


def humano(t, v, jt=0.012, jv=8):
    return t + rng.normal(0, jt), int(np.clip(v + rng.normal(0, jv), 20, 120))


def compor():
    mid = pm.PrettyMIDI(initial_tempo=BPM)
    vio = pm.Instrument(program=25, name="violao")          # violão de aço
    pia = pm.Instrument(program=0, name="piano")
    cor = pm.Instrument(program=48, name="cordas")
    fla = pm.Instrument(program=73, name="flauta")
    bai = pm.Instrument(program=32, name="baixo acustico")

    def t_de(c, bt):                                         # tempo com um leve ritardando no último compasso
        t = c * COMP + bt * B
        if c >= 9:
            x = bt / 4
            t = 9 * COMP + B * 4 * (x + 0.35 * x * x)
        return t

    for c, ac in enumerate(ACORDES):
        b_, q_, o_, t3, q5 = FORMA[ac]
        forte = 0 if c < 2 else (1 if c < 6 else 2)
        # dedilhado em colcheias: baixo, quinta, oitava, terça, quinta-de-cima, terça, oitava, terça
        padrao = [b_, q_, o_, t3, q5, t3, o_, t3] if c < 9 else [b_, q_, o_, t3, q5]
        for k, s in enumerate(padrao):
            ini, vel = humano(t_de(c, k * 0.5), [70, 52, 58, 56, 62, 54, 56, 52][k % 8] + 6 * forte)
            dur = (1.6 if k == 0 else 1.1) * B if c < 9 else 3.5 * B
            vio.notes.append(pm.Note(vel, nota(s), max(0, ini), ini + dur))
        # baixo e cordas entram depois da apresentação
        if c >= 2:
            ini, vel = humano(t_de(c, 0), 62 + 4 * forte, jt=0.006)
            bai.notes.append(pm.Note(vel, nota(b_) + 12 if nota(b_) < 36 else nota(b_), ini, t_de(c, 3.8 if c < 9 else 4)))
        if c >= 4:
            for s in (o_, t3, q5):
                v = 34 + 10 * (forte - 1)
                cor.notes.append(pm.Note(v, nota(s) + 12, t_de(c, 0) + 0.05, t_de(c, 4) + (0.6 if c == 9 else 0.15)))
    for c, bt, d, s in MELODIA:
        ini, vel = humano(t_de(c, bt), 74 if c < 6 else 82, jt=0.008)
        pia.notes.append(pm.Note(vel, nota(s), ini, t_de(c, bt + d) + 0.08))
        if c >= 6:                                           # a melodia dobra uma oitava abaixo (mais cheia)
            pia.notes.append(pm.Note(int(vel * 0.6), nota(s) - 12, ini + 0.004, t_de(c, bt + d) + 0.08))
    for c, bt, d, s in FLAUTA:
        ini, vel = humano(t_de(c, bt), 64, jt=0.006, jv=4)
        fla.notes.append(pm.Note(vel, nota(s), ini, t_de(c, bt + d)))
    # acorde final do piano (mi bemol, aberto)
    for s in ("Eb3", "Bb3", "G4", "Bb4"):
        pia.notes.append(pm.Note(58, nota(s), t_de(9, 0) + 0.02, t_de(9, 4) + 1.5))
    # pedal do piano: troca a cada compasso
    for c in range(10):
        pia.control_changes += [pm.ControlChange(64, 0, t_de(c, 0)), pm.ControlChange(64, 100, t_de(c, 0) + 0.06)]
    pia.control_changes.append(pm.ControlChange(64, 0, t_de(9, 4) + 2.0))
    for ins, vol, pan in ((vio, 100, 44), (pia, 96, 76), (cor, 70, 64), (fla, 72, 84), (bai, 84, 60)):
        ins.control_changes = [pm.ControlChange(7, vol, 0), pm.ControlChange(10, pan, 0),
                               pm.ControlChange(91, 70, 0)] + ins.control_changes
        mid.instruments.append(ins)
    return mid, t_de(9, 4) + 3.0


def main():
    saida = Path(sys.argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    mid, dur = compor()
    m = saida / "trilha_lamen.mid"
    bruto = saida / "_bruto.wav"
    mid.write(str(m))
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-R", "1", "-C", "1",
                    "-o", "synth.reverb.room-size=0.7", "-o", "synth.reverb.width=1.0",
                    "-o", "synth.reverb.level=0.6", "-F", str(bruto), SF2, str(m)],
                   check=True, stdout=subprocess.DEVNULL)
    y, sr = sf.read(str(bruto), always_2d=True)
    bruto.unlink()
    y = y[:int(dur * sr)]
    y = sosfilt(butter(2, 40, "hp", fs=sr, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 12000, fs=sr, output="sos"), y, axis=0)    # macio, sem agudo áspero
    f_in, f_out = int(0.05 * sr), int(2.5 * sr)
    y[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    y[-f_out:] *= np.linspace(1, 0, f_out)[:, None] ** 1.5
    y = y / (np.abs(y).max() + 1e-9) * 0.89
    tmp = saida / "_t.wav"
    sf.write(str(tmp), y, sr, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "44100", str(saida / "trilha_lamen.wav")], check=True)
    tmp.unlink()
    print("ok", round(len(y) / sr, 1), "s", saida / "trilha_lamen.wav")


if __name__ == "__main__":
    main()
