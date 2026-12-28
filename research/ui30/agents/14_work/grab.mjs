import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/14_work',m=process.argv[2];
const kill=setTimeout(()=>{console.log('TIMEOUT');process.exit(1)},280000);
const c=await chrome(9814,W+'/prof_'+m); await fetch('http://127.0.0.1:8814/mode/'+m); await fetch('http://127.0.0.1:8814/restart');
await c.size(1366,768); await c.send('Page.navigate',{url:'http://127.0.0.1:8814/'}); await sleep(5000);
const open=['insDetails','insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers','insBasket','sessionRoom','sessionZones','sessionBreadth','sessionQueue','sessionRisk','sessionHealth','insLedger','insReview','insWatch','proofDetails'];
const t0=Date.now();let got=false,miss=0,n=0;
while(Date.now()-t0<150000){n++;
 const ok=await c.ev(`(()=>{for(const i of ${JSON.stringify(open)}){const e=document.getElementById(i);if(e)e.open=true;}return !!document.querySelector('#insCall .ins-call-badge')&&!!document.querySelector('#insReadout .ins-metrics')&&!document.getElementById('sessionEvidence').hidden&&!!document.querySelector('#sessionHealth table')&&document.getElementById('proofBody').textContent.length>200})()`);
 if(ok){got=true;if(Date.now()-t0>75000)break;}else miss++;
 await sleep(1000);}
console.log(m,'ok',got,'checks',n,'without a full panel',miss,await c.ev(`String(window.__packerr||'')+'|'+document.getElementById('insHeadline').textContent`));
const h=await c.ev(`(()=>{const d=document.documentElement.cloneNode(true);d.querySelectorAll('script').forEach(x=>x.remove());return '<!doctype html>'+d.outerHTML})()`);
fs.writeFileSync(`${W}/snap_${m}.html`,h);await c.close();clearTimeout(kill);process.exit(0);
