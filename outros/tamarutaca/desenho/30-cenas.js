  const MONO='FarolMono',CIANO='#7fe4ff';
  const lighter=(fn,m='lighter')=>{c.save();c.globalCompositeOperation=m;fn();c.restore()};
  function fundo(im,t,zoom=1.06,dx=0,dy=0){if(!im){box(0,0,W,H,vertical(0,H,'#0a4a6a','#1f8fa8','#c9b98a'));return}const s=max(W/im.width,H/im.height)*zoom;c.imageSmoothingQuality='high';c.drawImage(im,(W-im.width*s)/2+7*sin(t*.4)+dx,(H-im.height*s)/2+dy,im.width*s,im.height*s)}
  function cabeca(k,n,l,s,d,claro=false,pronto=false){
    const f=claro?'#81532e':'#e9c98c',sai=1-E(d-.32,d-.04,s),a=pronto?1:E(.05,.4,s),b=pronto?1:E(.12,.6,s),b2=pronto?1:E(.34,.86,s);
    op(a*sai,()=>{c.font=font(27,MONO);const str=k+'   /   '+n;texto(str,540,152,27,MONO,f,'center',700,2.6);const w=(str.length)*18.9/2+22;for(const z of [-1,1]){ln([540+z*w,143,540+z*(w+76*a),143],f,2);estrela(540+z*(w+80*a),143,6,f)}});
    op(b*sai,()=>texto(l[0],540,284+22*(1-b),88,'FarolLivro',claro?'#17283e':'#fff8e6','center',930));op(b2*sai,()=>texto(l[1],540,386+22*(1-b2),88,'FarolItalico',claro?'#963e2b':cor,'center',930))
  }
  function rodape(a,b,s,d,t0=.8,t1=1.2,y=1640,claro=false){
    const sai=1-E(d-.32,d-.04,s),q=E(t0,t0+.4,s),z=E(t1,t1+.4,s);
    op(q*sai,()=>texto(a,540,y+18*(1-q),62,'FarolSans',claro?'#17283e':'#fffaf0','center',930));op(z*sai,()=>texto(b,540,y+74+18*(1-z),48,'FarolLivro',claro?'#963e2b':cor,'center',930))
  }
  function particulas(t,n=46){const r=aleatorio(91);for(let i=0;i<n;i++){const x=r()*W+16*sin(t*.5+i),y=(r()*1700+100+t*9*(1+r()))%1800,s=r();op(.12+.34*s,()=>bola(x,y,1.2+3*s,'#dffcf0'))}}
  const claroEscuro=()=>{box(0,0,W,520,vertical(0,520,'#03101cee','#03101ca8','#03101c00'));box(0,1430,W,490,vertical(1430,1920,'#03101c00','#03101cd8','#03101cf4'))};
  function bolha(x,y,R,a=.8){op(a,()=>{bola(x,y,R,gradR(x-R*.2,y-R*.25,R*1.25,'#e8fbff18','#bfeeff2a','#e8fdffb0'));bola(x,y,R,null,'#f0feff',max(1.2,R*.045));op(.9,()=>grupo(x-R*.38,y-R*.42,()=>bola(0,0,R*.20,'#ffffff',null,0,R*.10),1,-.7));op(.5,()=>arco(x,y,R*.80,.35,1.25,'#ffffff',max(1,R*.06)))})}
  // casco quebrando: a mesma concha recortada em lascas que se abrem a partir do ponto do soco
  function conchaQuebrada(x,y,e,a,px,py,k,seed=4){
    const m=imagens.meta.concha,im=imagens.concha,r=aleatorio(seed),n=11,ang=[...Array(n)].map((_,i)=>(i+.75*r())*tau/n);
    grupo(x,y,()=>{c.scale(e,e);const lx=px,ly=py;for(let i=0;i<n;i++){const a0=ang[i],a1=ang[(i+1)%n]+(i===n-1?tau:0),am=(a0+a1)/2,far=520;for(const [r0,r1,f] of [[0,120,1.5],[120,far,.55]]){
      const d=k*f*(90+90*r()),g=k*(r()-.5)*1.5*f,j=()=>.9+.2*r(),dente=(i,R)=>{const z=aleatorio(seed*97+i*31+round(R));return .10*(z()+z()-1)*min(1,90/max(R,40))*2},raio=(i,A)=>[...Array(9)].map((_,z)=>{const R=L(r0*.9,r1,z/8);return [R,A+dente(i,round(R))]}),q=[...raio(i,a0),...(r1<200?[...Array(5)].map((_,z)=>[r1*(1+.13*sin(z*2.6+i*3)),L(a0,a1,(z+1)/6)]):[[r1*1.04,am]]),...raio((i+1)%n,a1).reverse()].map(([R,A])=>[lx+cos(A)*R,ly+sin(A)*R]);const cx=lx+cos(am)*(r0+min(r1,260))/2,cy=ly+sin(am)*(r0+min(r1,260))/2;
      c.save();c.translate(cx+cos(am)*d,cy+sin(am)*d);c.rotate(g);c.translate(-cx,-cy);c.beginPath();q.forEach(([X,Y],z)=>z?c.lineTo(X,Y):c.moveTo(X,Y));c.closePath();c.clip();c.drawImage(im,-m.px,-m.py);c.restore();
    }}},1,a)
  }
  // clarão e raios ficam atrás do martelo; as bolhas de cavitação, na frente
  function clarao(x,y,t,k){
    lighter(()=>{halo(x,y,460*k,'#fff4c8b0','#ffb45a50','#ff7a3a18','#ff7a3a00');halo(x,y,165*k,'#ffffff','#fff2cce0','#ffe0a000')},'screen');
    const r=aleatorio(33);for(let i=0;i<18;i++){const a=tau*(i+.7*r())/18,R=(r()<.4?390:250)*k*(.75+.5*r()),z=.05;lighter(()=>pol([x+cos(a-1.57)*13,y+sin(a-1.57)*13,x+cos(a)*R,y+sin(a)*R,x+cos(a+1.57)*13,y+sin(a+1.57)*13],gradR(x,y,R,'#ffffff','#ffe9b0a0','#ffc06a00')))}
  }
  function impacto(x,y,t,k){const r=aleatorio(33);for(let i=0;i<30;i++){const a=tau*r(),d=(125+230*r()**1.3)*k,R=(6+30*r()**2.6);bolha(x+cos(a)*d,y+sin(a)*d*.9,R,.85)}lighter(()=>{arco(x,y,150*k,pi*.55,pi*1.45,'#ffffffb0',5);arco(x,y,190*k,pi*.62,pi*1.38,'#bff2ff70',3)})}
  function poeira(x,y,w,t,f=1){desfocado(16,()=>{const r=aleatorio(12);for(let i=0;i<14;i++)op(.16*f,()=>bola(x+(r()-.5)*w,y-r()*60+6*sin(t+i),70+80*r(),'#e8cf9c',null,0,34+34*r()))})}
  const sombra=(x,y,w,h,a=.55)=>desfocado(20,()=>op(a,()=>bola(x,y,w,'#04121f',null,0,h)));
  const POSE={P:[[265,850],[490,770],[675,830],[790,985],[868,1130],[950,1225],[1060,1262]],e0:.65,e1:.37};
  function abertura(s,d,t,L0){
    fundo(imagens.recife,t,1.05,0,-60);box(0,0,W,H,vertical(0,H,'#03141eb0','#04202c10','#0a3a4000','#0a3a4000','#04182a80'));
    c.drawImage(imagens.areia,-110,1150,1300,790);sombra(610,1262,190,22,.7);sombra(925,1352,170,26,.75);sombra(215,1500,230,40,.75);
    const X=212,Y=1262,k=.9;
    conchaQuebrada(X-6,Y+92,.94,-.15,20,-98,k*.75);poeira(215,1540,520,t,.9);
    clarao(X-18,Y+14,t,.95);const r=tamarutaca({...POSE,t,aM:pi*.755,aP:pi*.665,bM:pi*.96,bP:pi*.30,passo:0});
    impacto(r.punho[0]-6,r.punho[1]+10,t,.95);
    particulas(t);claroEscuro();acabamento(t,1.0);cabeca('SUPERPODERES REAIS','02',L0,s,d,false,true);rodape('Tamarutaca','O camarão que luta boxe',s,d,.5,.85,1690)
  }
  function planta(t){
    box(0,0,W,H,vertical(0,H,'#071a33','#0f3a58','#0c2f4c','#061427'));halo(540,1080,820,'#1d6a8a66','#1d6a8a00');
    op(.12,()=>{for(let x=0;x<1100;x+=60)ln([x,0,x,H],'#92d2df',1.4);for(let y=0;y<H;y+=60)ln([0,y,W,y],'#92d2df',1.4)});
    for(const x of [57,1023])for(const y of [119,1801]){ln([x-13,y,x+13,y],'#8fe0f0',2.4);ln([x,y-13,x,y+13],'#8fe0f0',2.4)}for(let i=0;i<12;i++)for(const x of [44,1012])ln([x,560+i*84,x+24,560+i*84],'#5fa8bc',2)
  }
  function braco_(s,d,t,L0){
    planta(t);const k=a=>E(a,a+.45,s)*(1-E(d-.4,d-.1,s));
    // animal inteiro, pequeno, com o braço marcado
    grupo(0,0,()=>{c.translate(258,478);c.scale(.50,.50);tamarutaca({P:[[250,330],[480,262],[720,262],[960,300],[1180,336],[1390,330]],e0:.72,e1:.60,t,aM:pi*.88,aP:pi*.18,bM:pi*.92,bP:pi*.22,passo:0})});
    const bx=420,by=706;arco(bx,by,96,0,tau,cor,4);arco(bx,by,110,t*.4,t*.4+1,cor,5);tracejado([bx-88,by+40,72,868],cor,3,[10,9]);tracejado([bx+92,by+30,1008,868],cor,3,[10,9]);
    c.beginPath();c.roundRect(52,868,976,718,36);pintar(vertical(868,1586,'#061a30','#0b3350','#071d34'),cor,4);
    lighter(()=>halo(560,1130,460,'#2f9fc050','#2f9fc000'),'screen');
    // braço grande, armado
    const X=972,Y=1132,e=1.22,aM=pi*1.0,aP=.70,ex=X+cos(aM)*430*e,ey=Y+sin(aM)*430*e,cx=ex+cos(aP)*425*e*.98,cy=ey+sin(aP)*425*e*.98;
    por('mero_corte',X,Y,aM,e);const dentro=(u,v)=>[X+cos(aM)*(u-40)*e+sin(aM)*(v-118)*e*1,Y+sin(aM)*(u-40)*e+(v-118)*e];
    sombraPeca=false;const ten=.5+.5*sin(t*2.2);{const [x,y]=dentro(74,122);por('musculo',x,y,aM,e*.53,0,1.04-.05*ten)}
    {const [x,y]=dentro(352,82);lighter(()=>op(.5+.5*ten,()=>halo(x,y,150,'#ffd66090','#ffae2030','#ffae2000')));por('sela',x,y,aM,e*.62,0,1-.10*ten)}
    {const [x,y]=dentro(318,146);bola(x,y,21,gradR(x-6,y-8,28,'#eafcff','#54c8e8','#17597c'),'#06182a',4);ln([x+20,y-4,x+66,y-22],'#06182a',13);ln([x+20,y-4,x+66,y-22],'#bfeefa',6.5)}
    sombraPeca=true;por('martelo',cx,cy,aP+pi+.10,e*1.10);por('propodo',ex-cos(aP)*14*e,ey-sin(aP)*14*e,aP,e);por('carpo',ex-cos(aM)*46*e,ey-sin(aM)*46*e,aM,e*.9);
    // rótulos
    const tag=(l,n1,x,y,al,q,cl)=>{if(q<=0)return;op(min(1,q*3),()=>{bola(l[0],l[1],12,'#04142a',cl,4)});guia(l,cl,q,false);op(min(1,q*3),()=>bola(l[0],l[1],5,'#fff'));op(E(.5,1,q),()=>texto(n1,x,y,39,'FarolSans',cl,al,430))};
    const m=dentro(230,124),g=dentro(352,70),v=dentro(318,146);
    tag([m[0],m[1],m[0]+46,962,984,962],'Músculo aperta',984,946,'right',k(.8),'#ffb0a0');tag([g[0],g[1]-6,g[0]-56,962,96,962],'Mola em forma de sela',96,946,'left',k(1.5),'#ffe08a');tag([v[0],v[1],v[0]-150,v[1]+122,96,v[1]+122],'Trava',96,v[1]+106,'left',k(2.2),'#9df6ff');
    const kk=k(2.8),lx=236,ly=1452,R=104;op(kk,()=>{tracejado([cx-118,cy+18,lx+R*.75,ly-R*.72],'#ff9a7a',3,[9,9]);grupo(lx,ly,()=>{c.save();c.beginPath();c.arc(0,0,R,0,tau);c.clip();c.scale(.62,.62);c.drawImage(imagens.martelo_corte,-200,-200);c.restore();bola(0,0,R,null,'#ff9a7a',4);arco(0,0,R+13,t*.4,t*.4+1,'#ffd9b0',4)},.85+.15*kk);
      texto('Martelo',lx+R+30,ly+44,39,'FarolSans','#ffb59a','left',300);texto('em camadas',lx+R+30,ly+86,34,'FarolLivro','#ffd9c8','left',300)});
    acabamento(t,.7);cabeca('ANATOMIA REAL','01',L0,s,d);rodape('Arma, trava e dispara','Até 80 km/h dentro d’água',s,d,3.2,3.7,1684)
  }
  const CENAS={abertura,braco:braco_};
  function desenhar(info,u,j,item,plano){
    metricas={textos:[],pontos:{},transicao:false};movimento=1;brilho=j.luz??1;agitacao=1;letra='livro';cor=j.destaque||'#ffce81';
    c.save();c.scale(fator,fator);c.lineJoin='round';c.lineCap='round';const s=u*(item.total-1)/60,t=item.inicio/60+s;CENAS[item.info.tipo](s,item.seg,t,item.info.linhas);c.restore();return metricas
  }
  return {desenhar}
}
if(typeof module!=='undefined')module.exports={criarFilme}
