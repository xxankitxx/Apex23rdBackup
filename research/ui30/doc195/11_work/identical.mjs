// Are the points, the levels and every published word the same with and without the added cards? And are the cards' own numbers right?
//   node identical.mjs fut|lean <day> <switches> <file>     whole day; fut = futures chart only, lean = with the eight option charts: points, levels, strengths, next levels
//   node identical.mjs full <day> <switches> <file> <from> <to>   every field of the row, except the added facts.sides
import fs from 'node:fs'; import path from 'node:path'; import {input,loadLean,play} from './lean.mjs'; import {HERE,put,at} from './lib.mjs';
const [,,how,dd,swArg,file,from,to]=process.argv, sw=JSON.parse(swArg), I=input(dd), c0=process.cpuUsage();
const full=f=>{let c=fs.readFileSync(path.join(HERE,f),'utf8');c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:false,...sw}};new Function('window',c)(w);return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};};
const make=f=>how==='full'?full(f):loadLean(f,{sw,mode:how==='fut'?1:2}); let B=null,n=0,bad=0,cards=0; const ex=[];
const small=r=>r?.d?JSON.stringify([r.value,r.quality,r.d.ladder.map(v=>[v.z.id,v.z.p,v.side,v.strength,v.count,v.failed,v.stalled]),r.d.sup?.z.id,r.d.res?.z.id,r.d.diff.length,r.d.gaps]):JSON.stringify([r?.value,r?.quality]);
play(I,()=>{const b=B=make(file),a=make('orig/insight-levels.js'),stop=a.L.interrupt;a.L.interrupt=()=>{stop();b.L.interrupt();};return a;},(r,p,t,why,row,x)=>{
  if(why)return;n++;const rb=B.L.__structure(x.s,'CE',x.now,x.src,x.more);let u,v;
  if(how==='full'){if(rb.facts?.sides){cards++;rb.facts={...rb.facts};delete rb.facts.sides;}u=JSON.stringify(r);v=JSON.stringify(rb);}else{u=small(r);v=small(rb);}
  if(u!==v){bad++;if(ex.length<2)ex.push([t,u.slice(0,200),v.slice(0,200)]);}
},{from:from?at(I.day,from):0,to:to?at(I.day,to):Infinity});
const c=process.cpuUsage(c0);console.log(how,dd,swArg,from||'',to||'','compared',n,'different',bad,how==='full'?'rows with cards '+cards:'','cpu',((c.user+c.system)/1e6).toFixed(0));for(const e of ex)console.log(e.join('\n  '));
