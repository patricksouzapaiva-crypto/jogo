"""Trilha original do short do lámen em anime, com cara de música japonesa (pedido do usuário: "mais estilo japonês,
igual ao vídeo real"): koto dedilhando, shakuhachi na melodia, piano nostálgico, sininho de vento (furin) e um taiko
bem macio. Escala pentatônica japonesa yo (mi bemol, fá, lá bemol, si bemol, dó) e a sequência das baladas de
anime/J-pop (IV–V–iii–vi, "ōdō shinkō"). Melodia e harmonia próprias: nada copiado da música do vídeo.

Partitura escrita aqui → MIDI (pretty_midi) → tocada com o banco de sons FluidR3 GM (fluidsynth) → acabamento.
Versão 3 (pedido: menos seca, mais melódica): mais sala, notas ligadas, pad e cordas por baixo o tempo todo,
cordas cantando a melodia e um contracanto do piano. Sem estalos, sem chiado, sem cortes secos (regra dos shorts: nenhum som de falha).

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
BPM = 90.0
B = 60.0 / BPM                 # uma batida
COMP = 4 * B                   # um compasso (4/4) ≈ 2,67 s
rng = np.random.default_rng(90)

N = {n: i for i, n in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"])}
def nota(s):                   # "Eb5" → número MIDI
    return 12 * (int(s[-1]) + 1) + N[s[:-1]]

# compasso 0: abertura; 1–4 e 5–8: IV–V–iii–vi; 9: IV|V; 10: I (fim)
ACORDES = ["Eb", "Ab", "Bb", "Gm", "Cm", "Ab", "Bb", "Gm", "Cm", "AbBb", "Eb"]
FORMA = {  # baixo, quinta, oitava, terça, quinta de cima
    "Eb": ("Eb2", "Bb2", "Eb3", "G3", "Bb3"),
    "Ab": ("Ab1", "Eb2", "Ab2", "C3", "Eb3"),
    "Bb": ("Bb1", "F2", "Bb2", "D3", "F3"),
    "Gm": ("G1", "D2", "G2", "Bb2", "D3"),
    "Cm": ("C2", "G2", "C3", "Eb3", "G3"),
}
# melodia: (compasso, batida, duração, nota) — só notas da escala yo
MELODIA = [
    (1, 0, 1, "C5"), (1, 1, 0.5, "Bb4"), (1, 1.5, 0.5, "Ab4"), (1, 2, 1, "F4"), (1, 3, 1, "Ab4"),
    (2, 0, 2, "Bb4"), (2, 2, 1, "C5"), (2, 3, 1, "Eb5"),
    (3, 0, 1.5, "F5"), (3, 1.5, 0.5, "Eb5"), (3, 2, 1, "C5"), (3, 3, 1, "Bb4"),
    (4, 0, 3, "C5"), (4, 3, 0.5, "Bb4"), (4, 3.5, 0.5, "C5"),
    (5, 0, 1, "Eb5"), (5, 1, 0.5, "F5"), (5, 1.5, 0.5, "Eb5"), (5, 2, 1, "C5"), (5, 3, 1, "Ab4"),
    (6, 0, 1, "Bb4"), (6, 1, 1, "C5"), (6, 2, 1, "Eb5"), (6, 3, 1, "F5"),
    (7, 0, 1.5, "Bb5"), (7, 1.5, 0.5, "Ab5"), (7, 2, 1, "F5"), (7, 3, 1, "Eb5"),
    (8, 0, 2, "C5"), (8, 2, 1, "Eb5"), (8, 3, 1, "F5"),
    (9, 0, 1, "Eb5"), (9, 1, 1, "C5"), (9, 2, 1, "Bb4"), (9, 3, 1, "C5"),
    (10, 0, 4, "Eb5"),
]
# o shakuhachi responde nas pausas do piano (segunda volta)
RESPOSTA = [(5, 3.5, 0.5, "C6"), (6, 2.5, 1.5, "Bb5"), (8, 0.5, 1.5, "Ab5"), (8, 2.5, 1.5, "Bb5"), (10, 0.5, 3.0, "Bb5")]


def humano(t, v, jt=0.010, jv=7):
    return max(0.0, t + rng.normal(0, jt)), int(np.clip(v + rng.normal(0, jv), 20, 120))


def compor():
    mid = pm.PrettyMIDI(initial_tempo=BPM)
    koto = pm.Instrument(program=107, name="koto")
    shaku = pm.Instrument(program=77, name="shakuhachi")
    pia = pm.Instrument(program=0, name="piano")
    vio = pm.Instrument(program=24, name="violao de nylon")
    cor = pm.Instrument(program=49, name="cordas lentas")
    bai = pm.Instrument(program=32, name="baixo acustico")
    sino = pm.Instrument(program=112, name="furin")
    taiko = pm.Instrument(program=116, name="taiko")
    pad = pm.Instrument(program=89, name="pad quente")
    vln = pm.Instrument(program=48, name="cordas na melodia")

    def t_de(c, bt):                                         # leve ritardando no último compasso
        if c >= 10:
            x = bt / 4
            return 10 * COMP + B * 4 * (x + 0.4 * x * x)
        return c * COMP + bt * B

    def furin(t0, notas, v=40):
        for k, s in enumerate(notas):
            ini, vel = humano(t0 + k * 0.16 + rng.uniform(0, 0.05), v, jv=6)
            sino.notes.append(pm.Note(vel, nota(s), ini, ini + 2.5))

    # abertura: um glissando de koto subindo pela escala yo e o sininho de vento
    for k, s in enumerate(["Eb3", "F3", "Ab3", "Bb3", "C4", "Eb4", "F4", "Ab4", "Bb4", "C5", "Eb5"]):
        ini, vel = humano(0.05 + k * 0.075, 58 + 2 * k, jt=0.004)
        koto.notes.append(pm.Note(vel, nota(s), ini, ini + 2.2))
    furin(1.2, ["Bb6", "Eb7", "C7"])

    for c, ac in enumerate(ACORDES):
        partes = [(ac, 0, 4)] if ac != "AbBb" else [("Ab", 0, 2), ("Bb", 2, 2)]
        cheio = c >= 5
        for ac_, b0, nb in partes:
            b_, q_, o_, t3, q5 = FORMA[ac_]
            # koto: dedilhado em colcheias (a partir do compasso 1)
            if 1 <= c <= 9:
                padrao = [o_, q5, t3, q5, o_, q5, t3, q5][:int(nb * 2)]
                for k, s in enumerate(padrao):
                    ini, vel = humano(t_de(c, b0 + k * 0.5), [60, 46, 50, 46, 56, 46, 50, 46][k] + (6 if cheio else 0))
                    koto.notes.append(pm.Note(vel, nota(s) + 12, ini, ini + 2.6 * B))
            # piano: acorde suave no tempo 1 (e no 3 na segunda volta)
            if c >= 1:
                for bb in ([0, 2] if cheio and nb == 4 else [0]):
                    for k_, s in enumerate((t3, q5, o_)):
                        ini, vel = humano(t_de(c, b0 + bb) + 0.045 * k_, 42 if not cheio else 48, jt=0.006)
                        pia.notes.append(pm.Note(vel, nota(s) + 12, ini, t_de(c, b0 + nb) + 0.05))
            # baixo a partir do compasso 1; violão (arpejo largo) e cordas na segunda volta
            if c >= 1:
                for s in (b_, o_, t3, q5):                   # pad quente: liga um compasso no outro
                    pad.notes.append(pm.Note(30 if not cheio else 36, nota(s) + 12, t_de(c, b0), t_de(c, b0 + nb) + 0.4))
                if not cheio:
                    for s in (o_, t3, q5):
                        cor.notes.append(pm.Note(30, nota(s) + 12, t_de(c, b0) + 0.05, t_de(c, b0 + nb) + 0.3))
                ini, vel = humano(t_de(c, b0), 60 + (6 if cheio else 0), jt=0.005)
                bai.notes.append(pm.Note(vel, nota(b_) + 12, ini, t_de(c, b0 + nb - 0.15)))
            if cheio:
                for k, s in enumerate((b_, q_, o_, t3)):
                    ini, vel = humano(t_de(c, b0) + k * 0.035, 52)
                    vio.notes.append(pm.Note(vel, nota(s) + 12, ini, t_de(c, b0 + nb)))
                for s in (o_, t3, q5):
                    cor.notes.append(pm.Note(40, nota(s) + 12, t_de(c, b0) + 0.05, t_de(c, b0 + nb) + (0.8 if c == 10 else 0.12)))
                if c < 10:                                   # taiko macio, como um coração calmo
                    for bb, v in ((0, 30), (2, 22)):
                        if bb < nb:
                            ini, vel = humano(t_de(c, b0 + bb), v, jt=0.004, jv=3)
                            taiko.notes.append(pm.Note(vel, nota("C3"), ini, ini + 0.6))
    # melodia: shakuhachi na primeira volta; piano (com o shakuhachi uma oitava abaixo, baixinho) na segunda
    for c, bt, d, s in MELODIA:
        fim = t_de(c, bt + d)
        if c <= 4:
            ini, vel = humano(t_de(c, bt), 72, jt=0.008, jv=4)
            shaku.notes.append(pm.Note(vel, nota(s), ini, fim + 0.12))       # ligada na próxima nota
        else:
            ini, vel = humano(t_de(c, bt), 92, jt=0.006)
            pia.notes.append(pm.Note(vel, nota(s), ini, fim + 0.25))
            pia.notes.append(pm.Note(int(vel * 0.5), nota(s) + 12, ini + 0.003, fim + 0.25))
            vln.notes.append(pm.Note(58, nota(s) - 12, ini + 0.02, fim + 0.15))   # cordas cantando junto
    # contracanto: na primeira volta, o piano responde lá em cima, devagar
    for c, bt, d, s in [(1, 2, 2, "Eb6"), (2, 2, 2, "F6"), (3, 2, 2, "Bb5"), (4, 1, 3, "C6")]:
        ini, vel = humano(t_de(c, bt), 50, jt=0.006, jv=4)
        pia.notes.append(pm.Note(vel, nota(s), ini, t_de(c, bt + d) + 0.3))
    for c, bt, d, s in RESPOSTA:
        ini, vel = humano(t_de(c, bt), 66, jt=0.006, jv=4)
        shaku.notes.append(pm.Note(vel, nota(s), ini, t_de(c, bt + d) + 0.15))
    # fim: glissando de koto descendo, o acorde do piano soando e o sininho
    for k, s in enumerate(["Eb6", "C6", "Bb5", "Ab5", "F5", "Eb5", "C5", "Bb4", "Ab4", "Eb4"]):
        ini, vel = humano(t_de(10, 0) + k * 0.09, 62 - 2 * k, jt=0.004)
        koto.notes.append(pm.Note(vel, nota(s), ini, ini + 3.0))
    for s in ("Eb3", "Bb3", "G4", "Bb4"):
        pia.notes.append(pm.Note(54, nota(s), t_de(10, 0) + 0.02, t_de(10, 4) + 1.8))
    furin(t_de(10, 2), ["Eb7", "Bb6", "C7", "Eb7"], v=36)
    for c in range(11):                                      # pedal do piano a cada compasso
        pia.control_changes += [pm.ControlChange(64, 0, t_de(c, 0)), pm.ControlChange(64, 100, t_de(c, 0) + 0.06)]
    pia.control_changes.append(pm.ControlChange(64, 0, t_de(10, 4) + 2.2))
    for ins, vol, pan in ((koto, 98, 40), (shaku, 100, 70), (pia, 102, 80), (vio, 60, 30), (cor, 72, 64),
                          (bai, 76, 60), (sino, 70, 96), (taiko, 56, 56), (pad, 64, 64), (vln, 70, 50)):
        ins.control_changes = [pm.ControlChange(7, vol, 0), pm.ControlChange(10, pan, 0),
                               pm.ControlChange(91, 115, 0), pm.ControlChange(93, 40, 0)] + ins.control_changes
        mid.instruments.append(ins)
    return mid, t_de(10, 4) + 3.0


def main():
    saida = Path(sys.argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    mid, dur = compor()
    m = saida / "trilha_lamen.mid"
    bruto = saida / "_bruto.wav"
    mid.write(str(m))
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-R", "1", "-C", "1",
                    "-o", "synth.reverb.room-size=0.88", "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.damp=0.35",
                    "-o", "synth.reverb.level=0.9", "-F", str(bruto), SF2, str(m)],
                   check=True, stdout=subprocess.DEVNULL)
    y, sr = sf.read(str(bruto), always_2d=True)
    bruto.unlink()
    y = y[:int(dur * sr)]
    from scipy.signal import fftconvolve
    rr = np.random.default_rng(3)
    n_ir = int(3.0 * sr)
    tt = np.arange(n_ir) / sr
    ir = rr.standard_normal((n_ir, 2)) * np.exp(-tt / 0.75)[:, None]
    ir = sosfilt(butter(2, 5000, fs=sr, output="sos"), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(0))
    sala = np.stack([fftconvolve(y[:, k], ir[:, k])[:len(y)] for k in range(2)], 1)
    y = y * 0.82 + sala * 0.30
    # a segunda volta cresce um pouco (sem salto: sobe em 2 s)
    tt = np.arange(len(y)) / sr
    y *= np.interp(tt, [0, 5 * COMP - 1.0, 5 * COMP + 1.0, len(y) / sr], [1.0, 1.0, 1.3, 1.3])[:, None]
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
