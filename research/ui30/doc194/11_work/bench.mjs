// node bench.mjs extract TAPE FROM TO OUT   |   node bench.mjs run OUT old|new WORK
import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {createHash} from 'node:crypto';
const [mode,...q]=process.argv.slice(2),here=path.resolve('research/ui30/doc194/11_work');
if(mode==='extract'){
  const {tape}=await import('./fields.mjs');const T=tape(q[0]),d=T.head.day||'2026-12-24',at=x=>Date.parse(d+'T'+x+'+05:30')/1000;
  const out=fs.openSync(q[3],'w');let n=0,b=0;
  for(const r of T.rows)if(r.t>=at(q[1])&&r.t<=at(q[2])){const l=JSON.stringify({t:r.t,s:r.s,f:r.f})+'\n';b+=l.length;n++;fs.writeSync(out,l);}
  console.log(n,'publications',(b/1e6).toFixed(0)+' MB',T.head.trades?.map(t=>[t.key,t.src,t.trigger_t,t.t_in,t.t_out].join(' ')));process.exit();
}
const [file,which,work]=q,live=path.join(work,'live_'+which),ev=path.join(work,'ev_'+which);
for(const d of [live,ev]){fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true});}
const p=spawn(process.execPath,['--max-old-space-size=96','--require',path.resolve('research/ui30/rig/observer_shim.cjs'),path.join(here,which,'apex/session_evidence.cjs'),ev,live,'_8831'],
  {stdio:['pipe','pipe',fs.openSync(path.join(work,which+'.log'),'w')],env:{SystemRoot:process.env.SystemRoot,TEMP:process.env.TEMP,PATH:process.env.PATH,APEX_OBSERVER_NS:'1'}});
let buf='',wait=null;p.stdout.on('data',d=>{buf+=d;let i;while((i=buf.indexOf('\n'))>=0){buf=buf.slice(i+1);wait?.();}});
const rl=(await import('node:readline')).createInterface({input:fs.createReadStream(file)});
const FILES=['nifty_breadth','agree','trade_card','side_watch','premium_hold','forecast_lab'];
const extra=q[3]==='lab';const last={};let seq=0,lat=[];const skew=Number(q[4]||0);
for await(const l of rl){
  const r=JSON.parse(l),f={...r.f};
  const day=r.s.now.slice(0,10),hm=r.s.now.slice(11,16);
  f.side_watch??={ok:true,day,made:Math.floor(r.t/900)*900,t:hm,calls:'away',puts:'clear'};
  f.premium_hold??={ok:true,day,t:hm,events:[]};
  f.forecast_lab??={ok:true,date:day,t:Math.floor(r.t),plain:{rows:[{k:'way',text:'slight lean down'}]}};
  for(const n of FILES)if(f[n]){const j=JSON.stringify(f[n]);if(last[n]!==j){last[n]=j;fs.writeFileSync(path.join(live,n+'_8831.json'),j);}}
  const flap=skew&&Math.floor(r.t)%5<3;const s=flap?{...r.s,health:{...r.s.health,lag_s:-6}}:r.s;
  p.stdin.write(`clock\t${s.published_s+.16}\t0\n`);
  const a=performance.now();await new Promise(ok=>{wait=ok;p.stdin.write((seq+=2)+'\t'+JSON.stringify(s)+'\n');});lat.push(performance.now()-a);
}
p.stdin.end();await new Promise(ok=>p.on('exit',ok));
lat.sort((a,b)=>a-b);const g=x=>lat[Math.floor(x*(lat.length-1))].toFixed(1);
const name=fs.readdirSync(ev).find(n=>/^\d{4}.*jsonl$/.test(n)),rows=fs.readFileSync(path.join(ev,name),'utf8').trim().split('\n');
const sz={};for(const l of rows){const o=JSON.parse(l),k=(o.trade?'held':'flat')+(o.halted?' paused':'');(sz[k]??=[0,0])[0]++;sz[k][1]+=Buffer.byteLength(l)+1;}
console.log(which,'pubs',lat.length,'rows',rows.length,'bytes',rows.reduce((n,l)=>n+Buffer.byteLength(l)+1,0),'avg',Object.fromEntries(Object.entries(sz).map(([k,v])=>[k,[v[0],Math.round(v[1]/v[0])]])),'ms p50/p95/p99/max',g(.5),g(.95),g(.99),g(1),'snapshot',createHash('md5').update(fs.readFileSync(path.join(ev,'current.json'),'utf8').replace(/"bytes":\d+/,'')).digest('hex').slice(0,8));
console.log(fs.readFileSync(path.join(work,which+'.log'),'utf8').split('\n').filter(l=>/work over|failure|stage record|fault/.test(l)).join('\n').slice(0,900));
