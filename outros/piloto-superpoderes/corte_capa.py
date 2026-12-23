"""Capa do episódio: python3 capa.py saida.jpg"""
def planos(pal):
    at=lambda n,k,**o:('ator',n,[(0,k),(1,k)],o)
    G=[dict(id='capaf_1',cena='capaf',dur=.1,m={},alfa=0),dict(id='capat_1',cena='capat',dur=.1,m={},alfa=1)]
    P=[dict(t=0,cam=[('g','capaf_1',0),at('ecara',66,x=-650,y=60,e=1.02),at('encara',37,x=325,y=74,e=.87),('g','capat_1',0)],z=(1.,1.),f=(.5,.5),treme=[],soco=False)]
    return P,G,[],1.
