// Is the quick way the same as the page's own whole function? Same stretch, both ways: levels, strengths, points.
import {input,loadLean,play,stateOf} from './lean.mjs'; import {load,at} from './lib.mjs';
const [,,dd,file,swArg,to]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd), A=[]; let k=0,bad=0,n=0,gap=0;
const side=x=>x?[x.z.id,x.z.p,x.strength,x.count,x.failed,x.stalled].join():'-';
play(I,()=>loadLean(file,{sw,mode:2}),(r,p,t,why)=>{if(why==='')A.push([t,r.d?side(r.d.sup)+' '+side(r.d.res):'x',r.value,r.quality]);},{to:at(I.day,to)});
// the whole function, same states
const make=()=>{const P=load(file,{sw});P.L.__structure=(s,side,now,src,more)=>P.L.__whole(s,side,now,src,more);return P;};
const probe=['levels.source=source;','levels.source=source; levels.__whole=(s,side,now,src,more)=>structure(s,side,now,src,more);'];
const mk=()=>{const P=load(file,{sw,probes:[]});return P;};
import fs from 'node:fs'; import path from 'node:path'; import {HERE,put} from './lib.mjs';
const full=()=>{let c=fs.readFileSync(path.join(HERE,file),'utf8');c=put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks; levels.__structure=structure;');const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:false,...sw}};new Function('window',c)(w);return {w,L:w.ApexLevels,desk:(id='FUT')=>w.ApexLevels.__desks.get(id)||null};};
play(I,full,(r,p,t,why)=>{if(why!=='')return;const a=A[k++],f=Number.isFinite(r.facts?.record?.watch_s),d=p.desk('FUT');n++;const mine=f?side(d.sup)+' '+side(d.res):'x';if(mine!==a[1]||(r.value??null)!==a[2]||Math.abs((r.quality||0)-a[3])>1e-12){bad++;if(bad<4)console.log(t,mine,'|',a[1],r.value,a[2],r.quality,a[3]);}},{to:at(I.day,to)});
console.log(dd,file,swArg,'compared',n,'different',bad);
