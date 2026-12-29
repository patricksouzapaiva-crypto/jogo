"""faltam.py : quais arquivos de som o mixa7 precisa e não acha em /dev/shm (rodar antes do mixa7)"""
import re,os
s=open(os.path.dirname(os.path.abspath(__file__))+'/mixa7.py').read()
a=s.index('fx=np.zeros');s=s[:a].replace("def le(a,","def le_(a,");import sys;sys.argv=['x'];F=set()
s=s.replace("C={}\ndef som(n,ss=None):","C={}\ndef le(a,ch=2,ss=0,d=None):return np.ones((48000*60,ch),np.float32)\ndef som(n,ss=None):").replace("f=next(p+n+'.flac' for p in('/dev/shm/ep7/sfx/',P3,P2,P1) if os.path.exists(p+n+'.flac'))","f=next((p+n+'.flac' for p in('/dev/shm/ep7/sfx/',P3,P2,P1) if os.path.exists(p+n+'.flac')),None);f or F.add(n)")
exec(s)
for t,n,v,k in E:
    for x in M[n][1]:som(x[0],x[6])
for x in AMB:som(x[0],x[3])
print('faltam',sorted(F))
