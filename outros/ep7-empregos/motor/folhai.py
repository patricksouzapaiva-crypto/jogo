"""folhap.py SAIDA modulo [inicio fim] : folha de conferência só das cenas desenhadas (nada de imagem/trecho), início/meio/fim de cada uma"""
import sys
sai_,mod=sys.argv[1:3];a0,b0=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (0,9e9);sys.argv=['x','lista']
import render7 as R7,importlib,re,os
M=importlib.import_module(mod);TS=[]
for a,b,f in M.CENAS:
    if not a0<=a<b0:continue
    q=next((x.cell_contents.__qualname__.split('.')[0] for x in (f.__closure__ or ()) if callable(x.cell_contents) and hasattr(x.cell_contents,'__qualname__')),'')
    if q!='des':continue
    d=b-a;TS+=[a+x for x in(.06*d,.5*d,.94*d)]
print(len(TS));N0=int(os.environ.get('P','0'));TS=TS[N0*30:N0*30+30];R7.R.folha(sai_,TS)
