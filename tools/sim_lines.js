/* Linien-Kampf (Video 52): gemeinsame Physik für Seite (satisfy.js) und Seed-Suche (node).
   Regeln: Aufprall am Rand → Linienfächer vom Randpunkt zum Ball. Fliegt ein anderer Ball durch eine Linie, reißt sie.
   Verliert ein Ball dadurch seine letzte Linie, ist er raus. */
function simLinesCore(seedIn,o){
  let seed=seedIn;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
  const C=[540,1020],R=440,r=24,DT=1/240,FPS=60,v=o.v,fan=o.fan||3,spread=o.spread||.05,NF=Math.ceil(o.T*FPS)+1;
  const NEON=["#FF4FD8","#FFD43B","#4DE3FF","#7C6CFF","#3DFFA8","#FF6B4A"];
  const B=Array.from({length:6},(_,i)=>{const a=i/6*Math.PI*2+rnd(),d=120+rnd()*200,va=rnd()*Math.PI*2;return{i,x:C[0]+Math.cos(a)*d,y:C[1]+Math.sin(a)*d,vx:Math.cos(va)*v,vy:Math.sin(va)*v,c:NEON[i],an:[],alive:true,had:false,tOut:null};});
  const EV=[],FR=[];let t=0;
  for(let f=0;f<NF;f++){
    while(t<f/FPS){t+=DT;const L=B.filter(b=>b.alive);
      L.forEach(b=>{b.x+=b.vx*DT;b.y+=b.vy*DT;const dx=b.x-C[0],dy=b.y-C[1],d=Math.hypot(dx,dy);
        if(d+r>R){const nx=dx/d,ny=dy/d,dot=b.vx*nx+b.vy*ny;b.vx-=2*dot*nx;b.vy-=2*dot*ny;b.x=C[0]+nx*(R-r);b.y=C[1]+ny*(R-r);
          const a0=Math.atan2(ny,nx);for(let k=0;k<fan;k++){const a=a0+(k-(fan-1)/2)*spread;b.an.push([C[0]+Math.cos(a)*R,C[1]+Math.sin(a)*R]);}b.had=true;EV.push(["bounce",t,b.i]);}});
      for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i],b=L[j],dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);
        if(d<2*r&&d>0){const nx=dx/d,ny=dy/d,p=(a.vx-b.vx)*nx+(a.vy-b.vy)*ny;if(p>0){a.vx-=p*nx;a.vy-=p*ny;b.vx+=p*nx;b.vy+=p*ny;EV.push(["clack",t,a.i]);}const q=(2*r-d)/2;a.x-=nx*q;a.y-=ny*q;b.x+=nx*q;b.y+=ny*q;}}
      L.forEach(o2=>L.forEach(b=>{if(o2===b||!b.alive||!o2.alive)return;const n0=b.an.length;
        b.an=b.an.filter(([ax,ay])=>{const ex=b.x-ax,ey=b.y-ay,LL=ex*ex+ey*ey;const u=((o2.x-ax)*ex+(o2.y-ay)*ey)/LL;if(u<.02||u>.9)return true;const px=ax+ex*u-o2.x,py=ay+ey*u-o2.y;return px*px+py*py>r*r*.09;});
        if(b.an.length<n0){EV.push(["cut",t,b.i,n0-b.an.length]);if(b.an.length===0&&b.had){b.alive=false;b.tOut=t;EV.push(["out",t,b.i,o2.i]);}}}));
    }
    FR.push(B.map(b=>({x:b.x,y:b.y,c:b.c,an:b.alive?b.an.slice():[],alive:b.alive,tOut:b.tOut})));}
  return {FR,EV,B};
}
if(typeof module!=="undefined")module.exports=simLinesCore;
