/* Ring-Ausbruch (Video 53): Kugel in 8 sich langsam drehenden Ringen mit je einer Lücke.
   Trifft sie die Lücke, zerbricht der Ring und sie ist eine Runde weiter draußen. Gemeinsame Physik für Seite + Seed-Suche. */
function simRingsCore(seedIn,o){
  let seed=seedIn;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
  const C=[540,1020],r=20,DT=1/240,FPS=60,NF=Math.ceil(o.T*FPS)+1,N=8,gap=o.gap||.62;
  const RG=Array.from({length:N},(_,i)=>({rad:110+i*47,a0:rnd()*Math.PI*2,w:(i%2?-1:1)*(.35+.25*rnd()),alive:true,tBreak:null}));
  const va=rnd()*Math.PI*2,b={x:C[0],y:C[1],vx:Math.cos(va)*o.v,vy:Math.sin(va)*o.v};
  const EV=[],FR=[];let t=0,lvl=0;const ang=(rg,t)=>rg.a0+rg.w*t;
  for(let f=0;f<NF;f++){
    while(t<f/FPS){t+=DT;b.x+=b.vx*DT;b.y+=b.vy*DT;
      if(lvl<N){const rg=RG[lvl],dx=b.x-C[0],dy=b.y-C[1],d=Math.hypot(dx,dy);
        if(d+r>rg.rad){let da=Math.atan2(dy,dx)-ang(rg,t);da=Math.atan2(Math.sin(da),Math.cos(da));
          if(Math.abs(da)<gap/2-.04){rg.alive=false;rg.tBreak=t;EV.push(["ring",t,lvl]);lvl++;}
          else{const nx=dx/d,ny=dy/d,dot=b.vx*nx+b.vy*ny;if(dot>0){b.vx-=2*dot*nx;b.vy-=2*dot*ny;EV.push(["bounce",t,lvl]);}b.x=C[0]+nx*(rg.rad-r);b.y=C[1]+ny*(rg.rad-r);}}}
    }
    FR.push({x:b.x,y:b.y,lvl,rings:RG.map(rg=>({rad:rg.rad,a:ang(rg,f/FPS),alive:rg.alive,tBreak:rg.tBreak}))});}
  return {FR,EV,RG,gap};
}
if(typeof module!=="undefined")module.exports=simRingsCore;
