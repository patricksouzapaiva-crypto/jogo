"""Episódio inteiro: junta as cenas da amostra com as dos casos seguintes. FIM é o fim da narração."""
import cenas,importlib
from extra import *
for n in(5,4,3,2,1,0):
    try:m=importlib.import_module(f'caso{n}' if n else 'final')
    except ModuleNotFoundError as e:
        if (f'caso{n}' if n else 'final') not in str(e):raise
        continue
    cenas.CENAS.extend(getattr(m,f'CENAS{n}'))
INI,FIM=138.84,614.32
