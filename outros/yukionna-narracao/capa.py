"""Capa do short da Yuki-onna no mesmo estilo de gravura antiga das capas da Rokurokubi e da Hasshaku-sama
(usa outros/rokurokubi-narracao/capa.py e muda só textos, enquadramento e o nome a pincel: 雪女).

Uso: python3 capa.py IMAGEM_11.png SAIDA.png
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "capa_roku", Path(__file__).resolve().parents[1] / "rokurokubi-narracao" / "capa.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.ZOOM, C.FOCO = 1.05, (0.50, 0.42)      # o rosto dela, olhando para quem vê
C.FRASE = "SE ELA TE POUPAR NA NEVE..."
C.GRANDE = ("NUNCA", "CONTE")
C.KANJI = "雪女"
C.TIRA = (70, 600, 196, 1010)

if __name__ == "__main__":
    C.main(*sys.argv[1:3])
