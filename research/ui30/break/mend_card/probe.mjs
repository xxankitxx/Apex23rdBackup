// What the score's view says and what the line says, second by second, across the pause of gap20.
import {open} from './cdp.mjs';
const p=await open([1366,768]);
await p.go('http://127.0.0.1:8871/?scenario='+(process.argv[2]||'gap20'));const t0=Date.now(),at=s=>p.sleep(Math.max(0,t0+s*1000-Date.now()));
for(let s=8;s<=44;s+=1.5){await at(s);console.log(s.toFixed(1),JSON.stringify(await p.js(`(()=>{const v=ApexInsights.view(),q=x=>document.querySelector(x)?.textContent;return [document.getElementById('clock')?.textContent,v.state,v.shown,v.answered,v.at&&new Date((v.at+19800)*1000).toISOString().slice(14,21),Math.round((v.ageMs||0)/100)/10,q('#liveCard .lc-total'),q('#liveCard .lc-note'),q('#liveCard .sct-since'),q('#liveCard .sct-ends'),q('#liveCard .sct-x1')];})()`)));}
p.close();
