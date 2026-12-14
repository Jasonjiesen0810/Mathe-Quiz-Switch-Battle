/* SCHLICHTE Präsentation (Teil 1): pro Satz nur EINE große Zahl + EINE genaue Größen-Grafik, sonst kein Text.
   Hintergrund: echte 3D-Aufnahmen (Bildfolge), stark abgedunkelt. Erwartet window.PP (Satzanfänge) und window.DSPEC:
   {off, dur, frames:{dir,count}, map:[[t0,t1,f0,f1]], slides:[{s, big, phrase?, pair?, items:[{k, v, name, val, dir}]}]}
   items: v = echter Wert (gleiche Einheit innerhalb einer Folie) → exakte Höhenverhältnisse; dir:"down" = unter die Grundlinie.
   pair:1 → Symbole gleich groß nebeneinander (kein Maßstab). */
(function(){
const D=window.DSPEC,OFF=D.off||.2,PP=window.PP.map(x=>x+OFF);
document.head.insertAdjacentHTML("beforeend",`<style>
@font-face{font-family:"Inter";src:url("../materials/fonts/Inter-latin-var.woff2") format("woff2");font-weight:100 900;font-display:block}
@font-face{font-family:"ISerif";src:url("../materials/fonts/InstrumentSerif-italic.woff2") format("woff2");font-style:italic;font-display:block}
html,body{margin:0;background:#000;overflow:hidden}
#st{position:relative;width:1080px;height:1920px;font-family:"Inter";color:#fff;overflow:hidden;background:#000}
canvas{position:absolute;inset:0}
#veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55),rgba(0,0,0,.35) 30%,rgba(0,0,0,.35) 75%,rgba(0,0,0,.8))}
#dim{position:absolute;inset:0;background:rgba(0,0,0,.62);opacity:0}
.slide{position:absolute;inset:0;opacity:0}
.big{position:absolute;left:0;right:0;top:300px;text-align:center;font-size:176px;font-weight:800;letter-spacing:-6px;line-height:1;text-shadow:0 0 60px rgba(255,255,255,.22)}
.big em{font-family:"ISerif";font-weight:400;font-style:italic;letter-spacing:-1px}
.big.phrase{font-size:118px;letter-spacing:-3px;line-height:1.06;top:760px;padding:0 70px}
svg.g{position:absolute;left:40px;top:600px;width:1000px;height:900px;overflow:visible}
svg.g text{font-family:"Inter"}
#st.bottom .big{top:1430px}#st.bottom svg.g{top:250px}#st.bottom .big.phrase{top:760px}
#st.serif .big:not(.phrase){font-family:"ISerif";font-weight:400;font-style:italic;letter-spacing:-2px;font-size:230px}
#st.clear #dim{display:none}
</style>`);
const W="#F4F4F4",K="#0b0b0b";
/* Jede Form: fn(h) → SVG in px, Ursprung oben links, Höhe h, Breite = .w(h) */
const U=(w,d)=>({w:h=>w*h/100,fn:h=>`<g transform="scale(${(h/100).toFixed(4)})">${d}</g>`});
const S={
 domino:U(50,`<rect x="0" y="0" width="50" height="100" rx="4" fill="${W}"/><g fill="${K}"><rect x="6" y="49" width="38" height="2"/><circle cx="25" cy="25" r="6"/><circle cx="25" cy="75" r="6"/></g>`),
 rice:U(34,`<ellipse cx="17" cy="50" rx="17" ry="50" fill="${W}"/><path d="M17,8 C10,30 10,70 17,92" stroke="${K}" stroke-width="2" fill="none" opacity=".35"/>`),
 ball:U(100,`<circle cx="50" cy="50" r="50" fill="${W}"/>`+[[30,30],[55,25],[75,42],[40,55],[62,62],[30,75],[50,82],[78,68],[20,52]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="5" fill="#c8c8c8"/>`).join("")),
 bottle:U(31,`<path fill="${W}" d="M11,0h9v7l5,7c3,4 6,7 6,13v69c0,2-2,4-4,4H4c-2,0-4-2-4-4V27c0-6 3-9 6-13l5-7z"/><rect x="0" y="42" width="31" height="20" fill="#9a9a9a"/>`),
 giraffe:U(76,`<path fill="${W}" d="M18,100L18,64L14,60L11,51L19,46L47,44L54,40L60,14L57,9L61,2L63,6L65,1L67,6L74,11L72,16L64,15L60,42L58,50L58,64L56,100L51,100L51,66L44,62L28,62L24,66L24,100Z M11,51L6,62L8,63L13,55Z"/>`),
 empire:U(34,`<path fill="${W}" d="M16.4,0h1.2v9h1.4v8h2v6h2v7h4v10h3v20h4v40H0V60h4V40h3V30h4V23h2v-6h2V9h1.4z"/>`),
 mug:U(82,`<path fill="${W}" d="M0,8h64v70c0,12-10,22-22,22H22C10,100,0,90,0,78z"/><path d="M64,26c20,0 20,42 0,42" fill="none" stroke="${W}" stroke-width="8"/>`),
 liberty:U(36,`<g fill="${W}"><path d="M4,100h28l-2-30-2-18H8l-2,18z"/><path d="M12,52h12l-2-22 4-8-2-4-3,2-1-6-2-2-2,2-1,6-2,4 1,6z"/><path d="M22,24l6-18h2v-4l-3-2-1,4-2,2-4,16z"/></g>`),
 everest:U(170,`<path fill="${W}" d="M0,100L40,42L55,54L80,0L108,44L124,34L170,100Z"/>`),
 diamond:U(100,`<path fill="${W}" d="M20,20H80L100,42L50,100L0,42Z"/><path d="M0,42H100M35,20L30,42L50,100L70,42L65,20" fill="none" stroke="${K}" stroke-width="2.5" opacity=".45"/>`),
 pencil:U(24,`<path fill="${W}" d="M2,0h20v78L12,100L2,78z"/><path d="M2,78L12,100L22,78z" fill="#b5b5b5"/><path d="M8.5,92L12,100L15.5,92z" fill="${K}"/><rect x="2" y="0" width="20" height="10" fill="#9a9a9a"/>`),
 /* feste Breite, nur Höhe skaliert */
 stack:{w:()=>90,fn:h=>{const n=Math.max(1,Math.min(12,Math.round(h/14)));let l="";for(let i=1;i<n;i++)l+=`<line x1="0" x2="90" y1="${(h*i/n).toFixed(1)}" y2="${(h*i/n).toFixed(1)}" stroke="#b9b9b9" stroke-width="1.5"/>`;return `<rect width="90" height="${h}" rx="2" fill="${W}"/>${l}`;}},
 bamboo:{w:()=>34,fn:h=>{const n=Math.max(1,Math.round(h/46));let l="";for(let i=1;i<n;i++){const y=(h*i/n).toFixed(1);l+=`<rect x="-3" y="${y-2}" width="40" height="4" rx="2" fill="#bdbdbd"/>`;}return `<rect width="34" height="${h}" rx="6" fill="${W}"/>${l}<path d="M17,${Math.min(10,h)} q30,-10 42,-34" stroke="${W}" stroke-width="5" fill="none"/>`;}},
 roots:{w:()=>220,fn:h=>{let p=`M110,0 L110,${h}`;const br=[[.12,-70],[.2,80],[.32,-95],[.45,70],[.58,-80],[.7,95],[.82,-60],[.92,45]];br.forEach(([f,dx])=>{const y=h*f;p+=` M110,${y} q${dx*.5},${h*.04} ${dx},${h*.1}`;});return `<path d="${p}" stroke="${W}" stroke-width="5" fill="none" stroke-linecap="round"/>`;}},
 depth:{w:()=>60,fn:h=>`<line x1="30" y1="0" x2="30" y2="${h-40}" stroke="${W}" stroke-width="4" stroke-dasharray="12 9"/><path d="M14,${h-40}h32l10,12-26,28-26-28z" fill="${W}"/>`},
 hair:{w:()=>90,fn:h=>`<rect width="90" height="${h}" rx="2" fill="#9d9d9d"/>`},
 moon:{w:()=>70,fn:h=>`<line x1="35" y1="70" x2="35" y2="${h}" stroke="${W}" stroke-width="3" stroke-dasharray="8 8"/><circle cx="35" cy="35" r="35" fill="${W}"/><circle cx="22" cy="26" r="7" fill="#c4c4c4"/><circle cx="46" cy="44" r="10" fill="#c4c4c4"/>`},
 karman:{w:()=>230,fn:h=>`<line x1="0" y1="0" x2="230" y2="0" stroke="${W}" stroke-width="4" stroke-dasharray="14 10"/>`},
 thermo:{w:()=>64,fn:h=>{const b=26;return `<rect x="20" y="0" width="24" height="${h-b}" rx="12" fill="none" stroke="${W}" stroke-width="4"/><rect x="26" y="10" width="12" height="${h-b}" fill="${W}"/><circle cx="32" cy="${h-b+4}" r="${b}" fill="${W}"/>`;}},
};
const lw=(s,fs)=>String(s||"").replace(/<[^>]*>/g,"").length*fs*.6;
function graphic(sl,i){
  const items=sl.items;
  if(sl.pair){ /* gleich groß, ohne Maßstab */
    const H=300;let x=0;const parts=items.map((it,j)=>{const sh=S[it.k],w=sh.w(H),tx=x;x+=Math.max(w,200)+160;
      return `<g class="it" id="it${i}_${j}"><g transform="translate(${tx+(Math.max(w,200)-w)/2},250)">${sh.fn(H)}</g><text x="${tx+Math.max(w,200)/2}" y="${250+H+70}" font-size="32" font-weight="600" letter-spacing="5" fill="rgba(255,255,255,.8)" text-anchor="middle">${it.name||""}</text></g>`;});
    const tot=x-160;return `<svg class="g" viewBox="0 0 1000 900"><g transform="translate(${(1000-tot)/2},0)">${parts.join("")}</g></svg>`;}
  const hasDown=items.some(x=>x.dir==="down");
  const mx=Math.max(...items.map(x=>x.v));const HMAX=hasDown?520:560,base=hasDown?170:690;
  let x=0;const gap=items.length>2?50:90,VF=40,NF=28;
  const parts=items.map((it,j)=>{const sh=S[it.k];const h=Math.max(4,HMAX*it.v/mx),w=sh.w(h),down=it.dir==="down";
    const vw=it.val?lw(it.val,VF)+34:0,nw=lw(it.name,NF)*1.25;const L=Math.max(w/2,nw/2),R=Math.max(w/2+vw,nw/2);const tx=x+L-w/2;x+=L+R+gap;
    const y0=down?base:base-h,y1=down?base+h:base,dx=tx+w+16;
    const dim=it.val?`<g stroke="rgba(255,255,255,.8)" stroke-width="2.5"><line x1="${dx}" y1="${y0}" x2="${dx}" y2="${y1}"/><line x1="${dx-9}" y1="${y0}" x2="${dx+9}" y2="${y0}"/><line x1="${dx-9}" y1="${y1}" x2="${dx+9}" y2="${y1}"/></g>
      <text x="${dx+16}" y="${h<70&&!down?y0-16:Math.max(y0+40,(y0+y1)/2+14)}" font-size="${VF}" font-weight="700" fill="#fff">${it.val}</text>`:"";
    const nm=`<text x="${tx+w/2}" y="${down?y1+54:base+56}" font-size="${NF}" font-weight="600" letter-spacing="4" fill="rgba(255,255,255,.78)" text-anchor="middle">${it.name||""}</text>`;
    return `<g class="it" id="it${i}_${j}" data-down="${down?1:0}"><g transform="translate(${tx},${y0})">${sh.fn(h)}</g>${dim}${nm}</g>`;});
  const tot=x-gap,sc=Math.min(1,960/tot);
  return `<svg class="g" viewBox="0 0 1000 900"><g transform="translate(${(1000-tot*sc)/2},${base*(1-sc)}) scale(${sc})"><line x1="-40" y1="${base}" x2="${tot+40}" y2="${base}" stroke="rgba(255,255,255,.6)" stroke-width="2.5"/>${parts.join("")}</g></svg>`;}
document.body.insertAdjacentHTML("afterbegin",`<div id="st" class="${D.layout||""}"><canvas id="cv" width="1080" height="1920"></canvas><div id="veil"></div><div id="dim"></div>
${D.slides.map((s,i)=>`<div class="slide" id="sl${i}"><div class="big${s.phrase?" phrase":""}">${s.big||""}</div>${s.items?graphic(s,i):""}</div>`).join("")}</div>`);
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),P=(t,a,b)=>clamp((t-a)/(b-a)),ease=u=>u*u*(3-2*u),$=id=>document.getElementById(id);
const IM=[];let loaded=0;for(let i=1;i<=D.frames.count;i++){const im=new Image();im.onload=im.onerror=()=>loaded++;im.src=`${D.frames.dir}/f_${String(i).padStart(4,"0")}.png`;IM.push(im);}
const cv=$("cv"),cx=cv.getContext("2d");
const frameAt=t=>{for(const [t0,t1,f0,f1] of D.map)if(t>=t0&&t<t1)return Math.round(f0+(f1-f0)*P(t,t0,t1));const L=D.map[D.map.length-1];return t<D.map[0][0]?D.map[0][2]:L[3];};
function seek(t){
  const f=clamp(frameAt(t),1,D.frames.count);const im=IM[f-1];const z=1.05+.025*Math.sin(t*.3);
  cx.fillStyle="#000";cx.fillRect(0,0,1080,1920);
  if(im&&im.complete&&im.naturalWidth){const w=1080*z,h=1920*z;cx.drawImage(im,(1080-w)/2+Math.sin(t*.35)*8,(1920-h)/2+Math.cos(t*.27)*6,w,h);}
  let dimv=0;
  D.slides.forEach((sl,i)=>{const ta=PP[sl.s]??0,tb=(sl.until!=null?PP[sl.until]:PP[sl.s+1])??D.dur+1;
    const kin=ease(P(t,ta+.05,ta+.55)),kout=sl.s===window.PP.length-1?1:1-ease(P(t,tb-.35,tb-.05));const o=kin*kout;$("sl"+i).style.opacity=o.toFixed(3);
    if(sl.items)dimv=Math.max(dimv,o);
    $("sl"+i).querySelector(".big").style.transform=`translateY(${((1-kin)*26).toFixed(1)}px)`;
    (sl.items||[]).forEach((it,j)=>{const g=$(`it${i}_${j}`);const k=ease(P(t,ta+.35+j*.45,ta+1.0+j*.45));g.style.opacity=k.toFixed(3);
      g.style.transformBox="fill-box";g.style.transformOrigin=it.dir==="down"?"50% 0%":"50% 100%";g.style.transform=sl.pair?`scale(${(.85+.15*k).toFixed(3)})`:`scaleY(${(.15+.85*k).toFixed(3)})`;});});
  $("dim").style.opacity=dimv.toFixed(3);
}
window.seek=seek;window.DUR=D.dur;
const ready=()=>{if(loaded>=D.frames.count){seek(0);window.READY=true;}else setTimeout(ready,50);};
document.fonts.ready.then(ready);
})();
