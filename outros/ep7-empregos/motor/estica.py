"""estica.py : telas de número mais longas (pedido de 29/12). Cada tela ganha quadros no fim, já com a frase inteira escrita;
tudo que vem depois (cenas, voz, sons, música, ambientes, legenda) anda junto. Tempos dos outros arquivos seguem os da narração original.
estica.py voz ENTRA.wav SAI.wav | json ENTRA SAI (palavras) | srt ENTRA SAI | cap (capítulos)"""
import sys,re
FPS=24
# (quadro original em que a tela acaba, quadros a mais)
INS=[(1095,33),(4180,62),(6340,63),(9809,62),(12503,57),(15623,57)]
def f(t,folga=.055):return t+sum(n for q,n in INS if t>=q/FPS-folga)/FPS
def cena(a,b):return f(a,.02),f(b,.02)
TOTAL=sum(n for _,n in INS)/FPS
if __name__=='__main__':
    m=sys.argv[1]
    if m=='voz':
        import soundfile as sf,numpy as np
        x,sr=sf.read(sys.argv[2],dtype='int16');o=[];i=0
        for q,n in INS:
            j=round((q/FPS-.05)*sr);assert np.abs(x[j-200:j+200]).max()<500,(q,np.abs(x[j-200:j+200]).max());o+=[x[i:j],np.zeros(n*sr//FPS,x.dtype)];i=j
        o=np.concatenate(o+[x[i:]]);sf.write(sys.argv[3],o,sr);print(len(x)/sr,'->',len(o)/sr)
    elif m=='srt':
        def g(k):
            h,mi,s=k[0].split(':');t=f(int(h)*3600+int(mi)*60+float(s.replace(',','.')));ms=round(t*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
        S=re.sub(r'\d\d:\d\d:\d\d,\d{3}',g,open(sys.argv[2]).read());open(sys.argv[3],'w').write(S)
    elif m=='cap':
        for t in(0,42.5,172.42,262.54,365.67,407.21,519.33,649.33,832.2):k=f(t,.02);print(f'{int(k)//60:02d}:{int(k)%60:02d}')
