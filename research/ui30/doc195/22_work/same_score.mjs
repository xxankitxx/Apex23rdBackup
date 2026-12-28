// The patched level file against the one it was made from: every publication of 24 December 09:15 to 09:40, both with the repair off and on.
// Everything the score or the record reads must be the same; only the map for the picture has two new entries. node same_score.mjs
import os from 'node:os';import {Day} from '../11_work/day.mjs';import {load,at} from '../11_work/lib.mjs';
os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL);
const H='D:/ApexOptions/research/ui30/doc195/22_work/',end=process.argv[2]||'09:40:00';
const run=(file,on)=>{const out=[];let last=null;new Day('24').play(()=>load(file,{sw:{LEVEL_HISTORY_REPAIR:on}}),(r,s,page,t,ev,why)=>{if(!r)return;const ruler=r.facts?.ruler;if(ruler?.near)last={near:ruler.near,now:ruler.now,price:ruler.price,t};
  out.push(JSON.stringify(r,(k,v)=>k==='near'||k==='now'?undefined:v));},{side:'PE',to:at('2026-12-24',end)});return {out,last};};
let bad=0,n=0;
for(const on of [false,true]){const a=run(H+'orig/insight-levels.js',on),b=run(H+'static/insight-levels.js',on);n+=a.out.length;if(a.out.length!==b.out.length)bad++;a.out.forEach((x,i)=>{if(x!==b.out[i])bad++;});
  console.log('repair',on?'on':'off','publications',a.out.length,'different',bad,'| list now holds',b.last?.near.length,'levels, price',b.last?.price,'now',b.last?.now,JSON.stringify(b.last?.near.filter(x=>x.tests.length)).slice(0,300));}
console.log(bad?'NOT THE SAME':'the same in all '+n);
