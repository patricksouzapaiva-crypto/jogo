"""Atalhos das cenas do ep. 7: fábricas de cena do ep. 6 com as peças do ep. 7"""
from pec7 import *
from aux6 import _f,des,vid,VID,fto,com_lento,fecha,titulo_,ponto,lento,mapa_,citacao,fundo_rx,bicho_rx,icone,RXC
from g7 import bate,quica,_balcao,garrafa,_zoom
def pal(nome,fx,esq='roxo',v=.4):
    def fn(T,t,g,d):palco(T,g,esq) if esq else None;fx(T,t,g,d);vinheta(T.a,v);corte(T,t,0,60,.1)
    return _f(nome,fn)
def func(nome,keys,emp=(),x=960,y=1050,e=1.,esq='roxo',linhas=(),dur=4,sem=80,atras=None,frente=None,pisca=False):
    """o personagem de gravata no palco. linhas: (texto,x,y,tam,t,cor,rot)"""
    def fx(T,t,g,d):
        c=T.c;atras and atras(T,t,g,d);chefe(c,ator(nome,dur,keys,list(emp),semente=sem,pisca=pisca)(t),x,y,e);frente and frente(T,t,g,d)
        for s,a,b,tm,q,*k in linhas:letreiro(c,s,a,b,tm,k[0] if k else AMAR,t=t-q,rot=k[1] if len(k)>1 else -2)
    return pal(nome,fx,esq)
