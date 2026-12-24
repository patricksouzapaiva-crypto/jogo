"""Episódio inteiro: as cenas da amostra + os casos seguintes. FIM é o fim da narração."""
import cenas,importlib,sys
for n in(5,4,3,2,1,0):
    nome=f'cap{n}' if n else 'capfim'
    try:m=importlib.import_module(nome)
    except ModuleNotFoundError as e:
        if e.name!=nome:raise
        continue
    cenas.CENAS.extend(getattr(m,f'CENAS{n}'))
cenas.FIM=785.08
