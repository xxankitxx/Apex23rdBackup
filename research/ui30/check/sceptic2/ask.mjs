// Asks the installed test server for each second of forty.json, over the page's own websocket and file routes, and keeps what it sent.
//   node ask.mjs FROM TO          (rows of forty.json)   -> got_FROM.json
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
if(process.env.LOW)os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL);
const HERE=path.dirname(fileURLToPath(import.meta.url)),UI=path.resolve(HERE,'../..'),PORT=8851,base=`http://127.0.0.1:${PORT}`,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const [a,b]=process.argv.slice(2).map(Number),list=JSON.parse(fs.readFileSync(path.join(HERE,process.argv[4]||'forty.json'),'utf8')).slice(a,b),SC={apex:'full_apex',orb:'full_orb',loss:'full_loss',ce:'held_lose'};
const clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19),work=path.join(HERE,'run_ask'),began=Date.now();
const child=spawn(process.execPath,[path.join(UI,'rig/server.mjs'),'--port',PORT,'--work',work,'--static',path.join(UI,'build/static_before'),'--minutes','3'],{stdio:['ignore','pipe','pipe']});
let log='',ended=null;child.stdout.on('data',d=>log+=d);child.stderr.on('data',d=>log+=d);child.on('exit',c=>ended=c??'stopped');
for(let i=0;!log.includes('http://127')&&ended===null&&i<1200;i++)await sleep(25);
const out=[];
try{for(const x of list){
  const r=await fetch(`${base}/?`+new URLSearchParams({scenario:SC[x.tape],at:x.at,to:clock(x.t+60),warm:'0',observer:'0',loop:'0'}));await r.text();if(!r.ok)throw Error('page '+r.status+' '+log.slice(-400));
  // one publication over the websocket and the files that go with it: asked again until the server did not move on in between
  let got=[],files={},tries=0;const ws=new WebSocket(base.replace('http','ws')+'/ws/state');ws.onmessage=e=>{const m=JSON.parse(e.data);if(!m.hb)got.push(m);};
  for(;tries<12;tries++){
    for(let i=0;got.length<1&&i<400;i++)await sleep(5);const s=got.at(-1);
    await Promise.all(['agree','trade_card','side_watch','premium_hold','forecast_lab','indicators','nifty_breadth'].map(async n=>{const f=await fetch(`${base}/static/live/${n}_${PORT}.json`);files[n]=f.ok?await f.json():null;}));
    const z=await (await fetch(base+'/api/state')).json();if(z.published_s===s.published_s){got=[s];break;}got=[z];
  }
  ws.close();out.push({...x,s:got[0],n:tries,files});
}}catch(e){console.log('STOPPED',e.stack);}
finally{child.kill();for(let i=0;ended===null&&i<100;i++)await sleep(25);await sleep(150);fs.rmSync(work,{recursive:true,force:true});}
fs.writeFileSync(path.join(HERE,`got_${process.argv[4]?'x':''}${a}.json`),JSON.stringify(out));
console.log(out.length,'seconds kept in',((Date.now()-began)/1000).toFixed(0),'s; server ended',ended,'; log lines with an error:',log.split('\n').filter(l=>/error|fail/i.test(l)).length);
console.log(out.map(o=>`${o.tape}@${o.at}>${clock(o.s.published_s)}${o.s.published_s%1?'.5':''} ${o.s.pos?o.s.pos.strike+o.s.pos.rr:'flat'}`).join(' | '));
