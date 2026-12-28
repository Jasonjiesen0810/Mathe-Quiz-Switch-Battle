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
 pen:'<path d="M-70,80 L50,-40 L75,-15 L-45,105 Z M-70,80 L-80,110 L-45,105"/><path d="M-90,140 Q0,110 90,140" stroke-dasharray="1 0"/>',
 ring:'<path d="M60,-66 A90,90 0 1 1 -20,-88"/><circle cx="20" cy="-130" r="16" fill="#fff"/><path d="M12,-95 L18,-108" stroke-width="5"/>',
 loop:'<circle cx="0" cy="0" r="85"/><path d="M60,-60 l12,-30 m-12,30 l-30,-8"/><circle cx="0" cy="0" r="14" fill="#fff"/>',
 think:'<circle cx="0" cy="-5" r="80"/><path d="M-40,-20 q20,-40 40,0 t40,0 M-45,25 q25,-30 45,0 t45,0" stroke-width="6"/>',
 arrow:'<path d="M-90,40 L-20,-20 L20,15 L90,-60 M45,-60 H90 V-15"/>',
 run:'<circle cx="20" cy="-80" r="22"/><path d="M10,-55 L-10,10 L30,45 L20,95 M-10,10 L-50,40 L-80,30 M5,-35 L45,-10 L80,-25 M5,-35 L-40,-30 L-60,-60"/>',
 clock:'<circle cx="0" cy="0" r="88"/><path d="M0,-55 V0 L40,25"/>',
 cal:'<rect x="-85" y="-70" width="170" height="160" rx="10"/><path d="M-85,-25 H85 M-45,-90 V-50 M45,-90 V-50"/><path d="M-50,15 H-20 M5,15 H35 M-50,55 H-20 M5,55 H35" stroke-width="10"/>',
 cal3:'<rect x="-85" y="-70" width="170" height="160" rx="10"/><path d="M-85,-25 H85 M-45,-90 V-50 M45,-90 V-50"/><text x="0" y="65" text-anchor="middle" fill="#fff" stroke="none" font-family="Inter" font-weight="800" font-size="70">3Y</text>',
 note:'<ellipse cx="-35" cy="65" rx="38" ry="28" fill="#fff"/><path d="M0,60 V-90 Q40,-60 70,-50"/>',
 ear:'<path d="M-40,40 Q-70,-80 10,-90 Q80,-90 70,-20 Q65,20 25,40 Q0,55 10,85 Q5,110 -25,95"/><path d="M-10,-30 Q20,-55 35,-20 Q35,5 10,10"/><path d="M60,-110 L110,-60 M110,-110 L60,-60" stroke="#FF453A"/>',
 cloud:'<path d="M-80,20 Q-110,20 -105,-15 Q-100,-45 -65,-40 Q-55,-85 -5,-80 Q40,-80 50,-40 Q95,-50 100,-10 Q100,20 70,20 Z"/><path d="M-50,50 L-60,80 M0,50 L-10,80 M50,50 L40,80" stroke-width="6"/>',
 pad:'<path d="M-95,-30 Q-95,-55 -65,-55 H65 Q95,-55 95,-30 L105,40 Q110,75 75,70 L45,35 H-45 L-75,70 Q-110,75 -105,40 Z"/><path d="M-60,-15 V15 M-75,0 H-45"/><circle cx="45" cy="-10" r="8" fill="#fff"/><circle cx="65" cy="10" r="8" fill="#fff"/>',
 meal:'<circle cx="0" cy="10" r="75"/><circle cx="0" cy="10" r="45" stroke-width="5"/><path d="M-115,-60 V-10 M-130,-60 V-25 Q-115,-5 -100,-25 V-60 M-115,-10 V90 M115,-60 Q95,-20 115,10 V90"/>',
 kid:'<circle cx="0" cy="-30" r="30"/><path d="M0,0 V60 M0,60 L-25,105 M0,60 L25,105 M0,20 L-35,45 M0,20 L35,45"/>',
 bed:'<path d="M-100,60 V-50 M-100,20 H100 V60 M-100,-5 H100"/><rect x="-85" y="-35" width="50" height="28" rx="12"/>',
 mirror:'<ellipse cx="0" cy="-10" rx="70" ry="95"/><path d="M-30,-60 L-5,-85 M-35,-25 L20,-80" stroke-width="5"/><path d="M0,85 V110 M-40,110 H40"/>',
 trophy:'<path d="M-55,-80 H55 V-20 Q55,40 0,40 Q-55,40 -55,-20 Z M-55,-60 H-85 Q-85,-10 -50,0 M55,-60 H85 Q85,-10 50,0 M0,40 V80 M-40,90 H40"/>',
 dumbbell:'<path d="M-70,0 H70" stroke-width="14"/><rect x="-100" y="-55" width="30" height="110" rx="8"/><rect x="70" y="-55" width="30" height="110" rx="8"/><path d="M-118,-30 V30 M118,-30 V30"/>',
 chat:'<path d="M-90,-70 H90 Q105,-70 105,-55 V30 Q105,45 90,45 H-20 L-60,85 V45 H-90 Q-105,45 -105,30 V-55 Q-105,-70 -90,-70 Z"/><path d="M-60,-25 H60 M-60,10 H20" stroke-width="6"/>',
 noface:'<circle cx="0" cy="0" r="90"/><circle cx="0" cy="-25" r="30"/><path d="M-55,62 Q0,5 55,62"/><text x="0" y="-12" text-anchor="middle" fill="#fff" stroke="none" font-family="Inter" font-weight="900" font-size="40">?</text>',
 heart:'<path d="M0,80 C-120,0 -90,-90 -35,-80 Q-10,-75 0,-45 Q10,-75 35,-80 C90,-90 120,0 0,80 Z"/>',
 people:'<circle cx="-45" cy="-40" r="26"/><circle cx="45" cy="-40" r="26"/><path d="M-90,70 Q-90,0 -45,0 Q0,0 0,70 M0,70 Q0,0 45,0 Q90,0 90,70"/>',
 seed:'<path d="M0,90 V-10 M0,20 Q-60,10 -70,-50 Q-10,-40 0,20 M0,-10 Q50,-20 60,-80 Q5,-70 0,-10"/><path d="M-60,90 H60"/>'};
