// The observer worker, old files against new, on the same recorded publications. Counts rows, bytes, processor time and memory.
//   node obs_cmp.mjs NAME DIR(with session_evidence.cjs and static/) OUT TAPE FROM TO [EXISTING_CURRENT_JSON]
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {spawn} from 'node:child_process';
import {patch} from '../../rig/patch.mjs';import {Minutes} from '../../rig/minute.mjs';
const [,,NAME,DIR,OUT,TAPE,FROM,TO]=process.argv,ROOT='D:/ApexOptions',T=path.join(ROOT,'research/ui30/rig/tape',TAPE);
const head=JSON.parse(fs.readFileSync(path.join(T,'head.json'),'utf8')),hms=x=>Date.parse(head.day+'T'+x+'+05:30')/1000;
const EV=path.join(OUT,NAME,'evidence'),LIVE=path.join(OUT,NAME,'live');fs.rmSync(path.join(OUT,NAME),{recursive:true,force:true});fs.mkdirSync(EV,{recursive:true});fs.mkdirSync(LIVE,{recursive:true});
const late=Object.fromEntries(['indicators','premium_hold','side_watch','forecast_lab','money_map'].map(n=>{try{return [n,JSON.parse(fs.readFileSync(path.join(ROOT,'apex/static/live',n+'.json'),'utf8'))];}catch{return [n,null];}}));
const M=new Minutes(ROOT,head.day,late);
const shim=path.join(OUT,NAME,'shim.cjs');
fs.writeFileSync(shim,fs.readFileSync(path.join(ROOT,'research/ui30/rig/observer_shim.cjs'),'utf8')+`
process.on('exit',()=>{const c=process.cpuUsage(),m=process.memoryUsage();require('node:fs').writeFileSync(${JSON.stringify(path.join(OUT,NAME,'use.json'))},JSON.stringify({user_s:c.user/1e6,sys_s:c.system/1e6,heap_mb:m.heapUsed/1e6,rss_mb:m.rss/1e6}));});`);
const t00=performance.now();
const p=spawn(process.execPath,['--require',shim,'--max-old-space-size=96',path.join(DIR,'session_evidence.cjs'),EV,LIVE,'_9466'],{stdio:['pipe','pipe',fs.openSync(path.join(OUT,NAME,'err.log'),'w')],env:{SystemRoot:process.env.SystemRoot,PATH:process.env.PATH,TEMP:process.env.TEMP,APEX_OBSERVER_NS:'1766554443000000000',APEX_GATEWAY_BUILD_ID:'k6test'}});
let buf='',waiting=[];p.stdout.on('data',d=>{buf+=d;let i;while((i=buf.indexOf('\n'))>=0){buf=buf.slice(i+1);waiting.shift()?.();}});p.on('exit',()=>{for(const w of waiting)w();waiting=[];});
const line=x=>new Promise(ok=>{waiting.push(ok);p.stdin.write(x+'\n');});
let s=null,f={},wrote={},seq=0,n=0,held=0,first=null,slow=[];const a=hms(FROM),b=hms(TO);
for(const [m0,name] of head.minutes){if(m0>=b||m0+60<=a)continue;
  for(const l of zlib.gunzipSync(fs.readFileSync(path.join(T,name+'.gz'))).toString('utf8').split('\n')){if(!l)continue;const r=JSON.parse(l);
    if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}
    if(r.t<a||r.t>=b)continue;
    const files={...f,side_watch:M.side_watch(r.t,0),premium_hold:M.premium_hold(r.t,0),forecast_lab:Math.floor(r.t)%15===0?M.forecast_lab(r.t,0):wrote.forecast_lab};
    for(const k in files)if(files[k]&&wrote[k]!==files[k]){wrote[k]=files[k];fs.writeFileSync(path.join(LIVE,k+'_9466.json'),JSON.stringify(files[k]));}
    p.stdin.write(`clock\t${r.t+.02}\t1\n`);const q=M.publication(s,r.t);seq+=2;const t1=performance.now();await line(seq+'\t'+JSON.stringify(q));const dt=performance.now()-t1;
    if(first===null)first=performance.now()-t00;slow.push(dt);n++;if(q.pos)held++;}}
p.stdin.end();await new Promise(r=>p.exitCode!==null?r():p.on('exit',r));
const day=fs.readFileSync(path.join(EV,head.day+'.jsonl'),'utf8').split('\n').filter(Boolean),rows=day.map(x=>[x.length,JSON.parse(x)]);
const avg=x=>x.length?Math.round(x.reduce((q,w)=>q+w,0)/x.length):null;slow.sort((x,y)=>x-y);
const u=JSON.parse(fs.readFileSync(path.join(OUT,NAME,'use.json'),'utf8'));
console.log(JSON.stringify({NAME,publications:n,held,rows:rows.length,bytes_a_row_flat:avg(rows.filter(r=>!r[1].trade).map(r=>r[0])),bytes_a_row_held:avg(rows.filter(r=>r[1].trade).map(r=>r[0])),max_row:Math.max(...rows.map(r=>r[0])),
  mb:+(rows.reduce((q,r)=>q+r[0]+1,0)/1e6).toFixed(2),current_json:fs.statSync(path.join(EV,'current.json')).size,ms_a_publication:{median:+slow[slow.length>>1].toFixed(1),p95:+slow[Math.floor(slow.length*.95)].toFixed(1),max:+slow.at(-1).toFixed(0)},
  first_answer_ms:Math.round(first),cpu_s:+(u.user_s+u.sys_s).toFixed(1),cpu_ms_a_publication:+((u.user_s+u.sys_s)*1000/n).toFixed(1),heap_mb:+u.heap_mb.toFixed(0),rss_mb:+u.rss_mb.toFixed(0)}));
const K=x=>Object.keys(x).join(',');const seenK=new Map();for(const [,r] of rows)for(const k of Object.keys(r))seenK.set(k,(seenK.get(k)||0)+1);
console.log(NAME,'row fields',[...seenK].map(([k,c])=>k+':'+c).join(' '));
