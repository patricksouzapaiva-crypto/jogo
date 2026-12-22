  // ---------- Tamarutaca: peças com volume (py/pecas.py) montadas num esqueleto ----------
  function escura(nome,cl='#0a2c50',f=.42){return textura('esc'+nome+cl+f,imagens[nome].width,imagens[nome].height,()=>{c.drawImage(imagens[nome],0,0);c.globalCompositeOperation='source-atop';op(f,()=>box(0,0,2000,2000,cl))})}
  // põe a peça com o pivô em (x,y); quando ela aponta para a esquerda, espelha para a luz continuar vindo de cima
  function por(nome,x,y,ang,e,longe=0,ex=1){const m=imagens.meta[nome];c.save();c.translate(x,y);c.rotate(ang);c.scale(e*ex,cos(ang)<-.05?-e:e);c.imageSmoothingQuality='high';if(sombraPeca){c.shadowColor='#02101ca0';c.shadowBlur=16*e*fator;c.shadowOffsetY=7*e*fator;c.shadowOffsetX=3*e*fator}c.drawImage(longe?escura(nome,'#0a2c50',longe):imagens[nome],-m.px,-m.py);c.restore()}
  let sombraPeca=true;
  function linhaCurva(P,k=26){const o=[],n=P.length;for(let i=0;i<n-1;i++){const a=P[max(0,i-1)],b=P[i],d=P[i+1],e=P[min(n-1,i+2)];for(let j=0;j<k;j++){const t=j/k,f=q=>.5*(2*b[q]+(d[q]-a[q])*t+(2*a[q]-5*b[q]+4*d[q]-e[q])*t*t+(3*b[q]-a[q]-3*d[q]+e[q])*t*t*t);o.push([f(0),f(1)])}}o.push(P[n-1]);return o}
  // coluna: pontos da cabeça ao rabo; escala pode diminuir para o fundo (perspectiva)
  function coluna(P,e0,e1){
    const l=linhaCurva(P),S0=[0];for(let i=1;i<l.length;i++){const u=i/(l.length-1);S0.push(S0[i-1]+hypot(l[i][0]-l[i-1][0],l[i][1]-l[i-1][1])/L(e0,e1,u))}
    return s=>{let i=1;while(i<l.length-1&&S0[i]<s)i++;const a=l[i-1],b=l[i],k=(s-S0[i-1])/(S0[i]-S0[i-1]||1),A=l[max(0,i-9)],B=l[min(l.length-1,i+9)];return {x:L(a[0],b[0],k),y:L(a[1],b[1],k),a:atan2(B[1]-A[1],B[0]-A[0]),e:L(e0,e1,(i-1+k)/(l.length-1)),fim:S0[S0.length-1]}}
  }
  const local=(q,x,y)=>[q.x+(x*cos(q.a)-y*sin(q.a))*q.e,q.y+(x*sin(q.a)+y*cos(q.a))*q.e];
  function fio(x,y,a,comp,curv,t,w,cl,cl2){let P=[x,y],k=a;for(let i=0;i<22;i++){k+=curv/22+.018*sin(t*2.1+i*.45);x+=cos(k)*comp/22;y+=sin(k)*comp/22;P.push(x,y)}
    for(let g=0;g<6;g++){const f=P.slice(max(0,floor(g*22/6)*2-0),floor((g+1)*22/6)*2+2);ln(f,'#0b1c2c',w*(1.15-g*.15)+4)}for(let g=0;g<6;g++)ln(P.slice(floor(g*22/6)*2,floor((g+1)*22/6)*2+2),g%2?cl2:cl,w*(1.15-g*.15))}
  // braço: ombro, direção do mero e do própodo. O martelo é a base do dátilo; a ponta fica dobrada para trás.
  function braco(x,y,aM,aP,e,longe=0,corte=false,solto=.12){
    const X=x+cos(aM)*430*e,Y=y+sin(aM)*430*e,X2=X+cos(aP)*425*e,Y2=Y+sin(aP)*425*e;
    por('mero'+(corte?'_corte':''),x,y,aM,e,longe);por('martelo',X2,Y2,aP+pi-(cos(aP)<0?-1:1)*solto,e*1.12,longe);por('propodo',X-cos(aP)*14*e,Y-sin(aP)*14*e,aP,e,longe);por('carpo',X-cos(aM)*46*e,Y-sin(aM)*46*e,aM,e*.86,longe);return [X2,Y2,X,Y]
  }
  function perna(x,y,a,b,e,longe=0){por('perna_a',x,y,a,e,longe);const X=x+cos(a)*212*e,Y=y+sin(a)*212*e;por('perna_b',X,Y,b,e,longe);return [X+cos(b)*225*e,Y+sin(b)*225*e]}
  /* o = {P,e0,e1, t, aM,aP (braço de perto), bM,bP (braço de longe), passo, olho} */
  function tamarutaca(o){
    const t=o.t,Q=coluna(o.P,o.e0,o.e1),cb=Q(330),cl=(x,y)=>local(cb,x-350,y-215),A=cb.a,e=cb.e;
    // lado de longe
    {const [x,y]=cl(118,262);por('escama',x+34*e,y-26*e,A-.34+.04*sin(t*1.7),e*.86,.40)}
    {const [x,y]=cl(120,196);const h=A+.30+.05*sin(t*1.3);por('haste',x,y,h,e*.95,.35);por('olho',x+sin(h)*125*e,y-cos(h)*125*e,h-.45+.25*sin(t*.9+1),e*.92,.22)}
    if(o.bM!=null){const [x,y]=cl(420,360);braco(x,y,A+o.bM,A+o.bP,e*.92,.45)}
    for(let i=0;i<3;i++){const q=Q(735+i*74),[x,y]=local(q,6,140),g=sin(t*o.passo+i*2.1+1.5)*.22*(o.passo?1:0);perna(x,y,pi*(.70-.07*i)+q.a*.25+g,pi*(.50-.03*i)+g*.4,q.e*1.04,.48)}
    // cauda
    {const q=Q(1650),[x,y]=local(q,30,46),ab=o.leque??1;por('uropode',x,y-34*q.e,q.a-.34*ab,q.e*1.02,.30);por('telson',...local(q,-14,-6),q.a,q.e*1.06);por('uropode',x-8*q.e,y+18*q.e,q.a+.44*ab+.05*sin(t*1.5),q.e*1.12)}
    for(let i=4;i>=0;i--){const q=Q(985+i*146),[x,y]=local(q,-6,128),g=.45*sin(t*3.4-i*.75);por('pleopode',x+16*q.e,y,q.a+.18+g*.8,q.e*.82,.42);por('pleopode',x-10*q.e,y,q.a+g,q.e*.92)}
    for(let i=4;i>=0;i--){const q=Q(985+i*146);por('abd'+i,q.x,q.y,q.a,q.e*(1-.025*i))}
    for(let i=2;i>=0;i--){const q=Q(735+i*74),[x,y]=local(q,-8,146),g=sin(t*o.passo+i*2.1)*.22*(o.passo?1:0);perna(x,y,pi*(.66-.08*i)+q.a*.25+g,pi*(.47-.03*i)+g*.4,q.e*1.12)}
    for(let i=3;i>=0;i--){const q=Q(660+i*76);por('torax'+i,q.x,q.y,q.a,q.e*1.03)}
    // cabeça
    for(let i=0;i<3;i++){const [x,y]=cl(66,226);fio(x,y,A+pi+.55-i*.30,(330+i*46)*e,.75-i*.25,t+i*1.7,10*e,'#ff8a4a','#ffe0b0')}
    for(let i=0;i<3;i++){const [x,y]=cl(210+i*52,300+i*17);por('maxilipede',x,y,A+pi-.62-i*.16+.07*sin(t*2.2+i*1.9),e*(.80-i*.03),i*.10)}
    {const [x,y]=cl(112,268);por('escama',x,y,A-.10+.05*sin(t*1.5+2),e)}
    {const [x,y]=cl(168,176),h=A-.16+.05*sin(t*1.1+2);por('haste',x,y,h,e*1.08);o._olho=[x+sin(h)*138*e,y-cos(h)*138*e];}
    let punho=null;const bra=()=>{const [x,y]=cl(400,372);punho=braco(x,y,A+o.aM,A+o.aP,e*1.04)};
    if(!o.frente)bra();por('carapaca',cl(610,235)[0],cl(610,235)[1],A,e);if(o.frente)bra();
    por('olho',...o._olho,A-.30+.22*sin(t*.8)+(o.olho||0),e*1.12);return {punho,cl,Q}
  }
