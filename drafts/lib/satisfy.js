/* SATISFYING-Vorlage (Teil 1 der "What are you doing?!"-Videos): schöne, sinnfreie Physik-Simulation (deterministisch),
   dann friert das Bild ein → Pause-Symbol, Kamera-Punch, Shake, Glitch, Entsättigung → "BRO, WHAT ARE YOU DOING?" Wort für Wort.
   Erwartet window.SAT = {sim:"lines"|"grow"|"pend"|"galton", hook:"WHO WILL WIN?", tp:Pausenzeitpunkt, dur, seed}
   und window.PW = [[wort,start,ende]] (Zeiten relativ zu tp). Einzige Stelle mit Farbe: die Simulation selbst (Neon auf Schwarz). */
(function(){
const A=window.SAT,PW=window.PW||[],TP=A.tp,DUR=A.dur,FPS=60,DT=1/240;
document.head.insertAdjacentHTML("beforeend",`<style>
@font-face{font-family:"Inter";src:url("../materials/fonts/Inter-latin-var.woff2") format("woff2");font-weight:100 900;font-display:block}
html,body{margin:0;background:#000;overflow:hidden}canvas{display:block}</style>`);
const cv=document.createElement("canvas");cv.width=1080;cv.height=1920;document.body.appendChild(cv);const ctx=cv.getContext("2d");
const S=document.createElement("canvas");S.width=1080;S.height=1920;const sx=S.getContext("2d");
let seed=A.seed||7;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),P=(t,a,b)=>clamp((t-a)/(b-a)),eOut=u=>1-Math.pow(1-u,3),eBack=u=>{const c=1.9;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2);};
const NEON=["#FF4FD8","#FFD43B","#4DE3FF","#7C6CFF","#3DFFA8","#FF6B4A"];
const STARS=Array.from({length:120},()=>[rnd()*1080,rnd()*1920,rnd()*1.6+.3,rnd()]);
const C=[540,1020],R=440;
const hsh=n=>{const s=Math.sin(n*127.1)*43758.5453;return s-Math.floor(s);};
/* ---------- Simulationen: precompute → Zustände je 1/60 s ---------- */
const FR=[];const NF=Math.ceil(TP*FPS)+1;
function simLines(){const r=simLinesCore(A.seed,{v:A.v||380,T:TP});r.FR.forEach(x=>FR.push(x));window.EV=r.EV;}
function simGrow(){const EVG=window.EV=[];
  const b={x:C[0]+60,y:C[1]-200,vx:380,vy:0,r:22};const trail=[];let t=0,hue=0;
  for(let f=0;f<NF;f++){
    while(t<f/FPS){t+=DT;b.vy+=1500*DT;b.x+=b.vx*DT;b.y+=b.vy*DT;const dx=b.x-C[0],dy=b.y-C[1],d=Math.hypot(dx,dy);
      if(d+b.r>R){const nx=dx/d,ny=dy/d,dot=b.vx*nx+b.vy*ny;if(dot>0){b.vx-=2*dot*nx;b.vy-=2*dot*ny;const sp=Math.hypot(b.vx,b.vy),tgt=Math.max(sp,1100);b.vx*=tgt/sp;b.vy*=tgt/sp;b.r=Math.min(R*.985,b.r*(A.gr||1.075)+1.5);EVG.push(["bounce",t,EVG.length]);}
        b.x=C[0]+nx*(R-b.r);b.y=C[1]+ny*(R-b.r);}}
    hue=(hue+2.2)%360;trail.push([b.x,b.y,b.r,hue]);if(trail.length>260)trail.shift();
    FR.push({x:b.x,y:b.y,r:b.r,h:hue,trail:trail.slice()});}
}
function simPend(){
  const N=18,G=16;window.EV=[];for(let f=0;f<NF;f++){const t=f/FPS;FR.push(Array.from({length:N},(_,i)=>{const fr=(24+i)/G;return .62*Math.cos(2*Math.PI*fr*t);}));}
  for(let i=0;i<N;i++){const fr=(24+i)/G;for(let k=0;;k++){const tt=(k+.5)/(2*fr);if(tt>TP)break;window.EV.push(["chime",tt,i]);}}
}
function simGalton(){window.EV=[];
  const rows=13,sp=58,vs=50,top=520,n=300,rate=33,hop=.085;
  const balls=Array.from({length:n},(_,k)=>{let pos=0;const path=[0];for(let i=0;i<rows;i++){pos+=rnd()<.5?0:1;path.push(pos);}return{t0:k/rate+rnd()*.01,path,bin:pos};});
  const order=[...balls].sort((a,b)=>a.t0-b.t0);const tEnd=b=>b.t0+(rows+1)*hop+.45;order.forEach(b=>{if(tEnd(b)<TP)window.EV.push(["land",tEnd(b),b.bin]);});
  for(let f=0;f<NF;f++){const t=f/FPS;const binH=new Array(rows+1).fill(0);const out=[];
    order.forEach(b=>{if(t<b.t0)return;const k=(t-b.t0)/hop;
      if(k<rows){const i=Math.floor(k),u=k-i;const x0=540+(b.path[i]-i/2)*sp,x1=540+(b.path[i+1]-(i+1)/2)*sp;out.push([x0+(x1-x0)*u,top+i*vs+vs*u-Math.sin(u*Math.PI)*22,b.bin]);}
      else if(t<tEnd(b)){const u=(t-b.t0-rows*hop)/.45;const x=540+(b.bin-rows/2)*sp;const yb=1680-binH[b.bin]*9.5;out.push([x,top+rows*vs+(yb-top-rows*vs)*u*u,b.bin]);}
      else{const x=540+(b.bin-rows/2)*sp;out.push([x,1680-binH[b.bin]*9.5,b.bin]);binH[b.bin]++;}});
    FR.push({balls:out,rows,sp,vs,top});}
}
function simRings(){const r=simRingsCore(A.seed,{v:A.v||500,gap:A.gap||1.4,T:TP});r.FR.forEach(x=>FR.push(x));window.EV=r.EV;window.RGAP=r.gap;}
function simMelody(){const r=simMelodyCore(A.song||"elise",{T:TP,v:A.v||560});r.FR.forEach(x=>FR.push(x));window.EV=r.EV;window.MBL=r.blocks;}
({melody:simMelody,rings:simRings,lines:simLines,grow:simGrow,pend:simPend,galton:simGalton})[A.sim]();
/* ---------- Zeichnen der Simulation ---------- */
function glowStroke(c,w,b){sx.strokeStyle=c;sx.lineWidth=w;sx.shadowColor=c;sx.shadowBlur=b;}
function drawSim(st,t){
  sx.setTransform(1,0,0,1,0,0);sx.fillStyle="#05060B";sx.fillRect(0,0,1080,1920);sx.shadowBlur=0;
  STARS.forEach(([x,y,s,p])=>{sx.globalAlpha=.25+.35*Math.sin(t*1.3+p*9)**2;sx.fillStyle="#fff";sx.fillRect(x,y,s,s);});sx.globalAlpha=1;
  if(A.sim==="lines"||A.sim==="grow"){glowStroke("#fff",7,26);sx.beginPath();sx.arc(C[0],C[1],R+4,0,Math.PI*2);sx.stroke();}
  if(A.sim==="lines"){st.forEach(b=>{if(!b.an.length)return;glowStroke(b.c,1.8,8);sx.globalAlpha=.9;sx.beginPath();b.an.forEach(([ax,ay])=>{sx.moveTo(ax,ay);sx.lineTo(b.x,b.y);});sx.stroke();sx.globalAlpha=1;});
    st.forEach(b=>{if(b.alive){sx.shadowColor=b.c;sx.shadowBlur=30;sx.fillStyle=b.c;sx.beginPath();sx.arc(b.x,b.y,24,0,Math.PI*2);sx.fill();sx.shadowBlur=0;sx.strokeStyle="#fff";sx.lineWidth=5;sx.stroke();return;}
      /* ausgeschieden: Ball platzt (Ring + Funken) */
      const k=(t-b.tOut)/.6;if(k>1)return;sx.globalAlpha=1-k;sx.strokeStyle=b.c;sx.shadowColor=b.c;sx.shadowBlur=25;sx.lineWidth=6*(1-k)+1;sx.beginPath();sx.arc(b.x,b.y,24+90*Math.sqrt(k),0,Math.PI*2);sx.stroke();
      for(let q=0;q<10;q++){const a=q/10*Math.PI*2,dd=30+130*Math.sqrt(k);sx.fillStyle=b.c;sx.beginPath();sx.arc(b.x+Math.cos(a)*dd,b.y+Math.sin(a)*dd,5*(1-k)+1,0,Math.PI*2);sx.fill();}sx.globalAlpha=1;sx.shadowBlur=0;});
    /* Punktestand unten: Zahl der Linien, Ausgeschiedene durchgestrichen */
    st.forEach((b,i)=>{const x=165+i*150,y=1600;sx.globalAlpha=b.alive?1:.3;sx.fillStyle=b.c;sx.shadowColor=b.c;sx.shadowBlur=b.alive?18:0;sx.beginPath();sx.arc(x-34,y-14,14,0,Math.PI*2);sx.fill();sx.shadowBlur=0;
      sx.fillStyle="#fff";sx.font="800 46px Inter";sx.textAlign="left";sx.fillText(b.alive?String(b.an.length):"✕",x-12,y+2);sx.globalAlpha=1;});}
  if(A.sim==="melody"){const hue=m=>((m-55)*23+180)%360;
    /* Spur als Kette aus Kreisen */
    const f0=Math.round(t*FPS);for(let q=Math.max(0,f0-34);q<=f0;q+=2){const p=FR[Math.min(q,FR.length-1)],u=1-(f0-q)/34;sx.globalAlpha=.15+.6*u;sx.strokeStyle="#fff";sx.lineWidth=3;sx.fillStyle="#05060B";sx.beginPath();sx.arc(p.x,p.y,22,0,Math.PI*2);sx.fill();sx.stroke();}
    sx.globalAlpha=1;
    window.MBL.forEach(b=>{if(t<b.t)return;const k=t-b.t,fl=Math.exp(-k*5),c=`hsl(${hue(b.m)},100%,${(58+30*fl).toFixed(0)}%)`;const s=1+.5*fl;
      sx.shadowColor=c;sx.shadowBlur=20+40*fl;sx.fillStyle=c;sx.beginPath();sx.roundRect(b.x-b.w*s/2,b.y-b.h*s/2,b.w*s,b.h*s,8);sx.fill();
      if(k<.5){sx.globalAlpha=1-k/.5;sx.strokeStyle=c;sx.lineWidth=4;sx.beginPath();sx.arc(b.x,b.y,20+160*k,0,Math.PI*2);sx.stroke();sx.globalAlpha=1;}});
    sx.shadowBlur=0;const st2=st;const last=window.MBL.filter(b=>b.t<=t).pop();const c=last?`hsl(${hue(last.m)},100%,70%)`:"#fff";
    sx.shadowColor=c;sx.shadowBlur=40;sx.fillStyle="#fff";sx.beginPath();sx.arc(st2.x,st2.y,22,0,Math.PI*2);sx.fill();sx.shadowBlur=0;}
  if(A.sim==="rings"){const gap=window.RGAP,n=st.rings.length;
    st.rings.forEach((rg,i)=>{const c=`hsl(${(i*42+190)%360},100%,62%)`;
      if(rg.alive){glowStroke(c,9,24);sx.beginPath();sx.arc(C[0],C[1],rg.rad,rg.a+gap/2,rg.a+Math.PI*2-gap/2);sx.stroke();sx.shadowBlur=0;return;}
      /* zerbrochen: Bogenstücke fliegen nach außen und verblassen */
      const k=(t-rg.tBreak)/1.1;if(k>1)return;sx.globalAlpha=1-k;const seg=14;
      for(let q=0;q<seg;q++){const a0=rg.a+gap/2+(Math.PI*2-gap)*q/seg,a1=a0+(Math.PI*2-gap)/seg*.75,am=(a0+a1)/2,dd=rg.rad+260*eOut(k)*(.6+.4*hsh(q+i*31));
        glowStroke(c,9*(1-k)+1,20);sx.beginPath();sx.arc(C[0]+Math.cos(am)*(dd-rg.rad),C[1]+Math.sin(am)*(dd-rg.rad),rg.rad,a0,a1);sx.stroke();}
      sx.globalAlpha=1;sx.shadowBlur=0;});
    const c=`hsl(${(st.lvl*42+190)%360},100%,70%)`;sx.shadowColor=c;sx.shadowBlur=40;sx.fillStyle="#fff";sx.beginPath();sx.arc(st.x,st.y,20,0,Math.PI*2);sx.fill();sx.shadowBlur=0;
    sx.fillStyle="#fff";sx.font="800 54px Inter";sx.textAlign="center";sx.fillText(`${st.lvl} / ${n}`,540,1600);}
  if(A.sim==="grow"){st.trail.forEach(([x,y,r,h],i)=>{sx.strokeStyle=`hsla(${h},100%,62%,${(.25+.75*i/st.trail.length).toFixed(3)})`;sx.lineWidth=2.2;sx.beginPath();sx.arc(x,y,r,0,Math.PI*2);sx.stroke();});
    sx.shadowColor=`hsl(${st.h},100%,60%)`;sx.shadowBlur=40;sx.fillStyle=`hsl(${st.h},100%,60%)`;sx.beginPath();sx.arc(st.x,st.y,st.r,0,Math.PI*2);sx.fill();sx.shadowBlur=0;sx.strokeStyle="#fff";sx.lineWidth=5;sx.stroke();
    sx.fillStyle="#fff";sx.font="800 54px Inter";sx.textAlign="center";sx.fillText(Math.round(st.r/R*100)+"%",540,1600);}
  if(A.sim==="pend"){const N=st.length,y0=520,dy=62;sx.shadowBlur=0;
    st.forEach((a,i)=>{const y=y0+i*dy;sx.strokeStyle="rgba(255,255,255,.12)";sx.lineWidth=2;sx.beginPath();sx.moveTo(110,y);sx.lineTo(970,y);sx.stroke();});
    /* Verbindungslinie zeigt das Muster (Welle/Schlange) */
    glowStroke("rgba(255,255,255,.55)",3,14);sx.beginPath();st.forEach((a,i)=>{const x=540+Math.sin(a)*690,y=y0+i*dy;i?sx.lineTo(x,y):sx.moveTo(x,y);});sx.stroke();
    st.forEach((a,i)=>{const x=540+Math.sin(a)*690,y=y0+i*dy;const c=`hsl(${(i*19+180)%360},100%,62%)`;
      sx.shadowColor=c;sx.shadowBlur=30;sx.fillStyle=c;sx.beginPath();sx.arc(x,y,24,0,Math.PI*2);sx.fill();sx.shadowBlur=0;sx.strokeStyle="#fff";sx.lineWidth=4;sx.stroke();});}
  if(A.sim==="galton"){const {rows,sp,vs,top}=st;sx.fillStyle="#fff";sx.shadowColor="#fff";sx.shadowBlur=10;
    for(let i=0;i<rows;i++)for(let j=0;j<=i;j++){sx.beginPath();sx.arc(540+(j-i/2)*sp,top+i*vs+vs*.55,5,0,Math.PI*2);sx.fill();}
    sx.shadowBlur=0;sx.strokeStyle="rgba(255,255,255,.35)";sx.lineWidth=3;for(let k=0;k<=rows+1;k++){const x=540+(k-.5-rows/2)*sp;sx.beginPath();sx.moveTo(x,top+rows*vs+40);sx.lineTo(x,1680);sx.stroke();}
    sx.beginPath();sx.moveTo(540+(-.5-rows/2)*sp,1680);sx.lineTo(540+(rows+.5-rows/2)*sp,1680);sx.stroke();
    st.balls.forEach(([x,y,bin])=>{const c=`hsl(${(bin/rows*280+190)%360},100%,62%)`;sx.fillStyle=c;sx.beginPath();sx.arc(x,y,6,0,Math.PI*2);sx.fill();});}
}
/* ---------- Bild zusammensetzen: Kamera, Pause-Effekte, Text ---------- */
function seekBlack(t,k){
  /* Variante "black": harter Schnitt auf Schwarz, kurze Stille, dann ruhiger Satz in der Mitte */
  ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle="#000";ctx.fillRect(0,0,1080,1920);
  if(k<.07){ctx.globalAlpha=1-k/.07;ctx.filter="grayscale(1) brightness(.6)";ctx.drawImage(S,(hsh(9)-.5)*60,0);ctx.filter="none";ctx.globalAlpha=1;}
  const ws=PW.map(w=>[w[0].replace(/\.\.\.$/,"…"),w[1]]);ctx.font="800 84px Inter";ctx.textAlign="left";
  const lines=[[]];let lw=0;ws.forEach(w=>{const m=ctx.measureText(w[0]+" ").width;if(lw+m>900){lines.push([]);lw=0;}lines[lines.length-1].push([w,m]);lw+=m;});
  const y0=960-(lines.length-1)*52;
  lines.forEach((ln,li)=>{const tw=ln.reduce((a,b)=>a+b[1],0);let x=540-tw/2;ln.forEach(([w,m])=>{const u=clamp((k-w[1]+.03)/.22);if(u>0){ctx.save();ctx.globalAlpha=u;ctx.translate(x,y0+li*104+(1-eOut(u))*14);
    ctx.fillStyle="#fff";ctx.shadowColor="rgba(255,255,255,.35)";ctx.shadowBlur=20;ctx.fillText(w[0],0,0);ctx.restore();}x+=m;});});
}
function seek(t){
  const paused=t>=TP,k=Math.max(0,t-TP),f=Math.min(FR.length-1,Math.round(Math.min(t,TP)*FPS));
  if(paused&&A.cut==="black"){drawSim(FR[f],TP);seekBlack(t,k);return;}
  drawSim(FR[f],Math.min(t,TP));
  ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle="#000";ctx.fillRect(0,0,1080,1920);
  /* Kamera: vor der Pause langsame Fahrt, danach Punch + Shake + Push-in */
  let z=1.0+.06*eOut(P(t,0,TP)),rot=Math.sin(t*.6)*.012,ox=Math.sin(t*.5)*10,oy=Math.cos(t*.4)*8;
  if(paused){const sh=34*Math.exp(-k*5);z+=.22*eOut(P(k,0,.3))+.05*k;rot+=.05*Math.exp(-k*4)*Math.sin(k*38)+.02*eOut(P(k,0,1.4));ox+=(hsh(Math.floor(t*60))-.5)*2*sh;oy+=(hsh(Math.floor(t*60)+9)-.5)*2*sh;}
  ctx.save();ctx.translate(540+ox,960+oy);ctx.rotate(rot);ctx.scale(z,z);ctx.translate(-540,-960);
  if(paused){const g=clamp(k*3.5);ctx.filter=`grayscale(${g}) brightness(${1-.45*g}) blur(${(Math.min(1,k*2)*5).toFixed(1)}px)`;}
  ctx.drawImage(S,0,0);ctx.filter="none";
  /* Glitch: verschobene Streifen in den ersten 0,3 s nach der Pause */
  if(paused&&k<.3){for(let i=0;i<7;i++){const y=hsh(i+Math.floor(k*40))*1920,h=30+hsh(i*3+Math.floor(k*40))*110,dx=(hsh(i*7+Math.floor(k*40))-.5)*120;ctx.drawImage(S,0,y,1080,h,dx,y,1080,h);}}
  ctx.restore();
  /* Hook-Titel oben (wackelt bei der Pause mit) */
  ctx.save();const hk=paused?1-P(k,0,.25):1;ctx.globalAlpha=hk;ctx.translate(paused?(hsh(Math.floor(t*60)+3)-.5)*40*hk:0,0);
  let fs=112;ctx.font=`italic 900 ${fs}px Inter`;const mw=ctx.measureText(A.hook).width;if(mw>960){fs=Math.floor(fs*960/mw);ctx.font=`italic 900 ${fs}px Inter`;}ctx.textAlign="center";ctx.fillStyle="#fff";ctx.shadowColor="rgba(255,255,255,.7)";ctx.shadowBlur=30;ctx.fillText(A.hook,540,300);ctx.restore();
  /* Fortschrittsbalken wie in einer App – bleibt bei der Pause stehen */
  ctx.fillStyle="rgba(255,255,255,.18)";ctx.fillRect(60,1850,960,6);ctx.fillStyle="#fff";ctx.fillRect(60,1850,960*Math.min(t,TP)/(TP*3.2),6);
  if(paused){
    /* Vignette + Blitz */
    const vg=ctx.createRadialGradient(540,960,300,540,960,1200);vg.addColorStop(0,"rgba(0,0,0,0)");vg.addColorStop(1,`rgba(0,0,0,${(.75*clamp(k*3)).toFixed(3)})`);ctx.fillStyle=vg;ctx.fillRect(0,0,1080,1920);
    if(k<.15){ctx.fillStyle=`rgba(255,255,255,${(.7*(1-k/.15)).toFixed(3)})`;ctx.fillRect(0,0,1080,1920);}
    /* Pause-Symbol */
    const s=k<.3?.35+.65*eBack(P(k,0,.3)):1+.03*Math.sin(k*5);ctx.save();ctx.translate(540,900);ctx.scale(s,s);
    ctx.fillStyle="rgba(0,0,0,.5)";ctx.beginPath();ctx.arc(0,0,150,0,Math.PI*2);ctx.fill();ctx.strokeStyle="rgba(255,255,255,.25)";ctx.lineWidth=3;ctx.stroke();
    ctx.fillStyle="#fff";ctx.shadowColor="rgba(255,255,255,.8)";ctx.shadowBlur=30;[-1,1].forEach(d=>{ctx.beginPath();ctx.roundRect(d*34-18,-66,36,132,12);ctx.fill();});ctx.restore();
    /* Stimme als Text, Wort für Wort */
    const ws=PW.map(w=>[w[0].toUpperCase().replace(/\.\.\.$/,""),w[1]]);ctx.font="900 104px Inter";ctx.textAlign="left";
    const lines=[[]];let lw=0;ws.forEach(w=>{const m=ctx.measureText(w[0]+" ").width;if(lw+m>930){lines.push([]);lw=0;}lines[lines.length-1].push([w,m]);lw+=m;});
    lines.forEach((ln,li)=>{const tw=ln.reduce((a,b)=>a+b[1],0);let x=540-tw/2;ln.forEach(([w,m])=>{const u=clamp((k-w[1]+.04)/.16);if(u>0){ctx.save();ctx.globalAlpha=u;ctx.translate(x,1340+li*118+(1-eOut(u))*30);ctx.scale(1+.25*(1-eOut(u)),1+.25*(1-eOut(u)));
      ctx.fillStyle="#fff";ctx.shadowColor="rgba(255,255,255,.6)";ctx.shadowBlur=26;ctx.fillText(w[0],0,0);ctx.restore();}x+=m;});});
  }
}
window.seek=seek;window.DUR=DUR;
document.fonts.load("900 100px Inter").then(()=>document.fonts.ready).then(()=>{seek(0);window.READY=true;});
})();
