// DOES "STRENGTH" MEAN ANYTHING? Design, fixed before any result was looked at (25 Dec 2026):
//  Price: the Nifty index, one price a second, 46 days (19 Oct to 24 Dec), as a stand-in for the future. Page's own observe(), its own constants, one setting.
//  Width: the engine's volatility rule (average size of a 15 s move, 20 min half-life, never under 5 points) halved, as the page does.
//  Event: a visit opens at a level. Strength at that second, before the outcome is known. Outcome: the page's own (held, broke, stalled over 90 s).
//  Main question: among levels that have held before, do those printed 40 or more hold more often than those under 20 (cuts of docs/195N)? Whole days resampled.
//  Beside it: tested against never tested; the coin toss from the place where the visit starts, (x+2)/4.5 with x in widths; a pure random walk through the same code;
//  and, once a minute, the futures points against the index five minutes later.
// node strength.mjs <data folder> <first> <last> <real|walk> <out>
import fs from 'node:fs'; import path from 'node:path'; import {load,ist} from './rig.mjs';
const [,,W,a0,a1,kind,out]=process.argv, TAU=900, t0=Date.now(), L=load(true,'insight-levels.probe.js').ApexLevels;
const J=JSON.parse(fs.readFileSync(path.join(W,'idx.json'))), b=fs.readFileSync(path.join(W,'idx.f32')), X=new Float32Array(b.buffer,b.byteOffset,b.length/4), n=J.n;
let seed=195; const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296;}, gauss=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());
function rate(z,side,t,dist){ let H=0,F=0,O=0,k=0,sum=0,last=0,f=0,o=0; const e=x=>Math.exp(-(t-x)/TAU);
  for(const r of z.reactions) if(r.side===side){H+=e(r.t);k++;sum+=.35*Math.min(r.travel/6,1)+.2/(1+r.delay/45);last=r.t;}
  for(const r of z.fails) if(r.side===side){ if(r.kind==='timeout'){O+=e(r.t);o++;} else {F+=e(r.t);f++;} }
  const m=H+F+.5*O; return {k,f,o,D:m?1-Math.pow(.5,m):0,S:k?100*(.2+.25*Math.min(k/3,1)+sum/k)*Math.exp(-(t-last)/TAU)*H/m/(1+dist/(6*z.w)):null}; }
const visits=[],mins=[];
for(let q=+a0;q<=+a1&&q<J.days.length;q++){
  L.reset(); const day=J.days[q], base=J.base[q]; let P=X.subarray(q*n,(q+1)*n), prevClose=q?Array.from(X.subarray((q-1)*n,q*n)).filter(x=>x>0).at(-1):undefined;
  if(kind==='walk'){ seed=195+q; const w=new Float32Array(n); let p=25000; for(let i=0;i<n;i++){p+=1.25*gauss();w[i]=p;} P=w; prevClose=undefined; }
  let v=4,hi=-1e9,lo=1e9; const al=1-Math.exp(-Math.LN2/1200), open=new Map();
  for(let i=0;i<n;i++){ const px=+P[i].toFixed(2); if(!(px>0))continue; hi=Math.max(hi,px);lo=Math.min(lo,px);
    if(i>=30&&P[i-15]>0)v+=al*(Math.abs(P[i]-P[i-15])-v);
    const t=33300+i, s={mode:'live',now:day+' 10:00:00',published_s:base+i,w0:'x',reconnects:0,blackout:{gaps_today:0},fut_ltp:px,fut_hi:hi,fut_lo:lo,fut_prev:prevClose,fut_age:0,domino:{sigma15:Math.max(5,v)}};
    const d=L.observe(s,t,px,'FUT',{heard:true,lines:[null,null,null],pivots:[]});
    for(const z of d.zones){ const o=open.get(z);
      if(o&&(z.touch===null||z.touch!==o.t)){ const r=z.reactions.at(-1), f=z.fails.at(-1), how=r?.t===t&&r.side===o.side?'held':f?.t===t&&f.side===o.side?f.kind:'lost';
        visits.push([q,o.t,o.side,+o.x.toFixed(3),o.r.k,o.r.f,o.r.o,o.r.S===null?null:+o.r.S.toFixed(1),+o.r.D.toFixed(3),o.src,how,t-o.t,+z.w.toFixed(2)]); open.delete(z); }
      if(z.touch===t){ const side=z.arm; open.set(z,{t,side,x:(px-z.p)*side/z.w,r:rate(z,side,t,Math.abs(px-z.p)),src:[...z.src.keys()][0]||z.kind}); } }
    if(i%60===59&&i+300<n&&P[i+300]>0){ const g=(z)=>z?z.depth*z.strength:0; mins.push([q,i,+(.045*(g(d.sup)-g(d.res))).toFixed(4),d.sup?.strength??null,d.res?.strength??null,+(P[i+300]-P[i]).toFixed(2),+(4.5*((d.sup?.depth||0)+(d.res?.depth||0))).toFixed(2)]); }
  } }
fs.writeFileSync(out,JSON.stringify({visits,mins})); const c={}; for(const x of visits)c[x[10]]=(c[x[10]]||0)+1;
console.log(kind,a0,a1,'visits',visits.length,'minutes',mins.length,((Date.now()-t0)/1000).toFixed(0)+'s');
