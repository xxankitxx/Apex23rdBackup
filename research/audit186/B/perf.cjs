'use strict';
// Per-call timing of ApexEvidence next() / assess / stage / mergeStages. Fixture modules (cheap calculators) so the model's own work is visible.
const fs=require('node:fs');
const H=require('./h.cjs');const {model,held,data,closedRow,flatWith}=H;
const SRC='D:/ApexOptions/apex/static/insight-model.js';
const src=fs.readFileSync(SRC,'utf8');
function variant(patch){const w=model();if(patch){const js=patch(src);if(js===src)throw Error('patch did not apply');new Function('window',js)(w);}return w;}
const stats=a=>{a.sort((x,y)=>x-y);const q=p=>a[Math.min(a.length-1,Math.floor(p*a.length))];return {med:+q(.5).toFixed(2),p99:+q(.99).toFixed(2),max:+a.at(-1).toFixed(2)};};
function bench(label,w,mk,N=6000,warm=1500){
  const m=w.ApexEvidence.create();const t=[];let x=1000;
  for(let i=0;i<N+warm;i++){x+=.25;const s=mk(x);const a=process.hrtime.bigint();m.next(s,'CE');const b=process.hrtime.bigint();if(i>=warm)t.push(Number(b-a)/1000);}
  return [label,stats(t),m];
}
const mkHeld=t=>{const s=held(t);s.pos={...s.pos,t_in:1000.1,trigger_t:1000};s.conductor.alignment.t_in=1000.1;s.conductor.alignment.trigger_t=1000;return s;};
const mkFlat=t=>({...data(t),reconnects:0,blackout:{on:false,gaps_today:0}});
const noStage=js=>js.replace("if (fresh) { try { stage(s,pos?current:null,sequence,worker); } catch { /* the reading itself is unaffected */ } }","");
const out=[];
for(let rep=0;rep<3;rep++){
  out.push(bench('held  next() current',variant(),mkHeld).slice(0,2));
  out.push(bench('held  next() stage removed',variant(noStage),mkHeld).slice(0,2));
  out.push(bench('flat  next() current',variant(),mkFlat).slice(0,2));
  out.push(bench('flat  next() stage removed',variant(noStage),mkFlat).slice(0,2));
}
for(const o of out)console.log(o[0].padEnd(30),JSON.stringify(o[1]));
// assess alone
{const w=variant(),m=w.ApexEvidence.create();const f=m.next(mkHeld(2000),'CE').current;
 const raw=Object.fromEntries(f.rows.map(r=>[r.id,{value:r.value,quality:r.quality,overlap:r.overlap}]));const t=[];
 for(let i=0;i<8000;i++){const a=process.hrtime.bigint();w.ApexEvidence.assess(raw,true,false);const b=process.hrtime.bigint();if(i>1500)t.push(Number(b-a)/1000);}
 console.log('assess() alone'.padEnd(30),JSON.stringify(stats(t)));
 const t2=[];for(let i=0;i<8000;i++){const a=process.hrtime.bigint();w.ApexEvidence.describe(f);const b=process.hrtime.bigint();if(i>1500)t2.push(Number(b-a)/1000);}
 console.log('describe() (text) alone'.padEnd(30),JSON.stringify(stats(t2)));}
// held with a parked trade waiting 25 closed rows (settle scanning) + review of 25 trades
{const w=variant(),m=w.ApexEvidence.create();const t=[];let x=1000;const rows=[];for(let i=0;i<25;i++)rows.push(closedRow({t_in:500+i,trigger_t:499.9+i,t_out:600+i,exit_trigger_t:599+i}));
 for(let i=0;i<200;i++){x+=.25;m.next(mkHeld(x),'CE');}
 for(let i=0;i<6000;i++){x+=.25;const s={...mkFlat(x),trades:rows};const a=process.hrtime.bigint();m.next(s,'CE');const b=process.hrtime.bigint();if(i>1500)t.push(Number(b-a)/1000);}
 console.log('flat, 1 parked, 25 closed rows'.padEnd(30),JSON.stringify(stats(t)));}
// mergeStages with 32 trades x 3 stages (what the tab does on each fresh observer reply)
{const mkJ=()=>{const w=variant(),m=w.ApexEvidence.create();let x=1000;const rows=[];
  for(let k=0;k<32;k++){const tin=x+.1,trg=x;const P={t_in:tin,trigger_t:trg};
    for(let i=0;i<4;i++){x+=.5;const s=held(x,P);s.conductor.alignment.t_in=tin;s.conductor.alignment.trigger_t=trg;m.next(s,'CE');}
    x+=.5;rows.unshift(closedRow({...P,t_out:x-.2,exit_trigger_t:x-.4}));m.next({...flatWith(x,rows.slice(0,25))},'CE');x+=1;}
  return {j:m.journal(),s:flatWith(x,rows.slice(0,25)),w};};
 const {j,s,w}=mkJ();console.log('journal: stages',j.stages.length,'kinds',Object.keys(j.stages.at(-1)[1]).join('/'),'bytes',Buffer.byteLength(JSON.stringify(j.stages)));
 const str=JSON.stringify(j);
 for(const [label,patch] of [['merge 32 stages, current',null],['merge, reconciles() stubbed true',js=>js.replace("typeof x.clock==='string' && reconciles(x) &&","typeof x.clock==='string' &&")]]){
  const t=[];for(let i=0;i<1500;i++){const ww=variant(patch||(x=>x+' ')),m=ww.ApexEvidence.create();m.next(s,'CE');const jj=JSON.parse(str);const a=process.hrtime.bigint();m.merge(s,jj);const b=process.hrtime.bigint();if(i>300)t.push(Number(b-a)/1000);if(i===0)console.log('   merged stages',m.journal().stages.length);}
  console.log(label.padEnd(34),JSON.stringify(stats(t)));}
 // repeat merge onto an already-populated calc (steady state on the tab: every reply compares sig6)
 const ww=variant(),m=ww.ApexEvidence.create();m.next(s,'CE');m.merge(s,JSON.parse(str));const t=[];
 for(let i=0;i<3000;i++){const jj=JSON.parse(str);const a=process.hrtime.bigint();m.merge(s,jj);const b=process.hrtime.bigint();if(i>500)t.push(Number(b-a)/1000);}
 console.log('re-merge same 32 (steady state)'.padEnd(34),JSON.stringify(stats(t)));
 const t3=[];for(let i=0;i<2000;i++){const a=process.hrtime.bigint();JSON.stringify(j);const b=process.hrtime.bigint();if(i>300)t3.push(Number(b-a)/1000);}
 console.log('JSON.stringify(journal) per snapshot'.padEnd(34),JSON.stringify(stats(t3)));
}
