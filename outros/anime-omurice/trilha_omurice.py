"""Trilha do short do omurice: mesmo som da trilha v4 do lámen (piano Salamander, flauta, cordas, koto,
caixinha de música), com melodia e harmonia próprias e andamento um pouco mais vivo (96 BPM, ~31,5 s).

Usa outros/anime-lamen/trilha_lamen_v4.py como motor (só leitura) e troca a partitura.
Uso: python3 trilha_omurice.py PASTA_SAIDA  → trilha_omurice.wav
"""
import importlib.util
import os
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "v4", Path(__file__).resolve().parents[1] / "anime-lamen" / "trilha_lamen_v4.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

V.BPM = 96.0
V.B = 60.0 / V.BPM
V.COMP = 4 * V.B
V.rng = V.np.random.default_rng(1985)
V.ACORDES = ["Eb", "Ab", "Eb", "Bb", "Cm", "Ab", "Eb", "Bb", "Cm", "AbBb", "Eb"]
V.MELODIA = [
    (1, 0, 1, "Eb5"), (1, 1, 1, "C5"), (1, 2, 1, "Eb5"), (1, 3, 1, "F5"),
    (2, 0, 2, "G5"), (2, 2, 1, "F5"), (2, 3, 1, "Eb5"),
    (3, 0, 1.5, "D5"), (3, 1.5, 0.5, "Eb5"), (3, 2, 2, "F5"),
    (4, 0, 1, "G5"), (4, 1, 0.5, "F5"), (4, 1.5, 0.5, "Eb5"), (4, 2, 2, "C5"),
    (5, 0, 1, "Ab5"), (5, 1, 1, "G5"), (5, 2, 1, "Eb5"), (5, 3, 1, "C6"),
    (6, 0, 2, "Bb5"), (6, 2, 1, "G5"), (6, 3, 1, "Eb5"),
    (7, 0, 1.5, "F5"), (7, 1.5, 0.5, "G5"), (7, 2, 2, "Bb5"),
    (8, 0, 1, "C6"), (8, 1, 0.5, "Bb5"), (8, 1.5, 0.5, "G5"), (8, 2, 2, "Eb5"),
    (9, 0, 1, "C5"), (9, 1, 1, "Eb5"), (9, 2, 1, "F5"), (9, 3, 1, "D5"),
    (10, 0, 4, "Eb5"),
]

if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    V.main.__globals__["sys"].argv = ["x", str(pasta)]
    V.main()
    os.replace(pasta / "trilha_lamen_v4.wav", pasta / "trilha_omurice.wav")
    print("ok", pasta / "trilha_omurice.wav")
