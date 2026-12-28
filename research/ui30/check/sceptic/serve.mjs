// Asks the REAL installed test server for each second of sample.json (its own window, no history, no observer) and keeps what it sent.
//   node serve.mjs [sample.json] [served.json]
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),UI=path.resolve(HERE,'../..'),PORT=8851,base=`http://127.0.0.1:${PORT}`,sleep=ms=>new Promise(r=>setTimeout(r,ms));
if(!process.env.NORMAL)os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL);
const list=JSON.parse(fs.readFileSync(path.join(HERE,process.argv[2]||'sample.json'),'utf8')),SC={apex:'full_apex',orb:'held_win',loss:'full_loss',ce:'held_lose'};
const child=spawn(process.execPath,[path.join(UI,'rig/server.mjs'),'--port',PORT,'--work',path.join(HERE,'run'),'--static',path.join(UI,'build/static_before'),'--minutes','9'],{stdio:['ignore','pipe','pipe']});
let log='';child.stdout.on('data',d=>log+=d);child.stderr.on('data',d=>log+=d);let ended=null;child.on('exit',c=>ended=c??'stopped');
for(let i=0;!log.includes('http://127')&&ended===null&&i<800;i++)await sleep(25);
const clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19),out=[];
const get=async p=>{const r=await fetch(base+p);return r.ok?await r.json():null;};
try{
  for(const x of list){
    const to=clock(x.t+40),q=new URLSearchParams({scenario:SC[x.tape],at:x.at,to,warm:'0',observer:'0',loop:'0',...(x.extra||{})});
    const r=await fetch(base+'/?'+q);await r.text();if(!r.ok)throw Error('page '+r.status+log);
    const s=await get('/api/state'),files={};
    for(const n of ['nifty_breadth','agree','trade_card','side_watch','premium_hold','forecast_lab','indicators','money_map','shadow_books'])files[n]=await get(`/static/live/${n}_${PORT}.json`);
    const s2=await get('/api/state');                      // the publication may have moved on while the files were read
    out.push({...x,s,files,published_after:s2.published_s});
  }
}finally{child.kill();for(let i=0;ended===null&&i<80;i++)await sleep(25);await sleep(200);fs.rmSync(path.join(HERE,'run'),{recursive:true,force:true});}
fs.writeFileSync(path.join(HERE,process.argv[3]||'served.json'),JSON.stringify(out));
console.log(out.length,'seconds kept',(fs.statSync(path.join(HERE,process.argv[3]||'served.json')).size/1e6).toFixed(1),'MB','ended',ended);
console.log(out.map(o=>`${o.tape}@${o.at} pub ${clock(o.s.published_s)}.${String(Math.round(o.s.published_s%1*10))} ${o.s.pos?'held '+o.s.pos.strike+o.s.pos.rr:'flat'}${o.published_after!==o.s.published_s?' (moved on)':''}`).join('\n'));
console.log(log.split('\n').filter(l=>/error|fail/i.test(l)).slice(0,5));
