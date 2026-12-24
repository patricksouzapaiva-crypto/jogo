#!/bin/bash
# variações escolhidas: Caverna fiel (0.8), Ilha livre (0.5)
cd "$(dirname "$0")"
venv/bin/python variar.py 0.8 1 01_caverna_andar{2,3,4,5}
venv/bin/python variar.py 0.5 1 09_cerejeiras_de_lua 09_bosque_submerso 09_costao_dos_ecos 09_ilha_do_lume 09_primeira_raiz
