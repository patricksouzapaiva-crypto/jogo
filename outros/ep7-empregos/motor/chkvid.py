"""chkvid.py: confere se cada trecho real cobre a cena inteira (sem congelar no fim) e se cada imagem pedida existe"""
import cv2,re,os,sys
import aux7;from aux6 import VID
import importlib
for m in 'e5 e4 ei e3 e2 e1 ef'.split():
    M=importlib.import_module(m);ant=None
    for a,b,f in M.CENAS:
        if ant and abs(a-ant)>.001:print('BURACO',m,a)
        ant=b
        if b-a>4.6:print(f'  longa {m} {f.__name__} {b-a:.2f}')
tot={}
for nome,n,ss,vel,h in VID:
    p=f'/dev/shm/ep7/v/{n}.mp4'
    if not os.path.exists(p):print('FALTA',nome,n);continue
    L=cv2.VideoCapture(p).get(7)/24;u=ss+h.d*vel
    if u>L+.02:print(f'CURTO {nome} {n}: precisa {u:.2f}, tem {L:.2f}')
