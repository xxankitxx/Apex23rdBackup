// Facts about zones on one day, present code: thrown away in a visit? does the place ever move? how far has its line gone since?
import {input,loadLean,play} from './lean.mjs'; import {ist} from './lib.mjs'; import {quant} from './lib.mjs';
const [,,dd,file,swArg]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd);
const fam=n=>n.replace(/\d+/g,'').replace(/ +(CE|PE)/,'').trim();
const lost=[],born=new Map(),place=new WeakMap(); let moved=0,sec=0,two=0,visits=0,off1=0,offN=0,over=0,many=0,zonesN=0; const drift=[],ex=[];
const probes=[
 ['d.zones = d.zones.filter(z =>','levels.__z?.(d,id,now,px,cur,w); d.zones = d.zones.filter(z =>'],
 ['z.touch = now;','z.touch = now; levels.__v?.(id);'],
];
const make=()=>{const P=loadLean(file,{sw,probes});P.L.__v=id=>{if(id==='FUT')visits++;};
 P.L.__z=(d,id,now,px,cur,w)=>{ if(id!=='FUT')return; sec++;
  for(const z of d.zones){zonesN++;
   if(z.touch!==null&&!z.still&&!z.src.size&&!z.reactions.length&&!z.fails.length){lost.push(z);if(ex.length<4)ex.push([now,z.p,z.kind,px,now-z.touch]);}
   const k=z.p+'/'+z.w;if(!place.has(z)){place.set(z,k);const f=fam(z.kind);born.set(f,(born.get(f)||0)+1);}else if(place.get(z)!==k)moved++;
   if(z.src.size>1)many++;
   for(const n of z.src.keys()){const c=cur.filter(x=>x[0]===n).map(x=>Math.abs(x[1]-z.p));if(c.length){const m=Math.min(...c)/z.w;offN++;if(m>1)off1++;}}
  }
  const s=d.zones.map(z=>z.p).sort((a,b)=>a-b);if(s.some((v,i)=>i&&v-s[i-1]<2*w))over++;
 };return P;};
const r=play(I,make,()=>{});
const hms=t=>[t/3600,t%3600/60,t%60].map(x=>String(Math.floor(x)).padStart(2,'0')).join(':');
console.log(dd,swArg,'seconds',sec,'visits opened',visits,'visits thrown away with their zone',lost.length,'place or width changed after birth',moved);
console.log('   zones born',[...born.values()].reduce((a,b)=>a+b,0),JSON.stringify([...born].sort((a,b)=>b[1]-a[1])),'zones on the chart, mean',(zonesN/sec).toFixed(1),'with more than one line',(100*many/zonesN).toFixed(0)+'%');
console.log('   a line now more than one width from the zone that carries its name',(100*off1/offN).toFixed(1)+'% of line-seconds; seconds with two zones closer than two widths',(100*over/sec).toFixed(1)+'%');
console.log('   examples',ex.map(([t,p,k,px,a])=>hms(t)+' '+p+' '+k+' price '+px+' visit '+a+' s').join(' | '));
