"""Capa do short da Hasshaku-sama no mesmo estilo de gravura antiga da capa da Rokurokubi
(usa outros/rokurokubi-narracao/capa.py e muda só textos, enquadramento e o nome a pincel: 八尺様).

Uso: python3 capa.py IMAGEM_04.png SAIDA.png
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "capa_roku", Path(__file__).resolve().parents[1] / "rokurokubi-narracao" / "capa.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.ZOOM, C.FOCO = 1.08, (0.50, 0.40)      # ela por cima da cerca, o chapéu inteiro
C.FRASE = "SE OUVIR PÔ, PÔ, PÔ DO OUTRO LADO…"
C.GRANDE = ("NÃO OLHE", "POR CIMA")
C.KANJI = "八尺様"
C.TIRA = (70, 600, 196, 1010)            # a tira desce para não cobrir o chapéu

if __name__ == "__main__":
    C.main(*sys.argv[1:3])
