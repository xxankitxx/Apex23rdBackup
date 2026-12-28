import {spawn} from 'node:child_process';import fs from 'node:fs';
const W='D:/ApexOptions/research/ui30/agents/02_work/';
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--user-data-dir='+W+'prof','--remote-debugging-port=9802','--window-size=1536,900','--no-first-run','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let t;for(let i=0;i<40;i++){try{t=(await (await fetch('http://127.0.0.1:9802/json')).json()).find(x=>x.type==='page');if(t)break;}catch{}await sleep(300);}
const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let n=0;const p=new Map();ws.onmessage=m=>{const d=JSON.parse(m.data);if(p.has(d.id)){p.get(d.id)(d.result||d);p.delete(d.id);}};
const cmd=(method,params={})=>new Promise(r=>{p.set(++n,r);ws.send(JSON.stringify({id:n,method,params}));});
const ev=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});return r.result?.value??JSON.stringify(r.exceptionDetails||r).slice(0,400);};
const shot=async(f,full)=>{const r=await cmd('Page.captureScreenshot',{format:'jpeg',quality:60,captureBeyondViewport:!!full});fs.writeFileSync(W+f,Buffer.from(r.data,'base64'));};
await cmd('Page.enable');await cmd('Page.navigate',{url:process.argv[2]});for(let i=0;i<45;i++){await sleep(1000);if(await ev('typeof S!=="undefined"&&!!S&&!!S.now'))break;}await sleep(6000);console.log('S',await ev('S?JSON.stringify([S.mode,S.feed,S.phase,!!S.pos,S.now]):"null"'));
const LIST=`JSON.stringify([...document.querySelectorAll('main > section, main > details')].map(e=>{const s=getComputedStyle(e);return [e.id||e.className,e.hidden?'HIDDEN':Math.round(e.getBoundingClientRect().height),s.borderStyle.split(' ')[0],[...e.querySelectorAll('*')].filter(x=>{const c=getComputedStyle(x);return x.getClientRects().length&&(c.filter!=='none'||+c.opacity<.95)}).slice(0,6).map(x=>(x.id||String(x.className).slice(0,24))+':'+getComputedStyle(x).opacity+':'+getComputedStyle(x).filter).join(', ')]}))`;
console.log('STALE?',await ev('document.body.className+" | "+document.getElementById("stale").textContent'));
for(const r of JSON.parse(await ev(LIST)))console.log(JSON.stringify(r));
console.log('band',await ev('document.getElementById("posband").innerText.slice(0,900)'));
await shot(process.argv[3]+'_live.jpg');
// frozen: the gateway goes quiet, as a stall would do
await ev('live.at=Date.now()-1e7;Object.defineProperty(live,"at",{get:()=>Date.now()-9000,set(){}});checkStale();0');await sleep(1500);
console.log('--- after freeze',await ev('document.body.className+" | "+document.getElementById("stale").textContent'));
for(const r of JSON.parse(await ev(LIST)))console.log(JSON.stringify(r));
await shot(process.argv[3]+'_frozen.jpg');
ws.close();ch.kill();process.exit(0);
