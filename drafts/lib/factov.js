/* Transparentes Doku-Overlay für den schnellen Wissensteil (Teil 1).
   Erwartet window.PW (Lehrer-Wörter [[w,start,ende]]), window.PP (Satzanfänge) und window.FSPEC:
   {off, dur, src, big:{text,label,at,until}, rows:[[name,wert,wortIndex,hot?]], note:[text,wortIndex], tableFrom:wortIndex} */
(function(){
const F=window.FSPEC,OFF=F.off||0.15,W=window.PW.map(([w,a,b])=>[w,a+OFF,b+OFF]),PP=window.PP.map(x=>x+OFF);
document.head.insertAdjacentHTML("beforeend",`<style>
@font-face{font-family:"Inter";src:url("../materials/fonts/Inter-latin-var.woff2") format("woff2");font-weight:100 900;font-display:block}
html,body{margin:0;background:transparent;overflow:hidden}
#st{position:relative;width:1080px;height:1920px;font-family:"Inter";color:#fff}
.sub{position:absolute;left:80px;right:80px;top:1330px;text-align:center;font-size:46px;font-weight:600;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,.9),0 0 2px #000}
.src{position:absolute;left:60px;top:250px;font-size:20px;font-weight:600;letter-spacing:.12em;color:rgba(255,255,255,.88);text-shadow:0 1px 6px rgba(0,0,0,.85)}
.big{position:absolute;left:0;right:0;top:330px;text-align:center;font-size:150px;font-weight:800;letter-spacing:-5px;text-shadow:0 6px 30px rgba(0,0,0,.6)}
.bigl{position:absolute;left:0;right:0;top:520px;text-align:center;font-size:24px;font-weight:600;letter-spacing:.3em;color:rgba(255,255,255,.88);text-shadow:0 1px 8px rgba(0,0,0,.8)}
.tab{position:absolute;left:110px;right:110px;top:300px;padding:26px 34px;background:rgba(8,8,8,.62);backdrop-filter:blur(8px);border-radius:18px;border:1px solid rgba(255,255,255,.22)}
.row{display:flex;justify-content:space-between;font-size:44px;font-weight:600;padding:6px 0;font-variant-numeric:tabular-nums}
.row .n{color:rgba(255,255,255,.62);font-weight:500}
.row.hot{font-size:60px;font-weight:800}
.es{font-size:24px;letter-spacing:.14em;color:rgba(255,255,255,.82);margin-top:10px;font-weight:600}
</style>`);
document.body.insertAdjacentHTML("afterbegin",`<div id="st"><div class="src" id="src"></div><div class="big" id="big"></div><div class="bigl" id="bigl"></div>
<div class="tab" id="tab">${(F.rows||[]).map((r,i)=>`<div class="row${r[3]?" hot":""}" id="r${i}"><span class="n">${r[0]}</span><span>${r[1]}</span></div>`).join("")}${F.note?`<div class="es" id="es">${F.note[0]}</div>`:""}</div>
<div class="sub" id="sub"></div></div>`);
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),P=(t,a,b)=>clamp((t-a)/(b-a)),$=id=>document.getElementById(id),at=k=>W[Math.min(k,W.length-1)][1];
$("src").textContent=F.src||"";if(F.big){$("big").textContent=F.big.text;$("bigl").textContent=F.big.label||"";}
const sentOf=t=>{let k=-1;PP.forEach((p,i)=>{if(t>=p-.05)k=i;});return k;};
function pop(el,t,a){const k=P(t,a,a+.18);el.style.opacity=k.toFixed(3);el.style.transform=`scale(${(1.25-.25*k).toFixed(3)})`;}
function seek(t){
  const s=sentOf(t);const a=PP[s]??0,b=PP[s+1]??1e9;
  $("sub").textContent=s<0?"":W.filter(w=>w[1]>=a-.05&&w[1]<b-.05&&w[1]<=t+.05).map(w=>w[0]).join(" ");
  $("src").style.opacity=(P(t,.1,.35)*(1-P(t,2.2,2.5))).toFixed(3);
  const tf=F.tableFrom!=null?at(F.tableFrom)-.05:0;
  if(F.big){const on=t>=at(F.big.at)&&t<at(F.big.until)-.05;pop($("big"),t,at(F.big.at));if(!on)$("big").style.opacity=0;$("bigl").style.opacity=on?P(t,at(F.big.at),at(F.big.at)+.2):0;}
  $("tab").style.opacity=(F.rows&&F.rows.length&&t>=tf)?1:0;
  (F.rows||[]).forEach((r,i)=>pop($("r"+i),t,at(r[2])));
  if(F.note)$("es").style.opacity=P(t,at(F.note[1]),at(F.note[1])+.15).toFixed(3);
}
window.seek=seek;window.DUR=F.dur;document.fonts.ready.then(()=>{seek(0);window.READY=true;});
})();
