  // ---------- Fundo do mar ----------
  const PELE={
    viva:{esc:'#6a1440',base:'#dd3f2c',claro:'#ff8a3c',luz:'#ffd88a',baixo:'#ffe2bd',vent:'#f58a6c',anel:'#b03c34',ponto:'#8e1f35',traco:'#2a0f2c'},
    pedra:{esc:'#123a56',base:'#2f7280',claro:'#72ab96',luz:'#f0dfa4',baixo:'#a9c7a6',vent:'#79a792',anel:'#3f7680',ponto:'#1c4f66',traco:'#0b2844'}
  };
  // ---------- Polvo ----------
  // Luz aplicada sobre a silhueta pronta: contorno claro do sol, sombra do lado oposto e rede de luz da água na pele.
  function iluminar(b,x,t,k=1){
    const w=b.width,h=b.height,e=max(1,2*fator),W2=round(w/e),H2=round(h/e),f=fator/e;
    const faz=(nome,cor,dx,dy)=>{
      const [m,z]=camada(nome,e);z.drawImage(b,0,0,W2,H2);z.globalCompositeOperation='source-in';z.fillStyle=cor;z.fillRect(0,0,W2,H2);
      z.globalCompositeOperation='destination-out';z.drawImage(b,dx*f,dy*f,W2,H2);const q=Math.ceil(abs(dx*f))+1,v=Math.ceil(abs(dy*f))+1;z.clearRect(dx>0?0:W2-q,0,q,H2);z.clearRect(0,dy>0?0:H2-v,W2,v);return m};
    const luz=faz('rim1','#ffefc0',-8,12),som=faz('rim2','#0a1248',15,-20);
    x.save();x.setTransform(1,0,0,1,0,0);x.imageSmoothingQuality='high';
    x.globalCompositeOperation='multiply';x.globalAlpha=.40*k;x.drawImage(som,0,0,w,h);x.globalCompositeOperation='overlay';x.globalAlpha=.75*k*brilho;x.drawImage(luz,0,0,w,h);
    x.restore();
    // A rede é desenhada pequena e ampliada: vira mancha macia de luz, não linha.
    const g=max(1,9*fator),[n1,y]=camada('rede',g),old=c;c=y;c.setTransform(fator/g,0,0,fator/g,0,0);redeLuz(t);c=old;
    y.setTransform(1,0,0,1,0,0);y.globalCompositeOperation='destination-in';y.drawImage(b,0,0,n1.width,n1.height);
    x.save();x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='soft-light';x.imageSmoothingQuality='high';x.globalAlpha=.50*k*brilho;x.drawImage(n1,0,0,w,h);x.restore()
  }
  // Cáusticas: células deformadas que dançam devagar.
  function redeLuz(t){
    c.beginPath();
    for(let j=0;j<17;j++)for(let i=0;i<11;i++){
      const P=(a,b)=>[a*112-40+34*sin(b*2.1+t*1.1+a)+16*sin(a*3.3-t*1.7),620+b*82+30*sin(a*1.9+t*1.3+b*.7)+14*sin(b*2.7+t*1.9)];
      const o=j%2*.5,[x,y]=P(i+o,j),[x2,y2]=P(i+1+o,j),[x3,y3]=P(i+.5+o,j+1);
      c.moveTo(x,y);c.quadraticCurveTo((x+x2)/2,(y+y2)/2+20,x2,y2);c.moveTo(x,y);c.quadraticCurveTo((x+x3)/2+16,(y+y3)/2,x3,y3)
    }
    c.strokeStyle='#fdffd8';c.lineWidth=9;c.stroke()
  }
  const SEG=[[-100,66],[-146,20,-182,-64,-164,-164],[-142,-284,-40,-366,66,-352],[186,-336,244,-236,214,-134],[194,-62,142,14,104,66],[66,104,-66,104,-100,66]];
  const MANTO='M'+SEG[0].join(' ')+SEG.slice(1).map(v=>' C'+v.join(' ')).join('')+'Z';
  // Pontos do contorno (só a cúpula) com a direção para fora.
  const CUPULA=(()=>{const out=[];let [x0,y0]=SEG[0];
    for(const [a,b,d,e,x,y] of SEG.slice(1,5)){for(let i=0;i<9;i++){const u=i/9,v=1-u,q=(p0,p1,p2,p3)=>v*v*v*p0+3*v*v*u*p1+3*v*u*u*p2+u*u*u*p3,dq=(p0,p1,p2,p3)=>v*v*(p1-p0)+2*v*u*(p2-p1)+u*u*(p3-p2);
      out.push([q(x0,a,d,x),q(y0,b,e,y),atan2(-dq(x0,a,d,x),dq(y0,b,e,y))+0])}x0=x;y0=y}return out.slice(3,-3)})();
  function pontas(pe,rel,larg,resp,sem){
    const r=aleatorio(sem);
    CUPULA.forEach(([x,y,n],i)=>{const vao=sin(i*1.27+sem*2.1)+.5*sin(i*.53+sem);for(let k=0;k<2;k++){if(vao<-.05){r();r();r();r();continue}
      const X=x*larg+(r()-.5)*14,Y=66+(y-66)*resp+(r()-.5)*10,h=rel*(1+11*r()*min(1,vao+.35)),R=rel*(4+9*r()),dx=cos(n),dy=sin(n);
      ln([X-dx*6,Y-dy*6,X+dx*h,Y+dy*h],pe.traco,R*1.5+5);ln([X-dx*8,Y-dy*8,X+dx*h,Y+dy*h],i%3?pe.base:pe.claro,R*1.5);bola(X+dx*h+R*.2,Y+dy*h-R*.2,R*.30,pe.claro)}
    })
  }
  function manto(nome){
    return textura('manto-'+nome,1200,1200,()=>{
      const pe=PELE[nome],viva=nome==='viva',r=aleatorio(viva?55:91);
      c.scale(2.5,2.5);c.translate(225,372);
      p(MANTO,cores(c.createRadialGradient(-20,-240,14,24,-130,310),[pe.luz,pe.claro,pe.base,pe.esc]),pe.traco,viva?7:5.5);
      corte(MANTO,()=>{
        for(let i=0;i<70;i++){const x=(r()-.5)*440,y=100-470*r();op(.13+.17*r(),()=>elipse(x,y,16+42*r(),10+24*r(),r()*3,i%2?pe.ponto:pe.claro))}
        // Reticulado fino da pele: manchinhas claras cercadas de sulcos.
        for(let j=0;j<26;j++)for(let i=0;i<24;i++){
          const x=-215+(i+(j%2)*.5)*19+6*r(),y=-352+j*18+6*r(),d=hypot(x+20,y+240)/340;
          op(.30+.25*r(),()=>elipse(x,y,5+4*r(),4+3*r(),r()*3,r()<.72-.4*d?pe.luz:pe.claro));
        }
        for(let i=0;i<1100;i++){const x=(r()-.5)*440,y=100-470*r(),d=hypot(x+20,y+240)/340;bola(x,y,.7+2.6*r()**2,r()<.25+.4*(1-d)?pe.luz+'80':pe.ponto+(r()<.5?'b0':'70'))}
        if(!viva){
          for(let i=0;i<40;i++){const x=(r()-.5)*400,y=90-440*r();elipse(x,y,10+30*r(),5+12*r(),r()-.5,['#d8d29a','#164763','#c98f7a','#6fb09a'][i%4]+'60')}
          p('M-230 -120 L-172 -96 L-150 -130 L-112 -60 L-70 -78 L-42 -14 L16 -34 L44 14 L96 -6 L128 30 L240 4 L240 120 L-240 120Z',pe.esc+'94');
          p('M-230 -30 L-150 -8 L-120 -34 L-70 26 L-10 14 L30 48 L240 40 L240 120 L-240 120Z','#0a2546a0');
          p('M20 -352 C110 -350 196 -300 214 -190 L186 -214 L176 -178 L140 -236 L112 -212 L92 -268 L52 -256 L34 -306Z','#fff0b88c');
          for(let i=0;i<9;i++){const x=(r()-.5)*300,y=20-300*r(),k=30+40*r();ln([x,y,x+k*.4,y+k*.25,x+k*.5,y+k*.7],pe.esc+'b0',3.5);ln([x+3,y-1,x+k*.4+3,y+k*.25-1],pe.luz+'90',1.8)}
        }
        box(-240,-40,480,160,vertical(-40,110,pe.esc+'00',pe.esc+'55'));
        if(viva){
          p('M-124 -178 C-128 -250 -70 -318 18 -330 C-50 -296 -92 -250 -104 -182 C-106 -166 -123 -164 -124 -178Z','#fff6d8e0');elipse(-126,-150,8,20,.14,'#fff6d8c0');
          p('M150 -300 Q196 -262 194 -196 Q176 -258 138 -292Z','#ffd0a060')
        }
      });
      p(MANTO,null,pe.traco,viva?7:5.5)
    })
  }
  function coroa(x,y,l,sem,t){ // moradores no alto da pedra
    c.drawImage(textura('coroa'+sem,520,300,()=>{const r=aleatorio(sem*31);for(let i=0;i<9;i++){const u=i/8*2-1;coralAoAcaso(260+u*l*.8,250+u*u*34,(44+46*r())*(1-.35*abs(u)),longe(RC[CORES[floor(r()*6)]],.08,'#0a2c54'),r)}for(let i=0;i<8;i++){const u=r()*2-1;tufo(260+u*l,262+u*u*40,30+34*r(),r,'#0d3f56',i%3?'#6fd0b4':'#ffd27a',7)}}),x-260,y-250)
  }
  function pedregulho(x,y,sx,sy,sem,t){
    const w=225*abs(sx),h=430*sy;
    c.drawImage(textura('pedra'+sem,900,760,()=>{
      const r=aleatorio(sem*97),pe=PELE.pedra,P=[],n=15;c.translate(450,640);
      for(let i=0;i<=n;i++){const a=pi+pi*i/n,k=.90+.20*r()+.07*sin(i*2.1+sem);P.push([cos(a)*w*k*1.08,sin(a)*h*(.92+.14*r())*(1-.10*abs(cos(a)))])}
      P.push([w*1.0,6],[w*.6,20],[w*.1,12],[-w*.5,22],[-w*1.02,4]);
      const forma=()=>{c.beginPath();const m=P.length;for(let i=0;i<m;i++){const A=P[i],B=P[(i+1)%m],q=.20,d=P[(i+m-1)%m];const e=[L(A[0],d[0],q),L(A[1],d[1],q)],g=[L(A[0],B[0],q),L(A[1],B[1],q)];i?c.lineTo(e[0],e[1]):c.moveTo(e[0],e[1]);c.quadraticCurveTo(A[0],A[1],g[0],g[1])}c.closePath()};
      forma();
      c.fillStyle=cores(c.createRadialGradient(w*.35,-h*.95,10,0,-h*.3,h*1.15),[pe.luz,pe.claro,pe.base,pe.esc]);c.fill();
      c.save();forma();c.clip();
      for(let i=0;i<150;i++){const X=(r()*2-1)*w*1.1,Y=60-r()*h*1.1;op(.20+.3*r(),()=>elipse(X,Y,8+26*r(),5+11*r(),r()-.5,[pe.claro,pe.anel,pe.esc,'#d8d29a','#c98f7a'][i%5]))}
      for(let i=0;i<170;i++){const X=(r()*2-1)*w*1.1,Y=60-r()*h*1.1;bola(X,Y,1.5+4.5*r(),i%3?pe.luz+'a0':pe.esc+'c0')}
      // facetas: planos de luz e de sombra partindo de uma quina
      for(let j=0;j<3;j++){const X=(-.5+.5*j)*w+30*(r()-.5),Y=-h*(.62-.12*j);pol([X,-h*1.2,X-w*.10,Y,X+w*.13,Y+h*.24,X-w*.02,Y+h*.52,X+w*.08,80,X-w*.62,80,X-w*.55,Y+h*.10],pe.esc+['8c','52','40'][j]);
        pol([X-w*.10,Y,X+w*.13,Y+h*.24,X+w*.44,Y+h*.13,X+w*.32,Y-h*.13],pe.luz+'48');ln([X,-h*1.2,X-w*.10,Y,X+w*.13,Y+h*.24,X-w*.02,Y+h*.52,X+w*.08,80],pe.traco+'90',4.5);ln([X-w*.10+4,Y-2,X+w*.13+4,Y+h*.24-2],pe.luz+'a0',2.2)}
      p('M'+(-w*1.3)+' -40 L'+(-w*.7)+' -20 L'+(-w*.45)+' -70 L'+(-w*.1)+' -8 L'+(w*.3)+' -30 L'+(w*.6)+' 6 L'+(w*1.3)+' -16 L'+(w*1.3)+' 100 L'+(-w*1.3)+' 100Z','#0a2546a8');
      c.restore();forma();pintar(null,pe.traco,6);
      for(let i=1;i<n;i++)if(r()<.5){const [X,Y]=P[i];coralAoAcaso(X*.97,Y*.95+16,(30+34*r()),longe(RC[CORES[floor(r()*6)]],.08,'#0a2c54'),r)}
      for(let i=0;i<13;i++){const v=P[1+floor(r()*(n-1))];tufo(v[0]*.94,v[1]*.92+18,28+40*r(),r,'#0d3f56',i%3?'#6fd0b4':'#ffd27a',7)}
    }),x-450,y-574);
    coroa(x+16*sx,y+66-h*.98+14,130*abs(sx),sem,t)
  }
  function caminhoBraco(x,y,a0,len,curva,fase,t,viva=1){
    const n=54,P=[];let a=a0+.05*sin(t*1.1+fase)*viva;
    for(let i=0;i<=n;i++){
      const s=i/n,d=len/n*(1.12-.24*s);P.push([x,y,a,s]);
      x+=cos(a)*d;y+=sin(a)*d;
      // A onda corre da base para a ponta; a ponta enrola em espiral.
      a+=(curva[0]+curva[1]*s+curva[2]*s**4*1.35)/n+viva*(.062*sin(t*1.7+fase-s*7)*(.2+s)+.05*sin(t*2.6+fase*2-s*12)*s*s)*agitacao
    }return P
  }
  function braco(P,w0,pe,lado,relevo,sem,sombra){
    const W=s=>w0*(1-s)**.95*(1+.34*exp(-s*8))+2.2,A=[],B=[],C=[],D=[],E2=[];
    for(const [x,y,a,s] of P){const w=W(s),nx=-sin(a)*lado,ny=cos(a)*lado;
      A.push(x-nx*w,y-ny*w);B.unshift(x+nx*w,y+ny*w);C.push(x+nx*w*.10,y+ny*w*.10);D.push(x-nx*w*.58,y-ny*w*.58);E2.push(x-nx*w*.15,y-ny*w*.15)}
    if(sombra){c.save();c.globalCompositeOperation='source-atop';c.translate(7,20);pol([...A,...B],pe.esc+'70',pe.esc+'48',13);c.restore()}
    pol([...A,...B],grad(P[0][0],P[0][1],P[30][0],P[30][1],pe.base,pe.base,pe.claro),pe.traco,7);
    pol([...C,...B],grad(P[0][0],P[0][1],P[30][0],P[30][1],pe.vent,pe.baixo,pe.luz));
    ln(E2,pe.esc+'50',w0*.20);ln(C,pe.anel,2.6);
    const passo=hypot(P[1][0]-P[0][0],P[1][1]-P[0][1]);
    for(let i=1.2,k=0;i<P.length-1;k++){
      const [x,y,a,s]=P[floor(i)],w=W(s),nx=-sin(a)*lado,ny=cos(a)*lado,q=w*.36;
      if(q>1.8)grupo(x+nx*w*.60,y+ny*w*.60,()=>{
        elipse(1.5,q*.22,q*1.04,q*.92,0,pe.anel+'b0');bola(0,0,q,cores(c.createRadialGradient(-q*.3,-q*.3,1,0,0,q),['#fffbe8',pe.luz,pe.baixo]),pe.anel,max(1,q*.13),q*.88);
        bola(0,0,q*.46,pe.vent,pe.anel,max(.7,q*.09),q*.40);if(q>6)elipse(-q*.42,-q*.40,q*.17,q*.10,-.6,'#ffffff')},1,a);
      i+=max(.5,q*2.08/passo)
    }
    // Volume: faixa de luz molhada e manchas.
    ln(D,pe.luz+'70',w0*.17);ln(D.slice(8,52),'#fff6dcd0',w0*.055);
    const r=aleatorio(sem);
    for(let i=0;i<60;i++){
      const [x,y,a,s]=P[floor(r()*46)],w=W(s),nx=-sin(a)*lado,ny=cos(a)*lado,k=.02-.88*r();
      bola(x+nx*w*k,y+ny*w*k,(1.6+r()*6.5)*(1-s*.75),i%3?pe.ponto+'a8':pe.luz+'98')
    }
    if(relevo>0)for(let i=2;i<44;i+=2){
      const [x,y,a,s]=P[i],w=W(s),nx=-sin(a)*lado,ny=cos(a)*lado,h=relevo*(9+12*r())*(1-s);
      pol([x-nx*w+cos(a)*8,y-ny*w+sin(a)*8,x-nx*(w+h),y-ny*(w+h),x-nx*w-cos(a)*8,y-ny*w-sin(a)*8],i%4?pe.claro:pe.base,pe.traco,2.5,false)
    }
  }
  // Olho saltado que nasce da pele: contorno só em cima, íris dourada e pupila em barra.
  function olhoPolvo(x,l,t,pe,fechar,olha,dil,bravo=0){
    grupo(x,14,()=>{
      const M='M-66 52 C-84 -8 -58 -62 -2 -64 C54 -64 82 -14 64 50 Q0 84 -66 52Z';
      p(M,cores(c.createRadialGradient(-14,-34,3,0,4,80),[pe.luz,pe.claro,pe.base,pe.base+'00']));
      p('M-70 36 C-82 -16 -56 -62 -2 -64 C54 -64 80 -20 68 34',null,pe.traco,5.5);
      p('M-52 -24 Q-32 -56 6 -55 Q-24 -46 -42 -14Z','#fff6dcb0');
      const d='M-50 6 C-50 -45 48 -47 50 4 C48 50 -44 52 -50 6Z';
      p(d,'#2a0f24',pe.traco,6);
      corte(d,()=>{
        const [ox,oy]=olha;
        bola(ox,oy,50,cores(c.createRadialGradient(ox,oy+18,4,ox,oy,51),['#fffbd0','#ffdc6a','#f59a2e','#a8432a','#3a1024']));
        for(let i=0;i<44;i++){const a=i*tau/44;ln([...pc(ox,oy,a,24+3*(i%3)),...pc(ox,oy,a,44)],i%2?'#fff0a878':'#8a301e60',1.8)}
        grupo(ox,oy,()=>{c.scale(.9+.12*dil,.62+.62*dil);
          p('M-35 0 C-36 -17 -22 -19 -12 -13 Q0 -8 12 -13 C22 -19 36 -17 35 0 C36 18 20 20 0 19 C-20 20 -36 18 -35 0Z','#0d0614','#4a1626',2.4)});
        p('M-50 -50 L50 -50 L50 -14 Q0 -36 -50 -10Z','#1a082266');
        bola(ox-16,oy-19,11,'#ffffff');bola(ox+19,oy+15,5.2,'#fff6d8');elipse(ox-2,oy+34,22,5,0,'#fff3b870');
        // pálpebras que se encontram no meio
        const y1=-52+62*fechar,y2=54-40*fechar;
        p('M-60 -60 L60 -60 L60 '+(y1+4)+' Q0 '+(y1+10-14*(1-fechar)+10*bravo)+' -60 '+(y1+4)+'Z',vertical(-50,20,pe.claro,pe.base),pe.traco,4.5);
        p('M-60 66 L60 66 L60 '+y2+' Q0 '+(y2-6*fechar)+' -60 '+y2+'Z',pe.claro,pe.traco,3.5)
      });
      p('M-52 2 C-50 -48 50 -50 52 0',null,pe.traco,7)
    },.94,.05*l)
  }
  function polvo(t,nome,relevo,olha,fechar,baixo,olhos,imp,dil){
    const pe=PELE[nome],viva=1-baixo,ar=sin(t*2.1),resp=(1+.026*ar)*(1-.27*baixo)*(1+.16*imp),larg=(1-.022*ar)*(1+.13*baixo)*(1-.10*imp);
    const B=[// x, y, ângulo, comprimento, curvatura, largura, lado — os quatro primeiros ficam atrás
      [-92,84,2.92,640,[-1.0,-1.3,-9.5],50,1],[96,80,.10,600,[1.5,1.0,10.5],50,-1],
      [-62,112,2.02,560,[1.9,-2.8,-9],54,1],[66,112,1.24,600,[-2.2,3.2,9],54,-1],
      [-84,104,2.46,690,[1.2,.9,8.5],62,-1],[86,104,.66,700,[-.7,-1.6,-9.5],62,1],
      [-28,124,1.92,600,[-1.2,2.4,10.5],62,-1],[32,124,1.28,560,[1.5,-3.0,-11],62,1]];
    if(baixo<.985)B.forEach((b,i)=>{
      const P=caminhoBraco(b[0],b[1]-130*baixo,b[2]+(b[0]<0?1:-1)*.42*imp,b[3]*(1-.93*baixo)*(1-.10*imp),b[4],i*1.37,t,viva);
      braco(P,b[5]*(1-.45*baixo),pe,b[6],relevo,300+i,i>3);
      if(i===3){c.save();c.globalCompositeOperation='source-atop';c.globalAlpha=.34;c.setTransform(1,0,0,1,0,0);c.fillStyle=pe.esc;c.fillRect(0,0,tela.width,tela.height);c.restore()}
    });
    const gira=viva*(.085*sin(t*1.05-.7)+.03*sin(t*2.1-.4));
    grupo(0,66,()=>{c.translate(0,-66);
      if(baixo<.9){ // sifão respirando ao lado da cabeça
        op(viva,()=>grupo(136,34,()=>{const f=1+.10*ar;p('M-34 -22 Q12 -34 44 '+(-19*f)+' L46 '+(17*f)+' Q8 28 -34 24Z',vertical(-26,26,pe.claro,pe.base,pe.esc),pe.traco,5.5);elipse(45,-1,9,18*f,.03,'#3a1024');elipse(46,-1,5,12*f,.03,'#160612')},1,.32))}
      if(relevo>0)pontas(pe,relevo,larg,resp,12);
      grupo(0,66,()=>{c.scale(larg,resp);c.drawImage(manto(nome),-225,-438,480,480);
        // Cromatóforos vivos: ondas de pontos que incham e murcham pela cabeça.
        if(nome==='viva'){c.translate(0,-66);const r=aleatorio(808);
          for(let i=0;i<170;i++){const x=(r()-.5)*380+20,y=60-400*r(),m=r();if(hypot((x-24)/172,(y+140)/192)>1)continue;
            const o=.5+.5*sin(y*.021+x*.008+t*2.6+m*1.4),q=(2+8*m*m)*(.25+.95*o*o);bola(x,y,q,m>.8?'#5a1230c8':'#96203cb8')}}
      });
      if(baixo>.02)op(E(.35,1,baixo),()=>coroa(28,66-418*resp+20,120,7,t));
      if(relevo>0){const r=aleatorio(31);for(let i=0;i<26;i++){const x=(r()-.5)*290+20,y=66+(-86-270*r())*resp,h=relevo*(1-.7*baixo)*(9+15*r());if(hypot((x-20)/175,((y-66)/resp+216)/180)>.86)continue;p('M'+(x-9)+' '+y+' Q'+(x-2)+' '+(y-h)+' '+(x+3)+' '+(y-h)+' Q'+(x+5)+' '+(y-h*.4)+' '+(x+10)+' '+y,i%2?pe.claro:pe.luz,pe.traco,2.4)}}
    },1,gira);
    if(viva>.12)op(E(.12,.30,viva),()=>grupo(0,34,()=>{c.scale(.62+.38*viva,.35+.65*viva);c.translate(0,-34);
      // Membrana: pele esticada entre os braços, com pregas e borda clara.
      const o=6*sin(t*1.9),saia='M-104 34 C-126 84 -176 122 -206 '+(150+o)+' Q-150 '+(142+o)+' -118 194 Q-74 160 -40 '+(214-o)+' Q-4 172 26 '+(212+o)+' Q64 160 108 192 Q144 '+(140-o)+' 206 '+(148-o)+' C176 120 128 82 106 34Z';
      c.save();c.globalCompositeOperation='source-atop';c.translate(4,20);p(saia,pe.esc+'60');c.restore();
      p(saia,vertical(30,212,pe.base+'00',pe.base,pe.base,pe.claro));
      p(saia.replace('Z',''),null,pe.traco,6);
      corte(saia,()=>{
        const r=aleatorio(71);for(let i=0;i<150;i++)bola((r()-.5)*400,76+140*r(),1+4.8*r()**2,i%3?pe.ponto+'a0':pe.luz+'90');
        for(let i=-4;i<=4;i++){p('M'+(i*20)+' 100 Q'+(i*34)+' 140 '+(i*46)+' 206',null,pe.esc+'58',7);p('M'+(i*20+6)+' 104 Q'+(i*34+7)+' 142 '+(i*46+8)+' 204',null,pe.luz+'60',3)}
        p('M-206 '+(150+o)+' Q-150 '+(142+o)+' -118 194 Q-74 160 -40 '+(214-o)+' Q-4 172 26 '+(212+o)+' Q64 160 108 192 Q144 '+(140-o)+' 206 '+(148-o),null,pe.luz+'b0',12)
      });
    }));
    if(olhos>0)grupo(0,-4*baixo,()=>{c.globalAlpha*=olhos;olhoPolvo(-78,-1,t,pe,fechar,olha,dil);olhoPolvo(82,1,t,pe,fechar,olha,dil)},1,gira*.35)
  }
  // Tudo num só recorte: camuflagem, cor viva revelada em pontos a partir do olho, e a luz por cima.
  function polvoVivo(t,q,x,y,s,o){
    const m=c.getTransform(),old=c,relevo=1-E(.1,.7,q),baixo=1-E(.06,.60,q);
    const pinta=(ctx,n)=>{ctx.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);ctx.lineJoin='round';ctx.lineCap='round';c=ctx;grupo(x,y,()=>polvo(t,n,n==='viva'&&q>=1?0:relevo,o.olha,o.fechar,baixo,o.olhos,o.imp,o.dil),s,o.ang);c=old};
    const [a,xa]=camada('polvo',1);
    if(q<1)pinta(xa,'pedra');else pinta(xa,'viva');
    if(q>0&&q<1){
      const [b,k]=camada('cromo',1),[b2,z]=camada('cromo2',1);pinta(k,'viva');
      z.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);z.fillStyle='#fff';const r=aleatorio(4);z.beginPath();
      for(let j=0;j<78;j++)for(let i=0;i<48;i++){
        const X=(i+(j%2)*.5)*24-20+7*r(),Y=440+j*19+7*r(),d=hypot(X-x+70*s,Y-y-20)/1000+.10*r(),R=18.5*E(d,d+.22,q*1.32);
        if(R>.3){z.moveTo(X+R,Y);z.arc(X,Y,R,0,tau)}
      }z.fill();
      k.setTransform(1,0,0,1,0,0);k.globalCompositeOperation='destination-in';k.drawImage(b2,0,0);
      xa.setTransform(1,0,0,1,0,0);xa.drawImage(b,0,0)
    }
    iluminar(a,xa,t);
    c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(a,0,0);c.restore()
  }
  // Areia e bolhas que sobem quando ele se solta do chão.
  function estouro(dt,x,y,bolhasAtras){
    if(dt<0||dt>2.6)return;const r=aleatorio(606);
    if(!bolhasAtras)for(let i=0;i<46;i++){
      const a=-pi*r(),v=(150+420*r()),k=1-exp(-dt*2.4),X=x+cos(a)*v*k*1.15+(r()-.5)*300,Y=y+sin(a)*v*k*.42+30*dt*dt,R=(16+54*r())*(.4+k);
      op((1-dt/2.6)**1.6*.42,()=>halo(X,Y,R,'#e8dcaad0','#c9c08a60','#a9b97c00'))
    }
    if(bolhasAtras)for(let i=0;i<34;i++){const v=170+300*r(),R=4+13*r()**2,X=x+(r()-.5)*760+20*sin(dt*6+i),Y=y-60-v*dt-60*r();op((1-dt/2.6)*.9,()=>{bola(X,Y,R,'#d8fff630','#e6fffa',2);bola(X-R*.35,Y-R*.38,R*.24,'#ffffff')})}
  }
  function cenaPolvo(u,t){
    const d=t; // segundos desde o início da cena de teste
    const q=E(3.35,4.45,d),abre=E(2.45,2.75,d),imp=gauss((d-3.42)/.10)*-.55+gauss((d-3.86)/.20)-.35*gauss((d-4.35)/.18);
    // Olha para a esquerda, para a direita e só então encara a câmera.
    const ox=-15*E(2.70,2.82,d)+30*E(2.98,3.10,d)-15*E(3.24,3.34,d)+q*7*sin(d*1.3),oy=2+q*3*sin(d*.9);
    const z=1.02+.05*u*movimento+.055*E(2.4,3.3,d)-.055*E(3.35,3.9,d)+.02*exp(-max(0,d-3.5)*3)*(d>3.5?sin(d*38):0);
    palcoRecife(t,()=>{
      pedras(t);
      op(.6,()=>elipse(545,L(1362,1452,q),L(270,360,q),L(34,40,q),0,'#04142e'));
      estouro(d-3.5,540,1360,true);
      polvoVivo(t,q,540,L(1258,1118,E(0,.6,q))-40*imp+9*q*sin(t*1.7),1.18,{ang:.035*q*sin(t*1.1),olha:[ox,oy],fechar:max(1-abre,batida(d,5.45)),olhos:E(2.30,2.50,d),imp,dil:.25+.75*gauss((d-3.7)/.45)+.12*sin(d*2)});
      estouro(d-3.5,540,1360)
    },z)
  }
