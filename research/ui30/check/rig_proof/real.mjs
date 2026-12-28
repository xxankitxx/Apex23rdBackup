// One short run in real time with the observer worker on: the parts of the rig that lockstep leaves out.
//   node real.mjs --rig ../../rig [--tape DIR] [--secs 14]
import path from 'node:path';import fs from 'node:fs';import {spawn} from 'node:child_process';import {HERE,ROOT,clock} from './rigrun.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},RIG=path.resolve(HERE,arg('rig')),PORT=8851,work=path.join(HERE,'run_real'),base=`http://127.0.0.1:${PORT}`,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const child=spawn(process.execPath,[path.join(RIG,'server.mjs'),'--port',PORT,'--work',work,'--static',path.join(ROOT,'research/ui30/build/static_before'),'--scenario','held_win','--warm','40','--minutes','1',...(arg('tape')?['--tape',path.resolve(HERE,arg('tape'))]:[])],{stdio:['ignore','pipe','pipe']});
let log='',ended=null;child.stdout.on('data',d=>log+=d);child.stderr.on('data',d=>log+=d);child.on('exit',c=>ended=c??'stopped');
for(let i=0;!log.includes('http://127')&&ended===null&&i<800;i++)await sleep(25);
const get=async(p,f='json')=>{const r=await fetch(base+p);return {code:r.status,head:r.headers,body:r.ok?await r[f]():null};};
try{
  await sleep(6000);
  const page=await get('/?scenario=held_win&warm=40','text');console.log('page',page.code,page.body.length,'letters, the rig script is in it:',page.body.includes('window.__rig='),'reloads at the end:',page.body.includes('location.reload'));
  const n={state:0,hb:0,ticks:0},last={};
  for(const k of ['state','ticks']){const w=new WebSocket(base.replace('http','ws')+'/ws/'+k);w.onmessage=e=>{const m=JSON.parse(e.data);if(m.hb)n.hb++;else{n[k]++;last[k]=m;}};}
  await sleep(Number(arg('secs',14))*1000);
  const s=last.state;console.log(`websocket: ${n.state} publications, ${n.hb} heartbeats, ${n.ticks} tick messages; last ${clock(s.published_s)} held ${s.pos?.key} side now ${s.voice?.now?.side}/${s.voice?.now?.score} conditions ${s.voice?.hold?.cond?.score}`);
  const rig=await get('/rig');console.log('/rig',rig.code,Object.keys(rig.body.scenarios).length,'scenarios, running',rig.body.running.name,rig.body.running.clock);
  for(const f of ['side_watch','premium_hold','forecast_lab','indicators','nifty_breadth','agree','trade_card','shadow_books','money_map']){const r=await get(`/static/live/${f}_${PORT}.json`);let disk=null;try{disk=JSON.parse(fs.readFileSync(path.join(work,String(PORT),'live',`${f}_${PORT}.json`),'utf8'));}catch{}console.log(' ',f.padEnd(14),r.code,'on disk:',!!disk);}
  let e=null;for(let i=0;i<20&&!e;i++){const r=await get('/api/evidence');if(r.body)e=r;else{console.log('  evidence',r.code,r.head.get('x-apex-observer'));await sleep(1000);}}
  if(e){const c=e.body.call??e.body.reading?.call??null;console.log('/api/evidence',e.code,e.head.get('x-apex-observer'),'top keys',Object.keys(e.body).join(' ').slice(0,400));fs.writeFileSync(path.join(work,'../real_evidence.json'),JSON.stringify(e.body));}
  console.log('ended early:',ended);
}finally{child.kill();for(let i=0;ended===null&&i<80;i++)await sleep(25);await sleep(300);fs.rmSync(work,{recursive:true,force:true});}
console.log('server window:\n'+log.split('\n').slice(0,14).join('\n'));process.exit(0);
