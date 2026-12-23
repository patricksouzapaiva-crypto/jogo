"""guardar.py guardar|restaurar — cópia compacta (WebP) da animação já calculada e dos trechos de filme, no disco."""
import sys,glob,os,shutil,json;from multiprocessing import Pool;import cv2
D='/dev/shm/pil/';G='/tmp/claude-0/outros/piloto-superpoderes/'
def um(p):
    de,para,q=p
    if os.path.exists(para) and os.path.getmtime(para)>=os.path.getmtime(de):return 0
    os.makedirs(os.path.dirname(para),exist_ok=True);im=cv2.imread(de,-1);cv2.imwrite(para,im,[cv2.IMWRITE_WEBP_QUALITY,q] if para.endswith('webp') else [cv2.IMWRITE_PNG_COMPRESSION,1]);return 1
if __name__=='__main__':
    if sys.argv[1]=='guardar':
        L=[(f,G+'anim/'+f[len(D):-3]+'webp',96) for f in glob.glob(D+'a/*/*.png')+glob.glob(D+'r/**/*.png',recursive=True)]
        with Pool(4) as t:print(sum(t.map(um,L)),'imagens')
        for f in glob.glob(D+'a/*.json'):shutil.copy(f,G+'anim/a/')
        os.makedirs(G+'cin',exist_ok=True)
        for f in glob.glob('/dev/shm/cin/t_*.mp4')+['/dev/shm/cin/safety.mp4']:
            if os.path.exists(f):shutil.copy(f,G+'cin/')
        open(G+'guardado.ok','w')
    else:
        L=[(f,D+f[len(G)+5:-4]+'png',0) for f in glob.glob(G+'anim/**/*.webp',recursive=True)]
        with Pool(4) as t:print(sum(t.map(um,L)),'imagens')
        for f in glob.glob(G+'anim/a/*.json'):shutil.copy(f,D+'a/')
