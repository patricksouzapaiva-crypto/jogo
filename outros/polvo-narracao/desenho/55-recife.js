  // ================= RECIFE =================
  // Planejado como a noite da coruja: um sol que ancora a luz, quatro planos com névoa, jardim no chão e moldura escura na lente.
  const SOL=[740,500,300]; // onde o sol bate na superfície: só clarão, nunca um disco
  const RC={rosa:['#5c1a48','#c9445f','#ff8f80','#ffe2c4'],ouro:['#6b3326','#cf7f33','#ffc364','#fff1bd'],violeta:['#2d1d58','#6545ac','#a587ec','#e9d9ff'],teal:['#0b3a52','#1c7480','#55bba9','#d3f8dc'],azul:['#0d2a5a','#235c9e','#5aa6dc','#d2f2ff'],musgo:['#143a48','#3a7567','#93b97c','#f3e8a8']};
  const longe=(pal,k,fundo='#0d3a66')=>pal.map(v=>corMix(v,fundo,k));
  function mar(t){
    const [sx,sy,R]=SOL;
    box(-300,-300,1680,2600,vertical(-60,1920,'#040d2b','#08245a','#0c4a7c','#13809b','#0f6283','#0a3a60','#051731'));
    c.drawImage(textura('aguas',1400,1500,()=>{ // aguada: manchas largas de violeta, petróleo e azul
      const r=aleatorio(515);
      for(let i=0;i<70;i++){const x=r()*1400,y=r()**.8*1400,s=130+320*r();op(.05+.09*r(),()=>grupo(x,y,()=>{c.scale(1.9,.55);halo(0,0,s,['#6f55c8','#1fa3b0','#0a2f78','#c66aa0','#38c0c0'][i%5],'#00000000')}))}
      for(let i=0;i<34;i++){const x=r()*1500-200,y=120+r()*1000;op(.05+.08*r(),()=>folha(x,y,320+500*r(),(r()-.5)*30,5+18*r(),i%3?'#bff4ee':'#ffe3b0'))}
    }),-160,-60);
    // água clara: o clarão se espalha para baixo e para os lados, sem borda
    grupo(sx,sy+190,()=>{c.scale(1.25,1);halo(0,0,760,'#d9fff0e8','#8fead8b8','#45bfc890','#1f8fae48','#136a9400')});
    halo(sx,sy+20,430,'#f6fff2f0','#d9ffeea0','#b4f8e450','#9ff0dc00');
    // superfície vista de baixo: ondas em perspectiva, largas perto de nós e finas no horizonte
    const r=aleatorio(616);
    for(let j=0;j<22;j++){
      const u=j/21,y=640-430*u**1.7,esc=.22+1.25*u,n=round(15-6*u);
      for(let i=0;i<n;i++){
        const w=(70+150*r())*esc,x=((r()*1500+t*(10+16*u)*(j%2?1:-1)+3000)%1500)-210,f=r()*6,o=.5+.5*sin(t*(1.3+.8*r())+f),k=exp(-(((x-sx)/(210+330*u))**2)),yy=y+6*esc*sin(t*1.1+f+x*.006),h=(2.4+5.5*r())*esc*(.6+.6*o);
        op((.20+.80*k)*(.35+.65*o)*(1-.25*u),()=>{
          p('M'+(x-w/2)+' '+yy+' Q'+(x-w*.2)+' '+(yy-h*1.8)+' '+(x+w*.08)+' '+(yy-h*.3)+' T'+(x+w/2)+' '+yy+' Q'+(x+w*.2)+' '+(yy+h*1.3)+' '+(x-w*.05)+' '+(yy+h*.5)+' T'+(x-w/2)+' '+yy+'Z',k>.45?'#fffbe2':'#aef3e6')})
      }
    }
  }
  // Arco de pedra do recife: enquadra a água clara e dá um lugar real ao fundo.
  function arcoRecife(dx){
    c.drawImage(textura('arcoPedra',1100,1150,()=>{
      const r=aleatorio(4242),d='#2a7d98',esc='#175a7c',luz='#a6ecd8',T=[],I=[];
      const topo=x=>250-120*sin(pi*E(60,1040,x))**.8+34*sin(x*.011+1)+18*sin(x*.031),vao=a=>[600+cos(a)*(330+26*sin(a*5+1)+14*sin(a*11)),640+sin(a)*(352+26*sin(a*4)+12*sin(a*9))];
      for(let x=30;x<=1090;x+=8)T.push(x+(x<60?-10:0),topo(x)+6*r());
      for(let i=0;i<=90;i++)I.push(vao(-pi*i/90));
      // moradores no alto do arco
      for(let x=50;x<1070;x+=9+11*r())mudinha(x,topo(x)+10,26+95*r()**2,d,luz+'80',r);
      const forma=()=>{c.beginPath();c.moveTo(-10,1150);c.lineTo(34,900);c.lineTo(12,760);c.lineTo(52,600);c.lineTo(22,470);c.lineTo(44,400);for(let i=0;i<T.length;i+=2)c.lineTo(T[i],T[i+1]);c.lineTo(1110,1150);const A=I[0];c.lineTo(A[0]+18,1150);for(const v of I)c.lineTo(v[0],v[1]);c.lineTo(I[90][0]-14,1150);c.closePath()};
      forma();pintar(vertical(120,1000,'#3b95a8',d,esc,'#1c6284'));
      c.save();forma();c.clip();
      for(let i=0;i<64;i++){const x=r()*1100,y=130+r()*900,w=34+80*r();op(.17,()=>pol([x,y,x+w,y-14-14*r(),x+w*.85,y+22,x+w*.4,y+46+40*r(),x+w*.05,y+26],i%2?luz:'#0b3a5c'))}
      for(let i=0;i<9;i++){let x=60+r()*980,y=topo(x)+20;const l=[x,y];for(let k=0;k<4;k++){x+=(r()-.5)*50;y+=26+40*r();l.push(x,y)}ln(l,'#0f4668a0',3);ln(l.map((v,i)=>i%2?v:v+3),luz+'50',1.4)}
      // sombra na parte de baixo do arco e fio de luz na quina
      c.beginPath();I.forEach((v,i)=>i?c.lineTo(v[0],v[1]-14):c.moveTo(v[0],v[1]-14));pintar(null,'#0d446858',34);
      c.beginPath();I.forEach((v,i)=>i?c.lineTo(v[0],v[1]):c.moveTo(v[0],v[1]));pintar(null,luz+'c0',5);
      c.beginPath();for(let i=0;i<T.length;i+=2)i?c.lineTo(T[i],T[i+1]+3):c.moveTo(T[i],T[i+1]+3);pintar(null,grad(20,0,330,0,'#dcffe600','#dcffe6b0'),5);
      c.restore();
      // corais moles pendurados no teto do vão
      for(let i=12;i<80;i+=2+floor(4*r())){const [x,y]=I[i],h=18+58*r()*sin(pi*i/90);for(let k=-1;k<=1;k++)folha(x+k*5,y-6,k*7+(r()-.5)*8,h*(1-.25*abs(k)),6,k?esc:d);if(r()<.4)bola(x,y+h*.9,3.4,luz)}
    }),235+dx,470)
  }
  function raiosSol(t,forca=1){ // feixes macios que saem do sol e morrem na água
    const [sx,sy,R]=SOL;c.save();c.globalCompositeOperation='screen';
    desfocado(13,()=>{for(let i=0;i<12;i++){
      const a=.42+i*.21+.03*sin(t*.4+i*1.9),w=.016+.024*(1+sin(i*2.7+t*.3)),k=(.26+.24*(.5+.5*sin(t*.7+i*2.2)))*forca,q=1500,Y=sy-260;
      op(k,()=>pol([...pc(sx,Y,a-w*.6,230),...pc(sx,Y,a-w,q),...pc(sx,Y,a+w,q),...pc(sx,Y,a+w*.6,230)],cores(c.createRadialGradient(sx,Y,230,sx,Y,q),['#f4ffe000','#ecffe4','#b4f6e6a0','#6fd6d838','#4fb0c000'])))
    }});c.restore()
  }
  // ---------- Corais: contorno, base, sombra e luz em passadas separadas ----------
  function coralRamo(x,y,s,pal,r,niveis=4,a0=-pi/2,abre=.52){
    const S=[],pontas=[];
    const cresce=(x,y,a,len,w,n)=>{
      const g=(r()-.5)*.5,x1=x+cos(a+g*.5)*len*.5,y1=y+sin(a+g*.5)*len*.5,x2=x1+cos(a-g*.4)*len*.5,y2=y1+sin(a-g*.4)*len*.5;
      S.push([x,y,x1,y1,w],[x1,y1,x2,y2,w*.9]);
      if(n<=0){pontas.push([x2,y2,w]);return}
      const k=r()<.32?3:2;for(let i=0;i<k;i++)cresce(x2,y2,a+(i-(k-1)/2)*(abre+.28*r())*(k===3?.85:1.15)+(r()-.5)*.2+(-pi/2-a)*.12,len*(.70+.2*r()),w*.76,n-1)
    };
    cresce(x,y,a0,s*.34,s*.105,niveis);
    const pass=(dx,dy,k,m,col)=>{for(const [a,b,d,e,w] of S)ln([a+dx*w,b+dy*w,d+dx*w,e+dy*w],col,w*k+m)};
    pass(0,0,1,max(3,s*.022),corMix(pal[0],'#050c24',.45));pass(0,0,1,0,pal[1]);pass(-.26,.10,.42,0,corMix(pal[1],pal[0],.62));pass(.24,-.08,.34,0,pal[2]);
    for(const [a,b,w] of pontas){bola(a,b,w*.62,pal[2]);bola(a+w*.12,b-w*.14,w*.34,pal[3])}
  }
  function coralLeque(x,y,s,pal,r){
    const S=[],T=[];const cresce=(x,y,a,len,w,n)=>{const x2=x+cos(a)*len,y2=y+sin(a)*len;S.push([x,y,x2,y2,w]);if(n<=0){T.push([x2,y2]);return}
      const b=.20+.10*r();cresce(x2,y2,a-b,len*(.80+.12*r()),w*.72,n-1);cresce(x2,y2,a+b,len*(.80+.12*r()),w*.72,n-1);if(r()<.25)cresce(x2,y2,a+(r()-.5)*.1,len*.7,w*.6,n-1)};
    for(const o of [-.42,0,.42])cresce(x,y,-pi/2+o,s*.24,s*.05,5);
    T.sort((a,b)=>atan2(a[1]-y,a[0]-x)-atan2(b[1]-y,b[0]-x));
    c.beginPath();c.moveTo(x,y);for(const v of T)c.lineTo(v[0],v[1]);c.closePath();op(.34,()=>pintar(vertical(y-s*1.2,y,pal[1],pal[0]),null));
    for(const [a,b,d,e,w] of S)ln([a,b,d,e],pal[0],w+3);for(const [a,b,d,e,w] of S)ln([a,b,d,e],pal[1],w);for(const [a,b,d,e,w] of S)ln([a+w*.2,b,d+w*.2,e],pal[2],max(1,w*.42));
    for(const v of T)bola(v[0],v[1],max(1.6,s*.012),pal[3])
  }
  function coralMesa(x,y,s,pal,r){
    const tr=corMix(pal[0],'#050c24',.45);
    for(let j=2;j>=0;j--){
      const w=s*(.62-.13*j)*(1+.1*r()),cy=y-s*(.24+.22*j),cx=x+(r()-.5)*s*.3,h=w*.20;
      p('M'+(x-s*.05)+' '+y+' Q'+(x-s*.02)+' '+(cy+h*2)+' '+(cx-w*.38)+' '+(cy+h*.4)+' L'+(cx+w*.38)+' '+(cy+h*.4)+' Q'+(x+s*.04)+' '+(cy+h*2)+' '+(x+s*.07)+' '+y+'Z',vertical(cy,y,pal[0],corMix(pal[0],pal[1],.5)),tr,3);
      const P=[];for(let i=0;i<54;i++){const a=i*tau/54,k=1+.045*sin(i*2.9+j)+.03*sin(i*5.3);P.push(cx+cos(a)*w*k,cy+sin(a)*h*k)}
      pol(P.map((v,i)=>i%2?v+h*.42:v),pal[0],tr,4);pol(P,grad(cx-w,cy,cx+w,cy,pal[1],pal[2]),tr,3);
      for(let i=0;i<70;i++){const a=tau*r(),q=sqrt(r())*.92;bola(cx+cos(a)*w*q,cy+sin(a)*h*q,max(1.2,s*.012*(.6+r())),i%3?corMix(pal[1],pal[0],.35):pal[3])}
    }
  }
  function coralCerebro(x,y,w,h,pal,r){
    const tr=corMix(pal[0],'#050c24',.45);
    c.save();c.beginPath();c.moveTo(x-w,y);c.bezierCurveTo(x-w*1.04,y-h*.8,x-w*.5,y-h*1.04,x+w*.05,y-h);c.bezierCurveTo(x+w*.62,y-h*.98,x+w*1.05,y-h*.7,x+w,y);c.closePath();
    c.fillStyle=cores(c.createRadialGradient(x+w*.35,y-h*.85,2,x,y-h*.2,w*1.15),[pal[3],pal[2],pal[1],pal[0]]);c.fill();c.lineWidth=5;c.strokeStyle=tr;c.stroke();c.clip();
    const m=max(5,round(h/15));
    for(const [dx,dy,col,lw] of [[0,0,corMix(pal[0],pal[1],.25),max(3,w*.036)],[1.5,-3,pal[2],max(1.2,w*.012)]])for(let j=1;j<=m;j++){
      const q=j/m;c.beginPath();for(let i=0;i<=120;i++){const a=pi+pi*i/120,k=q+.040*sin(i*.55+j*2.4)+.020*sin(i*1.13-j);const X=x+cos(a)*w*k+dx,Y=y+sin(a)*h*k+dy;i?c.lineTo(X,Y):c.moveTo(X,Y)}pintar(null,col,lw)}
    p('M'+(x-w*1.1)+' '+(y-h*.75)+' L'+(x-w*.42)+' '+(y-h*.52)+' L'+(x-w*.50)+' '+(y-h*.34)+' L'+(x-w*.05)+' '+(y-h*.22)+' L'+(x-w*.08)+' '+(y-h*.10)+' L'+(x+w*.7)+' '+(y+4)+' L'+(x-w*1.1)+' '+(y+4)+'Z',pal[0]+'8c');
    c.restore()
  }
  function coralTubo(x,y,s,pal,r,n=5){
    const tr=corMix(pal[0],'#050c24',.45),L1=[];for(let i=0;i<n;i++)L1.push([i-(n-1)/2,.55+.5*r()]);L1.sort((a,b)=>b[1]-a[1]);
    for(const [k,q] of L1){
      const h=s*q,w=s*(.085+.035*r()),X=x+k*s*.13,b=k*s*.10+(r()-.5)*s*.05,g=w*1.28,Y=y-h;
      p('M'+(X-w*.7)+' '+y+' C'+(X-w*1.1+b*.2)+' '+(y-h*.4)+' '+(X-w*.85+b*.7)+' '+(y-h*.7)+' '+(X-g+b)+' '+Y+' L'+(X+g+b)+' '+Y+' C'+(X+w*.85+b*.7)+' '+(y-h*.7)+' '+(X+w*1.1+b*.2)+' '+(y-h*.4)+' '+(X+w*.7)+' '+y+'Z',vertical(Y,y,pal[1],corMix(pal[1],pal[0],.7)),tr,4);
      p('M'+(X+w*.18+b*.2)+' '+(y-h*.12)+' C'+(X+w*.3+b*.3)+' '+(y-h*.4)+' '+(X+w*.2+b*.8)+' '+(y-h*.75)+' '+(X+g*.35+b)+' '+(Y+6)+' L'+(X+g*.86+b)+' '+(Y+6)+' C'+(X+w*.7+b*.7)+' '+(y-h*.7)+' '+(X+w*.9+b*.2)+' '+(y-h*.4)+' '+(X+w*.5)+' '+(y-h*.12)+'Z',pal[2]);
      p('M'+(X-w*.55)+' '+y+' C'+(X-w*.95+b*.2)+' '+(y-h*.4)+' '+(X-w*.7+b*.7)+' '+(y-h*.7)+' '+(X-g*.86+b)+' '+(Y+6)+' L'+(X-g*.45+b)+' '+(Y+6)+' Q'+(X-w*.3+b*.4)+' '+(y-h*.5)+' '+(X-w*.2)+' '+y+'Z',pal[0]+'90');
      for(let i=0;i<9;i++)bola(X+b*.5+(r()-.5)*w*1.3,y-h*(.15+.7*r()),max(1,s*.008),i%2?pal[3]+'b0':pal[0]+'a0');
      c.beginPath();c.ellipse(X+b,Y,g,g*.40,0,0,tau);pintar(pal[2],tr,3.2);c.beginPath();c.ellipse(X+b,Y+g*.05,g*.70,g*.25,0,0,tau);pintar(corMix(pal[0],'#050c24',.55));arco(X+b,Y,g*.98,-.9,.1,pal[3],2)
    }
  }
  function coralCouve(x,y,s,pal,r){ // coral mole: cachos de lóbulos
    const tr=corMix(pal[0],'#050c24',.4),B=[];for(let i=0;i<26;i++){const a=-pi*r(),q=sqrt(r());B.push([x+cos(a)*s*.52*q,y+sin(a)*s*.62*q-s*.05,s*(.10+.07*r())])}
    B.sort((a,b)=>a[1]-b[1]);
    for(const [X,Y,R] of B){bola(X,Y,R+2.5,tr);bola(X,Y,R,corMix(pal[1],pal[0],.45*(1-E(y-s*.7,y,Y))));bola(X+R*.20,Y-R*.20,R*.70,pal[1]);bola(X+R*.32,Y-R*.34,R*.44,pal[2]);
      for(let k=0;k<7;k++){const a=tau*r(),q=R*.8*sqrt(r());bola(X+cos(a)*q,Y+sin(a)*q,max(1,R*.09),pal[3]+'d0')}}
  }
  function tufo(x,y,h,r,co='#0a2b45',luz='#3f9a94',n=9){
    for(let i=0;i<n;i++){const b=(i-(n-1)/2)/n,dx=b*h*1.1+(r()-.5)*h*.25,dy=-h*(.6+.5*r())*(1-abs(b)*.5),X=x+b*h*.35;folha(X,y,dx,dy,h*.10,co);folha(X+1.5,y,dx*1.01,dy*1.01,h*.022,luz)}
  }
  function estrelaMar(x,y,s,pal,a0){
    const P=[];for(let i=0;i<10;i++){const a=a0+i*pi/5,q=i%2?s*.42:s;P.push([x+cos(a)*q,y+sin(a)*q*.62])}
    const traca=(k)=>{c.beginPath();P.forEach((v,i)=>{const n=P[(i+1)%10],mx=(v[0]+n[0])/2,my=(v[1]+n[1])/2;i?c.quadraticCurveTo(x+(v[0]-x)*k,y+(v[1]-y)*k,x+(mx-x)*k,y+(my-y)*k):c.moveTo(x+(mx-x)*k,y+(my-y)*k)});const v=P[0],n=P[1];c.quadraticCurveTo(x+(v[0]-x)*k,y+(v[1]-y)*k,x+((v[0]+n[0])/2-x)*k,y+((v[1]+n[1])/2-y)*k);c.closePath()};
    elipse(x,y+s*.22,s*.95,s*.35,0,'#04122c80');traca(1.18);pintar(pal[1],pal[0],4);
    for(let i=0;i<5;i++){const a=a0+i*tau/5;for(let k=1;k<6;k++)bola(x+cos(a)*s*.15*k,y+sin(a)*s*.62*.15*k,s*(.075-.009*k),pal[3])}bola(x,y,s*.08,pal[3])
  }
  function seixo(x,y,s,pal,r){
    const k=.55+.15*r();elipse(x-s*.1,y+s*k*.6,s*1.15,s*.34,0,'#04122c70');
    const P=[];for(let i=0;i<9;i++){const a=i*tau/9+.3*r(),q=.88+.2*r();P.push(x+cos(a)*s*q,y+sin(a)*s*k*q)}
    c.beginPath();for(let i=0;i<9;i++){const X=P[2*i],Y=P[2*i+1],n=(i+1)%9,mx=(X+P[2*n])/2,my=(Y+P[2*n+1])/2;i?c.quadraticCurveTo(X,Y,mx,my):c.moveTo(mx,my)}c.quadraticCurveTo(P[0],P[1],(P[0]+P[2])/2,(P[1]+P[3])/2);c.closePath();pintar(pal[0],corMix(pal[0],'#050c24',.5),3);
    elipse(x+s*.12,y-s*k*.16,s*.72,s*k*.62,0,pal[1]);elipse(x+s*.28,y-s*k*.38,s*.38,s*k*.26,-.1,pal[2])
  }
  const CORES=['rosa','ouro','violeta','teal','azul','musgo'];
  function coralAoAcaso(x,y,s,pal,r){
    const q=r();
    if(q<.25)coralRamo(x,y,s*1.05,pal,r,s>70?4:3);else if(q<.42)coralLeque(x,y,s*.8,pal,r);else if(q<.55)coralMesa(x,y,s*.95,pal,r);
    else if(q<.68)coralCerebro(x,y,s*.5,s*.46,pal,r);else if(q<.82)coralTubo(x,y,s*.95,pal,r,3+floor(3*r()));else coralCouve(x,y,s*.85,pal,r)
  }
  // Silhueta miúda para os planos do fundo, no papel dos pinheiros da coruja.
  function mudinha(x,y,h,col,luz,r){
    const q=r();
    if(q<.40){ // alga alta com folhas alternadas
      const b=(r()-.5)*h*.35,n=5+floor(h/16);c.beginPath();c.moveTo(x,y+6);c.quadraticCurveTo(x-b*.3,y-h*.5,x+b,y-h);pintar(null,col,max(1.4,h*.022));
      for(let i=1;i<=n;i++){const u=i/n,X=x+b*u*u-b*.3*u*(1-u),Y=y-h*u,l=i%2?1:-1,g=h*(.20-.10*u);folha(X,Y,l*g,-g*.75,g*.20,col);if(luz&&l>0)folha(X+1,Y,l*g,-g*.78,g*.045,luz)}
    }else if(q<.62){const cresce=(x,y,a,len,w,n)=>{const X=x+cos(a)*len,Y=y+sin(a)*len;ln([x,y,X,Y],col,w);if(luz&&w>2)ln([x+w*.25,y,X+w*.25,Y],luz,w*.25);if(n>0)for(const o of [-1,1])cresce(X,Y,a+o*(.32+.3*r()),len*.76,w*.74,n-1)};cresce(x,y+4,-pi/2+(r()-.5)*.3,h*.22,max(1.6,h*.05),h>70?4:3)}
    else if(q<.74){const w=h*.42;p('M'+(x-w*.08)+' '+(y+5)+' L'+(x-w*.2)+' '+(y-h*.42)+' L'+(x-w)+' '+(y-h*.56)+' Q'+x+' '+(y-h*.74)+' '+(x+w)+' '+(y-h*.56)+' L'+(x+w*.2)+' '+(y-h*.42)+' L'+(x+w*.08)+' '+(y+5)+'Z',col);if(luz)folha(x-w*.7,y-h*.60,w*1.6,0,h*.03,luz)}
    else if(q<.86)for(let i=0;i<4;i++){const X=x+(i-1.5)*h*.11,H=h*(.4+.45*r());ln([X,y+5,X+(i-1.5)*h*.05,y-H],col,h*.085);if(luz)elipse(X+(i-1.5)*h*.05,y-H,h*.045,h*.018,0,luz)}
    else tufo(x,y+4,h*.62,r,col,luz||col,7)
  }
  function planosRecife(t,delta=0){
    for(let i=0;i<4;i++){
      const k=textura('plano'+i,2010,1500,()=>{c.translate(0,420);
        const r=aleatorio(2210+i*13),d=['#3f93aa','#1f6388','#103f68','#08234a'][i],e=['#8fd3cf','#3b9fae','#1c6f8c','#0f4468'][i],luz=['#d9f5dc','#7fd6cc','#3fa3ad','#2b7c92'][i];
        const deg=(x,a,b)=>E(a,b,x)-E(a+520,b+560,x);
        const y=x=>240+46*sin(.0056*x+i*1.7)+26*sin(.013*x+4*i)+10*sin(.041*x+i)-[190,150,120,60][i]*(deg(x,[250,1050,120,900][i],[420,1180,330,1080][i]))-[60,110,40,90][i]*deg(x,[1250,150,1150,60][i],[1330,300,1290,180][i]);
        const pts=[0,1200];for(let x=0;x<=2030;x+=6)pts.push(x,y(x)+4*r());pts.push(2040,1200);
        pol(pts,vertical(60,700,corMix(d,luz,.10),d,e));
        // paredões: planos de luz recortados na encosta
        for(let j=0;j<[0,64,46,46][i];j++){const x=r()*2000,Y=y(x)+20+r()*[330,230,190,190][i],w=[20,26,30,30][i]+[60,70,80,80][i]*r();op([.15,.18,.20,.20][i],()=>pol([x,Y,x+w,Y-10-12*r(),x+w*.8,Y+14,x+w*.35,Y+34+30*r()],j%3?luz:'#04122c'))}
        const passo=[4,7,12,20][i];
        for(let x=0;x<2040;x+=passo*(.5+r())){const h=(12+(r()**2*.8+.16)*[88,130,190,280][i])*(1+.5*(r()<.06));mudinha(x,y(x)+8+r()*6,h,d,i>0?luz+(i>2?'c0':'90'):null,r)}
        for(let j=0;j<[110,80,70,60][i];j++){const x=r()*2030;mudinha(x,y(x)+50+r()*230,(16+30*r())*(1+i*.5),corMix(d,'#04122c',.18),luz+'70',r)}
      });
      if(i===1)halo(830,1010,420,'#dcfff0d0','#a8f4e080','#6fd8d000');
      if(i===1)arcoRecife(-1.5*(t%60));
      const dx=-520+(delta-9*(t%60))*(.18+.17*i),y=930+130*i+16*i*i;
      for(let q=-1;q<=1;q++){const x=dx%2000+q*2000;if(x<1200&&x+2006>-100)c.drawImage(k,x,y-420-200)}
      if(i<3)box(-300,y+40,1700,420,vertical(y+40,y+460,['#c9fbe600','#a6ece000','#4eb8cb00'][i],['#c9fbe64a','#8fe0da45','#3f9fb83c'][i],'#1f6f9000'))
    }
  }
  // ---------- Peixes ----------
  function peixinho(s,co,luz,ventre,b){
    p('M30 0 C20 -13 -8 -17 -30 -3 L-50 '+(-15+b)+' Q-43 0 -50 '+(15+b)+' L-30 3 C-8 15 20 12 30 0Z',co);
    if(ventre)p('M29 1 C18 10 -8 13 -30 2 Q-4 5 29 1Z',ventre);if(luz)p('M24 -5 C12 -13 -8 -14 -26 -4 Q-2 -9 24 -5Z',luz);p('M6 -13 L-10 -21 L-14 -11Z',co);bola(20,-3,2.2,'#061226')
  }
  function cardume(t,n=64){ // fita de peixes que passa diante do sol, como a coruja diante da lua
    const r=aleatorio(6464);
    for(let i=0;i<n;i++){
      const q=r(),z=r(),v=(t*.030+q)%1,x=1330-1700*v+60*(r()-.5),y=745+150*sin(v*5.2+t*.25)+(r()-.5)*(70+150*sin(pi*v))+90*v,s=.30+.42*z,a=-.12*cos(v*5.2+t*.25)*3;
      const sol=1-E(SOL[2]*.8,SOL[2]*1.3,hypot(x-SOL[0],y-SOL[1]));
      grupo(x,y,()=>{c.scale(-1,1);peixinho(1,corMix('#1a6f8e','#1d4a6e',sol),corMix('#8fe3da','#ffcf8a',sol),z>.55?'#ffd58a':null,5*sin(t*10+i))},s,a)
    }
  }
  function olhoPeixe(x,y,s,iris='#ffcf5a'){bola(x,y,s,'#fff7df','#160a1e',s*.22);bola(x+s*.08,y,s*.74,iris);bola(x+s*.12,y,s*.48,'#0c0716');bola(x-s*.14,y-s*.26,s*.22,'#ffffff')}
  function emCamada(nome,fn,t,k=1){
    const m=c.getTransform(),old=c,a0=c.globalAlpha,[a,x]=camada(nome,1);x.setTransform(m.a,m.b,m.c,m.d,m.e,m.f);x.lineJoin='round';x.lineCap='round';c=x;fn();c=old;iluminar(a,x,t,k);
    c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(a,0,0);c.restore()
  }
  function nadadeira(P,co,raio,tr,n=7){ // P: 'M..' caminho; raios desenhados em leque entre dois lados
    p(P[0],co,tr,4.5);corte(P[0],()=>{for(let i=0;i<=n;i++){const u=i/n;ln([L(P[1][0],P[1][2],u),L(P[1][1],P[1][3],u),L(P[2][0],P[2][2],u),L(P[2][1],P[2][3],u)],raio,2)}})
  }
  function peixePalhaco(t){
    const k=8*sin(t*7),w=6*sin(t*5),tr='#2a0c1c',C='M128 4 C120 -44 60 -78 -10 -72 C-62 -66 -98 -34 -116 -18 L-116 20 C-94 40 -58 70 -8 74 C62 78 120 46 128 4Z';
    const orla=(d,a,b)=>{nadadeira([d,a,b],grad(0,-110,0,110,'#ffb048','#f07a24','#c94a1c'),'#ffd58a90',tr);p(d,null,tr,8)};
    orla('M-106 -16 C-140 -52 -176 -56 -196 '+(-40+k)+' C-184 -12 -184 12 -196 '+(40+k)+' C-176 58 -140 52 -106 18Z',[-108,-12,-108,14],[-196,-50+k,-196,50+k]);
    orla('M72 -58 C56 -104 10 -118 -16 -92 C-30 -112 -72 -106 -86 -44Z',[70,-50,-80,-40],[60,-130,-90,-130]);
    orla('M20 66 C2 108 -44 112 -72 48Z',[16,60,-66,44],[-10,130,-90,110]);
    p(C,cores(c.createRadialGradient(40,-50,8,0,0,150),['#ffe08a','#ffa63c','#f4772a','#c8421f']),tr,6);
    corte(C,()=>{
      p('M130 24 L84 30 L70 20 L18 36 L2 24 L-52 34 L-64 22 L-130 26 L-130 90 L130 90Z','#a82f2060');
      p('M104 -34 C70 -66 10 -72 -50 -58 L-30 -50 L-6 -58 L14 -48 L50 -56 L62 -44Z','#fff0b8b0');
      for(const [x,b,g] of [[46,20,26],[-34,16,24],[-100,6,13]]){const d='M'+x+' -90 C'+(x+b)+' -40 '+(x+b)+' 40 '+x+' 90 L'+(x-g)+' 90 C'+(x-g-4)+' 40 '+(x-g+b*.6)+' -30 '+(x-g)+' -90Z';p(d,'#fffaf0',tr,8);corte(d,()=>box(-130,20,260,80,'#7fa8c890'))}
    });
    p(C,null,tr,6);
    olhoPeixe(88,-16,15);p('M124 14 Q112 26 98 24',null,tr,4.5);p('M66 -34 Q80 2 64 40',null,'#a8361c',3.5);
    grupo(24,22,()=>nadadeira(['M0 -14 C-28 -34 -62 -26 -72 -2 C-66 24 -30 32 0 14Z',[0,-10,0,12],[-80,-28,-74,28]],'#ff9a3a','#ffe0a0',tr),1,.22+.2*sin(t*6))
  }
  function peixeCirurgiao(t){
    const k=7*sin(t*6),tr='#071536',C='M112 2 C100 -50 40 -70 -20 -62 C-66 -54 -96 -22 -112 -9 L-112 11 C-94 28 -62 58 -18 64 C44 70 104 48 112 2Z';
    p('M92 -36 C50 -92 -40 -90 -92 -26 L-60 -40Z','#1b3f9c',tr,5);p('M70 48 C30 90 -44 86 -90 26 L-50 40Z','#173484',tr,5);
    p('M-104 -10 L-168 '+(-52+k)+' Q-146 0 -168 '+(52+k)+' L-104 12Z','#ffc94a',tr,5);p('M-110 -4 L-154 '+(-34+k)+' L-142 0Z','#fff0b0');
    p(C,cores(c.createRadialGradient(30,-44,6,0,0,130),['#9fe0ff','#3f8ae6','#2456c4','#142f86']),tr,5.5);
    corte(C,()=>{p('M70 -56 C20 -40 -50 -46 -110 -12 C-60 -20 -30 8 -8 26 C6 4 40 -20 70 -56Z','#0b1a4e');p('M-30 -20 C-14 -26 6 -24 16 -14 C2 -6 -10 0 -16 8Z','#2f6ad6');p('M120 26 L60 30 L40 22 L-10 40 L-30 30 L-120 34 L-120 80 L120 80Z','#0c226870')});
    olhoPeixe(78,-14,11,'#ffe9a0');p('M110 8 Q100 16 90 13',null,tr,3.6);p('M30 6 C6 -4 -18 4 -26 18 C-8 26 14 24 30 14Z','#ffc94a',tr,3.6)
  }
  function peixeBorboleta(t){
    const k=5*sin(t*6),tr='#24112a',C='M104 6 C86 -12 74 -62 10 -78 C-46 -84 -78 -36 -88 -12 L-88 14 C-76 42 -44 84 10 78 C66 66 84 26 104 6Z';
    p('M30 -72 C-10 -112 -78 -92 -92 -12Z','#f2a830',tr,5);p('M28 72 C-8 106 -76 88 -92 14Z','#dc8a28',tr,5);p('M-84 -12 L-130 '+(-32+k)+' Q-120 0 -130 '+(32+k)+' L-84 13Z','#fff3cf',tr,4.5);
    p(C,cores(c.createRadialGradient(20,-50,6,0,0,120),['#fffbe0','#ffe07a','#ffc23f','#e08a2a']),tr,5.5);
    corte(C,()=>{for(let i=0;i<7;i++)p('M'+(40-i*20)+' -90 q-26 90 0 180',null,'#d9802890',3);p('M74 -80 C58 -30 58 30 74 80 L52 80 C36 30 36 -30 52 -80Z','#24112a');p('M110 30 L40 36 L20 28 L-90 46 L-90 90 L110 90Z','#a8502a50')});
    olhoPeixe(62,-8,10,'#fff0b0');bola(-46,-34,13,'#24112a','#fffbe0',4)
  }
  function vizinhos(t,k=1){ // três moradores do recife, em profundidades diferentes
    const nada=(x,y,s,d,f,fn)=>grupo(x+6*sin(t*.7+f),y+10*sin(t*.9+f),()=>{c.scale(d,1);fn(t+f)},s,.035*sin(t*.8+f)); // f: fase fixa de cada peixe; nunca usar x, que anda e faria tremer
    nada(1180-((t*46+260)%1500),1010,.42*k,-1,.4,peixeCirurgiao);nada(1330-((t*46+260)%1500),1062,.33*k,-1,2.3,peixeCirurgiao);nada(-220+((t*36+430)%1560),1120,.36*k,1,4.1,peixeBorboleta)
  }
  function neveMar(t,n=46){ // partículas claras à deriva na água, sem brilho de vaga-lume
    const r=aleatorio(4747);
    for(let i=0;i<n;i++){const z=r(),x=((r()*1240+t*(5+9*z)+14*sin(t*.5+i))%1240)-80,y=((r()*1500+t*(8+14*z))%1500)+470;op((.18+.42*z)*(.7+.3*sin(t*.9+i*2)),()=>elipse(x,y,1+2.3*z,.8+1.5*z,i,'#eafff2'))}
  }
  function bolhas(t,n=30){
    const r=aleatorio(909);
    for(let i=0;i<n;i++){
      const s=2.5+13*r()**2.4,x=r()*1080+18*sin(t*1.8+i),y=2000-((r()*2000+t*(60+7*s))%2100);
      op(.75,()=>{bola(x,y,s,cores(c.createRadialGradient(x,y,s*.4,x,y,s),['#bff4f000','#d8fff060']),'#d8fff6b0',1.3);if(s>5)arco(x,y,s*.72,-1.1,.1,'#fff6d8',s*.16);bola(x-s*.32,y+s*.36,s*.10,'#ffffffb0')})
    }
  }
  // ---------- Chão, jardim e moldura ----------
  function chao(t){
    c.drawImage(textura('chao',1400,1100,()=>{
      const r=aleatorio(3131),top=x=>110+26*sin(x*.006+1.1)+12*sin(x*.021)-34*exp(-(((x-700)/330)**2));
      // fileira miúda no horizonte do chão
      for(let x=0;x<1400;x+=9+12*r())mudinha(x,top(x)+12,26+66*r()**2,'#0f4a6c','#58bdb4',r);
      const pts=[0,1100];for(let x=0;x<=1400;x+=8)pts.push(x,top(x));pts.push(1400,1100);
      pol(pts,vertical(70,900,'#ecd8a4','#c8b88e','#93978a','#5c7480','#2e4a68','#0f2748'));
      c.save();c.beginPath();c.moveTo(0,1100);for(let i=2;i<pts.length;i+=2)c.lineTo(pts[i],pts[i+1]);c.closePath();c.clip();
      halo(700,190,520,'#ffe9b085','#9fe0b84a','#2f859000');
      for(let i=0;i<50;i++){const y=150+r()*620,x=r()*1500-50;op(.10+.08*r(),()=>elipse(x,y,120+200*r(),14+26*r()*(y/500),0,i%2?'#ffe9b8':'#0a2f52'))}
      for(let j=0;j<17;j++){ // marcas de onda na areia: crista curta com luz de um lado e sombra do outro
        const Y=142+j*j*2.0+j*13,h=2.2+j*.42;let x=-60+90*r();
        while(x<1440){const w=(70+190*r())*(.6+j*.035),b=(r()-.5)*h*3,q=.5+.5*r();
          const d=(k,o)=>'M'+x+' '+(Y+o)+' Q'+(x+w*.25)+' '+(Y+o-h*1.6+b)+' '+(x+w*.5)+' '+(Y+o+b*.4)+' T'+(x+w)+' '+(Y+o)+' Q'+(x+w*.7)+' '+(Y+o+k+b*.6)+' '+(x+w*.5)+' '+(Y+o+k*.9+b*.4)+' T'+x+' '+(Y+o)+'Z';
          op(.30*q,()=>p(d(h*1.7,h*1.1),'#0a2c50'));op(.36*q*(1-j/22),()=>p(d(h,0),'#fff0c4'));x+=w*(.9+1.5*r())}}
      for(let i=0;i<700;i++){const y=130+r()**1.3*800,x=r()*1400;bola(x,y,.7+2*r()*(y/600+.3),['#fff3cf90','#0a2c5080','#f0a98a80','#fff3cf60'][i%4])}
      for(let i=0;i<26;i++){const y=200+r()*560,x=r()*1400,k=(5+7*r())*(y/420),a=r()*6;p('M'+x+' '+y+' q'+k*1.4*cos(a)+' '+(-k)+' '+k*2*cos(a)+' '+k*.4+' q'+(-k)+' '+k*.7+' '+(-k*2*cos(a))+' '+(-k*.4)+'Z',['#ffe2c4','#e8a08c','#c9b8e8'][i%3]+'c0','#0a2c5090',1.4)}
      for(let i=0;i<340;i++){const y=130+r()**1.4*800,x=r()*1400;bola(x,y,.8+2.4*r()*(y/600+.3),i%3?'#e9f7d070':'#04183870')}
      c.restore();
      const S=[];for(let i=0;i<34;i++){const y=185+r()*560,x=r()*1400;if(abs(x-700)<300&&y>230&&y<420)continue;S.push([x,y,(7+22*r())*(y/480)])}S.sort((a,b)=>a[1]-b[1]);
      for(const [x,y,s] of S)seixo(x,y,s,longe(RC[r()<.5?'teal':r()<.5?'musgo':'azul'],.22+.35*E(300,800,y),'#0a2a4c'),r);
      estrelaMar(330,560,46,longe(RC.rosa,.12),.4);estrelaMar(1010,470,34,longe(RC.ouro,.1),1.1)
    }),-160,1130)
  }
  function moita(cx,cy,larg,alt,n,sem,escuro){ // maciço de corais: grandes atrás, miúdos na frente
    const r=aleatorio(sem),I=[];
    for(let i=0;i<n;i++){const u=i/(n-1),f=r()*2-1;I.push([cx+f*larg*(.55+.45*u),cy+u*alt*.42-(1-abs(f))*alt*.30*(1-u),(alt*(.62-.40*u))*(.7+.5*r()),u])}
    for(const [x,y,s,u] of I)coralAoAcaso(x,y,s,longe(RC[CORES[floor(r()*6)]],escuro*(1-.45*u),'#0a2c54'),r);
    for(let i=0;i<n*1.3;i++){const f=r()*2-1;tufo(cx+f*larg,cy+alt*.44+r()*16,26+48*r(),r,'#0a2b48',i%3?'#4fb3a4':'#e8c06a',6+floor(4*r()))}
  }
  function jardimAtras(){
    c.drawImage(textura('jardimA',1400,760,()=>{moita(120,470,230,330,15,77,.34);moita(1290,450,240,360,16,141,.34);moita(480,330,110,120,8,19,.52);moita(980,318,110,130,8,23,.50)}),-160,800)
  }
  function jardimPe(){ // tufos que assentam as pedras no chão
    c.drawImage(textura('jardimP',1200,300,()=>{const r=aleatorio(88);
      for(const [x,n,l] of [[60,9,130],[372,4,34],[828,4,34],[1010,10,140]])for(let i=0;i<n;i++){const X=x+(r()*2-1)*l,Y=170+26*r();r()<.42?coralAoAcaso(X,Y,34+34*r(),longe(RC[CORES[floor(r()*6)]],.16,'#0a2c54'),r):tufo(X,Y,30+44*r(),r,'#0b3350',i%3?'#5cc4b0':'#f0c870',7)}
    }),-60,1180)
  }
  function jardimFrente(){
    c.drawImage(textura('jardimF',1400,700,()=>{moita(120,400,250,330,16,205,.30);moita(1290,420,250,330,16,319,.30);moita(700,560,430,190,20,407,.50);moita(330,560,150,230,9,91,.42);moita(1080,570,150,230,9,62,.42);
      c.globalCompositeOperation='source-atop';box(0,0,1400,700,vertical(120,700,'#04122c00','#04122c40','#04122cc8'))}),-160,1330)
  }
  function fitaMar(x,y,h,bend,k,co,luz){
    folha(x,y,bend,-h,17*k,co);c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+.47*bend-3*k,y-.47*h,x+bend,y-h);pintar(null,luz,2.1*k)
  }
  function algaGrande(x,y,h,k,t,f,co,luz){
    const at=u=>[x+agitacao*(46*sin(t*.9+f+u*2.4)*u+18*sin(t*1.7+f+u*5)*u*u)*k+f%2*30*u,y-h*u],n=round(h/(34*k));c.beginPath();for(let i=0;i<=24;i++){const [X,Y]=at(i/24);i?c.lineTo(X,Y):c.moveTo(X,Y)}pintar(null,co,7*k);
    for(let i=1;i<=n;i++){const u=i/n,[X,Y]=at(u),l=i%2?1:-1,g=(118-56*u)*k,a=-pi/2+l*(1.02-.35*u)+.16*agitacao*sin(t*1.5+i*.7+f),dx=cos(a)*g,dy=sin(a)*g;bola(X+l*4*k,Y,6.5*k,co);folha(X,Y,dx,dy,17*k,co);folha(X,Y,dx*1.01,dy*1.01,3.2*k,luz)}
  }
  function moldura(t,n=1){ // primeiro plano: denso nas laterais, escuro, com fio de luz, e quatro hastes fora de foco
    desfocado(9,()=>{for(let i=0;i<4;i++){const l=i%2?1:-1;algaGrande(540+l*(505+55*(i>1)),2090,(740-190*(i>1))*n,1.35,t,i*2.3,i>1?'#3a2a72':'#0a3a58',i>1?'#c98ad8':'#e0a75a')}});
    const r=aleatorio(9911);
    for(let i=0;i<60;i++){
      const x=r()*1500-210,q=abs(x-530)/610,h=(96+r()**2*250+250*q*q)*n,b=(x<530?1:-1)*r()*150+52*agitacao*sin(t*1.3+i*.53),k=.8+1.0*r(),z=2010+r()*70;
      if(i%9===4&&q>.35)algaGrande(x,z,h*1.0,.55+.2*k,t,i,'#08223f',i%2?'#e0a75a':'#4fb3b0');else fitaMar(x,z,h*1.15,b*1.2,k*1.15,i%3?'#06172f':'#0e3f5c',['#2f8f98','#8fd3c0','#2f8f98','#e3b064'][i%4])
    }
  }
  function lateral(t){ // floresta de algas nas bordas, como os pinheiros altos
    for(const [x,y,h,k,f,co,luz] of [[6,1560,760,.80,1,'#0c3a5e','#3fa0a8'],[84,1500,560,.62,4,'#114a6e','#4fb3b0'],[1076,1540,820,.84,2,'#0c3a5e','#3fa0a8'],[1004,1490,520,.60,5,'#114a6e','#4fb3b0'],[-40,1700,900,1.05,7,'#06203f','#2b7f94'],[1130,1700,880,1.05,8,'#06203f','#2b7f94']])algaGrande(x,y,h,k,t,f,co,luz)
  }
  function anemona(x,y,s,t,pal,f=0){
    const tr=corMix(pal[0],'#050c24',.4);
elipse(x,y+s*.13,s*.62,s*.10,0,'#04142e70');p('M'+(x-s*.42)+' '+(y-s*.14)+' C'+(x-s*.46)+' '+(y+s*.02)+' '+(x-s*.52)+' '+(y+s*.08)+' '+(x-s*.60)+' '+(y+s*.14)+' Q'+x+' '+(y+s*.25)+' '+(x+s*.60)+' '+(y+s*.14)+' C'+(x+s*.52)+' '+(y+s*.08)+' '+(x+s*.46)+' '+(y+s*.02)+' '+(x+s*.42)+' '+(y-s*.14)+'Z',grad(x-s*.5,0,x+s*.5,0,pal[0],pal[1]),tr,4);{const r=aleatorio(5);for(let i=0;i<7;i++)tufo(x+(i-3)*s*.2,y+s*(.24-.02*abs(i-3)),s*(.16+.14*r()),r,'#0b3350',i%3?'#5cc4b0':'#f0c870',7)}
    for(let j=0;j<3;j++)for(let i=0;i<17;i++){
      const u=(i-8)/8,a=-pi/2+u*(1.18-.16*j),h=s*(.86-.15*j)*(1-.18*u*u)*(.9+.14*sin(i*2.4+j*1.7)),b=s*.17*sin(t*1.6+i*.5+j+f),X=x+cos(a)*h+b,Y=y-s*.08+sin(a)*h,x0=x+u*s*.38,m=[x+cos(a)*h*.52-b*.5,y+sin(a)*h*.62],w=s*.072;
      const tra=(col,W,d=0)=>{c.beginPath();c.moveTo(x0+d,y-s*.06);c.quadraticCurveTo(m[0]+d,m[1],X+d,Y);pintar(null,col,W)};
      tra(tr,w+4);tra(corMix(pal[1],pal[0],.55-.27*j),w);tra(pal[2],w*.30,w*.20);bola(X,Y,w*.72,pal[2],tr,2);bola(X+w*.14,Y-w*.16,w*.38,pal[3])
    }
  }
  // Tubarão-de-pontas-negras, de perfil. Corpo por tabela de medidas, ondulando da cabeça à cauda.
  function tubarao(t,x,y,s,l,simples){
    grupo(x,y,()=>{c.scale(l,1);
      const tab=(T,v)=>{let i=0;while(i<T.length-2&&v>T[i+1][0])i++;const [a,b]=T[i],[d,e]=T[i+1],m=j=>{const q=T[max(0,j-1)],w=T[min(T.length-1,j+1)];return (w[1]-q[1])/(w[0]-q[0])},h=d-a,u=(v-a)/h,u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*b+(u3-2*u2+u)*h*m(i)+(-2*u3+3*u2)*e+(u3-u2)*h*m(i+1)};
      const TT=[[0,2],[.03,20],[.08,38],[.16,62],[.27,86],[.38,94],[.50,84],[.64,60],[.78,36],[.90,20],[1,15]],BB=[[0,4],[.03,13],[.08,26],[.16,46],[.27,70],[.38,78],[.50,70],[.64,48],[.78,28],[.90,16],[1,13]];
      const onda=v=>30*sin(t*3.2-v*2.7)*v*v,X=v=>440-900*v,at=(v,q)=>[X(v),onda(v)+(q<0?tab(TT,v)*q:tab(BB,v)*q)],lin=(q,a,b,n=30)=>{const o=[];for(let i=0;i<=n;i++)o.push(...at(L(a,b,i/n),typeof q==='function'?q(L(a,b,i/n)):q));return o},vira=o=>{const z=[];for(let i=o.length-2;i>=0;i-=2)z.push(o[i],o[i+1]);return z};
      const tr='#071a36',cE='#234e6e',cB='#3f7893',cL='#7fb6c2',b=sin(t*3.2-2.9);
      // cauda em foice
      const [cx,cy]=at(1,0);
      const cauda='M'+(cx+16)+' '+(cy-15)+' C'+(cx-44)+' '+(cy-44)+' '+(cx-92)+' '+(cy-118)+' '+(cx-150)+' '+(cy-212+16*b)+' C'+(cx-132)+' '+(cy-130)+' '+(cx-116)+' '+(cy-62)+' '+(cx-78)+' '+(cy-12)+' C'+(cx-88)+' '+(cy+26)+' '+(cx-104)+' '+(cy+66)+' '+(cx-128)+' '+(cy+104+12*b)+' C'+(cx-76)+' '+(cy+82)+' '+(cx-28)+' '+(cy+40)+' '+(cx+16)+' '+(cy+13)+'Z';
      p(cauda,vertical(cy-200,cy+100,cE,cB,cE),tr,5.5);corte(cauda,()=>{p('M'+(cx-170)+' '+(cy+130)+' L'+(cx-108)+' '+(cy+56)+' L'+(cx-60)+' '+(cy+72)+' L'+(cx-60)+' '+(cy+140)+'Z','#0b1c34');p('M'+(cx+10)+' '+(cy-10)+' C'+(cx-50)+' '+(cy-50)+' '+(cx-92)+' '+(cy-112)+' '+(cx-142)+' '+(cy-196+16*b)+' C'+(cx-100)+' '+(cy-120)+' '+(cx-70)+' '+(cy-60)+' '+(cx+4)+' '+(cy-4)+'Z',cL+'90');for(let i=0;i<6;i++)ln([cx-20,cy,cx-90-10*i,cy-150+44*i],tr+'40',2)});
      // peitoral de trás, segunda dorsal, pélvica e anal
      const nad=(d,g,pt)=>{p(d,g,tr,5);if(pt)corte(d,()=>p(pt,'#0b1c34'))};
      let [a1,b1]=at(.27,.86);p('M'+a1+' '+b1+' C'+(a1-20)+' '+(b1+50)+' '+(a1-52)+' '+(b1+86)+' '+(a1-92)+' '+(b1+108)+' C'+(a1-84)+' '+(b1+66)+' '+(a1-72)+' '+(b1+30)+' '+(a1-66)+' '+(b1-4)+'Z','#1b4160',tr,4.5);
      let [a2,b2]=at(.70,-.92);nad('M'+(a2+30)+' '+(b2+2)+' C'+(a2+4)+' '+(b2-26)+' '+(a2-14)+' '+(b2-44)+' '+(a2-36)+' '+(b2-50)+' C'+(a2-32)+' '+(b2-26)+' '+(a2-34)+' '+(b2-8)+' '+(a2-42)+' '+(b2+10)+'Z',cE,'M'+(a2-60)+' '+(b2-60)+' h80 v26 l-80 8Z');
      let [a3,b3]=at(.60,.90);nad('M'+(a3+28)+' '+(b3-4)+' C'+(a3+6)+' '+(b3+26)+' '+(a3-18)+' '+(b3+44)+' '+(a3-44)+' '+(b3+50)+' C'+(a3-36)+' '+(b3+24)+' '+(a3-34)+' '+(b3+8)+' '+(a3-36)+' '+(b3-10)+'Z',cB,'M'+(a3-70)+' '+(b3+60)+' h70 v-26 l-70 4Z');
      let [a4,b4]=at(.76,.90);nad('M'+(a4+20)+' '+(b4-2)+' C'+(a4+2)+' '+(b4+18)+' '+(a4-14)+' '+(b4+32)+' '+(a4-34)+' '+(b4+36)+' C'+(a4-28)+' '+(b4+18)+' '+(a4-28)+' '+(b4+6)+' '+(a4-30)+' '+(b4-6)+'Z',cB,'M'+(a4-50)+' '+(b4+44)+' h50 v-20 l-50 2Z');
      // dorsal
      let [d1,e1]=at(.36,-.94);const dorsal='M'+(d1+62)+' '+(e1+8)+' C'+(d1+26)+' '+(e1-52)+' '+(d1-14)+' '+(e1-122)+' '+(d1-76)+' '+(e1-150)+' C'+(d1-62)+' '+(e1-96)+' '+(d1-60)+' '+(e1-46)+' '+(d1-86)+' '+(e1+12)+'Z';
      nad(dorsal,grad(d1-80,e1,d1+60,e1,cE,cB),'M'+(d1-110)+' '+(e1-170)+' h140 v68 l-58 10 l-20 -8 l-62 14Z');corte(dorsal,()=>{p('M'+(d1+62)+' '+(e1+8)+' C'+(d1+26)+' '+(e1-52)+' '+(d1-14)+' '+(e1-122)+' '+(d1-76)+' '+(e1-150)+' C'+(d1-26)+' '+(e1-110)+' '+(d1+2)+' '+(e1-50)+' '+(d1+30)+' '+(e1+8)+'Z',cL+'a8')});p(dorsal,null,tr,5);
      // corpo
      const corpo=[...lin(-1,0,1,44),...vira(lin(1,0,1,44))];
      pol(corpo,vertical(-96,80,cE,cB,cB),tr,6);
      c.save();c.beginPath();c.moveTo(corpo[0],corpo[1]);for(let i=2;i<corpo.length;i+=2)c.lineTo(corpo[i],corpo[i+1]);c.closePath();c.clip();
      const serrilha=v=>.20+.10*sin(v*9)+.07*(((v*14)%1)<.5?((v*14)%1)*2:2-((v*14)%1)*2);
      pol([...lin(serrilha,0,1,90),...vira(lin(1.2,0,1,20))],'#f3f0dc');                              // ventre claro, borda recortada
      pol([...lin(v=>.66+.05*sin(v*17),0,1,60),...vira(lin(1.2,0,1,20))],'#9fbcc2');                    // sombra do ventre
      pol([...lin(-1.1,0,1,20),...vira(lin(v=>-.58-.08*sin(v*11)-.05*(((v*18)%1)<.5?1:0),0,1,80))],cE+'d0'); // dorso escuro
      pol([...lin(-.52,.10,.72,30),...vira(lin(v=>-.52+.20*sin(pi*E(.10,.72,v)),.10,.72,30))],cL+'b0');  // luz no flanco
      const r=aleatorio(27);for(let i=0;i<46;i++){const v=.12+.8*r(),[X1,Y1]=at(v,-.9+.9*r());op(.32,()=>folha(X1,Y1,-16-26*r(),2,2.4,i%2?cL:tr))}
      ln(lin(-.08,.24,.95,40),cL+'70',2);
      c.restore();
      for(let i=0;i<5;i++){const v=.215+i*.019,[X1,Y1]=at(v,-.30),[X2,Y2]=at(v+.006,.40);p('M'+X1+' '+Y1+' Q'+(X1-11)+' '+((Y1+Y2)/2)+' '+X2+' '+Y2,null,tr,4.6);p('M'+(X1+5)+' '+(Y1+3)+' Q'+(X1-6)+' '+((Y1+Y2)/2)+' '+(X2+5)+' '+(Y2-3),null,cL+'a0',2)}
      pol(corpo,null,tr,6);
      // cabeça
      const [ex,ey]=at(.088,-.30);elipse(ex,ey,13.5,12,0,tr);elipse(ex,ey,10.5,9.5,0,'#e9dfb4');elipse(ex+1,ey,4.4,8.6,0,'#060b16');bola(ex-3.6,ey-3.6,2.7,'#ffffff');p('M'+(ex-19)+' '+(ey-9)+' Q'+(ex+2)+' '+(ey-19)+' '+(ex+20)+' '+(ey-7),null,tr,5);
      const [mx,my]=at(.052,.86),[m2,n2]=at(.150,.50);p('M'+mx+' '+my+' Q'+((mx+m2)/2+4)+' '+(my+9)+' '+m2+' '+n2,null,tr,5);p('M'+m2+' '+n2+' q-7 -3 -6 -12',null,tr,4);
      const [nx,ny]=at(.035,.05);p('M'+nx+' '+ny+' q8 -5 12 2',null,tr,3.6);for(let i=0;i<12;i++){const [X1,Y1]=at(.018+.05*r(),-.7+1.2*r());bola(X1,Y1,1.5,tr+'90')}
      // peitoral da frente
      let [f1,g1]=at(.285,.50);const pt='M'+(f1+34)+' '+(g1-12)+' C'+(f1+14)+' '+(g1+56)+' '+(f1-44)+' '+(g1+132)+' '+(f1-122)+' '+(g1+172+8*sin(t*1.8))+' C'+(f1-104)+' '+(g1+110)+' '+(f1-76)+' '+(g1+50)+' '+(f1-54)+' '+(g1-6)+'Z';
      nad(pt,vertical(g1-10,g1+170,cB,cE),'M'+(f1-160)+' '+(g1+190)+' h140 v-54 l-40 -8 l-30 12 l-70 -8Z');corte(pt,()=>p('M'+(f1+34)+' '+(g1-12)+' C'+(f1+14)+' '+(g1+56)+' '+(f1-44)+' '+(g1+132)+' '+(f1-122)+' '+(g1+172)+' C'+(f1-60)+' '+(g1+120)+' '+(f1-18)+' '+(g1+50)+' '+(f1+4)+' '+(g1-12)+'Z',cL+'b0'));p(pt,null,tr,5);
    },s,.022*sin(t*1.6))
  }
