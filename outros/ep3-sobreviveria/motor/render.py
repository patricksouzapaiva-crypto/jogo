"""render.py folha SAIDA.png t1 t2 ...   |  render.py video SAIDA.mp4 a b [escala]   |  render.py tudo PASTA (4 processos, partes)"""
import sys,subprocess,os,time
import os as _o
if _o.environ.get("AMOSTRA")!="1":import episodio
from cenas import *
def folha(sai_,ts,col=4,l=640):
    T=Tela();q=[]
    for t in ts:
        a=time.time()
        try:f=quadro(T,t)
        except FileNotFoundError as e:f=np.full((1080,1920,3),40,np.uint8);cv2.putText(f,os.path.basename(str(e.filename)),(300,560),0,3,(255,200,0),6)
        o=cv2.resize(f,(l,l*9//16),interpolation=cv2.INTER_AREA);cv2.putText(o,f'{t:.2f} {time.time()-a:.2f}s',(8,16),0,.5,(255,255,255),2);cv2.putText(o,f'{t:.2f} {time.time()-a:.2f}s',(8,16),0,.5,(0,0,0),1);q.append(o)
    while len(q)%col:q.append(np.zeros_like(q[0]))
    cv2.imwrite(sai_,np.vstack([np.hstack(q[i:i+col]) for i in range(0,len(q),col)])[:,:,::-1])
def video(sai_,a,b,esc=1.):
    w,h=int(W*esc)//2*2,int(H*esc)//2*2;p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',sai_],stdin=subprocess.PIPE);T=Tela()
    for n in range(round(a*FPS),round(b*FPS)):
        o=quadro(T,n/FPS)
        if esc!=1:o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
        p.stdin.write(np.ascontiguousarray(o).tobytes())
    p.stdin.close();p.wait()
def cortes():
    L=CENAS;q=lambda x:round(x*FPS)/FPS
    return [(i,q(a),q(L[i+1][0] if i+1<len(L) else FIM),f) for i,(a,f) in enumerate(L)]
if __name__=='__main__':
    m=sys.argv[1]
    if m=='folha':folha(sys.argv[2],[float(x) for x in sys.argv[3:]])
    elif m=='video':video(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]) if len(sys.argv)>5 else 1.)
    elif m=='sons':json.dump(SONS,open(sys.argv[2],'w'),ensure_ascii=False)
    elif m=='lista':# cenas novas (de INI em diante), cada uma num arquivo; só faz as que faltam
        print('\n'.join(f'{i:03d} {a:.2f} {b:.2f} {f.__name__}' for i,a,b,f in cortes()))
    elif m=='tudo':# tudo PASTA [nomes...]: 4 processos, uma cena por arquivo; depois junta com a amostra aprovada
        P=sys.argv[2];os.makedirs(P,exist_ok=True);so=sys.argv[3:];C_=cortes();fila=[(f'{P}/{f.__name__}.mp4',a,b) for i,a,b,f in C_ if (not so or f.__name__ in so) and not os.path.exists(f'{P}/{f.__name__}.mp4')];viv=[];t=time.time();print(len(fila),'cenas')
        while fila or viv:
            for p,x in viv:
                if p.poll()==0:os.replace(x+'.tmp.mp4',x)
                elif p.poll() is not None:print('ERRO',x,flush=True)
            viv=[z for z in viv if z[0].poll() is None]
            while fila and len(viv)<int(os.environ.get('PROC',4)):x,a,b=fila.pop(0);viv.append((subprocess.Popen([sys.executable,__file__,'video',x+'.tmp.mp4',str(a),str(b)],stderr=subprocess.DEVNULL),x))
            time.sleep(.3)
        falta=[f.__name__ for i,a,b,f in C_ if not os.path.exists(f'{P}/{f.__name__}.mp4')];print('faltam',len(falta),falta[:8]) if falta else print('todas prontas',round(time.time()-t),'s')
