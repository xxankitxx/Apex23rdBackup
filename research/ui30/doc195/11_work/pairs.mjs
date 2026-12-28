// What stands on each side of price through the day, and for how long. Present code or a copy, switches as given.
//   node pairs.mjs <23|24> <file> <switches> <name of the output> [mode]
import fs from 'node:fs'; import {input,loadLean,play,TMP} from './lean.mjs';
const [,,dd,file,swArg,name,mode]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd), rows=[], t0=Date.now(), c0=process.cpuUsage(); let gen=0,had=null;
const side=x=>x?[x.z.id,+x.z.p.toFixed(2),x.strength,x.count,x.failed,x.stalled,+x.distance.toFixed(2),x.z.touch!==null?1:0]:null;
const P=play(I,()=>loadLean(file,{sw,mode:+(mode||1)}),(r,page,t,why)=>{
  if(why==='guard'){rows.push([t,2]);return;}
  const d=r?.d, now=page.desk('FUT'); if(now&&now!==had){had=now;gen++;}          // another chart object = everything before was thrown away
  rows.push([t,d?1:0,gen,now?.gaps??0,d?side(d.sup):null,d?side(d.res):null,r?+(.15*(r.quality||0)*(r.value||0)).toFixed(4):0,r?+(15*r.quality).toFixed(3):0,d?d.t-d.since:null,d?.diff?.length?now.t-now.diff[0][0]:null]);
});
fs.writeFileSync(TMP+name+'.json',JSON.stringify(rows)); const c=process.cpuUsage(c0);
console.log(dd,file,swArg,'mode',mode||1,'publications',P.n,'calculated',P.calc,'cpu',((c.user+c.system)/1e6).toFixed(1),'wall',((Date.now()-t0)/1000).toFixed(1));
