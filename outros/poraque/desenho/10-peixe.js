  // ---------- Poraquê: a pele reta (imagem) dobra pela espinha, faixa por faixa ----------
  const PX0=60,PL=3480,PCY=250,PH=560;
  function curvaPontos(P){ // Catmull-Rom com passo de comprimento igual
    const g=i=>P[max(0,min(P.length-1,i))],l=[];
    for(let i=0;i<P.length-1;i++)for(let k=0;k<40;k++){const u=k/40,[a,b,d,e]=[g(i-1),g(i),g(i+1),g(i+2)],f=j=>.5*(2*b[j]+(d[j]-a[j])*u+(2*a[j]-5*b[j]+4*d[j]-e[j])*u*u+(3*b[j]-a[j]-3*d[j]+e[j])*u*u*u);l.push([f(0),f(1)])}
    l.push(P[P.length-1]);const S1=[0];for(let i=1;i<l.length;i++)S1.push(S1[i-1]+hypot(l[i][0]-l[i-1][0],l[i][1]-l[i-1][1]));
    const tot=S1[S1.length-1],f=q=>{const a=normal(q)*tot;let i=1;while(i<S1.length-1&&S1[i]<a)i++;const u=(a-S1[i-1])/(S1[i]-S1[i-1]||1);return [L(l[i-1][0],l[i][0],u),L(l[i-1][1],l[i][1],u)]};f.tot=tot;return f
  }
  // Espinha com nado: onda que cresce para a cauda. Devolve estações {x,y,nx,ny,e}.
  function espinha(P,t,larg,amp=0,N=190){
    const f=curvaPontos(P),k=f.tot/PL,R=[];
    for(let i=0;i<=N;i++){const q=i/N,[x,y]=f(q),[a,b]=f(q-.006),[d,e]=f(q+.006),m=hypot(d-a,e-b)||1,nx=(e-b)/m,ny=-(d-a)/m,o=amp*(.12+q)*sin(q*9-t*2.6);R.push({q,x:x+nx*o,y:y+ny*o,nx,ny,e:k*larg(q)})}
    for(let i=0;i<=N;i++){const a=R[max(0,i-2)],b=R[min(N,i+2)],m=hypot(b.x-a.x,b.y-a.y)||1;R[i].nx=(b.y-a.y)/m;R[i].ny=-(b.x-a.x)/m}
    for(let i=0;i<=N;i++){const a=R[max(0,i-5)],b=R[min(N,i+5)],d=hypot(b.x-a.x,b.y-a.y),g=(a.nx*b.ny-a.ny*b.nx);R[i].curva=max(0,g/(d||1))}
    for(let i=0;i<=N;i++){let a=0,n=0;for(let k=-9;k<=9;k++){const w=1-abs(k)/10,z=R[max(0,min(N,i+k))].curva;a+=w*z;n+=w}R[i].raio=a/n>.0006?n/a:0}
    return R
  }
  const noCorpo=(R,q,v)=>{const i=min(R.length-2,floor(q*(R.length-1))),u=q*(R.length-1)-i,a=R[i],b=R[i+1],h=v*132*L(a.e,b.e,u);return [L(a.x,b.x,u)-L(a.nx,b.nx,u)*h,L(a.y,b.y,u)-L(a.ny,b.ny,u)*h]};
  function tri(im,s,d){
    const [x0,y0,x1,y1,x2,y2]=s,[X0,Y0,X1,Y1,X2,Y2]=d,z=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(!z)return;
    const a=((X1-X0)*(y2-y0)-(X2-X0)*(y1-y0))/z,cc=((X2-X0)*(x1-x0)-(X1-X0)*(x2-x0))/z,b=((Y1-Y0)*(y2-y0)-(Y2-Y0)*(y1-y0))/z,dd=((Y2-Y0)*(x1-x0)-(Y1-Y0)*(x2-x0))/z;
    const mx=(X0+X1+X2)/3,my=(Y0+Y1+Y2)/3,ex=(X,Y)=>{const h=hypot(X-mx,Y-my)||1,g=1+1.5/h;return [mx+(X-mx)*g,my+(Y-my)*g]};
    c.save();c.beginPath();c.moveTo(...ex(X0,Y0));c.lineTo(...ex(X1,Y1));c.lineTo(...ex(X2,Y2));c.closePath();c.clip();
    c.transform(a,b,cc,dd,X0-a*x0-cc*y0,Y0-b*x0-dd*y0);const u=max(0,min(x0,x1,x2)-3),w=min(im.width-u,max(x0,x1,x2)-u+3),v=max(0,min(y0,y1,y2)-3),h=min(PH-v,max(y0,y1,y2)-v+3);c.drawImage(im,u,v,w,h,u,v,w,h);c.restore()
  }
  function vestir(im0,R,onda=null){ // malha: faixas ao longo e 6 fileiras de alto a baixo
    const n=R.length-1,V=[0,.14,.32,.5,.68,.84,1].map(v=>v*PH);
    const pt=(r,x,y)=>{let h=(y-PCY)*r.e;if(h>0){h*=onda?onda(r.q):1;if(r.raio>0){const m=r.raio*(onda?.60:.86);if(h>m)h=m+r.raio*.08*(1-exp(-(h/m-1)*3))}}const g=(x-PX0-r.q*PL)*r.e;return [r.x-r.nx*h-r.ny*g,r.y-r.ny*h+r.nx*g]};
    for(let i=n-1;i>=0;i--){const a=R[i],b=R[i+1],im=typeof im0==='function'?im0(a.q):im0,x0=i?PX0+a.q*PL:0,x1=i===n-1?im.width:PX0+b.q*PL;
      for(let j=0;j<6;j++){const y0=V[j],y1=V[j+1],A=pt(a,x0,y0),B=pt(b,x1,y0),C2=pt(a,x0,y1),D2=pt(b,x1,y1);
        tri(im,[x0,y0,x1,y0,x0,y1],[...A,...B,...C2]);tri(im,[x1,y0,x1,y1,x0,y1],[...B,...D2,...C2])}}
  }
  function poraque(R,t,im=imagens.pele){vestir(imagens.nada,R,q=>1+.05*sin(q*70-t*9));vestir(im,R)}
  // Descarga: linha quebrada por divisões sucessivas, afinando na ponta. Troca de forma 12 vezes por segundo.
  function descarga(x,y,x2,y2,seed,am,w=5,cor1='#7fe4ff',ramo=2){
    const r=aleatorio(seed);let P=[[x,y],[x2,y2]],a=am;
    for(let k=0;k<5;k++){const Q=[P[0]];for(let i=1;i<P.length;i++){const [p0,p1]=[P[i-1],P[i]],m=hypot(p1[0]-p0[0],p1[1]-p0[1])||1,o=(r()*2-1)*a;Q.push([(p0[0]+p1[0])/2-(p1[1]-p0[1])/m*o,(p0[1]+p1[1])/2+(p1[0]-p0[0])/m*o],p1)}P=Q;a*=.52}
    const n=P.length-1,l=P.flat(),fio=(q,cl)=>{for(let g=0;g<4;g++)ln(l.slice(floor(g*n/4)*2,floor((g+1)*n/4)*2+2),cl,w*q*(1-g*.2))};
    c.save();c.globalCompositeOperation='lighter';op(.10,()=>fio(8,cor1));op(.20,()=>fio(4,cor1));op(.6,()=>fio(1.7,cor1));c.restore();fio(.7,'#ffffff');
    if(ramo>0)for(let k=0;k<ramo;k++){const i=floor(n*(.22+.5*r())),g=atan2(y2-y,x2-x)+(r()<.5?-1:1)*(.45+.6*r()),d=hypot(x2-x,y2-y)*(.22+.2*r());descarga(P[i][0],P[i][1],P[i][0]+cos(g)*d,P[i][1]+sin(g)*d,seed*7+k+1,am*.45,w*.55,cor1,ramo-1)}
  }
