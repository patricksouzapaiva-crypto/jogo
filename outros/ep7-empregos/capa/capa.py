"""capa.py ARTE.png SAIDA.png [--final] : o babuíno com a carteira assinada, os colegas atrás e CONTRATADO!"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','motor'))
from aux7 import *
A,S=sys.argv[1:3];E=W/1024
a=cv2.imread(A)[:,:,::-1].astype(np.float32);a=cv2.resize(a,(W,round(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_CUBIC)[:H];a=np.clip(a+.45*(a-cv2.GaussianBlur(a,(0,0),2.2)),0,255)
T=Tela();T.a[...,:3]=a;T.a[...,3]=255;c=T.c
letreiro(c,'CONTRATADO!',W/2,1012,300,rot=-3,t=9)
vinheta(T.a,.18)
o=np.ascontiguousarray(np.asarray(T.a)[...,2::-1]);cv2.imwrite(S,o if '--final' in sys.argv else cv2.resize(o,(1280,720),interpolation=cv2.INTER_AREA))
