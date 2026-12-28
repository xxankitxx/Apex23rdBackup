// Time per publication and memory of the added cards. node --expose-gc measure.mjs time <day> <from> <to> | memory <day>
import fs from 'node:fs'; import path from 'node:path'; import {input,loadLean,play} from './lean.mjs'; import {HERE,put,at,quant} from './lib.mjs';
const [,,how,dd,from,to,trade]=process.argv, I=input(dd), sw={LEVEL_HISTORY_REPAIR:true};
const full=(f,x={})=>{let c=fs.readFileSync(path.join(HERE,f),'utf8');c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');const w={niftyBreadth:[],ApexSwitches:{...sw,...x}};new Function('window',c)(w);return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};};
if(how==='time'){
  // three pages see the same publications one after the other, in a changing order. The slowest and quickest calls are the laptop's, so the middle is compared.
  const F=[['present file','orig/insight-levels.js',{}],['with the cards','fix/a/insight-levels.js',{}],['cards, switch on','fix/b/insight-levels.js',{STEADY_LEVEL_ZONES:true}]], T=F.map(()=>[]), T2=F.map(()=>[]);let P,n=0,bytes=[];
  const dummy=()=>{P=F.map(([,f,x])=>full(f,x));return {w:{},L:{interrupt:()=>P.forEach(p=>p.L.interrupt()),__structure:(s,side,now,src,more)=>{n++;if(trade)s={...s,pos:{strike:s.atm,rr:'CE',expiry:s.w0,t_in:s.published_s-60,src:'x'}};
    for(let k=0;k<F.length;k++){const i=(k+n)%F.length;
      let a=process.hrtime.bigint();const r=P[i].L.__structure(s,side,now,src,more);T[i].push(Number(process.hrtime.bigint()-a)/1e3);   // the first call of a publication does the work
      a=process.hrtime.bigint();P[i].L.__structure(s,side,now,src,more);T2[i].push(Number(process.hrtime.bigint()-a)/1e3);            // the calls for the other strikes only read
      if(i===1&&r.facts?.sides)bytes.push(JSON.stringify(r.facts.sides).length);}
    return null;}},desk:()=>null};};
  play(I,dummy,()=>{},{from:at(I.day,from),to:at(I.day,to)});
  console.log(dd,from,to,'publications',n,'microseconds per call, 25/50/75/90 %');
  F.forEach(([name],i)=>console.log('  ',name.padEnd(18),'first call',[.25,.5,.75,.9].map(p=>quant(T[i],p).toFixed(0)).join(' / '),'  repeated call',[.25,.5,.75].map(p=>quant(T2[i],p).toFixed(0)).join(' / ')));
  console.log('   size of the added part in the row, bytes 50/90/100 %',[.5,.9,1].map(p=>quant(bytes,p)).join(' / '));
}else{
  let next=0,max=0;const seen=[];const page=()=>loadLean('fix/a/insight-levels.js',{sw,mode:2});
  const strip=L=>{for(const d of L.__desks.values()){for(const k of ['path','past','stood','stand','before','view'])delete d[k];for(const z of d.zones)delete z.card;}};
  const {page:p}=play(I,page,(r,p,t,w)=>{if(w||t<next)return;next=t+600;let steps=0,cards=0,rows=0,past=0;for(const d of p.L.__desks.values()){rows+=d.path?.length||0;past+=d.past?.length||0;for(const c of [...d.zones.map(z=>z.card),...(d.past||[])]){if(!c)continue;cards++;steps+=c.own[0].length+c.own[1].length;}}
    seen.push([new Date((t+19800)*1000).toISOString().slice(11,16),p.L.__desks.size,cards,past,rows,steps]);},{});
  global.gc();global.gc();const a=process.memoryUsage().heapUsed;strip(p.L);global.gc();global.gc();const b=process.memoryUsage().heapUsed;
  console.log(dd,'at the end of the day: memory held by the cards',((a-b)/1024).toFixed(0),'KB, charts',p.L.__desks.size);
  const top=k=>Math.max(...seen.map(x=>x[k]));console.log('   largest in the day: cards',top(2),'of them gone',top(3),'price rows',top(4),'evidence steps',top(5));console.log('  ',seen.filter((_,i)=>i%6===0).map(x=>x.join(' ')).join(' | '));
}
