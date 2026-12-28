// The same day, the same prices, the same lines; only the order in which the lines are handed to the grouping differs.
//   node shuffle.mjs <23|24> <file> <switches> <seed>
import {input,loadLean} from './lean.mjs'; import * as LEAN from './lean.mjs'; import {rng,shuffled,quant,at} from './lib.mjs';
const [,,dd,file,swArg,seed,from,to]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd), c0=process.cpuUsage(); const R=rng(+seed||1);
let B=null,asked=0,mixed=0; const pts=r=>r?.15*(r.quality||0)*(r.value||0):0, near=(d,k)=>{let b=null;for(const z of d.zones){const x=(d.px-z.p)*k;if(x>=0&&(b===null||x<(d.px-b)*k))b=z.p;}return b;};
let n=0,grid=0,next=0,tested=0,testedN=0,moved=0; const dp=[],shift=[]; const same=(a,b)=>a===null||b===null?a===b:Math.abs(a-b)<=.05;
// both pages are fed from one loop, so that they see exactly the same publications
const pageB=[]; LEAN.play(I,()=>{const b=B=loadLean(file,{sw,shuffle:(cur)=>{const out=shuffled(cur,R);if(cur.length>1){asked++;if(out.some((x,i)=>x!==cur[i]))mixed++;}return out;}}),a=loadLean(file,{sw}),stop=a.L.interrupt;a.L.interrupt=()=>{stop();b.L.interrupt();};return a;},(r,p,t,why,row,x)=>{
  if(why)return;
  const rb=B.L.__structure(x.s,'CE',x.now,x.src,x.more); if(!r.d||!rb.d)return; n++;
  const a=r.d,b=rb.d,A1=a.zones.map(z=>z.p).sort((x,y)=>x-y),B1=b.zones.map(z=>z.p).sort((x,y)=>x-y);
  if(A1.length!==B1.length||A1.some((v,i)=>Math.abs(v-B1[i])>.05))grid++;
  const nd=[1,-1].map(k=>[near(a,k),near(b,k)]);if(nd.some(([u,v])=>!same(u,v)))next++;
  const td=[[a.sup,b.sup],[a.res,b.res]].map(([u,v])=>[u?.z.p??null,v?.z.p??null]);if(td.some(([u,v])=>u!==null||v!==null)){testedN++;if(td.some(([u,v])=>!same(u,v)))tested++;for(const [u,v] of td)if(u!==null&&v!==null)shift.push(Math.abs(u-v));}
  const d=Math.abs(pts(r)-pts(rb));dp.push(d);if(d>=.5)moved++;
},{from:from?at(I.day,from):0,to:to?at(I.day,to):Infinity});
const c=process.cpuUsage(c0),pc=(a,b)=>(100*a/b).toFixed(1)+'%';
console.log(dd,from||'',to||'',file,swArg,'seed',seed,'calculated',n,'| levels differ',pc(grid,n),'| nearest level differs',pc(next,n),'| tested level differs',pc(tested,testedN),'of',testedN,'| futures points differ by 0.5 or more',pc(moved,n),'| 90/99/100% of the difference',[.9,.99,1].map(q=>quant(dp,q).toFixed(2)).join(' '),'| lists really mixed',mixed,'of',asked,'| cpu',((c.user+c.system)/1e6).toFixed(0));
