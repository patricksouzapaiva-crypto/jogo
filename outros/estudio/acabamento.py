"""Acabamento de cor e luz quadro a quadro: acabamento.py PASTA_ENTRADA SAIDA.mp4 FPS LARGURA_FINAL [quadros de clarão: 145:.55,146:.25]"""
import sys,glob,subprocess,numpy as np;from PIL import Image;from scipy import ndimage as nd;from multiprocessing import Pool
E,S,FPS,LF=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);CL={int(a.split(':')[0]):float(a.split(':')[1]) for a in sys.argv[5].split(',')} if len(sys.argv)>5 else {}
f=sorted(glob.glob(E+'/*.png'));HF=LF*16//9;y,x=np.mgrid[0:HF,0:LF].astype(np.float32);x/=LF;y/=HF
vin=1-np.array([.34,.20,.12],np.float32)*(np.clip(np.hypot((x-.5)*.9,np.clip(y-.45,0,1)*1.15)-.40,0,1)[...,None]*1.5);gr=np.random.default_rng(1).normal(0,1,(HF+64,LF+64)).astype(np.float32);gr=nd.gaussian_filter(gr,(.7,.7));gr/=gr.std();fibra=nd.gaussian_filter(np.random.default_rng(2).normal(0,1,(HF,LF)).astype(np.float32),(1.2,3.5));fibra/=fibra.std()
def um(i):
    im=Image.open(f[i]).convert('RGB').resize((LF,HF),Image.LANCZOS);a=np.asarray(im,np.float32)/255;t=i/FPS;q=int(f[i][-9:-4])
    L=a.mean(-1,keepdims=True);a=L+(a-L)*1.20;a=np.clip(a,0,1);a=a+(a*a*(3-2*a)-a)*.42;a=a*np.array([1.0,.985,.965],np.float32)+np.array([.0,.004,.018],np.float32) # cor mais rica, sombra levemente azul
    p=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((LF//6,HF//6),Image.BILINEAR),np.float32)/255;g=nd.gaussian_filter(np.clip(p-.70,0,1)*3,(7,7,0));g=np.asarray(Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).resize((LF,HF),Image.BICUBIC),np.float32)/255;a=1-(1-np.clip(a,0,1))*(1-g*.16) # luz que vaza
    r=0 # raios de sol que caminham devagar
    for k in range(5):c=.10+.22*k+.03*np.sin(t*.35+k*2);d=(x-c)+(y)*(-.10-.05*k);r=r+np.exp(-(d/(.035+.05*y))**2)*(.5+.5*np.sin(t*.8+k*1.9))
    a=1-(1-a)*(1-(r*np.exp(-y/.55)*.13)[...,None]*np.array([1,.98,.82],np.float32));a=a*vin*(1+.007*fibra[...,None]);dx,dy=(q//2*37)%64,(q//2*23)%64;a=a+.008*gr[dy:dy+HF,dx:dx+LF,None]
    if q in CL:a=a+(1-a)*CL[q]
    return (np.clip(a,0,1)*255+.5).astype(np.uint8).tobytes()
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{LF}x{HF}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',S],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(um,range(len(f)),4):p.stdin.write(b)
    p.stdin.close();print(len(f),'quadros',p.wait())
