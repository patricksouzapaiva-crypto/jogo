"""A cena do recife do estúdio em 16:9 (só leitura do estúdio; troca textos em memória).
recife169.py soco INI FIM PASSO FASE DE   -> /dev/shm/pil/r/soco/   |   recife169.py placas -> /dev/shm/pil/r/placa_*.png"""
import sys,os,re;AQ=os.path.dirname(os.path.abspath(__file__));ES=os.path.join(AQ,'..','estudio');sys.path.insert(0,ES);MODO=sys.argv[1];L=int(os.environ.get('LARG','1920'))
A=open(ES+'/cena_soco.py').read();B=open(ES+'/cena_soco_efeitos.py').read()
def tr(s,a,b,n=1):assert s.count(a)>=1,a[:50];return s.replace(a,b)
A=tr(A,"INI,FIM,PASSO,LARG,AM=[int(v) for v in sys.argv[1:6]]",f"INI,FIM,PASSO,LARG,AM=1,1,1,{L},5").replace("os.path.dirname(os.path.abspath(__file__))",repr(ES));A=tr(A,"s.cycles.max_bounces=0;","s.cycles.max_bounces=0;s.cycles.min_transparent_bounces=24;s.render.resolution_y=LARG*9//16;")
B=tr(B,"mar_ok.png","mar_largo.png");B=tr(B,"for o,dist,la,esc,bal,ln in itens:","for o,dist,la,esc,bal,ln in itens:\n        la*=2.15 if la<0 else 2.6")
corte=B.index("print('cena pronta'");B1=B[:corte];A=A[:A.index("if __name__=='__main__'")]
if MODO=='placas':A=A.replace("FIMT=9.6","FIMT=6.4");B1=B1.replace("FU,HF=fundo(PT+'mar_largo.png')","FU,HF=fundo(PT+'mar_largo.png',folga=1.5)")
G={'__name__':'cena','__file__':ES+'/cena_soco.py'};exec(compile(A,'cena','exec'),G);exec(compile(B1,'efeitos','exec'),G);globals().update({k:v for k,v in G.items() if not k.startswith('__')})
os.makedirs('/dev/shm/pil/r/soco',exist_ok=True)
if MODO=='soco':
    I,F,P_,FA,DE=[int(v) for v in sys.argv[2:7]]
    for q in list(range(I,min(F,N)+1,P_))[FA::DE]:
        a=f'/dev/shm/pil/r/soco/{q:05d}.png'
        if os.path.exists(a):continue
        s.frame_set(q);t=(q-1)/FPS;c,d,rr=olhar_cam(t);cam.data.lens=60 if t<CORTE1 else 64 if t<CORTE2 else 80;mirar(cam,c,d,rr);FU.location=(0,-HF*.02,-90)
        for w in TEMPO:w.outputs[0].default_value=t*.55
        k=time.time();foto(a);print(q,round(time.time()-k,1),flush=True)
else:
    fica=set(REC)|{FU,bpy.data.objects['chao'],cam}
    for o in list(bpy.data.objects):
        if o not in fica and o.type=='MESH':o.animation_data_clear();o.hide_render=True
    for o in REC:o.animation_data_clear();o.hide_render=o.location.y<0
    s.cycles.samples=12
    for n,(c,d,le) in dict(tres=((-7.4,-7.6,2.3),(-.02,0,1.05),102),close=((-6.15,-3.35,1.62),(-1.50,-.06,1.58),88),lado=((-2.05,-12.,1.35),(-2.05,0,1.36),92),frente=((-10.6,-2.6,1.75),(-.75,-.05,1.12),138),alto=((-7.4,-7.6,2.1),(-.10,0,1.50),82)).items():
        cam.data.lens=le;s.frame_set(100);mirar(cam,c,d);h=2*90*math.tan(cam.data.angle_y/2)*1.3;FU.scale=(h/HF,)*3;FU.location=(0,h*.02,-90);foto(f'/dev/shm/pil/r/placa_{n}.png');print(n,flush=True)
