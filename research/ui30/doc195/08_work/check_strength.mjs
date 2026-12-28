// Independent check of strength.mjs on single days: the strength at the second a visit opens, read from the page's own ladder, and the outcome read from the
// page's own counters one second at a time; then compared with the visits that strength.mjs saved. node check_strength.mjs <data folder> <day index> <visits file>
import fs from 'node:fs'; import path from 'node:path'; import {load} from './rig.mjs';
const [,,W,q0,vf]=process.argv, q=+q0, L=load(true,'insight-levels.probe.js').ApexLevels, J=JSON.parse(fs.readFileSync(path.join(W,'idx.json'))), b=fs.readFileSync(path.join(W,'idx.f32')), X=new Float32Array(b.buffer,b.byteOffset,b.length/4), n=J.n;
const P=X.subarray(q*n,(q+1)*n), prev=q?Array.from(X.subarray((q-1)*n,q*n)).filter(x=>x>0).at(-1):undefined, day=J.days[q], base=J.base[q];
let v=4,hi=-1e9,lo=1e9; const al=1-Math.exp(-Math.LN2/1200), mine=[], open=new Map(), cnt=z=>[z.reactions.length,z.failures[1]+z.failures[-1],z.timeouts[1]+z.timeouts[-1],z.reactions.at(-1)?.t??0];
for(let i=0;i<n;i++){ const px=+P[i].toFixed(2); if(!(px>0))continue; hi=Math.max(hi,px);lo=Math.min(lo,px); if(i>=30&&P[i-15]>0)v+=al*(Math.abs(P[i]-P[i-15])-v);
  const t=33300+i, s={mode:'live',now:day+' 10:00:00',published_s:base+i,w0:'x',reconnects:0,blackout:{gaps_today:0},fut_ltp:px,fut_hi:hi,fut_lo:lo,fut_prev:prev,fut_age:0,domino:{sigma15:Math.max(5,v)}};
  const d=L.observe(s,t,px,'FUT',{heard:true,lines:[null,null,null],pivots:[]});
  for(const [z,o] of [...open]) if(z.touch!==o.t){ const c=cnt(z), how=c[3]===t?'held':c[2]>o.c[2]?'timeout':c[1]>o.c[1]?'break':'lost'; mine.push([o.t,o.side,o.S,how]); open.delete(z); }
  for(const z of d.zones) if(z.touch===t){ const r=d.ladder.find(x=>x.z===z), same=r&&r.side===z.arm; open.set(z,{t,side:z.arm,S:same?r.strength:'behind',c:cnt(z)}); } }
const saved=JSON.parse(fs.readFileSync(path.join(W,vf))).visits.filter(x=>x[0]===q), key=x=>x[0]+'/'+x[1], S=new Map(saved.map(x=>[x[1]+'/'+x[2],x])); let ok=0,badS=0,badHow=0,none=0,behind=0;
for(const m of mine){ const x=S.get(key(m)); if(!x){none++;continue;} if(x[10]!==m[3])badHow++; if(m[2]==='behind')behind++; else if((m[2]===null)!==(x[7]===null)||m[2]!==null&&Math.abs(m[2]-x[7])>.51)badS++; else ok++; }
console.log(day,'visits mine',mine.length,'saved',saved.length,'| strength equal',ok,'differs',badS,'price already past the middle of the level (page rates the other side)',behind,'| outcome differs',badHow,'| not found',none);
