'use strict';
// received (doc 184, sha 77a6aaf62ab1) vs current (doc 185, sha 72c196feb936) insight-model.js; identical fixture calculators.
const fs=require('node:fs');const H=require('./h.cjs');const {model,held,data,closedRow,flatWith}=H;
const NEW=fs.readFileSync('D:/ApexOptions/apex/static/insight-model.js','utf8'),OLD=fs.readFileSync(__dirname+'/model_received_184.js','utf8');
const win=js=>{const w=model();new Function('window',js)(w);return w;};
const q=(a,p)=>a[Math.min(a.length-1,Math.floor(p*a.length))];
function bench(js,mk,N=8000,warm=2000){const m=win(js).ApexEvidence.create();const t=[];let x=1000;
  for(let i=0;i<N+warm;i++){x+=.25;const s=mk(x);const a=process.hrtime.bigint();m.next(s,'CE',null,2*i+2,'w');const b=process.hrtime.bigint();if(i>=warm)t.push(Number(b-a)/1000);}
  t.sort((x,y)=>x-y);return [q(t,.5),q(t,.99),t.at(-1)];}
const mkHeld=t=>{const s=held(t);s.pos={...s.pos,t_in:1000.1,trigger_t:1000};s.conductor.alignment.t_in=1000.1;s.conductor.alignment.trigger_t=1000;return s;};
const mkFlat=t=>({...data(t),reconnects:0,blackout:{on:false,gaps_today:0}});
const res={};
for(let rep=0;rep<7;rep++)for(const [k,js,mk] of [['held received',OLD,mkHeld],['held current',NEW,mkHeld],['flat received',OLD,mkFlat],['flat current',NEW,mkFlat]])(res[k]??=[]).push(bench(js,mk));
for(const [k,v] of Object.entries(res)){const med=v.map(x=>x[0]).sort((a,b)=>a-b),p99=v.map(x=>x[1]).sort((a,b)=>a-b),mx=v.map(x=>x[2]).sort((a,b)=>a-b);
  console.log(k.padEnd(15),'median µs per next(): best',med[0].toFixed(1),'mid',med[3].toFixed(1),'worst',med[6].toFixed(1),'| p99 mid',p99[3].toFixed(0),'| max over 7×8000 calls',mx[6].toFixed(0));}
// merge of a full 32-trade journal as produced by each version
function journal(js){const m=win(js).ApexEvidence.create();let x=1000;const rows=[];
  for(let k=0;k<32;k++){const P={t_in:x+.1,trigger_t:x};
    for(let i=0;i<4;i++){x+=.5;const s=held(x,P);s.conductor.alignment.t_in=P.t_in;s.conductor.alignment.trigger_t=P.trigger_t;m.next(s,'CE',null,2,'w');}
    x+=.5;rows.unshift(closedRow({...P,t_out:x-.2,exit_trigger_t:x-.4}));m.next(flatWith(x,rows.slice(0,25)),'CE');x+=1;}
  return {str:JSON.stringify(m.journal()),s:flatWith(x,rows.slice(0,25))};}
for(const [k,js] of [['received',OLD],['current',NEW]]){const {str,s}=journal(js);const r=[];
  for(let rep=0;rep<5;rep++){const m=win(js).ApexEvidence.create();m.next(s,'CE');m.merge(s,JSON.parse(str));const t=[];
    for(let i=0;i<1500;i++){const jj=JSON.parse(str);const a=process.hrtime.bigint();m.merge(s,jj);const b=process.hrtime.bigint();if(i>300)t.push(Number(b-a)/1000);}
    t.sort((x,y)=>x-y);r.push(q(t,.5));}
  const t2=[];for(let i=0;i<1500;i++){const a=process.hrtime.bigint();JSON.parse(str);const b=process.hrtime.bigint();if(i>300)t2.push(Number(b-a)/1000);}t2.sort((x,y)=>x-y);
  console.log(('merge 32 trades '+k).padEnd(26),'journal bytes',Buffer.byteLength(str),'| steady-state merge median µs (5 reps)',r.map(v=>v.toFixed(0)).join(','),'| JSON.parse µs',q(t2,.5).toFixed(0));}
