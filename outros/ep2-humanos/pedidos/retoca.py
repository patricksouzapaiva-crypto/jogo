"""Retoques feitos por cima das ilustrações reprovadas em um detalhe só."""
import sys,cv2,numpy as np
P='/tmp/claude-0/outros/ep2-humanos/imagens/'
def cirurgiao():
    """o parafuso só encostava no polegar: passa a ficar preso entre o polegar e o indicador"""
    a=cv2.imread(P+'cirurgiao.png');m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([[284,262],[312,215],[322,182],[356,192],[350,212],[334,238],[318,272],[312,280],[288,274]])],255);poli=np.array([[299,277],[318,277],[330,262],[300,262]]);m2=cv2.dilate(m,np.ones((5,5)));fundo=cv2.inpaint(a,m2,7,cv2.INPAINT_TELEA);d=np.abs(a.astype(int)-fundo).max(2);k=((d>26)&(m>0)).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((7,7)));n,lb,st,_=cv2.connectedComponentsWithStats(k);k=(lb==1+np.argmax(st[1:,4])).astype(np.float32)
    M=cv2.getRotationMatrix2D((320,232),58,1.16);M[0,2]+=292-320;M[1,2]+=241-232;s=(a.shape[1],a.shape[0]);pf=cv2.warpAffine(a,M,s,flags=cv2.INTER_CUBIC);pk=cv2.GaussianBlur(cv2.warpAffine(k,M,s,flags=cv2.INTER_LINEAR),(0,0),.7)[...,None];cv2.imwrite(P+'cirurgiao.png',np.clip(fundo*(1-pk)+pf*pk,0,255).astype(np.uint8))
def pedreiro():
    """tira a boca desenhada por cima da máscara e troca o fio que saía da ponta da furadeira por uma broca"""
    import skia;a=cv2.imread(P+'pedreiro.png');m=np.zeros(a.shape[:2],np.uint8);cv2.ellipse(m,(230,229),(13,16),0,0,360,255,-1);a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
    m[:]=0;cv2.polylines(m,[np.array([[694,482],[712,500],[724,520],[733,545],[738,576]])],False,255,17);a=cv2.inpaint(a,m,6,cv2.INPAINT_NS)
    g=np.dstack([a[:,:,::-1],np.full(a.shape[:2],255,np.uint8)]).copy();c=skia.Surface(g).getCanvas();c.translate(690,474);c.rotate(47);E=skia.Color(14,12,20);T=lambda co,w=0:skia.Paint(AntiAlias=True,Color=co,Style=skia.Paint.kStroke_Style if w else skia.Paint.kFill_Style,StrokeWidth=w or 1,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap)
    p=skia.Path();p.moveTo(-6,-7);p.lineTo(98,-7);p.lineTo(114,0);p.lineTo(98,7);p.lineTo(-6,7);p.close();c.drawPath(p,T(E,5));c.drawPath(p,T(skia.Color(196,200,214)));c.save();c.clipPath(p,True)
    for i in range(9):q=skia.Path();x=i*13-6;q.moveTo(x,9);q.quadTo(x+8,2,x+13,-9);c.drawPath(q,T(E,3));q.offset(4,0);c.drawPath(q,T(skia.Color(250,250,255),2))
    c.restore();cv2.imwrite(P+'pedreiro.png',g[:,:,2::-1])
globals()[sys.argv[1]]()
