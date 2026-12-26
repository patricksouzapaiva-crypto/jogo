"""conserta.py: acertos à mão nas ilustrações (grava NOME_ok.png)"""
import cv2,numpy as np
I='/tmp/claude-0/outros/ep6-presos/imagens/'
# formiga: faltava uma pata do lado esquerdo -> espelha as patas do lado direito
a=cv2.imread(I+'r_formiga.png');b=a.copy();eixo=514.5;m=cv2.warpAffine(a,np.float32([[-1,0,2*eixo],[0,1,0]]),(a.shape[1],a.shape[0]),borderValue=(255,255,255));w=np.zeros(a.shape[:2],np.float32);w[250:436,:476]=1;w=cv2.GaussianBlur(w,(0,0),1.2)[...,None];cv2.imwrite(I+'r_formiga_ok.png',(b*(1-w)+m*w).astype(np.uint8))
# ursa: sem peito nem umbigo de gente -> pelo liso
a=cv2.imread(I+'r_ursa.png');h=a.copy();cor=np.median(a[345:400,480:545].reshape(-1,3),0);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32([(432,262),(470,256),(512,262),(554,256),(592,262),(590,300),(577,330),(512,334),(450,330),(434,300)])],255);cv2.ellipse(m,(511,434),(14,14),0,0,360,255,-1);g=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.6)[...,None];h=(h*(1-g)+cor*g).astype(np.uint8)
cv2.imwrite(I+'r_ursa_ok.png',h)
