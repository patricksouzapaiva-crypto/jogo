import cv2,numpy as np
D='/tmp/claude-0/outros/ep5-proibidos/imagens/';i=cv2.imread(D+'foge_v3.png');E=4;big=cv2.resize(i[370:530,390:790],None,fx=E,fy=E,interpolation=cv2.INTER_CUBIC);H,W=big.shape[:2]
leg=[(34,100),(40,165),(95,238),(200,358),(276,458),(312,446),(320,490),(288,548),(212,588),(208,614),(235,626),(332,616),(400,568),(425,578),(486,522),(478,488),(410,398),(408,368),(362,322),(326,266),(290,212),(262,186),(240,100)]
m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(leg)],255)
dx,dy=790,-46;M=np.float32([[1,0,dx],[0,1,dy]]);L=cv2.warpAffine(big,M,(W,H));mm=cv2.warpAffine(m,M,(W,H))
# o topo copiado traz a barra do casaco 1: pinta de calça escura (sombra do casaco)
y0=np.arange(H)[:,None];top=((y0<190+dy)&(mm>0));L[top]=(18,16,18)
exc=np.array([(1003,100),(1030,245),(1058,268),(1200,305),(1365,342),(1400,335),(1600,335),(1600,0),(868,0),(872,140),(880,204),(945,152)]);mm=cv2.fillPoly(mm,[exc],0);mm[:200,:874]=0
a=cv2.GaussianBlur(mm,(0,0),1.2)[...,None]/255.;big=(big*(1-a)+L*a).astype(np.uint8)
e=np.array([(max(x+dx+2,0),y+dy) for x,y in leg[1:5]]);cv2.polylines(big,[e[0:]],False,(8,8,10),9,cv2.LINE_AA)
o=i.copy();sm=cv2.resize(big,(400,160),interpolation=cv2.INTER_AREA);k=cv2.resize(cv2.dilate(mm,np.ones((9,9))),(400,160),interpolation=cv2.INTER_AREA)>0
o[370:530,390:790][k]=sm[k];cv2.imwrite(D+'foge.png',o);cv2.imwrite('/dev/shm/ep5/s/k.png',cv2.resize(o[130:540,320:900],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
