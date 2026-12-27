"""conserta2.py : fecha as ilustrações corrigidas (junta partes limpas, tira manchas) -> /dev/shm/r/ok/NOME_ok.png"""
import cv2,numpy as np,os,sys
from PIL import Image
I='/tmp/claude-0/outros/ep6-presos/imagens/';G='/dev/shm/r/g/';O='/dev/shm/r/ok/';os.makedirs(O,exist_ok=True)
le=lambda p:np.array(Image.open(p).convert('RGB'))[:,:,::-1].copy()
def junta(base,limpo,poli,caixa):
    """traz para a base a região poli vinda da versão limpa, alinhada pelo entorno (caixa)"""
    x0,y0,x1,y1=caixa;g=lambda a:cv2.cvtColor(a[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
    m=np.zeros(base.shape[:2],np.float32);cv2.fillPoly(m,[np.int32(poli)],1.);fora=(cv2.dilate(m,np.ones((9,9)))[y0:y1,x0:x1]<.5).astype(np.uint8)*255
    M=np.eye(2,3,dtype=np.float32);cc,M=cv2.findTransformECC(g(base),g(limpo),M,cv2.MOTION_TRANSLATION,(3,200,1e-6),fora,3);print('alinhou',round(cc,3),M[:,2])
    M=np.float32([[1,0,M[0,2]],[0,1,M[1,2]]]);w=cv2.warpAffine(limpo,M,(base.shape[1],base.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.GaussianBlur(m,(0,0),.8)[...,None];return np.clip(base*(1-m)+w*m,0,255).astype(np.uint8)
def salva(n,a):cv2.imwrite(O+n+'_ok.png',a)
def portao():
    # recorte 3x: canto (300,270); calombo em x 605..705, y 350..436
    q=lambda p:[(300+x/3,270+y/3) for x,y in p]
    salva('u_portao',junta(le(I+'u_portao_ok.webp'),le(G+'u_portao_e_701.png'),q([(611,345),(640,345),(712,392),(712,430),(612,424)]),(500,330,590,420)))
def recusa():
    q=lambda p:[(520+(x-960)/1.5,40+(y-540)/1.5) for x,y in p]
    salva('u_recusa',junta(le(I+'u_recusa.webp'),le(G+'u_recusa_e_701.png'),q([(1497,925),(1552,925),(1552,990),(1500,990)]),(830,200,980,380)))
def volta():
    a=le(G+'v_volta_n_702.png');x0,y0,x1,y1=355,321,445,368;L,R=np.median(a[y0:y1,x0-8:x0],1)[:,None],np.median(a[y0:y1,x1:x1+8],1)[:,None];t=np.linspace(0,1,x1-x0)[None,:,None];a[y0:y1,x0:x1]=L*(1-t)+R*t;salva('v_volta',a)
def direto():
    for n,o in dict(u_dorme='u_dorme_n_702',h_estatua='h_estatua_n_702',i_nojo='i_nojo_n_701',e_coletiva='e_coletiva_e_701').items():salva(n,le(G+o+'.png'))
def rebanho():
    # tira a marca que parece um brinco na anca: cobre com o pelo liso ao lado
    a=le(G+'v_rebanho_n2_801.png');x0,y0,x1,y1=280,206,330,296;m=np.zeros(a.shape[:2],np.uint8);cv2.ellipse(m,(303,248),(22,42),0,0,360,255,-1)
    b=a.copy();b[y0:y1,x0:x1]=a[y0+28:y1+28,x0+52:x1+52];w=cv2.GaussianBlur(m,(0,0),3)[...,None]/255.;a=np.clip(a*(1-w)+b*w,0,255).astype(np.uint8)
    # rebanho do fundo: a vaca da esquerda tinha cinco patas e um penduricalho; a da direita, um calombo branco atrás
    e=lambda x0,y0,k:(lambda L:[(x0+x/k,y0+y/k) for x,y in L]);q=e(30,190,950/245);v=e(800,190,4.5)
    def mancha(poli,cor):
        z=4;x,y,W,H=cv2.boundingRect(np.int32(poli));x-=4;y-=4;W+=8;H+=8;r=cv2.resize(a[y:y+H,x:x+W],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);cv2.fillPoly(r,[np.int32([((X-x)*z,(Y-y)*z) for X,Y in poli])],cor,cv2.LINE_AA);a[y:y+H,x:x+W]=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)
    def traco(L,esp):
        z=4;P=np.int32([(X*z,Y*z) for X,Y in L]);x,y,W,H=cv2.boundingRect(P);x=x//z-4;y=y//z-4;W=W//z+9;H=H//z+9;r=cv2.resize(a[y:y+H,x:x+W],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);cv2.polylines(r,[P-np.int32([x*z,y*z])],False,(12,12,12),esp,cv2.LINE_AA);a[y:y+H,x:x+W]=cv2.resize(r,(W,H),interpolation=cv2.INTER_AREA)
    vd=tuple(int(k) for k in np.median(a[265:274,113:126].reshape(-1,3),0));print('verde',vd)
    mancha(q([(1330-950,276),(1386-950,268),(1392-950,330),(1378-950,352),(1330-950,352)]),vd);mancha(q([(1330-950,350),(1385-950,348),(1392-950,372),(1335-950,366)]),(14,26,14))
    mancha(q([(1172-950,262),(1202-950,268),(1200-950,308),(1176-950,308)]),vd)
    vv=tuple(int(k) for k in np.median(a[232:246,980:1000].reshape(-1,3),0));mancha(v([(622,76),(720,62),(806,110),(806,262),(780,300),(716,166),(676,106)]),vv);traco(v([(560,97),(630,98),(676,112),(712,160),(742,236),(784,318)]),9)
    c=(770+186/6,130+192/6);cv2.circle(a,(int(c[0]*16),int(c[1]*16)),int(4.6*16),(16,14,12),-1,cv2.LINE_AA,4);cv2.circle(a,(int((c[0]-1.4)*16),int((c[1]-1.5)*16)),int(1.5*16),(250,250,250),-1,cv2.LINE_AA,4)
    salva('v_rebanho',a)
def presos():salva('u_presos',le(G+'u_presos_n2_801.png'))
def fundo():salva('a_partem',le(G+'a_fundo_e_801.png'))
def formiga():
    # o gerador deu oito patas: apaga o par de cima, ficam as seis
    a=le(G+'r_formigav_n_802.png');E=[(205,175),(262,175),(300,235),(329,290),(329,322),(322,324),(296,306),(272,290),(262,262),(246,240),(205,215)]
    for L in(E,[(766.5-x,y) for x,y in E]):cv2.fillPoly(a,[np.int32(L)],(255,255,255),cv2.LINE_AA)
    salva('r_formigav',a)
if __name__=='__main__':[globals()[n]() for n in sys.argv[1:]]
