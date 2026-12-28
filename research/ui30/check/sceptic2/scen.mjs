// Every scenario of the installed test server once (no browser, no observer): answer, position, forecasts, chance, trade card, and the faults while they run.
//   node scen.mjs [FROM TO]     (gap20 is watched for half a minute: price OLD while the feed is silent, fresh as soon as quotes come again)
import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';import {SCENARIOS} from '../../rig/scenarios.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)),UI=path.resolve(HERE,'../..'),PORT=8851,base=`http://127.0.0.1:${PORT}`,sleep=ms=>new Promise(r=>setTimeout(r,ms)),work=path.join(HERE,'run_scen');
const names=Object.keys(SCENARIOS).slice(+(process.argv[2]||0),+(process.argv[3]||99));
const child=spawn(process.execPath,[path.join(UI,'rig/server.mjs'),'--port',PORT,'--work',work,'--static',path.join(UI,'build/static_before'),'--minutes','3'],{stdio:['ignore','pipe','pipe']});
let log='',ended=null;child.stdout.on('data',d=>log+=d);child.stderr.on('data',d=>log+=d);child.on('exit',c=>ended=c??'stopped');
for(let i=0;!log.includes('http://127')&&ended===null&&i<2400;i++)await sleep(25);
const get=async p=>{const r=await fetch(base+p);return r.ok?r.json():null;},line=async()=>{const s=await get('/api/state'),c=await get(`/static/live/trade_card_${PORT}.json`),w=s?.pos?.win_chance,h=c?.headline;
  return `${s?.now?.slice(11)} ${s?.pos?s.pos.src+' '+s.pos.strike+s.pos.rr:s?.pos_pending?'PENDING':'flat'} | lines ${s?.forecast?.rows.length}+${s?.forecast?.near?.length} | guard ${s?.blackout?.on?s.blackout.why.slice(0,22)+(s.blackout.exits_ok?' exits allowed':' exits held back'):'off'} price ${s?.pos?(s.pos.mark_stale?'OLD':'fresh')+' '+s.pos.last:''} | chance ${w?`${w.source} ${w.p_show??''} ${w.book_won??'-'}/${w.book_n??'-'} ${w.reason||''}`:'none'} | card ${h?(h.net_odds?'pair ':'old ')+(h.net_odds?.source||h.chance_source):c?'flat card':'no file'}`;};
try{for(const n of names){const c=SCENARIOS[n],at=c.fault?{after:'1'}:{};const r=await fetch(`${base}/?`+new URLSearchParams({scenario:n,warm:'0',observer:'0',loop:'0',...at}));await r.text();await sleep(500);
  console.log(n.padEnd(13),r.status,await line());
  if(c.fault==='gap'){await sleep(3500);console.log('   4 s later  ',await line());if(c.secs>3){await sleep(4000);console.log('   8 s later  ',await line());if(n==='gap20'){for(const w of [12000,3000,6000]){await sleep(w);console.log('   '+w/1000+' s on      ',await line());}}}}
}}catch(e){console.log('STOPPED',e.message);}finally{child.kill();for(let i=0;ended===null&&i<100;i++)await sleep(25);await sleep(200);fs.rmSync(work,{recursive:true,force:true});}
console.log('server ended',ended,'| lines with an error:',log.split('\n').filter(l=>/error|fail/i.test(l)).slice(0,5));
