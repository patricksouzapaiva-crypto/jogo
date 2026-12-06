import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; F="/usr/share/fonts/truetype/"
def f(n,s): return ImageFont.truetype(F+n,s)
SANSB="liberation/LiberationSans-Bold.ttf"; SANS="liberation/LiberationSans-Regular.ttf"
MONO="dejavu/DejaVuSansMono-Bold.ttf"; SER="liberation/LiberationSerif-Bold.ttf"; SERI="freefont/FreeSerifItalic.ttf"
COUR="liberation/LiberationMono-Regular.ttf"
W,H=720,540
rng=np.random.default_rng(7)
def vhs(im, forte=1.0, rec=False):
    im=im.convert("RGB").resize((W,H),Image.LANCZOS)
    a=np.asarray(im).astype(np.float32)/255
    # YIQ-ish: blur chroma horizontally (PAL-M bleed)
    Y=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
    C=a-Y[...,None]
    Ci=Image.fromarray(np.uint8(np.clip(C*0.5+0.5,0,1)*255)).filter(ImageFilter.BoxBlur(0))
    Ci=Ci.resize((W//5,H),Image.BILINEAR).resize((W,H),Image.BILINEAR)
    C=(np.asarray(Ci).astype(np.float32)/255-0.5)*2*0.85
    C=np.roll(C,3,axis=1)
    Ys=Image.fromarray(np.uint8(np.clip(Y,0,1)*255)).resize((W*2//3,H),Image.LANCZOS).resize((W,H),Image.BICUBIC)
    Y=np.asarray(Ys).astype(np.float32)/255
    Y=Y+ (Y-np.asarray(Image.fromarray(np.uint8(Y*255)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255)*0.6  # sharpening halo
    Y=Y*0.92+0.04  # crushed range
    Y+= rng.normal(0,0.018*forte,(H,1))  # line noise
    Y+= rng.normal(0,0.02*forte,(H,W))
    out=np.clip(Y[...,None]+C,0,1)
    if rec:  # head switching
        out[-10:]=np.roll(out[-10:],18,axis=1); out[-10:]*=0.8
    return Image.fromarray(np.uint8(out*255))
def tela(im, nome):
    up=im.resize((1440,1080),Image.BILINEAR)
    c=Image.new("RGB",(1920,1080),(0,0,0)); c.paste(up,(240,0)); c.save(f"{S}/{nome}.jpg",quality=92)
def centro(d,y,t,fn,cor):
    w=d.textlength(t,font=fn); d.text(((W-w)/2,y),t,font=fn,fill=cor)
def selo(d,cx,cy,r,cor):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=cor,width=3); d.ellipse((cx-r+14,cy-r+14,cx+r-14,cy+r-14),outline=cor,width=1)
    txt="SERVIÇO NACIONAL DE ABRIGOS · 1971 · "; fn=f(SANSB,10)
    for i,ch in enumerate(txt):
        a=-math.pi/2+2*math.pi*i/len(txt); x=cx+(r-8)*math.cos(a); y=cy+(r-8)*math.sin(a)
        g=Image.new("L",(14,14)); ImageDraw.Draw(g).text((2,0),ch,font=fn,fill=255)
        g=g.rotate(-math.degrees(a)-90,resample=Image.BICUBIC)
        d._image.paste(Image.new("RGB",(14,14),cor),(int(x-7),int(y-7)),g)
    # o olho
    d.ellipse((cx-26,cy-13,cx+26,cy+13),outline=cor,width=2); d.ellipse((cx-7,cy-7,cx+7,cy+7),fill=(200,30,30))
    for k in range(-2,3): d.line((cx+k*9,cy+16,cx+k*11,cy+r-24),fill=cor,width=1)

# ---- A: emissora/órgão público brasileiro (cartela de alerta)
g=np.zeros((H,W,3),np.float32); yy=np.linspace(0,1,H)[:,None]
base=np.array([18,32,92])/255; g[:]=base*(1-0.75*yy)[...,None]
im=Image.fromarray(np.uint8(g*255)); d=ImageDraw.Draw(im)
selo(d,W//2,118,74,(214,206,170))
centro(d,214,"BOLETIM DE ORIENTAÇÃO NOTURNA",f(SANSB,26),(236,232,214))
centro(d,252,"LOCALIZADOR: SNA / 0316-B    VÁLIDO ATÉ: 31/12/1989",f(MONO,13),(170,176,200))
for i,t in enumerate(["Permaneça no cômodo onde está.","Mantenha o televisor ligado.","Não responda a chamados vindos da rua,","mesmo que reconheça a voz."]):
    centro(d,300+i*30,t,f(SANS,22),(236,232,214))
centro(d,440,"O SERVIÇO AGRADECE A SUA COLABORAÇÃO",f(SANSB,15),(214,206,170))
tela(vhs(im,1.0,True),"A1_cartela_orgao")
# A2: nossa imagem como gravação da TV, 4:3, com tarja
b=Image.open(f"{S}/a13.png").convert("RGB"); w,h=b.size; cw=int(h*4/3); b=b.crop((w-cw,0,w,h))
b=b.resize((W,H)); d=ImageDraw.Draw(b)
d.rectangle((0,430,W,486),fill=(16,30,88)); d.rectangle((0,430,12,486),fill=(200,30,30))
d.text((26,436),"TELEDUCAÇÃO NOTURNA",font=f(SANSB,20),fill=(236,232,214)); d.text((26,462),"Módulo 3 · O que a televisão mostra quando ninguém assiste",font=f(SANS,15),fill=(200,204,220))
d.text((W-96,18),"SNA",font=f(SANSB,26),fill=(236,232,214))
tela(vhs(b,1.1),"A2_tarja_teleducacao")
# ---- B: fita educativa infantil (serifa amarela em verde-petróleo)
im=Image.new("RGB",(W,H),(24,64,62)); d=ImageDraw.Draw(im)
p=Image.open(f"{S}/a01.png").convert("RGB"); p=p.resize((360,int(360*p.size[1]/p.size[0])))
im.paste(p,((W-360)//2,40)); 
for i,t in enumerate(["Lição 4: Quem mora na sua casa?","Conte as pessoas que dormem no seu quarto.","Se o número mudou durante a noite,","não conte de novo. Que divertido!"]):
    centro(d,272+i*44+(0 if i else 0),t,f(SERI if i else SERI,30 if i==0 else 25),(232,206,120))
tela(vhs(im,0.8),"B1_fita_educativa")
# ---- C: dossiê do Abrigo (papel, foto colada, datilografia, carimbo)
pap=np.ones((H,W,3),np.float32)*np.array([0.86,0.83,0.74]); pap+=rng.normal(0,0.02,(H,W,1)); im=Image.fromarray(np.uint8(np.clip(pap,0,1)*255)); d=ImageDraw.Draw(im)
d.text((40,30),"ÚLTIMO ABRIGO — ARQUIVO DE OCORRÊNCIAS",font=f(COUR,18),fill=(40,36,34))
d.text((40,56),"PROVA A-01      LOCAL: dormitório      HORA: 03:00",font=f(COUR,15),fill=(40,36,34))
p=Image.open(f"{S}/a01.png").convert("L").convert("RGB").resize((380,214)); im.paste(p,(40,96))
d.rectangle((40,96,420,310),outline=(30,30,30),width=2)
for i,t in enumerate(["Declaração da testemunha:","\"a TV estava desligada","quando acordei. A luz","vermelha não.\""]):
    d.text((440,100+i*26),t,font=f(COUR,16),fill=(40,36,34))
d.text((40,330),"Observação: a pessoa na cama não foi identificada.",font=f(COUR,16),fill=(40,36,34))
d.text((40,356),"Os moradores afirmam que dormiam no quarto ao lado.",font=f(COUR,16),fill=(40,36,34))
st=Image.new("L",(300,70)); sd=ImageDraw.Draw(st); sd.rectangle((2,2,297,67),outline=255,width=4); sd.text((18,12),"NÃO ARQUIVAR",font=f(SANSB,34),fill=255)
st=st.rotate(8,expand=True); im.paste(Image.new("RGB",st.size,(170,30,30)),(390,380),st.point(lambda v:int(v*0.8)))
tela(vhs(im,0.6),"C1_dossie")
