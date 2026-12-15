/* Melodie-Ball: Eine Kugel fliegt diagonal; bei JEDER Note prallt sie ab (Richtung kippt) und an der Aufprallstelle
   entsteht ein leuchtender Block. Die Aufprallzeiten SIND die Notenzeiten → der Ball "spielt" die Melodie.
   Nur gemeinfreie Melodien verwenden (z. B. Klassik), keine aktuellen Hits. */
const MELODIES={
  /* Beethoven, Für Elise (gemeinfrei). [MIDI, Dauer in Achteln] */
  elise:[[76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,2],[60,1],[64,1],[69,1],[71,2],[64,1],[68,1],[71,1],[72,2],[64,1],
         [76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,2],[60,1],[64,1],[69,1],[71,2],[64,1],[72,1],[71,1],[69,3]]
};
function simMelodyCore(name,o){
  const mel=MELODIES[name],e8=o.e8||.27,t0=o.t0||.6,FPS=60,NF=Math.ceil(o.T*FPS)+1,v=o.v||560,r=22;
  const B={x0:110,x1:970,y0:430,y1:1640};
  const notes=[];let t=t0;mel.forEach(([m,d])=>{notes.push({t,m,d:d*e8});t+=d*e8;});
  /* Weg vorausberechnen: Segment zwischen zwei Noten geradlinig, beim Ton Richtung kippen (x oder y) */
  let x=540,y=900,vx=v/Math.SQRT2,vy=-v/Math.SQRT2;const pts=[[0,x,y]],blocks=[],EV=[];
  /* Startpunkt so wählen, dass der erste Ton nach t0 kommt: rückwärts aus (540,900) */
  x-=vx*t0;y-=vy*t0;pts[0]=[0,x,y];
  const inside=(px,py,dx,dy,dt)=>{let m=1e9;for(let k=0;k<=8;k++){const qx=px+dx*dt*k/8,qy=py+dy*dt*k/8;m=Math.min(m,qx-B.x0,B.x1-qx,qy-B.y0,B.y1-qy);}return m;};
  let prev=0;
  notes.forEach((n,i)=>{const dt=n.t-prev;x+=vx*dt;y+=vy*dt;prev=n.t;pts.push([n.t,x,y]);
    const nd=notes[i+1]?notes[i+1].t-n.t:1.2;
    const fy=inside(x,y,vx,-vy,nd),fx=inside(x,y,-vx,vy,nd);
    const flipY=fy>=fx-60; /* lieber auf/unter Plattformen springen */
    if(flipY){blocks.push({t:n.t,m:n.m,x:x,y:y+(vy>0?r+9:-r-9),w:96,h:16});vy=-vy;}
    else{blocks.push({t:n.t,m:n.m,x:x+(vx>0?r+9:-r-9),y:y,w:16,h:96});vx=-vx;}
    EV.push(["note",n.t,n.m,n.d]);});
  const FR=[];let k=0;
  for(let f=0;f<NF;f++){const tt=f/FPS;while(k<pts.length-1&&pts[k+1][0]<=tt)k++;const [ta,xa,ya]=pts[k];
    let px=xa,py=ya;if(k<pts.length-1){const [tb,xb,yb]=pts[k+1];const u=(tt-ta)/(tb-ta);px=xa+(xb-xa)*u;py=ya+(yb-ya)*u;}
    else{const sx=Math.sign(vx),sy=Math.sign(vy);px=xa+sx*v/Math.SQRT2*(tt-ta);py=ya+sy*v/Math.SQRT2*(tt-ta);}
    FR.push({x:px,y:py});}
  return {FR,EV,blocks,notes};
}
if(typeof module!=="undefined")module.exports={simMelodyCore,MELODIES};
