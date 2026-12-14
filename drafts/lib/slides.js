/* PRÄSENTATIONS-Wissensteil (Teil 1): echte 3D-Aufnahmen (Bildfolge) + edle Keynote-Folien.
   Erwartet window.PW/PP (Lehrer-Wörter/Satzanfänge) und window.DSPEC:
   {off, dur, topic, frames:{dir,count}, map:[[t0,t1,f0,f1],…], dim:[[t0,t1,stärke],…],
    slides:[{s:satz, kind:"title"|"rule"|"step"|"final", title, big, sub, cmp, icon, step:"1/4", bar:0..1}]} */
(function(){
const D=window.DSPEC,OFF=D.off||.2,W=window.PW.map(([w,a,b])=>[w,a+OFF,b+OFF]),PP=window.PP.map(x=>x+OFF);
document.head.insertAdjacentHTML("beforeend",`<style>
@font-face{font-family:"Inter";src:url("../materials/fonts/Inter-latin-var.woff2") format("woff2");font-weight:100 900;font-display:block}
@font-face{font-family:"ISerif";src:url("../materials/fonts/InstrumentSerif-italic.woff2") format("woff2");font-style:italic;font-display:block}
html,body{margin:0;background:#000;overflow:hidden}
#st{position:relative;width:1080px;height:1920px;font-family:"Inter";color:#fff;overflow:hidden;background:#000}
canvas{position:absolute;inset:0}
#shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.85) 0%,rgba(0,0,0,.35) 38%,rgba(0,0,0,.15) 60%,rgba(0,0,0,.6) 100%)}
#dim{position:absolute;inset:0;background:#000;opacity:0}
.topic{position:absolute;left:70px;top:240px;font-size:20px;font-weight:600;letter-spacing:.3em;color:rgba(255,255,255,.7)}
.stepc{position:absolute;right:70px;top:240px;font-size:20px;font-weight:600;letter-spacing:.2em;color:rgba(255,255,255,.7);font-variant-numeric:tabular-nums}
.slide{position:absolute;left:70px;right:70px;top:300px;opacity:0}
.slide .t{font-size:30px;font-weight:600;letter-spacing:-.3px;color:rgba(255,255,255,.75)}
.slide .b{font-size:150px;font-weight:800;letter-spacing:-6px;line-height:1;margin-top:14px;text-shadow:0 0 40px rgba(255,255,255,.25)}
.slide .b em{font-family:"ISerif";font-weight:400;font-style:italic;letter-spacing:-1px}
.slide .s{font-size:34px;font-weight:500;color:rgba(255,255,255,.85);margin-top:16px;line-height:1.25}
.cmp{display:flex;align-items:center;gap:22px;margin-top:30px;padding:18px 22px;border-radius:18px;background:rgba(10,10,10,.6);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(12px);width:max-content}
.cmp svg{width:70px;height:70px}
.cmp span{font-size:30px;font-weight:600;letter-spacing:.02em}
.bar{margin-top:28px;height:6px;border-radius:3px;background:rgba(255,255,255,.15);width:100%;position:relative}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:#fff;box-shadow:0 0 16px rgba(255,255,255,.6)}
.sub{position:absolute;left:80px;right:80px;top:1330px;text-align:center;font-size:44px;font-weight:600;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,.9),0 0 2px #000}
</style>`);
const ICON={
 rice:'<ellipse cx="35" cy="35" rx="11" ry="24" transform="rotate(30 35 35)"/>',
 bottle:'<path d="M29 8h12v10l6 8v38H23V26l6-8z"/><path d="M23 36h24"/>',
 giraffe:'<path d="M20 64V40l6-6V14l-4-6h10l4 8v18l10 4v26M30 64V44M44 64V44"/>',
 tower:'<path d="M26 64V20l9-12 9 12v44zM22 64h26M31 30h8M31 42h8M31 54h8M35 8V2"/>',
 mug:'<path d="M14 22h32v30a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8z"/><path d="M46 28h6a6 6 0 0 1 0 14h-6"/>',
 statue:'<path d="M35 6l3 8-3 4-3-4zM30 18h10v18l-3 4v18h-4V40l-3-4zM24 58h22v6H24zM40 20l8-10"/>',
 space:'<path d="M6 50q29-30 58 0"/><circle cx="35" cy="22" r="4"/><path d="M35 26v14"/><text x="35" y="66" font-size="11" text-anchor="middle" fill="#fff" stroke="none">100 km</text>',
 moon:'<path d="M44 12a24 24 0 1 0 14 36A20 20 0 0 1 44 12z"/>',
 pencil:'<path d="M14 56l6-16L46 14l10 10-26 26zM20 40l10 10M14 56l10-4"/>',
 diamond:'<path d="M20 14h30l12 14-27 32L8 28zM8 28h54M28 14l-6 14 13 32 13-32-6-14"/>',
 depth:'<path d="M35 6v52M25 48l10 12 10-12"/><path d="M10 14h50" stroke-dasharray="4 4"/>',
 gauge:'<path d="M10 50a25 25 0 0 1 50 0"/><path d="M35 50l14-16"/><circle cx="35" cy="50" r="3"/>',
 fire:'<path d="M35 6c6 12 18 18 18 34a18 18 0 0 1-36 0c0-10 6-14 8-22 4 6 6 8 10 8 0-8 0-14 0-20z"/>',
 paper:'<path d="M18 8h26l10 10v44H18z"/><path d="M44 8v10h10"/>',
 domino:'<rect x="24" y="6" width="22" height="58" rx="3"/><path d="M24 35h22"/><circle cx="35" cy="20" r="3"/><circle cx="35" cy="50" r="3"/>',
};
const SH={domino:'<rect x="24" y="2" width="22" height="68" rx="3" fill="#F2F2F2" stroke="none"/><circle cx="35" cy="18" r="3.5" fill="#222"/><circle cx="35" cy="52" r="3.5" fill="#222"/><path d="M24 35h22" stroke="#222" stroke-width="2"/>',
 stack:'<rect x="14" y="2" width="42" height="68" rx="2" fill="#F2F2F2" stroke="none"/><path d="M14 14h42M14 26h42M14 38h42M14 50h42M14 62h42" stroke="#bbb" stroke-width="1"/>'};
function scaleSvg(sc,i){const H=300,mx=Math.max(...sc.map(x=>x[1]));let x=40;const parts=sc.map(([k,h,l],j)=>{const hh=Math.max(14,H*h/mx);const w=hh;const g=`<g transform="translate(${x},${330-hh}) scale(${(hh/70).toFixed(3)})" class="sc${j}">${SH[k]||ICON[k]||""}</g><text x="${x+w/2}" y="380" font-size="26" fill="rgba(255,255,255,.88)" stroke="none" text-anchor="middle" font-family="Inter" font-weight="600">${l}</text>`;x+=Math.max(w,180)+70;return g;});
  return `<svg class="scale" id="scl${i}" viewBox="0 0 940 400" width="940" height="400" style="margin-top:26px" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><line x1="20" y1="332" x2="920" y2="332" stroke="rgba(255,255,255,.5)" stroke-width="2"/>${parts.join("")}</svg>`;}
const icon=k=>k?`<svg viewBox="0 0 70 70" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">${ICON[k]||""}</svg>`:"";
document.body.insertAdjacentHTML("afterbegin",`<div id="st"><canvas id="cv" width="1080" height="1920"></canvas><div id="shade"></div><div id="dim"></div>
<div class="topic" id="topic">${D.topic||""}</div><div class="stepc" id="stepc"></div>
${D.slides.map((s,i)=>`<div class="slide" id="sl${i}">${s.title?`<div class="t">${s.title}</div>`:""}${s.big?`<div class="b">${s.big}</div>`:""}${s.sub?`<div class="s">${s.sub}</div>`:""}${s.cmp?`<div class="cmp">${icon(s.icon)}<span>${s.cmp}</span></div>`:""}${s.bar!=null?`<div class="bar"><i id="bar${i}"></i></div>`:""}${s.scale?scaleSvg(s.scale,i):""}</div>`).join("")}
<div class="sub" id="sub"></div></div>`);
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),P=(t,a,b)=>clamp((t-a)/(b-a)),ease=u=>u*u*(3-2*u),$=id=>document.getElementById(id);
/* Bildfolge vorladen */
const IM=[];let loaded=0;for(let i=1;i<=D.frames.count;i++){const im=new Image();im.onload=()=>loaded++;im.onerror=()=>loaded++;im.src=`${D.frames.dir}/f_${String(i).padStart(4,"0")}.png`;IM.push(im);}
const cv=$("cv"),cx=cv.getContext("2d");
const frameAt=t=>{for(const [t0,t1,f0,f1] of D.map)if(t>=t0&&t<t1)return Math.round(f0+(f1-f0)*P(t,t0,t1));const L=D.map[D.map.length-1];return t<D.map[0][0]?D.map[0][2]:L[3];};
const sentOf=t=>{let k=-1;PP.forEach((p,i)=>{if(t>=p-.05)k=i;});return k;};
function seek(t){
  const f=clamp(frameAt(t),1,D.frames.count);const im=IM[f-1];
  const z=1.04+.03*Math.sin(t*.35);cx.setTransform(1,0,0,1,0,0);cx.fillStyle="#000";cx.fillRect(0,0,1080,1920);
  if(im&&im.complete){const w=1080*z,h=1920*z;cx.drawImage(im,(1080-w)/2+Math.sin(t*.4)*10,(1920-h)/2+Math.cos(t*.3)*8,w,h);}
  let dm=0;(D.dim||[]).forEach(([a,b,k])=>{dm=Math.max(dm,k*clamp(Math.min(P(t,a,a+.4),1-P(t,b-.4,b))));});$("dim").style.opacity=dm.toFixed(3);
  const s=sentOf(t);const a=PP[s]??0,b=PP[s+1]??1e9;
  $("sub").textContent=s<0?"":W.filter(w=>w[1]>=a-.05&&w[1]<b-.05&&w[1]<=t+.05).map(w=>w[0]).join(" ");
  $("topic").style.opacity=P(t,.1,.6);
  D.slides.forEach((sl,i)=>{const ta=PP[sl.s]??0,tb=(sl.until!=null?PP[sl.until]:PP[sl.s+1])??D.dur;const k=ease(P(t,ta+.05,ta+.45))*(1-ease(P(t,tb-.3,tb)));
    const e=$("sl"+i);e.style.opacity=k.toFixed(3);e.style.transform=`translateY(${((1-ease(P(t,ta+.05,ta+.45)))*30).toFixed(1)}px)`;
    if(sl.bar!=null)$("bar"+i).style.width=(100*sl.bar*ease(P(t,ta+.3,ta+1.2))).toFixed(1)+"%";
    if(k>.5&&sl.step)$("stepc").textContent=sl.step;});
  $("stepc").style.opacity=D.slides.some((sl,i)=>sl.step&&+$("sl"+i).style.opacity>.5)?1:0;
}
window.seek=seek;window.DUR=D.dur;
const ready=()=>{if(loaded>=D.frames.count){seek(0);window.READY=true;}else setTimeout(ready,50);};
document.fonts.ready.then(ready);
})();
