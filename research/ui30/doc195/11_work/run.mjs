// One day, one file, one setting -> what stood on each side of price at every publication (kept in the session's temporary folder).
import fs from 'node:fs'; import {Day} from './day.mjs'; import {load} from './lib.mjs';
const [,,dd,file,swArg,out,only]=process.argv, sw=JSON.parse(swArg||'{}'), D=new Day(dd,{futureOnly:only==='fut'}), rows=[], t0=Date.now(); let calls=0,gen=0,lastPage=null;
const side=(x,p)=>x?[x.z.id,x.z.p,x.strength,x.count,x.failed,x.stalled,+x.distance.toFixed(2)]:null;
D.play(()=>{gen++;return load(file,{sw});},(r,s,page,t,ev,why)=>{
  if(why==='guard'){rows.push([t,2]);return;}
  if(why!=='same')calls++;
  const d=page.desk('FUT'),rec=r?.facts?.record,ok=!!rec&&Number.isFinite(rec.watch_s);
  // a fresh chart object = the old one was thrown away
  if(d&&d!==lastPage){lastPage=d;gen++;}
  rows.push([t,ok?1:0,gen,d?.gaps??0,ok?rec.watch_s:null,ok?side(d.sup,1):null,ok?side(d.res,-1):null,+(.15*(r?.quality||0)*(r?.value||0)).toFixed(4),+(15*(r?.quality||0)).toFixed(3),ok?rec.balance_30s??null:null,ok?rec.balance_5m??null:null,ev&&ev[10]?1:0]);
});
fs.writeFileSync(out,JSON.stringify(rows)); console.log(dd,file,swArg,only||'all inputs','publications',rows.length,'calculated',calls,((Date.now()-t0)/1000).toFixed(1)+'s');