const SP=window.SPEC,W=window.WORDS,MP=window.MP;
const CARDN=SP.echo?SP.echo.n:SP.cardWords;                        // so viele Wörter gehören zur Karte
/* Satzteile bilden */
const phrases=[];let cur=[];
const NRM=x=>x.toLowerCase().replace(/[^a-z0-9'äöüß]/g,"");if(SP.bold){SP.red=(SP.red||[]).map(NRM);SP.serif=(SP.serif||[]).map(NRM);}
const KEYW=w=>{const k=w[0].toLowerCase().replace(/[^a-z0-9'äöüß]/g,"");return SP.bold&&((SP.red||[]).includes(k)||(SP.serif||[]).includes(k));};
W.slice(CARDN).forEach((w,i)=>{cur.push(w);if(/[.!?,]$/.test(w[0])||cur.length>=4||KEYW(w)){phrases.push(cur);cur=[];}});
if(cur.length)phrases.push(cur);
const NOCARD=!SP.card;const HEADS=NOCARD?[]:[{a:MP[0]-.05,b:MP[1]-.12,top:700,lines:SP.card.lines}];
phrases.forEach((p,i)=>{const nx2=phrases[i+2];const a=p[0][1]-.06;const b=nx2?nx2[0][1]-.1:SP.dur-.4;
  const toks=p.map(w=>{const k=w[0].toLowerCase().replace(/[^a-z0-9'äöüß]/g,"");return (SP.red||[]).includes(k)?{t:w[0],red:1}:(SP.serif||[]).includes(k)?{t:w[0],gold:1}:w[0];});
  if(SP.bold){/* Stil wie Referenz: kleine Vorzeile + riesiges Schlüsselwort mit rotem Versatzschatten */
    const last=p[p.length-1];const isKey=KEYW(last);const k=last[0].toLowerCase().replace(/[^a-z0-9'äöüß]/g,"");
    const small=(isKey?p.slice(0,-1):p).map(w=>({t:w[0],sm:1}));
    const ln=[];if(small.length)ln.push(small);if(isKey)ln.push([{t:last[0].toUpperCase(),big:1,red:(SP.red||[]).includes(k)?1:0,fs:Math.min(176,Math.round(1320/Math.max(4,last[0].length)))}]);
    HEADS.push({a:(NOCARD&&!SP.echo&&i===0)?-1:a,b:phrases[i+1]?phrases[i+1][0][1]-.12:b,top:SP.headTop??250,lines:ln,ph:1});}
  else HEADS.push({a:(NOCARD&&!SP.echo&&i===0)?-1:a,b,top:470,lines:[toks],ph:1});});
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
    if(sc.type==="cards")sc.els=sc.items.map(([hd,body,j,mode],n,arr)=>{const g=el("g",{opacity:0},scene);const w=262,h=236,hc=mode==="dark"?"#2A2A2A":"#FF453A";
      g.innerHTML=`<rect x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" rx="22" fill="#F2EFEA"/><path d="M${-w/2},${-h/2+70} V${-h/2+22} Q${-w/2},${-h/2} ${-w/2+22},${-h/2} H${w/2-22} Q${w/2},${-h/2} ${w/2},${-h/2+22} V${-h/2+70} Z" fill="${hc}"/>`+
        `<text y="${-h/2+50}" text-anchor="middle" fill="#fff" font-family="Inter" font-weight="900" font-size="40">${hd}</text><text y="${42}" text-anchor="middle" fill="#111" font-family="Inter" font-weight="900" font-size="${Math.min(46,Math.round(400/Math.max(5,body.length)))}">${body}</text>`;
      g.x=540+(n-(arr.length-1)/2)*285;g.y=sc.y??840;g.j=j;return g;});
    if(sc.type==="bars"){sc.g=el("g",{opacity:0},scene);const x0=sc.x??520,base=sc.y??1180,H=420;
      sc.els=sc.items.map(([lab,val,j,red],n)=>{const x=x0+n*260;const c=red?"#FF453A":"#fff";const r=el("rect",{x:x,y:base,width:150,height:0,rx:10,fill:c,"fill-opacity":red?1:.9,filter:"url(#glow)"},sc.g);
        const tl=txt(sc.g,x+75,base+60,lab,30,{fill:c,"font-weight":800,"letter-spacing":2});return{r,tl,val,j,base,H};});
      el("line",{x1:x0-30,y1:sc.y??1180,x2:x0+440,y2:sc.y??1180,stroke:"#fff","stroke-width":4,"stroke-linecap":"round"},sc.g);
      if(sc.title)txt(sc.g,x0+205,(sc.y??1180)-H-70,sc.title,36,{fill:"#fff","font-weight":800,"letter-spacing":3});
      if(sc.src)txt(sc.g,700,(sc.y??1180)+120,sc.src,26,{fill:"#8A8A8A","font-weight":500});}
    if(sc.type==="icons")sc.els=sc.items.map(([nm,j,lab],n,arr)=>{const g=el("g",{opacity:0},scene);
      g.innerHTML=`<g fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">${ICON[nm]}</g>`+(lab?`<text y="150" text-anchor="middle" fill="#fff" font-family="Inter" font-weight="700" font-size="30" letter-spacing="4">${lab}</text>`:"");
      const cols=arr.length;g.x=cols>2?540+(n-(cols-1)/2)*285:cols>1?(sc.x??560)+(n-(cols-1)/2)*340:(sc.x??760);g.sc3=cols>2?.95:null;g.y=sc.y??860;g.j=j;return g;});
  });
},
render(t,K){const {P,eIO,eOut,eBack,lerp,clamp,win,C,GY,S,camFX}={...K,S:K.S};
  const s=sIdx(t),card=(!NOCARD||!!SP.echo)&&t<MP[1]-.05;const nextT=i=>MP[i+1]??SP.dur;
  let realOn=false;
  (SP.scenes||[]).forEach(sc=>{const a=MP[sc.s],b=nextT(sc.s+(sc.span||0));
    if(sc.type==="cards")sc.els.forEach(g=>K.popAt(g,t,wAt(sc.s,g.j),b-.08,1));
    if(sc.type==="bars"){sc.g.setAttribute("opacity",win(t,a+.05,b-.05,.2,.2).toFixed(3));sc.els.forEach(e=>{const h=e.H*e.val*eOut(P(t,wAt(sc.s,e.j),wAt(sc.s,e.j)+.7));e.r.setAttribute("y",(e.base-h).toFixed(1));e.r.setAttribute("height",h.toFixed(1));});}
    if(sc.type==="icons")sc.els.forEach(g=>K.popAt(g,t,wAt(sc.s,g.j),b-.08,sc.scale||g.sc3||1.3));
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
