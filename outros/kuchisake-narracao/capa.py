"""Capa do short da Kuchisake-onna no mesmo estilo de gravura antiga das capas da Rokurokubi, Hasshaku-sama e
Yuki-onna (usa outros/rokurokubi-narracao/capa.py e muda só textos, enquadramento e o nome a pincel: 口裂け女).

Uso: python3 capa.py IMAGEM_05.jpg SAIDA.png
"""
import importlib.util
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "capa_roku", Path(__file__).resolve().parents[1] / "rokurokubi-narracao" / "capa.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

C.ZOOM, C.FOCO = 1.08, (0.50, 0.40)      # os olhos dela por cima da máscara, olhando para quem vê
C.FRASE = "SE ELA PERGUNTAR SE É BONITA..."
C.GRANDE = ("NÃO", "RESPONDA")
C.KANJI = "口裂け女"
C.TIRA = (70, 90, 196, 634)

if __name__ == "__main__":
    C.main(*sys.argv[1:3])
