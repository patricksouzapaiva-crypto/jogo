  // ---------- Cenas ----------
  const MONO='FarolMono';
  function fundoRio(t,im,zoom=1.06,dy=0){
    const b=im,s=max(W/b.width,H/b.height)*zoom;c.drawImage(b,(W-b.width*s)/2+8*sin(t*.4),(H-b.height*s)/2+dy,b.width*s,b.height*s)
  }
  function cabeca(k,n,l1,l2,claro=false){
    const f=claro?'#81532e':'#e9c98c';
    c.font=font(27,MONO);texto(k+'   /   '+n,540,152,27,MONO,f,'center',700,2.6);
    const w=(k.length+n.length+7)*18.9/2+22;for(const l of [-1,1]){ln([540+l*w,143,540+l*(w+76),143],f,2);estrela(540+l*(w+80),143,6,f)}
    texto(l1,540,284,88,'FarolLivro',claro?'#17283e':'#fff8e6','center',930);texto(l2,540,386,88,'FarolItalico',claro?'#963e2b':cor,'center',930)
  }
  function rodape(a,b,y=1640){texto(a,540,y,64,'FarolSans','#fffaf0','center',920);texto(b,540,y+74,50,'FarolLivro',cor,'center',920)}
  function folhas(t){ // moldura escura de folhas, com fio de luz
    const r=aleatorio(17),F=(x,y,a,len,w,k)=>{const dx=cos(a)*len,dy=sin(a)*len;folha(x,y,dx,dy,w+7,'#02101c');folha(x,y,dx,dy,w,k);ln([x+dx*.06,y+dy*.06,x+dx*.5,y+dy*.5,x+dx*.93,y+dy*.93],'#2f7f78',2.4)};
    for(let i=0;i<15;i++){const l=i%2?1:-1,x=540+l*(300+300*r()),a=-pi/2+l*(-.25-.75*r())*-1*(.7)+.03*sin(t+i);F(x,1960,a-l*1.15*r(),330+260*r(),34+26*r(),['#07303a','#0a3c42','#052632'][i%3])}
    for(let i=0;i<10;i++){const l=i%2?1:-1;F(540+l*(430+170*r()),-50,pi/2+l*(.15+.8*r())+.02*sin(t+i),300+190*r(),30+22*r(),['#062833','#083640'][i%2])}
  }
  function particulas(t,n=46){const r=aleatorio(91);for(let i=0;i<n;i++){const x=r()*W+16*sin(t*.5+i),y=(r()*1700+100+t*9*(1+r()))%1800,s=r();op(.12+.34*s,()=>bola(x,y,1.2+3*s,'#dffcf0'))}}
  function abertura(u,t){
    fundoRio(t,imagens.rio);box(0,0,W,H,vertical(0,H,'#03141ed8','#04202c30','#0a3a4000','#0a3a4000','#04182af0'));
    const P=[[178,872],[350,836],[570,800],[800,834],[925,960],[868,1100],[670,1160],[430,1192],[285,1280],[345,1392],[560,1430],[800,1392]],R=espinha(P,t,q=>1.60-1.02*q,8);
    // brilho da descarga atrás do corpo
    c.save();c.globalCompositeOperation='screen';halo(560,1040,800,'#5fe4ffb0','#1d8fd050','#0a4a9000');c.restore();
    const k=floor(t*12);
    // campo elétrico: a descarga sai do corpo inteiro, em ondas
    c.save();c.globalCompositeOperation='screen';for(let i=0;i<4;i++){const v=((t*.8+i/4)%1),g=1+v*.55;op(.55*sin(pi*v),()=>grupo(560,1090,()=>bola(0,0,440*g,null,'#8feaff',3.4,400*g)))}c.restore();
    for(const [q,a,d] of [[.10,-1.9,250],[.24,-1.35,235],[.37,-.55,190],[.70,2.75,230],[.80,2.3,215]]){const [x,y]=noCorpo(R,q,-.85+(q>.6?1.7:0)),g=a+.16*sin(k*2.3+q*40);descarga(x,y,x+cos(g)*d,y+sin(g)*d,k*31+round(q*770)+5,52,5)}
    poraque(R,t);
    for(let i=0;i<5;i++){const q=.13+i*.15,[a,b]=noCorpo(R,q,-.82),[d,e]=noCorpo(R,q+.08,.5);descarga(a,b,d,e,k*13+i*29+3,34,3.4,'#a9f0ff',1)}
    particulas(t);desfocado(3,()=>folhas(t));
    box(0,0,W,520,vertical(0,520,'#03101cf2','#03101cb0','#03101c00'));box(0,1430,W,490,vertical(1430,1920,'#03101c00','#03101ce0','#03101cf6'));
    acabamento(t,1.1);cabeca('SUPERPODERES REAIS','01','Como um peixe','solta 860 volts?');rodape('Poraquê','O peixe-elétrico da Amazônia',1660)
  }
  function planta(){
    box(0,0,W,H,vertical(0,H,'#071a33','#0f3a58','#0c2f4c','#061427'));halo(540,980,800,'#1d6a8a66','#1d6a8a00');
    op(.12,()=>{for(let x=0;x<1100;x+=60)ln([x,0,x,H],'#92d2df',1.4);for(let y=0;y<H;y+=60)ln([0,y,W,y],'#92d2df',1.4)});
    for(const x of [57,1023])for(const y of [119,1801]){ln([x-13,y,x+13,y],'#8fe0f0',2.4);ln([x,y-13,x,y+13],'#8fe0f0',2.4)}
    for(let i=0;i<12;i++)for(const x of [44,1012])ln([x,560+i*84,x+24,560+i*84],'#5fa8bc',2)
  }
  function etiqueta(a,b,x,y,al,cl){texto(a,x,y,40,'FarolSans',cl,al,430);if(b)texto(b,x,y+44,33,'FarolLivro','#e8f4f4',al,430)}
  function anatomia(u,t){
    planta();
    bola(540,1070,498,null,'#4b9db4',1.6);for(let j=0;j<96;j++)ln([...pc(540,1070,tau*j/96,506),...pc(540,1070,tau*j/96,j%8?516:532)],'#5fa8bc',j%8?1.6:3);arco(540,1070,518,t*.3,t*.3+.9,cor,5);
    const P=[[112,742],[290,716],[560,692],[800,722],[930,856],[880,1020],[650,1088],[390,1108],[222,1210],[238,1372],[430,1452],[690,1446],[950,1376]],R=espinha(P,t,q=>1.20-.30*q,5);
    poraque(R,t,imagens.corte);
    // pulso que corre pelas pilhas, da cabeça para a cauda
    const f=(t*.55)%1;c.save();c.globalCompositeOperation='lighter';for(let i=0;i<9;i++){const q=.21+.74*((f+i*.012)%1),[x,y]=noCorpo(R,q,.03);op(.5-.05*i,()=>halo(x,y,95,'#ffffff70','#5fe4ff44','#2aa0ff00'))}c.restore();
    const g=(q,v,l,cl)=>{const [x,y]=noCorpo(R,q,v);bola(x,y,13,'#04142a',cl,4);guia([x,y,...l],cl,1,false);bola(x,y,5,'#fff')};
    g(.155,-.1,[318,548,96,548],'#ffb0a0');etiqueta('Órgãos vitais',null,96,528,'left','#ffc4b4');
    g(.345,.05,[770,548,984,548],'#7df3ff');etiqueta('Órgão principal',null,984,528,'right','#9df6ff');
    g(.60,.62,[540,1262,900,1262],'#d9c2ff');etiqueta('Órgão de Hunter',null,900,1242,'right','#dfccff');
    g(.86,.05,[740,1566,984,1566],'#ffe08a');etiqueta('Órgão de Sachs',null,984,1612,'right','#ffe08a');
    acabamento(t,.7);cabeca('ANATOMIA REAL','01','Quase todo o corpo','é uma bateria.');rodape('80% do corpo gera choque','São três órgãos elétricos',1722)
  }
  function desenhar(info,u,j,item){
    metricas={textos:[],pontos:{},transicao:false};movimento=1;brilho=1;agitacao=1;letra='livro';cor='#ffce81';
    c.save();c.scale(fator,fator);c.lineJoin='round';c.lineCap='round';({abertura,anatomia})[info.tipo](u,item.t);c.restore();return metricas
  }
  return {desenhar}
}
if(typeof module!=='undefined')module.exports={criarFilme}
