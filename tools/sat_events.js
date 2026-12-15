// Liest die Ereignisse (window.EV) einer Satisfying-Seite aus. Aufruf: node tools/sat_events.js <html> <out.json>
const {chromium}=require('playwright');(async()=>{const [h,o]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+require('path').resolve(h));await p.waitForFunction('window.READY',null,{timeout:300000});
require('fs').writeFileSync(o,JSON.stringify(await p.evaluate(()=>window.EV||[])));await b.close();})();
