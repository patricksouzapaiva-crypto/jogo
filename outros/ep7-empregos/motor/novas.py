"""novas.py PASTA [cenas] : grava cenas sem perda (ffv1; LEVE=1 usa x264 quase sem perda, para muitas cenas de uma vez), para encaixar no vídeo final (sem lista: as seis telas de número)"""
import sys,os
from multiprocessing import Pool
def um(n):
    import render7 as r,subprocess as sp,skia
    C=[(a,b,f) for i,a,b,f in r.R.cortes() if f.__name__==n][0];a,b=round(C[0]*24),round(C[1]*24)
    T=r.R.Tela()
    p=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*(['-c:v','libx264','-preset','veryfast','-crf','9','-g','24','-threads','1'] if os.environ.get('LEVE') else ['-c:v','ffv1']),f'{sys.argv[1]}/{n}.mkv'],stdin=sp.PIPE)
    for i in range(a,b):p.stdin.write(r.quadro(T,i/24).tobytes())
    p.stdin.close();p.wait();return n,b-a
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True);print(Pool(4).map(um,sys.argv[2:] or ['e6_00_titulo6','e5_00_titulo5','e4_00_titulo4','e3_00_titulo3','e2_00_titulo2','e1_00_titulo1'],1))
