  // ---------- Peças comuns ----------
  const MONO='FarolMono',CIANO='#7fe4ff';
  const lighter=(fn,m='lighter')=>{c.save();c.globalCompositeOperation=m;fn();c.restore()};
  function fundo(im,t,zoom=1.06,dx=0,dy=0){const s=max(W/im.width,H/im.height)*zoom;c.drawImage(im,(W-im.width*s)/2+7*sin(t*.4)+dx,(H-im.height*s)/2+dy,im.width*s,im.height*s)}
  // só a parte submersa da pintura (corta a linha d'água de cima ou o chão de baixo)
  function submerso(im,t,a,b,z=1.04,py=.5){const h=im.height*(b-a),k=max(W/im.width,H/h)*z,vw=W/k,vh=H/k,sx=(im.width-vw)/2+5*sin(t*.4);c.drawImage(im,sx,im.height*a+(h-vh)*py,vw,vh,0,0,W,H)}
  function cabeca(k,n,l,s,d,claro=false,pronto=false){
    const f=claro?'#81532e':'#e9c98c',sai=1-E(d-.32,d-.04,s),a=pronto?1:E(.05,.4,s),b=pronto?1:E(.12,.6,s),b2=pronto?1:E(.34,.86,s);
    op(a*sai,()=>{c.font=font(27,MONO);const str=k+'   /   '+n;texto(str,540,152,27,MONO,f,'center',700,2.6);
      const w=(str.length)*18.9/2+22;for(const z of [-1,1]){ln([540+z*w,143,540+z*(w+76*a),143],f,2);estrela(540+z*(w+80*a),143,6,f)}});
    op(b*sai,()=>texto(l[0],540,284+22*(1-b),88,'FarolLivro',claro?'#17283e':'#fff8e6','center',930));
    op(b2*sai,()=>texto(l[1],540,386+22*(1-b2),88,'FarolItalico',claro?'#963e2b':cor,'center',930))
  }
  function rodape(a,b,s,d,t0=.8,t1=1.2,y=1640,claro=false){
    const sai=1-E(d-.32,d-.04,s),q=E(t0,t0+.4,s),z=E(t1,t1+.4,s);
    op(q*sai,()=>texto(a,540,y+18*(1-q),62,'FarolSans',claro?'#17283e':'#fffaf0','center',930));op(z*sai,()=>texto(b,540,y+74+18*(1-z),48,'FarolLivro',claro?'#963e2b':cor,'center',930))
  }
  function folhas(t){
    const r=aleatorio(17),F=(x,y,a,len,w,k)=>{const dx=cos(a)*len,dy=sin(a)*len;folha(x,y,dx,dy,w+7,'#02101c');folha(x,y,dx,dy,w,k);ln([x+dx*.06,y+dy*.06,x+dx*.5,y+dy*.5,x+dx*.93,y+dy*.93],'#2f7f78',2.4)};
    for(let i=0;i<15;i++){const l=i%2?1:-1,x=540+l*(300+300*r()),a=-pi/2+l*(.25+.75*r())*.7+.03*sin(t+i);F(x,1960,a-l*1.15*r(),330+260*r(),34+26*r(),['#07303a','#0a3c42','#052632'][i%3])}
    for(let i=0;i<10;i++){const l=i%2?1:-1;F(540+l*(430+170*r()),-50,pi/2+l*(.15+.8*r())+.02*sin(t+i),300+190*r(),30+22*r(),['#062833','#083640'][i%2])}
  }
  function particulas(t,n=46){const r=aleatorio(91);for(let i=0;i<n;i++){const x=r()*W+16*sin(t*.5+i),y=(r()*1700+100+t*9*(1+r()))%1800,s=r();op(.12+.34*s,()=>bola(x,y,1.2+3*s,'#dffcf0'))}}
  function bolhas(t,x,y,n,seed,alt=500){const r=aleatorio(seed);for(let i=0;i<n;i++){const q=(t*(.35+.25*r())+r())%1,z=r(),R=3+9*z,X=x+(r()-.5)*70+14*sin(t*3+i*2),Y=y-q*alt;op(.7*sin(pi*q),()=>{bola(X,Y,R,'#bff3ff22','#dffbff',1.8);bola(X-R*.35,Y-R*.35,R*.22,'#ffffff')})}}
  const claroEscuro=()=>{box(0,0,W,520,vertical(0,520,'#03101cf2','#03101cb0','#03101c00'));box(0,1430,W,490,vertical(1430,1920,'#03101c00','#03101ce0','#03101cf6'))};
  function raiosCorpo(R,t,f,lista,seed=0){if(f<=.01)return;const k=floor(t*12);op(f,()=>{for(const [q,v,a,d] of lista){const [x,y]=noCorpo(R,q,v),g=a+.16*sin(k*2.3+q*40);descarga(x,y,x+cos(g)*d,y+sin(g)*d,k*31+round(q*770)+seed,52,5)}})}
  function raiosPele(R,t,f,n=5){if(f<=.01)return;const k=floor(t*12);op(f,()=>{for(let i=0;i<n;i++){const q=.13+i*.75/n,[a,b]=noCorpo(R,q,-.82),[d,e]=noCorpo(R,q+.08,.5);descarga(a,b,d,e,k*13+i*29+3,34,3.4,'#a9f0ff',1)}})}
  function ondas(x,y,t,f,r0=440,ry=400,cl='#8feaff',n=4,v0=.8,larg=.55){if(f<=.01)return;lighter(()=>{for(let i=0;i<n;i++){const v=(t*v0+i/n)%1,g=1+v*larg;op(.55*f*sin(pi*v),()=>bola(x,y,r0*g,null,cl,3.4,ry*g))}},'screen')}
  const pul=(s,a,b,e=.12)=>E(a,a+e,s)*(1-E(b-.25,b,s));
  // ---------- 1. Abertura ----------
  function abertura(s,d,t,L0){
    const f=max(1-E(.85,1.25,s),pul(s,2.2,4.6,.18)),z=1+.05*s/d;submerso(imagens.rio,t,.02,.82,1.04+.03*s/d,0);box(0,0,W,H,vertical(0,H,'#03141ed8','#04202c30','#0a3a4000','#0a3a4000','#04182af0'));
    grupo(540,1040,()=>{c.translate(-540,-1040);
      const R=espinha([[178,872],[350,836],[570,800],[800,834],[925,960],[868,1100],[670,1160],[430,1192],[285,1280],[345,1392],[560,1430],[800,1392]],t,q=>1.60-1.02*q,10);
      lighter(()=>op(.35+.65*f,()=>halo(560,1040,800,'#5fe4ffb0','#1d8fd050','#0a4a9000')),'screen');ondas(560,1090,t,f);
      raiosCorpo(R,t,f,[[.10,-.85,-1.9,250],[.24,-.85,-1.35,235],[.37,-.85,-.55,190],[.70,.85,2.75,230],[.80,.85,2.3,215]],5);poraque(R,t);raiosPele(R,t,f);
    },z);
    particulas(t);desfocado(3,()=>folhas(t));claroEscuro();acabamento(t,1.1);cabeca('SUPERPODERES REAIS','01',L0,s,d,false,true);rodape('Poraquê','O peixe-elétrico da Amazônia',s,d,.5,.85,1660)
  }
  function planta(t,anel=true){
    box(0,0,W,H,vertical(0,H,'#071a33','#0f3a58','#0c2f4c','#061427'));halo(540,980,800,'#1d6a8a66','#1d6a8a00');
    op(.12,()=>{for(let x=0;x<1100;x+=60)ln([x,0,x,H],'#92d2df',1.4);for(let y=0;y<H;y+=60)ln([0,y,W,y],'#92d2df',1.4)});
    for(const x of [57,1023])for(const y of [119,1801]){ln([x-13,y,x+13,y],'#8fe0f0',2.4);ln([x,y-13,x,y+13],'#8fe0f0',2.4)}
    for(let i=0;i<12;i++)for(const x of [44,1012])ln([x,560+i*84,x+24,560+i*84],'#5fa8bc',2);
    if(anel){bola(540,1070,498,null,'#4b9db4',1.6);for(let j=0;j<96;j++)ln([...pc(540,1070,tau*j/96,506),...pc(540,1070,tau*j/96,j%8?516:532)],'#5fa8bc',j%8?1.6:3);arco(540,1070,518,t*.3,t*.3+.9,cor,5)}
  }
  const sinal=(R,q,v,l,cl,k,nome,x,y,al,tx)=>{if(k<=0)return;const [a,b]=noCorpo(R,q,v);op(min(1,k*3),()=>bola(a,b,13,'#04142a',cl,4));guia([a,b,...l],cl,k,false);op(min(1,k*3),()=>bola(a,b,5,'#fff'));op(E(.5,1,k),()=>texto(nome,x,y,40,'FarolSans',tx,al,430))};
  // ---------- 2. Anatomia ----------
  function anatomia(s,d,t,L0){
    planta(t);const R=espinha([[112,742],[290,716],[560,692],[800,722],[930,856],[880,1020],[650,1088],[390,1108],[222,1210],[238,1372],[430,1452],[690,1446],[950,1376]],t,q=>1.20-.30*q,6),fr=-.03+1.08*E(.55,2.1,s);
    poraque(R,t,q=>q<fr?imagens.corte:imagens.pele);
    if(fr>0&&fr<1){const [a,b]=noCorpo(R,fr,-1.05),[e,g]=noCorpo(R,fr,1.05);lighter(()=>{op(.35,()=>ln([a,b,e,g],CIANO,34));ln([a,b,e,g],'#dffaff',6);halo((a+e)/2,(b+g)/2,210,'#9ff0ff90','#3fb0ff00')})}
    const f=((s-2.2)*.42)%1;if(s>2.2)lighter(()=>{for(let i=0;i<9;i++){const q=.21+.74*((f+i*.012)%1),[x,y]=noCorpo(R,q,.03);op((.5-.05*i)*sin(pi*((f+i*.012)%1))**.5,()=>halo(x,y,95,'#ffffff70','#5fe4ff44','#2aa0ff00'))}});
    const k=a=>E(a,a+.5,s)*(1-E(d-.4,d-.1,s));
    sinal(R,.155,-.1,[318,548,96,548],'#ffb0a0',k(1.5),'Órgãos vitais',96,528,'left','#ffc4b4');sinal(R,.345,.05,[770,548,984,548],'#7df3ff',k(3.9),'Órgão principal',984,528,'right','#9df6ff');
    sinal(R,.60,.62,[540,1262,900,1262],'#d9c2ff',k(4.5),'Órgão de Hunter',900,1242,'right','#dfccff');sinal(R,.86,.05,[740,1566,984,1566],'#ffe08a',k(5.1),'Órgão de Sachs',984,1612,'right','#ffe08a');
    acabamento(t,.7);cabeca('ANATOMIA REAL','01',L0,s,d);rodape('80% do corpo gera choque','São três órgãos elétricos',s,d,2.4,3.9,1722)
  }
  // ---------- 3. A célula (página creme) ----------
  function placa(x,y,w,h,car,det=1){ // célula elétrica em corte: lisa no lado do nervo, com pontas no outro
    const n=det?13:6,L1=[],dent=w*.20;
    c.beginPath();c.moveTo(x-w/2,y-h/2+w*.3);c.quadraticCurveTo(x-w/2,y-h/2,x-w*.1,y-h/2);c.lineTo(x+w*.24,y-h/2);
    for(let i=0;i<n;i++){const a=y-h/2+h*i/n,b=y-h/2+h*(i+1)/n,m=(a+b)/2;c.bezierCurveTo(x+w/2+dent,a+(b-a)*.1,x+w/2+dent,b-(b-a)*.1,x+w*.30,b)}
    c.lineTo(x-w*.1,y+h/2);c.quadraticCurveTo(x-w/2,y+h/2,x-w/2,y+h/2-w*.3);c.closePath();
    pintar(grad(x-w/2,0,x+w/2,0,corMix('#1590b8','#ffb52e',car),corMix('#48cbe4','#ffd566',car),corMix('#a8f0f4','#fff0b0',car)),det?'#12384c':'#062238',det?9:max(1.4,w*.05))
  }
  function celula(s,d,t,L0){
    box(0,0,W,H,vertical(0,H,'#f2e0b6','#faedcb','#f0dcb0'));op(.13,()=>{for(let x=0;x<1100;x+=60)ln([x,0,x,H],'#81532e',1.3);for(let y=0;y<H;y+=60)ln([0,y,W,y],'#81532e',1.3)});
    for(const x of [57,1023])for(const y of [119,1801]){ln([x-13,y,x+13,y],'#a8764a',2.4);ln([x,y-13,x,y+13],'#a8764a',2.4)}
    const cy=960,x=560,w=250,h=700,z=E(.0,.7,s),car=E(2.3,3.1,s);
    for(let i=0;i<3;i++)bola(x,cy,430+i*17,null,'#b98a5a66',1.8);arco(x,cy,447,-1+t*.12,.2+t*.12,'#c0603a',4);arco(x,cy,447,2.1+t*.12,3.3+t*.12,'#1f7f96',4);
    grupo(x,cy,()=>{c.translate(-x,-cy);
      if(car>0)lighter(()=>op(car*(.55+.12*sin(t*5)),()=>halo(x,cy,470,'#ffd060a0','#ffb02040','#ffb02000')),'multiply');
      placa(x,cy,w,h,car);
      // miolo: núcleos e brilho
      const r=aleatorio(8);for(let i=0;i<9;i++){const a=x-60+110*r(),b=cy-290+i*68+20*r(),m=3*sin(t*1.4+i);elipse(a+m,b,19,13,.4*r(),'#0f5672');elipse(a+m-4,b-4,8,5,.3,'#8fdcec')}
      p('M'+(x-94)+' '+(cy-262)+' Q'+(x-104)+' '+cy+' '+(x-94)+' '+(cy+262)+' L'+(x-80)+' '+(cy+250)+' Q'+(x-88)+' '+cy+' '+(x-80)+' '+(cy-250)+'Z','#ffffff9c');
      // nervo: tronco e ramos até a face lisa
      const T0=x-370;ln([T0-30,cy-380,T0,cy-150,T0,cy+150,T0-24,cy+380],'#7a4a12',30);ln([T0-30,cy-380,T0,cy-150,T0,cy+150,T0-24,cy+380],'#f2b844',19);
      for(let i=-3;i<=3;i++){const y0=cy+i*62,y1=cy+i*96,dd='M'+T0+' '+y0+' C'+(T0+100)+' '+y0+' '+(T0+120)+' '+y1+' '+(x-w/2-22)+' '+y1;p(dd,null,'#7a4a12',14);p(dd,null,'#f2b844',7.5);bola(x-w/2-18,y1,14,'#f2b844','#7a4a12',4);
        const q=E(1.35+abs(i)*.04,2.2+abs(i)*.04,s);if(q>0&&q<1){const u=q,X=(1-u)**3*T0+3*(1-u)**2*u*(T0+100)+3*(1-u)*u*u*(T0+120)+u**3*(x-w/2-22),Y=(1-u)**3*y0+3*(1-u)**2*u*y0+3*(1-u)*u*u*y1+u**3*y1;halo(X,Y,34,'#fffbe0','#ff9a2a80','#ff9a2a00');bola(X,Y,8,'#fffef0')}}
      // sódio: cargas positivas entram pela face do nervo
      for(let i=0;i<16;i++){const y1=cy-300+i*40,q=E(2.15+.05*(i%5),3.0+.05*(i%7),s),X=L(x-w/2-62-24*(i%3),x-62+34*(i%4),q)+3*sin(t*2+i),Y=y1+4*sin(t*1.7+i*2);op(z,()=>{bola(X,Y,16,'#ff7a45','#7a2614',3);ln([X-7,Y,X+7,Y],'#fff',3.6);ln([X,Y-7,X,Y+7],'#fff',3.6)})}
    },.88+.12*z);
    const k=a=>E(a,a+.45,s)*(1-E(d-.4,d-.1,s)),tag=(l,nome,X,Y,al,q,cl)=>{guia(l,cl,q);op(E(.5,1,q),()=>texto(nome,X,Y,38,'FarolSans',cl,al,330))};
    tag([214,700,262,560,400,560],'Nervo',268,542,'left',k(.7),'#7a4a12');tag([600,650,760,560,960,560],'Célula elétrica',984,542,'right',k(1.0),'#12506a');tag([470,1180,330,1392,120,1392],'Sódio entra',110,1438,'left',k(2.3),'#a83a1c');
    // mostrador
    const g=E(2.5,3.4,s);op(E(2.0,2.4,s),()=>grupo(884,1236,()=>{bola(0,0,112,'#fffaf0','#12384c',6);for(let i=0;i<=8;i++){const a=-pi*.82+i*pi*.64/8;ln([...pc(0,24,a,84),...pc(0,24,a,i%4?96:102)],'#12384c',i%4?2.5:4)}const a=-pi*.82+pi*.64*.62*g+.012*sin(t*9)*g;ln([0,24,...pc(0,24,a,80)],'#c0392b',6);bola(0,24,9,'#12384c');texto((.15*g).toFixed(2).replace('.',',')+' V',0,82,40,'FarolSans','#12384c','center',180)}));
    op(.6,ruido);cabeca('ANATOMIA REAL','02',L0,s,d,true);rodape('Só 0,15 volt','Dez vezes menos que uma pilha comum',s,d,2.9,3.4,1622,true)
  }
  // ---------- 4. Em fila ----------
  function fila(s,d,t,L0){
    planta(t,false);const R=espinha([[96,664],[260,640],[450,656],[640,630],[820,650],[984,622]],t,q=>1.35-.35*q,6);
    lighter(()=>halo(540,650,560,'#2f9fc040','#2f9fc000'));poraque(R,t,imagens.corte);
    const a0=noCorpo(R,.40,-.62),a1=noCorpo(R,.47,-.62),b0=noCorpo(R,.40,.66),b1=noCorpo(R,.47,.66),k=E(.35,.95,s);
    const X0=84,X1=996,Y0=840,Y1=1270;op(k,()=>{ln([...a0,...a1,...b1,...b0,...a0],cor,4);tracejado([...b0,L(b0[0],X0,k),L(b0[1],Y0,k)],cor,3,[10,9]);tracejado([...b1,L(b1[0],X1,k),L(b1[1],Y0,k)],cor,3,[10,9]);
      c.beginPath();c.roundRect(X0,Y0,X1-X0,Y1-Y0,34);pintar(vertical(Y0,Y1,'#04172c','#082c48'),cor,4);
      c.save();c.beginPath();c.roundRect(X0+3,Y0+3,X1-X0-6,Y1-Y0-6,32);c.clip();
      // começa numa célula só e abre até virar uma fila enorme
      const z=L(1,.17,E(1.2,3.6,s)**.8),pas=150*z,n=Math.ceil(480/pas)+1,h=330*(.45+.55*z)*.98,on=E(4.0,4.35,s),fr=(t*1.5)%1.25;
      for(let i=-n;i<=n;i++){const x=540+i*pas,ap=E(.7+abs(i)*.11*z,.95+abs(i)*.11*z,s);if(!ap)continue;const u=(x-X0)/(X1-X0),lu=max(on*.55,exp(-(((u-fr)/.11)**2)))*E(1.6,2.2,s);op(ap,()=>placa(x,1055,84*z,h*ap,lu,0));if(z>.5&&i<n)op(ap*E(.5,.75,z),()=>{const m=x+pas/2+4;ln([m-13,1055,m+13,1055],cor,6);ln([m,1042,m,1068],cor,6)})}
      c.restore();texto('órgão principal, ampliado',X0+30,Y0+50,30,MONO,'#bfeaf4','left',600,.6)});
    const q=E(1.1,3.4,s),num=round(1+5999*q**2.2);op(E(.9,1.3,s)*(1-E(d-.35,d-.05,s)),()=>{texto(num.toLocaleString('pt-BR').replace(/,/g,'.'),540,1420,128,'FarolSans','#fffaf0','center',800);texto(num===1?'célula':'células em fila',540,1482,46,'FarolLivro','#bfeaf4','center',700)});
    acabamento(t,.7);cabeca('ANATOMIA REAL','03',L0,s,d);rodape('A força de uma soma na outra','Como pilhas numa lanterna',s,d,3.7,4.2,1640)
  }
  // ---------- 5. A ordem do cérebro ----------
  function comando(s,d,t,L0){
    planta(t);const f=pul(s,2.35,d-.2,.1),R=espinha([[300,560],[430,640],[590,740],[790,810],[905,940],[830,1090],[610,1150],[380,1190],[230,1300],[300,1450],[520,1500],[760,1460]],t,q=>1.28-.42*q,6);
    lighter(()=>op(f,()=>halo(560,1050,720,'#5fe4ff90','#1d8fd040','#0a4a9000')),'screen');ondas(560,1050,t,f,420,430);
    raiosCorpo(R,t,f,[[.30,-.85,-.7,190],[.42,-.85,-.1,130],[.62,.85,2.4,200],[.78,.85,2.6,190],[.52,-.85,1.3,170]],11);poraque(R,t,imagens.corte);
    const N=[];for(let i=0;i<=60;i++)N.push(...noCorpo(R,.062+.885*i/60,-.50+.10*exp(-i/3)));
    const g=E(.75,2.2,s);if(g>0){ln(N.slice(0,2*max(2,ceilI(61*g))),'#4a3000',11);ln(N.slice(0,2*max(2,ceilI(61*g))),'#ffe27a',6);const [x,y]=noCorpo(R,.062+.885*g,-.5);if(g<1)lighter(()=>{halo(x,y,80,'#fffbe0','#ffc84080','#ffb02000')})}
    const [bx,by]=noCorpo(R,.062,-.42);lighter(()=>op(E(.2,.6,s)*(1-E(2.2,2.6,s)),()=>halo(bx,by,110+16*sin(t*9),'#fff2c0','#ff9ab090','#ff9ab000')));
    if(f>0)lighter(()=>{for(let i=0;i<34;i++){const [x,y]=noCorpo(R,.21+.75*i/33,.08);op(f*(.30+.08*sin(t*20+i)),()=>halo(x,y,88*(1.1-.5*i/33),'#ffffffc0','#7fe8ff60','#2aa0ff00'))}});
    raiosPele(R,t,f,4);const k=E(.35,.85,s)*(1-E(d-.4,d-.1,s));guia([bx,by,560,500,800,500],'#ffc4b4',k,false);op(E(.5,1,k),()=>texto('Cérebro',800,482,42,'FarolSans','#ffd3c6','right',400));
    acabamento(t,.9);cabeca('ANATOMIA REAL','04',L0,s,d);rodape('Milhares de uma vez','Num piscar de olhos',s,d,2.4,2.8,1690)
  }
  const ceilI=x=>Math.ceil(x);
  // ---------- 6. Medidor ----------
  function anelPeixe(cx,cy,r,ini,volta,t){const P=[];for(let i=0;i<=14;i++)P.push(pc(cx,cy,ini+volta*i/14,r+7*sin(t*1.8+i*.9)));return P}
  function tomada(x,y,q,al){op(al,()=>{c.beginPath();c.roundRect(x-74,y-74,148,148,26);pintar('#0b2a44','#8fe0f0',3.4);
      c.save();c.beginPath();c.roundRect(x-71,y-71,142,142,24);c.clip();box(x-74,y+74-148*q,148,148*q,vertical(y-74,y+74,'#ffe08a','#f39a2c'));c.restore();
      const F=[[-56,0],[-34,-32],[34,-32],[56,0],[34,32],[-34,32]].flatMap(([a,b])=>[x+a,y+b]);pol(F,'#f6fbff','#0b2236',4);for(const [a,b] of [[-26,0],[0,9],[26,0]])bola(x+a,y+b,7.5,'#0b2236')})}
  function medidor(s,d,t,L0){
    planta(t,false);const cx=540,cy=930,q=E(1.5,4.5,s),v=860*q,f=pul(s,3.6,7.9,.6)*.9;
    const R=espinha(anelPeixe(cx,cy,408,pi*1.02+t*.05,tau*.93,t),t,z=>1.22-.62*z,0);
    lighter(()=>op(.4+.6*q,()=>halo(cx,cy,620,'#3fc8ff60','#1d8fd030','#0a4a9000')),'screen');poraque(R,t);raiosPele(R,t,f,5);
    bola(cx,cy,322,vertical(cy-322,cy+322,'#0d3450','#051a30'),cor,5);bola(cx,cy,304,null,'#5fa8bc',1.8);
    const A0=pi*.78,AR=pi*1.44;for(let i=0;i<=50;i++){const a=A0+AR*i/50,on=i/50*1000<=v;ln([...pc(cx,cy,a,i%5?276:264),...pc(cx,cy,a,294)],on?(i>38?'#ff8a4a':cor):'#4f8ea4',i%5?4:7)}
    for(const n of [0,200,400,600,800,1000]){const [x,y]=pc(cx,cy,A0+AR*n/1000,226);texto(String(n),x,y+11,31,MONO,'#cfeef6','center',120)}
    const a=A0+AR*(v/1000)+.010*sin(t*17)*E(4.3,4.6,s),[x,y]=pc(cx,cy,a,196);lighter(()=>op(q,()=>arco(cx,cy,285,A0,max(A0+.001,a),'#ffb84055',30)));pol([...pc(cx,cy,a+pi/2,11),x,y,...pc(cx,cy,a-pi/2,11),...pc(cx,cy,a+pi,42)],'#ff7a45','#3a1008',3);bola(cx,cy,25,'#fff5d9','#3a1008',5);
    texto(String(round(v)),cx,cy+142,116,'FarolSans','#fffaf0','center',300);texto('VOLTS',cx,cy+190,32,MONO,cor,'center',300,5);
    for(let i=0;i<4;i++)tomada(231+i*206,1506,normal(E(5.0+i*.42,5.42+i*.42,s)*(i===3?.91:1)),E(4.6+i*.09,4.95+i*.09,s)*(1-E(d-.35,d-.05,s)));
    acabamento(t,.8);cabeca('SIMULAÇÃO','860 V',L0,s,d);rodape('Quase 4 tomadas de 220','Num único animal',s,d,5.2,6.0,1672)
  }
  // ---------- 7. Na água com ele ----------
  function mira(s,d,t,L0){
    const q=E(0,d,s),f=pul(s,2.35,d+.2,.12),z=.66+.46*q+.5*E(2.6,d,s);submerso(imagens.rio2,t,.03,.86,1.04+.12*q,.3);box(0,0,W,H,'#03182455');
    lighter(()=>op(.4+.6*f,()=>halo(560,1000,900,'#5fe4ff90','#1d8fd040','#0a4a9000')),'screen');
    if(f>0)op(f,()=>{const k=floor(t*12);for(let i=0;i<7;i++){const a=-.45+(pi+.9)*i/6+.10*sin(k*1.7+i);descarga(540+cos(a)*300,1050+sin(a)*330,540+cos(a)*980,1050+sin(a)*1150,k*19+i*41,90,8)}});
    grupo(560,1010,()=>{c.translate(-560,-1010);
      const R=espinha([[230,1130],[400,1090],[620,1040],[800,960],[850,850],[740,775],[600,770],[500,730],[540,680],[640,664]],t*1.2,k=>3.1*(1-k)**1.35+.46,10);
      raiosCorpo(R,t,f,[[.17,.9,2.2,470],[.13,-.9,-2.4,300],[.22,-.9,-1.5,190],[.30,.9,1.2,430],[.12,.9,1.9,460]],21);vestir(imagens.nada,R,k=>.55);vestir(imagens.perto,R);raiosPele(R,t,f,3)},z);
    particulas(t,60);claroEscuro();acabamento(t,1.2);op(.55*E(d-.55,d-.05,s),()=>box(0,0,W,H,'#d8f8ff'));
    cabeca('PONTO DE VISTA','01',L0,s,d);rodape('Todo mundo leva o choque','A água conduz a eletricidade',s,d,2.4,2.8,1660)
  }
  // ---------- 8. A caça ----------
  function presa(x,y,k,ang,t,parado,esc=1){ // peixinho prateado de rabo laranja
    grupo(x,y,()=>{c.scale(k,1);const b=parado?0:sin(t*13)*.22;
      grupo(74,0,()=>p('M-10 -8 Q28 -40 62 -46 Q44 -14 40 0 Q46 18 60 44 Q26 36 -10 8Z','#f08a3c','#12202c',4.5),1,b);
      p('M-12 -42 Q14 -82 46 -66 Q40 -46 36 -32Z','#f3a24e','#12202c',4);p('M8 40 Q30 72 50 58 Q44 40 34 28Z','#f08a3c','#12202c',4);
      p('M-92 2 Q-58 -46 0 -46 Q54 -40 84 -9 L84 9 Q50 44 0 46 Q-60 44 -92 2Z',vertical(-46,46,'#3f6f78','#a9d3cf','#f2fbf2','#cfe0c8'),'#12202c',5);
      p('M-40 -6 Q20 -20 78 -2 Q20 2 -40 8Z','#ffffff90');for(let i=0;i<5;i++)for(let j=0;j<3;j++)arco(-18+i*18,-14+j*16,9,-1.2,1.2,'#5d8f9280',2);
      p('M-46 -34 Q-32 0 -46 34',null,'#12202c',3.6);bola(-64,-10,12,'#fffbe8','#12202c',3.6);bola(-65,-10,6.4,'#0c1620');bola(-67,-13,2.2,'#fff');p('M-90 6 Q-80 12 -72 11',null,'#12202c',3.4)
    },esc,ang)}
  function caca(s,d,t,L0){
    submerso(imagens.rio2,t,.03,.86,1.03,.2);box(0,0,W,H,vertical(0,H,'#03141ed0','#04202c30','#0a3a4000','#0a3a4000','#04182af0'));
    const f=pul(s,1.15,3.0,.1),av=E(0,1.2,s)*60+E(3.15,3.75,s)*205;
    // a ação é desenhada virada para a esquerda e espelhada: aqui o poraquê nada para a direita
    c.save();c.translate(W,0);c.scale(-1,1);
    const R=espinha([[470,960],[610,890],[790,850],[930,930],[900,1070],[740,1130],[520,1170],[360,1260],[420,1380],[640,1420],[860,1370]].map(([a,b],i)=>[a-av*([1,.9,.55,.2][i]||0),b]),t,q=>1.42-.86*q,9),[hx,hy]=noCorpo(R,0,.12);
    const e=E(3.25,3.8,s),vivo=1-E(1.1,1.25,s),px=L(170+22*sin(t*1.3)*vivo,hx+16,e),py=L(1000+14*sin(t*1.9)*vivo,hy+6,e);
    lighter(()=>op(f,()=>halo(560,1040,820,'#5fe4ffa0','#1d8fd050','#0a4a9000')),'screen');ondas(hx,hy,t,f,150,150,'#8feaff',5,1.3,3.2);
    raiosCorpo(R,t,f,[[.15,-.85,-1.8,220],[.32,-.85,-1.2,200],[.72,.85,2.4,190]],31);
    if(e<.97){if(f>0)lighter(()=>op(f,()=>halo(px,py,170,'#d8fbffb0','#5fd8ff50','#5fd8ff00')));presa(px,py,-1,-.5*E(1.25,2.2,s),t,s>1.15,(1-.72*e)*.98)}
    poraque(R,t);raiosPele(R,t,f,4);if(e>.6)bolhas(t,hx-20,hy,9,77,360*E(.6,1,e));c.restore();
    particulas(t);desfocado(3,()=>folhas(t));claroEscuro();acabamento(t,1.1);cabeca('NA NATUREZA','01',L0,s,d);
    if(s<3.2)rodape('Os músculos travam','A presa fica paralisada',s,3.2,1.3,1.7,1660);else rodape('E ele engole inteiro','Num instante',s,d,3.5,3.9,1660)
  }
  // ---------- 9. Radar ----------
  function radar(s,d,t,L0){
    submerso(imagens.baixo,t,.505,1,1.02,1);box(0,0,W,H,'#020c1890');halo(540,1010,760,'#0d5a6a50','#02101c00');
    const R=espinha([[250,1010],[380,960],[540,945],[700,985],[800,1085],[730,1190],[570,1220],[400,1262],[380,1370],[520,1420],[700,1390]],t,q=>1.42-.86*q,9),[hx,hy]=noCorpo(R,.14,0);
    const T=1.45,W0=1150,G=[];for(let i=0;i<4;i++){const v=(s+1.1-i*T);if(v>0&&v<2.9)G.push(v/2.9*W0)}
    lighter(()=>{for(const r of G)op((1-r/W0)*.95,()=>{bola(hx,hy,r+40,null,'#8dffd0',4.5);op(.22,()=>bola(hx,hy,r+24,null,'#5fe8c0',34))})},'screen');
    // o que a onda toca aparece
    const alvo=(x,y,fn)=>{const D0=hypot(x-hx,y-hy);let a=0;for(const r of G){const z=(r+40-D0)/W0;if(z>-.02)a=max(a,z<.03?E(-.02,.03,z):1-E(.05,.52,z))}op(.06,fn);if(a>0){lighter(()=>op(a*.8,()=>halo(x,y,170,'#8dffd070','#8dffd000')),'screen');op(a,fn)}};
    alvo(205,650,()=>presa(205+10*sin(t),650,1,.1,t,false,.95));alvo(905,770,()=>presa(905+9*sin(t*1.2),770,-1,-.1,t+2,false,.85));alvo(190,1440,()=>presa(190,1440+8*sin(t),1,-.12,t+4,false,.78));
    alvo(915,1470,()=>{for(let i=0;i<4;i++)p('M'+(990+i*16)+' '+(1580+i*4)+' C'+(930-i*30)+' '+(1510-i*10)+' '+(930-i*8)+' '+(1450-i*30)+' '+(850+i*26)+' '+(1380-i*18),null,i%2?'#7a5a34':'#5a4026',19-i*3)});
    poraque(R,t);lighter(()=>op(.35+.2*sin(t*4),()=>halo(hx,hy,150,'#8dffd050','#8dffd000')),'screen');
    particulas(t,30);claroEscuro();acabamento(t,1);cabeca('NA NATUREZA','02',L0,s,d);rodape('Choques bem fraquinhos','Mostram tudo ao redor',s,d,.9,2.4,1660)
  }
  // ---------- 10. Respirar ----------
  function respira(s,d,t,L0){
    const Y=x=>880+9*sin(x*.012+t*1.7)+5*sin(x*.031-t*2.3),sb=E(.5,2.9,s),im=imagens.ar;
    {const k=W/im.width*1.16;c.save();c.beginPath();c.rect(0,0,W,905);c.clip();c.drawImage(im,(W-im.width*k)/2+6*sin(t*.3),905-im.height*k*.785,im.width*k,im.height*k);c.restore()}
    box(0,0,W,900,vertical(0,900,'#03141ec0','#04202c40','#04202c00'));
    // embaixo da linha d'água
    const l=[];for(let x=-10;x<=1090;x+=12)l.push(x,Y(x));c.save();c.beginPath();c.moveTo(-10,1930);for(let i=0;i<l.length;i+=2)c.lineTo(l[i],l[i+1]);c.lineTo(1090,1930);c.closePath();c.clip();submerso(imagens.baixo,t,.31,.95,1.03,0);box(0,860,W,400,vertical(860,1260,'#bff7e870','#4fc8c020','#0a3a4000'));c.restore();
    const dy=(1-sb)*330,R=espinha([[286,820],[372,905],[470,1010],[640,1090],[820,1110],[905,1220],[820,1330],[620,1350],[400,1390],[330,1500],[470,1560],[690,1540]].map(([a,b],i)=>[a+(1-sb)*50*(i<4?1:0),b+dy*(i<8?1-i/8:0)]),t,q=>1.46-.92*q,7);
    poraque(R,t);
    // véu de água sobre o que está submerso, linha clara e respingos
    c.save();c.beginPath();c.moveTo(-10,1930);for(let i=0;i<l.length;i+=2)c.lineTo(l[i],l[i+1]);c.lineTo(1090,1930);c.closePath();c.clip();op(.20,()=>box(0,860,W,1070,vertical(860,1900,'#5fd8c8','#0a4a58')));c.restore();
    ln(l,'#0a3440',9);ln(l,'#e4fff6',5);op(.5,()=>ln(l.map((v,i)=>i%2?v+15:v),'#9fe8dc',2.5));
    const e=E(2.3,2.9,s);if(e>0)for(let i=0;i<3;i++){const v=((s-2.3)*.6+i/3)%1;op((1-v)*.7*e,()=>bola(330,Y(330)+4,60+190*v,null,'#e4fff6',3.5,(60+190*v)*.13))}
    if(s>2.6){const [hx,hy]=noCorpo(R,.0,-.1);for(let i=0;i<4;i++){const v=((s-2.6)*.55+i/4)%1;op(sin(pi*v)*.75,()=>p('M'+(hx-170+110*v+i*9)+' '+(hy-120+i*34)+' q28 -16 56 0 t52 0',null,'#eafff8',5))}}
    bolhas(t,640,1290,10,5,380);particulas(t,26);desfocado(3,()=>folhas(t));claroEscuro();acabamento(t,1.1);cabeca('NA NATUREZA','03',L0,s,d);rodape('Ele sobe para respirar','Mais ou menos a cada 10 minutos',s,d,1.6,2.3,1660)
  }
  // ---------- 11. Encerramento ----------
  function fim(s,d,t,L0){
    fundo(imagens.escuro,t,1.1);box(0,0,W,H,vertical(0,H,'#030e1ae0','#041626b0','#041626c8','#030c18f4'));const cx=540,cy=600,z=E(.0,.9,s);
    particulas(t,50);ondas(cx,cy,t,.8*z,250,250,cor,3,.35,.7);lighter(()=>op(z,()=>halo(cx,cy,420,'#ffce8150','#3fb0c820','#0a4a9000')),'screen');
    op(z,()=>grupo(cx,cy,()=>{c.translate(-cx,-cy);const R=espinha(anelPeixe(cx,cy,205,pi*1.04+t*.35,tau*.92,t),t,q=>1.42-.72*q,0);bola(cx,cy,128,'#05182c',cor,4);bola(cx,cy,114,null,cor+'88',1.6);poraque(R,t);
      pol([cx+18,cy-84,cx-42,cy+12,cx-6,cy+12,cx-20,cy+84,cx+44,cy-20,cx+6,cy-20].flat(),vertical(cy-84,cy+84,'#fff3c8','#ffce81','#ee9440'),'#3a2010',4)},.9+.1*z));
    const a=E(.25,.7,s),b=E(.5,.95,s),g=E(1.5,1.95,s);op(a,()=>texto(L0[0],540,1070+20*(1-a),86,'FarolLivro','#fff8e6','center',940));op(b,()=>texto(L0[1],540,1174+20*(1-b),86,'FarolItalico',cor,'center',940));
    op(g,()=>{for(const l of [-1,1]){ln([540+l*36,1262,540+l*156,1262],cor,2);bola(540+l*36,1262,3.5,cor)}estrela(540,1262,15,cor);texto(L0[2],540,1366,54,'FarolSans','#fffaf0','center',900)});acabamento(t,1)
  }
  // ---------- Montagem: cortes na diagonal com fio dourado ----------
  const CENAS={abertura,anatomia,celula,fila,comando,medidor,mira,caca,radar,respira,fim};
  function desenhar(info,u,j,item,plano){
    metricas={textos:[],pontos:{},transicao:false};movimento=1;brilho=j.luz??1;agitacao=1;letra='livro';cor=j.destaque||'#ffce81';
    c.save();c.scale(fator,fator);c.lineJoin='round';c.lineCap='round';
    const s=u*(item.total-1)/60,t=item.inicio/60+s,ant=item.i>0?plano.cenas[item.i-1]:null,D0=.5,q=normal(s/D0);
    const faz=(it,ss)=>CENAS[it.info.tipo](ss,it.seg,t,it.info.linhas);
    if(ant&&q<1){
      metricas.transicao=true;const e=q*q*(3-2*q);faz(ant,ant.seg+s);metricas.textos=[];
      const old=c;if(!memo.has('nova'))memo.set('nova',criarTela(tela.width,tela.height));const nova=memo.get('nova');c=nova.getContext('2d');c.setTransform(fator,0,0,fator,0,0);c.globalAlpha=1;c.lineJoin='round';c.lineCap='round';faz(item,s);c=old;
      const x=W+260-(W+520)*e,K=230;c.save();c.beginPath();c.moveTo(x+K,0);c.lineTo(W+10,0);c.lineTo(W+10,H);c.lineTo(x-K,H);c.closePath();c.clip();c.drawImage(nova,0,0,W,H);c.restore();
      ln([x+K,0,x-K,H],'#04142a',18);ln([x+K-5,0,x-K-5,H],cor,4);ln([x+K+6,0,x-K+6,H],'#fff3d0',2.4)
    }else faz(item,s);
    if(item.i===plano.cenas.length-1)op(E(.45,0,item.seg-s),()=>box(0,0,W,H,'#030c18'));
    c.restore();return metricas
  }
  return {desenhar}
}
if(typeof module!=='undefined')module.exports={criarFilme}
