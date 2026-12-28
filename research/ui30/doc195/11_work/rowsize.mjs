// Bytes the short list adds to one saved row (futures card only; and with a trade open).
import fs from 'node:fs'; import path from 'node:path'; import {input,play} from './lean.mjs'; import {HERE,put,at,quant} from './lib.mjs';
const I=input('24');for(const trade of [0,1]){const n=[];
play(I,()=>{let c=fs.readFileSync(path.join(HERE,'fix/a/insight-levels.js'),'utf8');c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};new Function('window',c)(w);const L=w.ApexLevels,real=L.__structure;
  L.__structure=(s,...a)=>{const r=real(trade?{...s,pos:{strike:s.atm,rr:'CE',expiry:s.w0,t_in:s.published_s-60,src:'x'}}:s,...a);
    n.push(JSON.stringify(Object.fromEntries(Object.entries(r.facts.sides).map(([k,c])=>[k,[c.support,c.resistance].map(v=>v.id&&[v.id,v.state,v.since,v.strength,v.s30.change,v.s300.change,v.visits,v.held,v.broke,v.back,v.stalled,v.unseen])]))).length);return null;};return {w,L,desk:()=>null};},()=>{},{from:at(I.day,'10:00:00'),to:at(I.day,'10:05:00')});
console.log(trade?'trade open':'flat','bytes in a saved row 50/90 %',quant(n,.5),quant(n,.9));}
