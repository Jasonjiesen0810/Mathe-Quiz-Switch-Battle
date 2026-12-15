/* ROAST-Vorlage (Teil 2 der Zwei-Teil-Videos): schwarze Karte mit gesprochenem Kipp-Satz → Harry-Roast.
   Erwartet window.WORDS ([[wort,start,ende]]), window.MP (Satzanfänge; MP[0] = Karte) und window.SPEC:
   {dur, card:{lines:[[...]]}, real:"bild.png", realLabel:"…", scenes:[{s:satzIndex, type, …}], shout:[satzIndizes], music…}
   Typen: pills{items:[[label, wortIndexImSatz, "strike"?]]} · big{text, red} · real · timer{from:"5:00"} · figure{pose} · final{label}
   Untertitel: ganze Satzteile (max. 4 Wörter), zwei Zeilen gleichzeitig, wandern langsam; Labels nur im unteren Bereich (keine Überlappung). */
(function(){
const st=document.createElement("style");st.textContent=`.hl{font-weight:800;font-size:78px;text-transform:uppercase;letter-spacing:-1.5px;line-height:1.05;transition:none}.hl.card{font-size:92px;text-transform:none;letter-spacing:-2.5px}.hl .red{color:#FF453A;text-shadow:0 0 30px rgba(255,69,58,.5)}`;document.head.appendChild(st);

/* Symbole (Linien-Grafik, 200×200 um 0,0) für bildliche Metaphern */
const ICON={
 book:'<path d="M-90,-60 Q-45,-80 0,-60 Q45,-80 90,-60 V70 Q45,50 0,70 Q-45,50 -90,70 Z M0,-60 V70"/>',
 eye:'<path d="M-95,0 Q0,-90 95,0 Q0,90 -95,0 Z"/><circle cx="0" cy="0" r="30"/><circle cx="0" cy="0" r="10" fill="#fff"/>',
 hammer:'<path d="M-70,-70 H40 L60,-40 H-70 Z"/><path d="M-5,-40 V90"/>',
 brick:'<rect x="-95" y="-60" width="90" height="40" rx="4"/><rect x="5" y="-60" width="90" height="40" rx="4"/><rect x="-50" y="-10" width="90" height="40" rx="4" stroke-dasharray="10 8"/><rect x="-95" y="40" width="90" height="40" rx="4"/><rect x="5" y="40" width="90" height="40" rx="4"/>',
 page:'<path d="M-65,-90 H35 L70,-55 V90 H-65 Z M35,-90 V-55 H70"/><path d="M-40,-30 H45 M-40,5 H45 M-40,40 H15" stroke-dasharray="6 10"/>',
 window:'<rect x="-80" y="-90" width="160" height="180" rx="8"/><path d="M0,-90 V90 M-80,0 H80"/>',
 wall:'<rect x="-90" y="-90" width="180" height="180" rx="6" fill="#fff" fill-opacity=".12"/><path d="M-90,-45 H90 M-90,0 H90 M-90,45 H90 M-30,-90 V-45 M30,-45 V0 M-30,0 V45 M30,45 V90 M-60,-45 V0 M60,0 V45"/>',
 ball:'<circle cx="0" cy="0" r="85"/><circle cx="25" cy="30" r="16" fill="#fff"/><path d="M25,30 L-60,-60 M25,30 L60,-58 M25,30 L-84,10" stroke-width="3"/>',
 phone:'<rect x="-55" y="-95" width="110" height="190" rx="20"/><path d="M-15,75 H15"/>',
 pen:'<path d="M-70,80 L50,-40 L75,-15 L-45,105 Z M-70,80 L-80,110 L-45,105"/><path d="M-90,140 Q0,110 90,140" stroke-dasharray="1 0"/>'};
const SP=window.SPEC,W=window.WORDS,MP=window.MP;
const CARDN=SP.echo?SP.echo.n:SP.cardWords;                        // so viele Wörter gehören zur Karte
/* Satzteile bilden */
const phrases=[];let cur=[];
W.slice(CARDN).forEach((w,i)=>{cur.push(w);if(/[.!?,]$/.test(w[0])||cur.length>=4){phrases.push(cur);cur=[];}});
if(cur.length)phrases.push(cur);
const NOCARD=!SP.card;const HEADS=NOCARD?[]:[{a:MP[0]-.05,b:MP[1]-.12,top:700,lines:SP.card.lines}];
phrases.forEach((p,i)=>{const nx2=phrases[i+2];const a=p[0][1]-.06;const b=nx2?nx2[0][1]-.1:SP.dur-.4;
  const toks=p.map(w=>{const k=w[0].toLowerCase().replace(/[^a-z0-9']/g,"");return (SP.red||[]).includes(k)?{t:w[0],red:1}:(SP.serif||[]).includes(k)?{t:w[0],gold:1}:w[0];});
  HEADS.push({a:(NOCARD&&!SP.echo&&i===0)?-1:a,b,top:470,lines:[toks],ph:1});});
const sIdx=t=>{let k=0;MP.forEach((m,i)=>{if(t>=m-.02)k=i;});return k;};
const wAt=(s,j)=>{const st=MP[s];const ws=W.filter(w=>w[1]>=st-.02);return ws[j]?ws[j][1]:st;};
window.VIDEO={DUR:SP.dur,theme:"mono",seed:SP.seed||7,audio:"",HEADS,LABELS:[],SFX:SP.sfx||[],
build(K){const {el,txt,C,scene,makeFig,label,pill,GY}=K;const S=K.S={};
  S.fig=makeFig();S.spot=K.spot(540);S.rays=K.raysG(540,1250);
  S.items=[];
  (SP.scenes||[]).forEach(sc=>{
    if(sc.type==="pills")sc.els=sc.items.map(([l,j,mode],n)=>{const g=pill(scene,0,0,l,mode==="hot"?C.gold:mode==="strike"?C.red:C.white,Math.max(260,l.length*24+90),30,78);g.w=Math.max(260,l.length*24+90);g.x=Math.max(60+g.w*.82,Math.min(sc.x??660,1080-60-g.w*.82));g.y=(sc.y??780)+n*118;g.j=j;g.mode=mode;
      if(mode==="strike")g.cut=el("line",{x1:-g.w/2,y1:0,x2:-g.w/2,y2:0,stroke:"#FF453A","stroke-width":8,"stroke-linecap":"round"},g);return g;});
    if(sc.type==="big")sc.el=txt(scene,sc.x??700,sc.y??1150,sc.text,sc.size??260,{fill:sc.red?"#FF453A":"#fff","font-weight":800,"letter-spacing":-8,opacity:0,filter:"url(#glowB)"});
    if(sc.type==="timer")sc.el=txt(scene,700,1150,sc.from||"5:00",170,{fill:"#fff","font-weight":700,"letter-spacing":-4,opacity:0,filter:"url(#glowB)"});
    if(sc.type==="real"){sc.el=el("image",{href:SP.real,x:-200,y:-100,width:1480,height:2120,opacity:0,preserveAspectRatio:"xMidYMid slice"},scene);sc.lab=pill(scene,0,0,SP.realLabel||"",C.gold,560,30,84);sc.lab.x=540;sc.lab.y=1250;}
    if(sc.type==="final")sc.lab=pill(scene,0,0,sc.label||"SAVE THIS",C.gold,340,30,84);
    if(sc.type==="icons")sc.els=sc.items.map(([nm,j,lab],n,arr)=>{const g=el("g",{opacity:0},scene);
      g.innerHTML=`<g fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">${ICON[nm]}</g>`+(lab?`<text y="150" text-anchor="middle" fill="#fff" font-family="Inter" font-weight="700" font-size="34" letter-spacing="5">${lab}</text>`:"");
      const cols=arr.length;g.x=cols>1?(sc.x??740)+(n-(cols-1)/2)*290:(sc.x??760);g.y=sc.y??860;g.j=j;return g;});
  });
},
render(t,K){const {P,eIO,eOut,eBack,lerp,clamp,win,C,GY,S,camFX}={...K,S:K.S};
  const s=sIdx(t),card=(!NOCARD||!!SP.echo)&&t<MP[1]-.05;const nextT=i=>MP[i+1]??SP.dur;
  let realOn=false;
  (SP.scenes||[]).forEach(sc=>{const a=MP[sc.s],b=nextT(sc.s+(sc.span||0));
    if(sc.type==="icons")sc.els.forEach(g=>K.popAt(g,t,wAt(sc.s,g.j),b-.08,sc.scale||1.3));
    if(sc.type==="pills")sc.els.forEach(g=>{const ta=wAt(sc.s,g.j);K.popAt(g,t,ta,b-.08,1.35);if(g.cut)g.cut.setAttribute("x2",-g.w/2+g.w*eOut(P(t,ta+.25,ta+.5)));});
    if(sc.type==="big"){const ta=wAt(sc.s,sc.j||0);const k=win(t,ta,b-.05,.12,.15);sc.el.setAttribute("opacity",k.toFixed(3));sc.el.setAttribute("transform",`translate(${(sc.x??700)*(1-(1.4-.4*eOut(P(t,ta,ta+.25))))},${(sc.y??1150)*(1-(1.4-.4*eOut(P(t,ta,ta+.25))))}) scale(${(1.4-.4*eOut(P(t,ta,ta+.25))).toFixed(3)})`);}
    if(sc.type==="timer"){const ta=wAt(sc.s,sc.j||0);sc.el.setAttribute("opacity",win(t,ta,b,.15,.2).toFixed(3));const sec=Math.max(0,300-Math.floor(Math.max(0,t-ta)));sc.el.textContent=`${Math.floor(sec/60)}:${String(sec%60).padStart(2,"0")}`;}
    if(sc.type==="real"){const on=t>=a&&t<b;realOn=realOn||on;sc.el.setAttribute("opacity",on?1:0);sc.el.setAttribute("transform",`translate(${-(t-a)*30},${-(t-a)*20}) scale(${1+(t-a)*.04})`);K.popAt(sc.lab,t,a+.1,b-.05,1.2);}
    if(sc.type==="final"){sc.lab.x=540;sc.lab.y=1000;K.popAt(sc.lab,t,a+.6,SP.dur,1.4);}
  });
  /* Figur: Pose je Satz */
  const fs=(SP.scenes||[]).filter(x=>x.type==="figure"&&x.s<=s).pop();const pose=fs?fs.pose:"stand";
  let o={x:330,y:GY,look:1,droop:.1};
  if(pose==="phone")o={x:330,y:GY,sit:1,chair:1,hold:1,droop:.35,look:.2};
  if(pose==="droop")o={x:330,y:GY,droop:.85,look:.2};
  if(pose==="point")o={x:330,y:GY,point:1,look:1,droop:-.2};
  if(pose==="angry")o={x:330,y:GY,raise:.9,raiseL:.9,droop:-.25,look:1};
  if(pose==="walk"){const w=P(t,MP[fs.s],SP.dur);o={x:lerp(250,640,w),y:GY,ph:w*12,stride:.9,droop:-.2,col:"#fff"};}
  if(pose==="run"){o={x:420,y:GY,run:1,ph:t*14,lean:.35,droop:-.1,col:"#fff"};K.floorScroll=2.5;}
  S.fig.draw(o);S.fig.shadow.setAttribute("opacity",0);S.fig.g.setAttribute("opacity",(card||realOn?0:K.endFade).toFixed(3));
  K.ground.setAttribute("opacity",card||realOn?0:1);
  S.spot.setAttribute("opacity",(card||realOn?0:.45).toFixed(3));
  S.rays.setAttribute("opacity",(t>=MP[MP.length-1]?.7:0).toFixed(3));S.rays.setAttribute("transform",`translate(540,1250) rotate(${t*9})`);
  /* Kamera: ständig in Bewegung, Fahrt je Satz, Punch auf jedem Satzteil, Shake auf geschrienen Sätzen */
  const c=K.cam;const k=P(t,MP[s],nextT(s));const dir=s%2?1:-1;
  c.sc=1.12+.08*eIO(k)+.03*Math.sin(t*.9);c.cx=540+dir*lerp(-40,40,eIO(k));c.cy=1180+30*Math.sin(t*.7);c.rot+=Math.sin(t*.55)*1.6+dir*eIO(k)*1.2;
  camFX.punch(t,c,HEADS.slice(NOCARD?0:1).map(h=>h.a+.06),SP.calm?.012:.035,6);if(NOCARD&&!SP.echo){camFX.punch(t,c,[0],.22,4);camFX.shake(t,c,[0],26,4);}camFX.punch(t,c,MP.slice(1),SP.calm?.03:.08,5);
  camFX.shake(t,c,(SP.shout||[]).map(i=>MP[i]+.05),SP.calm?5:14,5);
  if(card){c.sc=1.0;c.rot=0;}
  K.flash+=K.pulses(t,(SP.echo?[]:NOCARD?[0]:[MP[1]]).concat((SP.shout||[]).map(i=>MP[i])),9,.45,.25);
},
};

/* ECHO: Harrys Wiederholung des Lehrersatzes – groß, ruhig, Wort für Wort genau beim Sprechen */
if(SP.echo){const css=document.createElement("style");css.textContent=`#echo{position:absolute;left:60px;right:60px;top:0;bottom:0;pointer-events:none}
#echo .grp{position:absolute;left:0;right:0;text-align:center;color:#fff}
#echo .grp.serif{font-family:"ISerif";font-style:italic;font-size:150px;line-height:1.0;letter-spacing:-1px;text-shadow:0 0 50px rgba(255,255,255,.35)}
#echo .grp.bold{font-family:"Inter";font-weight:800;font-size:92px;line-height:1.08;letter-spacing:-2px;text-transform:uppercase}
#echo .w{display:inline-block;opacity:0;margin:0 .14em;will-change:transform}`;document.head.appendChild(css);
  document.addEventListener("DOMContentLoaded",()=>{const H=document.getElementById("heads");const E=document.createElement("div");E.id="echo";H.parentNode.insertBefore(E,H);
    SP.echo.groups.forEach(g=>{const d=document.createElement("div");d.className="grp "+(g.serif?"serif":"bold");d.style.top=g.top+"px";
      for(let i=g.from;i<g.to;i++){const sp=document.createElement("span");sp.className="w";sp.dataset.i=i;sp.textContent=W[i][0].replace(/\.\.\.$/,"").replace(/\.\.\./g,"");d.appendChild(sp);}E.appendChild(d);});});}
/* Satzteil-Zeilen: ältere Zeile wird dunkler, beide wandern langsam nach oben */
const s0=()=>{};
document.addEventListener("DOMContentLoaded",s0);
window.__roastPost=function(t){const E=document.getElementById("echo");if(E){const end=MP[1];const fo=1-Math.max(0,Math.min(1,(t-(end-.35))/.3));E.style.opacity=fo.toFixed(3);E.style.transform=`scale(${(1+.012*t).toFixed(4)})`;
  E.querySelectorAll(".w").forEach(sp=>{const ts=W[+sp.dataset.i][1]-.04;const u=Math.max(0,Math.min(1,(t-ts)/.22));const e=u*u*(3-2*u);sp.style.opacity=e.toFixed(3);sp.style.transform=`translateY(${((1-e)*22).toFixed(1)}px)`;});}document.querySelectorAll("#heads .hl").forEach((d,i)=>{const h=HEADS[i];if(!h||!h.ph)return;const newer=HEADS[i+1]&&t>=HEADS[i+1].a;
  const up=newer?Math.min(1,(t-HEADS[i+1].a)/.25):0;const e=up*up*(3-2*up);
  d.style.transform=`translateY(${(-(t-h.a)*10-190*e).toFixed(1)}px)`;d.style.filter=`brightness(${(1-.45*e).toFixed(2)})`;});};
})();
