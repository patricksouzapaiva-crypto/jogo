  // ---------- Pranchas técnicas do polvo ----------
  const FIG=['cromato','musculo','nervo','camadas','papilas'];
  const NOMES=['A PELE DO POLVO','CROMATÓFORO','SISTEMA NERVOSO','CORTE DA PELE','PAPILAS'];
  const rotulo=(s,x,y,col,al='left',n=27)=>texto(s,x,y,n,'FarolMono',col,al,470,1.6);
  function guia(l,col,q,ponta=true){ // linha de chamada que se desenha
    if(q<=0)return;const n=l.length/2,tot=[];let S2=0;
    for(let i=1;i<n;i++){const d=hypot(l[2*i]-l[2*i-2],l[2*i+1]-l[2*i-1]);tot.push(d);S2+=d}
    let r=S2*q;const o=[l[0],l[1]];
    for(let i=1;i<n&&r>0;i++){const k=min(1,r/tot[i-1]);o.push(L(l[2*i-2],l[2*i],k),L(l[2*i-1],l[2*i+1],k));r-=tot[i-1]}
    ln(o,col,2.6);if(ponta)bola(l[0],l[1],6.5,col)
  }
  function seta(x,y,x2,y2,col,w=5,q=1){
    if(q<=0)return;const a=atan2(y2-y,x2-x);x2=L(x,x2,q);y2=L(y,y2,q);
    ln([x,y,x2-cos(a)*12,y2-sin(a)*12],col,w);
    grupo(x2,y2,()=>pol([0,0,-w*4.4,-w*2.1,-w*3.3,0,-w*4.4,w*2.1],col),1,a)
  }
  function lente(cx,cy,ra,line,acento,t,u,fn){
    const z=E(.05,.19,u);
    op(.25+.75*z,()=>grupo(cx,cy,()=>{
      bola(0,0,ra+14,'#0a1f34',acento,2.8);bola(0,0,ra+31,null,line,1.25);
      for(let j=0;j<72;j++)ln([...pc(0,0,tau*j/72,ra+22),...pc(0,0,tau*j/72,ra+(j%6===0?44:29))],j%6===0?acento:line,j%6===0?3:1.75);
      arco(0,0,ra+31,t*.39,t*.39+.61,acento,5);arco(0,0,ra+31,t*.39+pi,t*.39+pi+.61,acento,5);
      c.save();c.beginPath();c.arc(0,0,ra,0,tau);c.clip();fn();c.restore();
      halo(0,0,ra,'#00000000','#00000000','#04102a55');bola(0,0,ra,null,'#fff0c3',3.25)
    },.82+.18*z))
  }
  // Cromatóforo: bolsa elástica de pigmento puxada por músculos em volta. a = 0 fechado, 1 aberto.
  function cromatoforo(x,y,R,a,col,seed,det){
    const r=aleatorio(seed),n=det?20:12,ri=R*(.15+.62*a),re=R*1.02,pts=[];
    grupo(x,y,()=>{
      for(let i=0;i<n;i++){
        const an=i*tau/n+.1*(r()-.5),w=(det?R*.052:R*.045)*(.75+.75*a),x1=cos(an),y1=sin(an);
        const m=(ri+re)/2,b=w*(1+.9*a);
        // fibra: afina nas pontas e engrossa quando contrai
        c.beginPath();c.moveTo(x1*ri*.9-y1*w*1.2,y1*ri*.9+x1*w*1.2);
        c.quadraticCurveTo(x1*m-y1*b,y1*m+x1*b,x1*re,y1*re);c.quadraticCurveTo(x1*m+y1*b,y1*m-x1*b,x1*ri*.9+y1*w*1.2,y1*ri*.9-x1*w*1.2);
        c.closePath();pintar(det?corMix('#f3b59a','#ff8a6a',a):'#ffd9c266',det?'#7a2f3c':null,2);
        if(det){ln([x1*(ri+8),y1*(ri+8),x1*(re-R*.12),y1*(re-R*.12)],'#ffe6d2c0',2);
          for(let k=1;k<5;k++){const q=L(ri,re,k/5.2),v=b*.62;ln([x1*q-y1*v,y1*q+x1*v,x1*q+y1*v,y1*q-x1*v],'#7a2f3c66',1.6)}}
      }
      const N=n*2;for(let i=0;i<N;i++){const an=i*pi/n,k=i%2?.90-.06*a:1+.10*a;pts.push(cos(an)*ri*k,sin(an)*ri*k)}
      c.beginPath();for(let i=0;i<N;i++){const X=pts[2*i],Y=pts[2*i+1],q=(i+1)%N,Xn=pts[2*q],Yn=pts[2*q+1];i?c.quadraticCurveTo(X,Y,(X+Xn)/2,(Y+Yn)/2):c.moveTo((X+Xn)/2,(Y+Yn)/2)}
      c.quadraticCurveTo(pts[0],pts[1],(pts[0]+pts[2])/2,(pts[1]+pts[3])/2);c.closePath();
      pintar(cores(c.createRadialGradient(-ri*.3,-ri*.35,1,0,0,ri*1.05),[corMix(col,'#ffffff',.35),col,corMix(col,'#2a0818',.42+.3*(1-a))]),corMix(col,'#1c0612',.7),det?5:2);
      if(det){c.save();c.beginPath();c.arc(0,0,ri*.9,0,tau);c.clip();
        for(let i=0;i<170;i++){const an=tau*r(),q=ri*sqrt(r())*.92;bola(cos(an)*q,sin(an)*q,(2+5*r())*(.5+.5*a),i%3?corMix(col,'#3a0a18',.5):corMix(col,'#ffe0a0',.45))}c.restore();
        p('M'+(-ri*.62)+' '+(-ri*.12)+' Q'+(-ri*.5)+' '+(-ri*.62)+' '+(-ri*.02)+' '+(-ri*.68)+' Q'+(-ri*.42)+' '+(-ri*.5)+' '+(-ri*.62)+' '+(-ri*.12)+'Z','#fff3d8a0')}
    })
  }
  const pulso=(t,f=0)=>{const q=((t*.42+f)%1+1)%1;return E(.08,.34,q)*(1-E(.62,.88,q))};
  function peleCromato(t,R){
    box(-R,-R,2*R,2*R,cores(c.createRadialGradient(-80,-120,30,0,0,R*1.1),['#fbe7c4','#e9c9a4','#b99482']));
    const r=aleatorio(77);
    for(let i=0;i<120;i++)op(.35,()=>bola((r()-.5)*2*R,(r()-.5)*2*R,4+18*r(),i%2?'#fff4da':'#c9a48e'));
    for(let j=-4;j<=4;j++)for(let i=-4;i<=4;i++){
      const x=i*84+(j%2?42:0)+22*(r()-.5),y=j*76+22*(r()-.5),m=floor(r()*3),onda=.5+.5*sin(t*2.6-hypot(x+120,y+90)*.0135+m*.5);
      cromatoforo(x,y,50+9*r(),.04+.96*S(onda),['#e8a22c','#d2452c','#5c2338'][m],i*31+j*7+400)
    }
  }
  // Polvo pequeno em pé para as pranchas (o mesmo personagem do filme).
  function polvoMini(t,x,y,s){ // em camada própria: as sombras internas não podem tingir a página
    const m=c.getTransform(),old=c,[a,k]=camada('mini',1);k.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);k.lineJoin='round';k.lineCap='round';c=k;
    grupo(x,y,()=>polvo(t,'viva',0,[4*sin(t),2],batida(t%4.2,2.2),0,1,0,.35),s,.02*sin(t));c=old;iluminar(a,k,t,.6);
    c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(a,0,0);c.restore()
  }
  // Silhueta translúcida, azul de planta, com o cérebro e os nervos.
  function polvoAzul(t,x,y,s,q){
    const m=c.getTransform(),old=c,[b,k]=camada('azul',1);k.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);k.lineJoin='round';k.lineCap='round';c=k;
    grupo(x,y,()=>polvo(t*.55,'viva',0,[0,0],0,0,1,0,.3),s);c=old;
    k.setTransform(1,0,0,1,0,0);k.globalCompositeOperation='saturation';k.fillStyle='#808080';k.fillRect(0,0,b.width,b.height);
    k.globalCompositeOperation='multiply';k.fillStyle='#2f86a8';k.fillRect(0,0,b.width,b.height);
    // volta a recortar na silhueta
    const [b2,z]=camada('azul2',1);z.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);z.lineJoin='round';z.lineCap='round';c=z;grupo(x,y,()=>polvo(t*.55,'viva',0,[0,0],0,0,1,0,.3),s);c=old;
    k.globalCompositeOperation='destination-in';k.drawImage(b2,0,0);
    c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha*=.80;c.drawImage(b,0,0);c.restore();
    // onda de cor: a pele acende quando o sinal chega
    if(q>0){z.setTransform(1,0,0,1,0,0);z.globalCompositeOperation='destination-in';const [X,Y]=[(m.a*x+m.e),(m.d*(y+10*s)+m.f)],R=max(1,q*900*fator*s);
      z.fillStyle=cores(z.createRadialGradient(X,Y,0,X,Y,R),['#000','#000','#0000']);z.fillRect(0,0,b.width,b.height);
      c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(b2,0,0);c.restore()}
  }
  function nervos(t,x,y,s,u){
    // do cérebro (entre os olhos) para o manto e para os braços
    const N=[];for(let i=0;i<9;i++){const a=-pi*.5+(i-4)*.31;N.push([[2,8],[2+cos(a)*70+14*(i-4),-50],[8+cos(a)*150,-150+sin(a)*120+90]])}
    [[-92,84,2.92,640,[-1.0,-1.3,-9.5]],[96,80,.10,600,[1.5,1.0,10.5]],[-84,104,2.46,690,[1.2,.9,8.5]],[86,104,.66,700,[-.7,-1.6,-9.5]],[-28,124,1.92,600,[-1.2,2.4,10.5]],[32,124,1.28,560,[1.5,-3.0,-11]]].forEach((b,i)=>{
      const P=caminhoBraco(b[0],b[1],b[2],b[3],b[4],[0,1,4,5,6,7][i]*1.37,t*.55,1);N.push([[2,20],...P.filter((_,k)=>k%4===0&&k<46).map(v=>[v[0],v[1]])])});
    grupo(x,y,()=>{
      for(const [i,l] of N.entries()){
        const f=l.flat();op(E(.06,.2,u),()=>{ln(f,'#04213c',8);ln(f,'#ffe08a',3.6)});
        const seg=l.length-1;
        for(let k=0;k<3;k++){const q=((t*.95+k/3+i*.017)%1)*seg,j=min(seg-1,floor(q)),v=q-j,X=L(l[j][0],l[j+1][0],v),Y=L(l[j][1],l[j+1][1],v);
          op(E(.16,.24,u)*sin(pi*q/seg)**.5,()=>{halo(X,Y,24,'#fffbe0','#ffd05aa0','#ffb02000');bola(X,Y,5.5,'#fffef0')})}
      }
      // cérebro em anel ao redor do esôfago
      const g=1+.06*sin(t*6);halo(2,8,96*g,'#fff0b0c0','#ffc04a60','#ffb02000');
      p('M-40 8 C-46 -22 -20 -36 0 -28 C22 -38 48 -20 44 8 C48 34 22 44 2 36 C-20 44 -44 34 -40 8Z','#ffb6a0','#7a2440',4.5);
      for(const l of [-1,1])for(let i=0;i<3;i++)p('M'+(6*l+2)+' '+(-16+i*15)+' q'+(12*l)+' -9 '+(18*l)+' 0 q'+(5*l)+' 6 '+(9*l)+' 1',null,'#b8445c',3.4);
      ln([2,-26,2,34],'#b8445c',3)
    },s)
  }
  // Corte da pele: camadas com nomes, luz entrando e voltando.
  function cortePele(t,u,creme){
    const X0=96,X1=984,Y=[760,900,1070,1230,1420];
    const on=(x,k)=>7*sin(x*.017+k*1.7)+4*sin(x*.041+k);
    const faixa=(a,b,k,g,ct)=>{const l=[];for(let x=X0;x<=X1;x+=8)l.push(x,Y[a]+on(x,a));for(let x=X1;x>=X0;x-=8)l.push(x,Y[b]+on(x,b));pol(l,g,ct,4)};
    const q=[E(.03,.12,u),E(.05,.16,u),E(.24,.36,u),E(.40,.52,u)];
    c.save();c.beginPath();c.rect(X0,612,X1-X0,830);c.clip();
    box(X0,612,X1-X0,170,vertical(612,782,'#bfe6e2','#7cc8cf'));
    faixa(0,1,0,vertical(760,900,'#ffe3bf','#f0b98f'),'#7a3a34');
    faixa(1,2,1,vertical(900,1070,'#f3c7a4','#d98f78'),'#7a3a34');
    faixa(2,3,2,vertical(1070,1230,'#9fd8d0','#4fa0a8'),'#1f4a5c');
    faixa(3,4,3,vertical(1230,1420,'#fffdf0','#dccfae'),'#7a5a3a');
    // células da epiderme
    const r=aleatorio(33);
    for(let i=0;i<19;i++){const x=X0+24+i*47;p('M'+(x-20)+' '+(778+on(x,0))+' h40 v46 h-40Z','#fff1d8','#c98a68',2.4);elipse(x,802+on(x,0),8,6,0,'#d9836a')}
    // cromatóforos em corte (discos que esticam)
    for(let i=0;i<7;i++){const x=X0+70+i*126,y=982+on(x,1),a=S(.5+.5*sin(t*2.1-i*.8)),w=20+40*a,h=27-13*a,col=['#e8a22c','#d2452c','#5c2338'][i%3];
      for(const l of [-1,1])p('M'+(x+l*w*.9)+' '+(y-6)+' Q'+(x+l*(w+18))+' '+(y-5)+' '+(x+l*61)+' '+y+' Q'+(x+l*(w+18))+' '+(y+5)+' '+(x+l*w*.9)+' '+(y+6)+'Z','#ff9a7c','#7a2f3c',2);
      elipse(x,y,w+3,h+3,0,'#3a0f1c');elipse(x,y,w,h,0,col);elipse(x-w*.25,y-h*.35,w*.35,h*.22,0,'#fff3d890')}
    // iridóforos: pilhas de plaquinhas
    for(let i=0;i<9;i++){const x=X0+54+i*98,y=1150+on(x,2);for(let k=0;k<5;k++){const h=(t*40+i*30+k*26)%360,s=.5+.5*sin(t*1.6+i+k*.6);pol([x-36,y-38+k*17,x+34,y-44+k*17,x+38,y-34+k*17,x-32,y-28+k*17],corMix(['#4fe0c0','#5cc8ff','#b48cff'][(i+k)%3],'#ffffff',.55*s),'#1f5a70',2)}}
    // leucóforos: esferas claras
    for(let i=0;i<8;i++){const x=X0+64+i*110,y=1322+on(x,3);bola(x,y,45,'#fffef4','#a08a62',3);for(let k=0;k<24;k++){const a=tau*r(),d=36*sqrt(r());bola(x+cos(a)*d,y+sin(a)*d,5+3*r(),'#ffffff','#cdbb90',1.4)}}
    // raios de luz: entram e voltam de camadas diferentes
    const raio=(x,yb,k,cor2)=>{if(k<=0)return;const f=(t*.9)%1;
      seta(x-150,640,x,yb,'#e09a1c',7,k);if(k>=1){seta(x,yb,x+150,640,cor2,7,E(0,.5,1));for(let j=0;j<3;j++){const v=(f+j/3)%1,[a,b]=v<.5?[L(x-150,x,v*2),L(640,yb,v*2)]:[L(x,x+150,v*2-1),L(yb,640,v*2-1)];halo(a,b,20,'#fffbe0','#ffe08aa0','#ffe08a00')}}};
    raio(470,1118,q[2],'#1c8f9c');raio(790,1290,q[3],'#8a6a3a');
    c.restore();ln([X0,612,X0,1420],creme,3);ln([X1,612,X1,1420],creme,3);
    const tag=(s,y,k,col)=>op(k,()=>{const w=s.length*17.4+44;c.save();c.beginPath();c.roundRect?.(X0+18,y-24,w,46,23);pintar('#fffaf0f2',col,2.6);c.restore();rotulo(s,X0+40,y+9,col,'left',26)});
    tag('CROMATÓFOROS',930,q[1],'#a8322a');tag('IRIDÓFOROS',1100,q[2],'#126a78');tag('LEUCÓFOROS',1262,q[3],'#6a4a22');
    op(q[1],()=>rotulo('LUZ',150,672,'#8a5a0c','left',27))
  }
  // Papila: a mesma pele lisa e depois levantada por dentro.
  function corPapila(t,u,line,acento){
    const h=E(.26,.46,u)*(1+.03*sin(t*3)),base=1300,X0=90,X1=990,cs=[[250,150,74],[540,250,104],[835,170,80]];
    const y=(x,k=1)=>{let v=0;for(const [cx,a,w] of cs){const d=(x-cx)/w;v+=a*h*k*exp(-(abs(d)**1.7))*(1+.10*sin(x*.13)*h)}return base-v+5*sin(x*.02+t)};
    const faixa=(o1,o2,k1,k2,g,ct,w=4)=>{const l=[];for(let x=X0;x<=X1;x+=5)l.push(x,y(x,k1)+o1);for(let x=X1;x>=X0;x-=5)l.push(x,y(x,k2)+o2);pol(l,g,ct,w)};
    const pe=k=>corMix(PELE.viva[k],PELE.pedra[k],h);
    // água
    box(X0,760,X1-X0,700,vertical(760,1400,'#0f5f80','#1a8fa4'));
    c.save();c.beginPath();c.rect(X0,760,X1-X0,740);c.clip();
    for(let i=0;i<14;i++){const f=(t*.10+i*.13)%1,x=X0+((i*173)%900),yy=1280-f*520;op(.5*sin(pi*f),()=>bola(x+10*sin(t*2+i),yy,4+i%5*2,null,'#d8fff6',2))}
    faixa(0,60,1,.86,vertical(1000,1400,pe('claro'),pe('base')),pe('traco'),6);
    faixa(60,400,.86,0,vertical(1100,1500,'#f3b59a','#c86a62'),'#7a2f3c',3);
    // pontos de pigmento acompanham a superfície
    const r=aleatorio(9);for(let i=0;i<150;i++){const x=X0+r()*(X1-X0),q=10+40*r();bola(x,y(x,L(1,.86,q/60))+q,2+5*r(),i%3?pe('ponto'):pe('luz'))}
    // músculos: anéis que apertam a base e fibras que levantam
    for(const [cx,a,w] of cs){
      const alto=a*h*.8;
      for(let k=0;k<6;k++){const v=k/5,Y=base+92-alto*v,W=(w*.98)*(1-.62*v)*(1-.20*h)+8;c.beginPath();c.ellipse(cx,Y,W,11+5*(1-v),0,0,tau);pintar(null,'#7a2036',12);pintar(null,corMix('#ff9a7c','#ff5a4a',h),7)}
      for(const l of [-1,0,1]){c.beginPath();c.moveTo(cx+l*w*.6,base+150);c.quadraticCurveTo(cx+l*w*.42,base+60-alto*.4,cx+l*8,base+70-alto*.98);pintar(null,'#7a2036',10);pintar(null,'#ffc2a0',5)}
    }
    c.restore();
    ln([X0,760,X0,1498],line,2.4);ln([X1,760,X1,1498],line,2.4);ln([X0,1498,X1,1498],line,2.4);
    const s=E(.27,.40,u);
    for(const [cx,a] of cs)seta(cx,base+128,cx,base+128-(a*.62)*h-24,'#fff3b0',7,s);
    // régua lisa -> áspera
    guia([540,y(540)+4,540,850,650,850],acento,E(.50,.60,u));op(E(.56,.64,u),()=>rotulo('PAPILA',666,860,acento,'left',30));
    guia([835+58,base+92,940,1010],acento,E(.60,.70,u));op(E(.66,.74,u),()=>rotulo('MÚSCULOS',950,995,acento,'right',30));
    return h
  }
  function prancha(info,u,t){
    const id=FIG.indexOf(info.tipo),claro=id===3,creme=claro?'#17283e':'#fff5d9',acento=claro?'#963e2b':cor,line=claro?'#81532e':'#92d2df';
    const base=claro?'#edd8a9':['#0a1d38','#0a1d38','#071a33','','#08263a'][id],fundo=claro?'#fff4d8':['#123752','#143a58','#0f3354','','#10465a'][id];
    box(0,0,W,H,vertical(0,H,base,fundo,claro?'#f9eccd':'#0a2842',base));
    op(.119,()=>{for(let x=0;x<1100;x+=60)ln([x,0,x,H],line,1.4);for(let y=0;y<H;y+=60)ln([0,y,W,y],line,1.4)});
    for(let x of [61,1019])for(let y of [119,1799]){ln([x-12,y,x+12,y],line,2);ln([x,y-12,x,y+12],line,2)}
    const k=E(.015,.10,u);
    op(k,()=>{rotulo(NOMES[id],96,153,line,'left',28);rotulo('FIG. 0'+(id+1)+' / 05',984,153,line,'right',28);bola(560,143,15,null,acento,1.6);estrela(560,143,15,acento);
      ln([96,178,984,178],line,1.6);ln([96,178,150,178],acento,4);ln([930,178,984,178],acento,4)});
    chamada(info.linhas,u,290,[77,77],93,[creme,acento],['FarolLivro','FarolItalico'],900,.018);
    if(id===0){
      const q=E(.02,.12,u);op(q,()=>polvoMini(t,540,700,.74));
      const px=482,py=610;
      op(E(.08,.2,u),()=>{tracejado([px,py,150,py,150,1150,232,1150],acento,3.2,[9,8]);bola(px,py,30,'#081a3150','#ffecb0',3.4);bola(px,py,8,'#ffda7e');const f=(t*1.2)%1;op(1-f,()=>bola(px,py,30+39*f,null,'#ffde94',3))});
      lente(540,1202,300,line,acento,t,u,()=>grupo(0,0,()=>peleCromato(t,310),1+.12*u));
    }else if(id===1){
      const a=E(.43,.66,u);
      const cy=950,R=330;
      op(E(.02,.12,u),()=>{
        for(let j=0;j<5;j++)bola(540,cy,R+22+j*20,null,line+'28',1.4);
        grupo(540,cy,()=>{halo(0,0,R*1.2,'#ff8a4a'+(round(20+70*a)).toString(16).padStart(2,'0'),'#ff8a4a00');cromatoforo(0,0,R,.03+.97*a+.012*sin(t*5),'#e2502c',5,true)},.9+.1*E(.02,.14,u));
        // setas de força
        for(let i=0;i<4;i++){const an=pi/4+i*pi/2,[x1,y1]=pc(540,cy,an,R+22),[x2,y2]=pc(540,cy,an,R+22+74*a+4);if(a>.05)op(a,()=>seta(x1,y1,x2,y2,'#fff3b0',8))}
      });
      const g=E(.12,.22,u),g2=E(.18,.28,u);
      guia([540-R*.13,cy+20,300,1392,140,1392],acento,g);op(g,()=>{rotulo('BOLSA DE',104,1432,creme,'left',28);rotulo('PIGMENTO',104,1468,creme,'left',28)});
      const [mx,my]=pc(540,cy,.32,R*.84);guia([mx,my,850,1392,958,1392],acento,g2);op(g2,()=>{rotulo('MÚSCULO',976,1432,creme,'right',28);rotulo('RADIAL',976,1468,creme,'right',28)});
      const st=a>.5;op(E(.2,.3,u),()=>{
        ln([330,1560,750,1560],line,2);bola(330,1560,9,st?line:acento);bola(750,1560,9,st?acento:line);bola(L(330,750,a),1560,16,acento,'#fff5d9',3);
        texto('músculo solto',330,1618,36,'FarolItalico',st?line:creme,'center',330);texto('músculo contraído',750,1618,36,'FarolItalico',st?creme:line,'center',360)});
    }else if(id===2){
      const X=540,Y=868,s=.90,onda=E(.24,.5,u);
      polvoAzul(t,X,Y,s,onda*1.25);nervos(t,X,Y,s,u);
      const g=E(.10,.2,u);guia([X+20,Y+2,830,640,900,640],acento,g);op(g,()=>rotulo('CÉREBRO',984,628,creme,'right',30));
      const g3=E(.22,.32,u);guia([X-150,Y+140,170,620],acento,g3);op(g3,()=>rotulo('NERVOS',96,606,creme,'left',30));
      op(E(.50,.60,u),()=>{
        texto('Tempo da mudança',540,1512,44,'FarolItalico',creme,'center',800);
        const x0=190,x1=890,yy=1572,v=E(.55,.84,u);ln([x0,yy,x1,yy],line,2.4);for(let i=0;i<=20;i++)ln([x0+i*35,yy,x0+i*35,yy+(i%10===0?26:13)],line,i%10===0?3:1.6);
        ln([x0,yy,L(x0,x0+490,v),yy],acento,10);halo(L(x0,x0+490,v),yy,34,'#fffbe0','#ffd05aa0','#ffb02000');bola(L(x0,x0+490,v),yy,10,'#fffef0');
        rotulo('0 s',x0,1640,line,'center',28);rotulo('0,5 s',540,1640,line,'center',28);rotulo('1 s',x1,1640,line,'center',28);
        op(E(.80,.9,u),()=>texto('menos de 1 segundo',540,1716,46,'FarolSans',acento,'center',700))});
    }else if(id===3)op(E(.01,.09,u),()=>grupo(0,-52,()=>cortePele(t,u,creme)));
    else{
      op(E(.01,.09,u),()=>grupo(0,-70,()=>{const h=corPapila(t,u,line,acento);
        const st=h>.5;texto(st?'pele áspera':'pele lisa',540,690,54,'FarolItalico',acento,'center',500);
        ln([340,722,740,722],line,1.6)}));
    }
    const notas=info.detalhe;
    if(notas){const b=E(.16,.27,u),y0={0:1610,3:1500,4:1540}[id];if(y0)op(b,()=>{notas.forEach((l,i)=>texto(l,540,y0+i*64+(1-b)*24,50,'FarolSans',creme,'center',880))})}
    op(k*.9,()=>texto('ILUSTRAÇÃO  ·  SEM ESCALA',540,1786,24,'FarolMono',line,'center',700,2.4));
    op(.65,()=>ruido())
  }
  // ---------- Cenas do recife ----------
  function palcoRecife(t,fn,z=1,cx=540,cy=1120){
    grupo(cx,cy,()=>{c.translate(-cx,-cy);
      mar(t);planosRecife(t);cardume(t);raiosSol(t);lateral(t);chao(t);jardimAtras();
      // cáusticas na areia
      const g=9,[a,x]=camada('chaoLuz',max(1,g*fator)),m=c.getTransform(),old=c,e=max(1,g*fator);c=x;c.setTransform(m.a/e,0,0,m.d/e*.62,m.e/e,(m.f+m.d*640)/e);redeLuz(t*.8);c=old;
      x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='destination-in';x.fillStyle=cores(x.createLinearGradient(0,1240*fator/e,0,1920*fator/e),['#0000','#000','#0008','#0000']);x.fillRect(0,0,a.width,a.height);
      c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='overlay';c.globalAlpha=.55*brilho;c.imageSmoothingQuality='high';c.drawImage(a,0,0,tela.width,tela.height);c.restore();
      vizinhos(t);fn();jardimFrente();
      op(.30*brilho,()=>halo(SOL[0]+60,SOL[1]+60,620,'#ffd08a90','#ffb65800'));
      vaga(t,30,760);bolhas(t,24)
    },z);
    moldura(t)
  }
  function pedras(t){
    op(.6,()=>{elipse(205,1356,250,32,0,'#04142e');elipse(905,1340,270,34,0,'#04142e')});
    emCamada('pedras',()=>{pedregulho(196,1290,-.90,.70,8,t);pedregulho(905,1270,1.0,.80,9,t+3)},t);jardimPe()
  }
  function noRecife(t,q,o={}){
    op(.6,()=>elipse(545,L(1362,1452,q),L(270,360,q),L(34,40,q),0,'#04142e'));
    polvoVivo(t,q,o.x||540,L(1258,1118,E(0,.6,q))-40*(o.imp||0)+9*q*sin(t*1.7),1.18,{ang:.035*q*sin(t*1.1),olha:o.olha||[0,2],fechar:o.fechar||0,olhos:o.olhos??1,imp:o.imp||0,dil:o.dil??.35})
  }
  function cenaPredador(u,t){
    const x=L(-760,1960,u<.5?.5-.5*pow(1-2*u,1.25):.5+.5*pow(2*u-1,1.25)),espia=E(.71,.76,u);
    palcoRecife(t,()=>{
      op(.80,()=>tubarao(t+3,L(1330,-160,u),700,.25,-1));
      pedras(t);
      noRecife(t,0,{olhos:E(.68,.71,u),fechar:1-espia*.86+0,olha:[24-40*E(.86,.92,u),0]});
      // sombra que passa sobre as pedras
      op(.34,()=>elipse(x,1400,430,44,0,'#030e24'));
      emCamada('tuba',()=>tubarao(t,x,1000+22*sin(t*1.3),1.12,1),t,1.1)
    },1.02+.05*u)
  }
  // Pelos olhos do polvo: a cor do recife some e só resta o claro e o escuro.
  function cenaVisao(u,t){
    palcoRecife(t,()=>{pedras(t);op(.6,()=>elipse(560,1400,320,38,0,'#04142e'));
      emCamada('buqueLuz',()=>{c.drawImage(textura('buque',960,700,()=>{c.translate(120,60);const r=aleatorio(37);coralMesa(560,520,250,RC.teal,r);coralLeque(210,500,330,RC.violeta,r);coralTubo(640,540,230,RC.violeta,r,4);coralRamo(395,545,400,RC.ouro,r,5);coralRamo(560,560,250,RC.rosa,r,4);coralCouve(120,560,170,RC.rosa,r);coralCerebro(690,575,80,80,RC.ouro,r);for(let i=0;i<9;i++)tufo(60+i*82,590,40+40*r(),r,'#0b3350',i%3?'#5cc4b0':'#f0c870',8)}),50,770)},t,.8);
      anemona(330,1420,170,t,RC.violeta);
      emCamada('nemo',()=>{grupo(560+170*sin(t*.8),1010+26*sin(t*1.9),()=>{const v=cos(t*.8);c.scale((v<0?-1:1)*max(.10,min(1,abs(v)*4.5)),1);peixePalhaco(t)},.98,.05*sin(t*1.9));grupo(250+40*sin(t*.7+1),1180+18*sin(t*1.5),()=>peixePalhaco(t+2),.46)},t,.9)
    },1.05+.05*u);
    // pupila em barra se fecha sobre a cena, e a cor vai embora
    const q=E(.10,.34,u),g=E(.50,.72,u);
    if(g>0){const [b,x]=camada('cinza',1);x.drawImage(c.canvas,0,0);x.globalCompositeOperation='saturation';x.fillStyle='#808080';x.fillRect(0,0,b.width,b.height);
      const X=L(-60,1140,g);c.save();c.beginPath();c.rect(0,0,X,H);c.clip();c.drawImage(b,0,0,W,H);box(0,0,W,H,'#16406016');c.restore();op(1-E(.96,1,g),()=>{ln([X,560,X,1700],'#fff0c3',5);bola(X,1130,13,'#fff0c3')})}
    const pup=(m)=>'M'+(540-500*m)+' 1090 C'+(540-520*m)+' '+(1090-400*m)+' '+(540-330*m)+' '+(1090-440*m)+' '+(540-170*m)+' '+(1090-330*m)+' Q540 '+(1090-260*m)+' '+(540+170*m)+' '+(1090-330*m)+' C'+(540+330*m)+' '+(1090-440*m)+' '+(540+520*m)+' '+(1090-400*m)+' '+(540+500*m)+' 1090 C'+(540+510*m)+' '+(1090+400*m)+' '+(540+300*m)+' '+(1090+470*m)+' 540 '+(1090+470*m)+' C'+(540-300*m)+' '+(1090+470*m)+' '+(540-510*m)+' '+(1090+400*m)+' '+(540-500*m)+' 1090Z';
    op(q,()=>{const m=L(1.9,1,q)+.012*sin(t*2);c.save();const f=new Tracado('M-50 -50H1130V1970H-50Z '+pup(m));c.fillStyle='#070414ee';c.fill(f,'evenodd');c.restore();
      p(pup(m),null,'#ffb347',9);p(pup(m*1.03),null,'#7a3420',16);p(pup(m*1.075),null,'#ffd98a70',4);
      op(E(.3,.42,u),()=>{ln([250,1672,340,1672],cor,2);ln([740,1672,830,1672],cor,2);texto('VISÃO DO POLVO',540,1682,30,'FarolMono','#fff5d9','center',400,2.6);texto('SIMULAÇÃO SEM CORES',540,1730,24,'FarolMono','#92d2df','center',500,2.2)})})
  }
  // Ele volta a ser pedra: a mesma transformação ao contrário.
  function cenaSome(u,t){
    const q=1-E(.40,.62,u),imp=-.45*gauss((u-.40)/.03)+.2*gauss((u-.64)/.03);
    palcoRecife(t,()=>{pedras(t);noRecife(t,q,{imp,olha:[8*sin(t*1.4),2],fechar:max(batida(u*6,1.2),E(.80,.86,u)),olhos:1-E(.86,.90,u),dil:.35+.5*gauss((u-.42)/.06)});estouro((u-.42)*5,540,1370)},1.08-.05*u)
  }
  function fimMar(info,u,t){
    palcoRecife(t,()=>pedras(t));
    box(0,0,W,H,vertical(64,1896,'#031229e6','#06203cf0','#08294aee','#06203cd0','#031128a8'));acabamento(t,.7);bolhas(t*1.1+3,22);fim(info,u,t)
  }
