// The REAL test server after the forecast repair: seconds in which the tape itself still holds one contract twice, and every scenario once.
import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';import {raw,feed,clock,hms} from './feed.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)),UI=path.resolve(HERE,'../..'),PORT=8851,base=`http://127.0.0.1:${PORT}`,sleep=ms=>new Promise(r=>setTimeout(r,ms)),SC={apex:'full_apex',orb:'held_win',loss:'full_loss',ce:'held_lose'};
const twice=f=>{const k=(f?.rows||[]).map(r=>r.strike+r.side);return k.length-new Set(k).size;},pick=[];
for(const [tape,a,b] of [['apex','09:36:30','09:38:00'],['orb','10:00:10','10:02:00'],['loss','11:08:30','11:10:00'],['ce','12:05:30','12:07:00']]){let k=0;for(const r of raw(tape,hms(a),hms(b)))if(r.t%1===0&&twice(r.s.forecast)&&k<2&&(!k||r.t-pick.at(-1).t>20)){pick.push({tape,t:r.t,held:!!r.s.pos});k++;}}
console.log('seconds with a contract twice on the tape',pick.map(x=>x.tape+' '+clock(x.t)+(x.held?' held':'')).join(', '));
const child=spawn(process.execPath,[path.join(UI,'rig/server.mjs'),'--port',PORT,'--work',path.join(HERE,'run'),'--static',path.join(UI,'build/static_before'),'--minutes','9'],{stdio:['ignore','pipe','pipe']});
let log='',ended=null;child.stdout.on('data',d=>log+=d);child.stderr.on('data',d=>log+=d);child.on('exit',c=>ended=c??'stopped');
for(let i=0;!log.includes('http://127')&&ended===null&&i<2400;i++)await sleep(25);
const get=async p=>{const r=await fetch(base+p);return r.ok?r.json():null;};
try{
  for(const x of pick){const q=new URLSearchParams({scenario:SC[x.tape],at:clock(x.t),to:clock(x.t+40),warm:'0',observer:'0',loop:'0'});await (await fetch(base+'/?'+q)).text();const s=await get('/api/state');let mine=null;for(const r of feed(x.tape,s.published_s-.01,s.published_s+.01))mine=r;
    console.log(x.tape,clock(s.published_s),'doubles',twice(s.forecast),'lines',s.forecast.rows.length,'near',s.forecast.near.length,s.pos?'held '+s.forecast.rows.filter(r=>r.strike===s.pos.strike&&r.side===s.pos.rr).length+' line for the contract':'flat','| same as my own reading of the tape:',JSON.stringify(mine?.s.forecast)===JSON.stringify(s.forecast));}
  const {SCENARIOS}=await import('../../rig/scenarios.mjs').then(m=>({SCENARIOS:m.default??m.SCENARIOS??m.scenarios})),names=Array.isArray(SCENARIOS)?SCENARIOS.map(x=>x.id??x.name):Object.keys(SCENARIOS||{});
  for(const n of names){const r=await fetch(`${base}/?scenario=${n}&warm=0&observer=0`),html=await r.text(),s=await get('/api/state').catch(()=>null);console.log('scenario',n.padEnd(16),r.status,html.length,'bytes',s?`${s.now} ${s.pos?'held':s.pos_pending?'pending':'flat'} doubles ${twice(s.forecast)}`:'no publication');}
}catch(e){console.log('STOPPED',e.message);}finally{child.kill();for(let i=0;ended===null&&i<80;i++)await sleep(25);await sleep(300);fs.rmSync(path.join(HERE,'run'),{recursive:true,force:true});}
console.log('server ended',ended,'| lines with an error:',log.split('\n').filter(l=>/error|fail|TypeError/i.test(l)).slice(0,5));
