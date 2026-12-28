// Two pages, one market: one open since 09:15, the other opened at `open`. Both see every publication after that. Do they show the same level?
//   node late.mjs <day> <file> <switches> <open> <compare from> [to]
import {input,loadLean,play} from './lean.mjs'; import {at,quant} from './lib.mjs';
const [,,dd,file,swArg,open,from,to]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd), t0=at(I.day,open), t1=at(I.day,from), c0=process.cpuUsage(); let B=null;
const pts=r=>r?.15*(r.quality||0)*(r.value||0):0, near=(d,k)=>{let b=null;for(const z of d.zones){const x=(d.px-z.p)*k;if(x>=0&&(b===null||x<(d.px-b)*k))b=z.p;}return b;}, same=(a,b)=>a===null||b===null?a===b:Math.abs(a-b)<=.05;
let n=0,next=0,tested=0,moved=0,gone=0;const dp=[],shift=[];
play(I,()=>{const b=B=loadLean(file,{sw,probes:[['if (d.volS >= 300 && d.vol.size >= 6) {','if (false) {']]}),a=loadLean(file,{sw,probes:[['if (d.volS >= 300 && d.vol.size >= 6) {','if (false) {']]}),stop=a.L.interrupt;a.L.interrupt=()=>{stop();b.L.interrupt();};return a;},(r,p,t,why,row,x)=>{
  if(why||t<t0)return;const q=B.L.__structure(x.s,'CE',x.now,x.src,x.more);if(t<t1||!r.d||!q.d)return;n++;const a=r.d,b=q.d;
  if([1,-1].some(k=>!same(near(a,k),near(b,k))))next++;
  const td=[[a.sup,b.sup],[a.res,b.res]].map(([u,v])=>[u?.z.p??null,v?.z.p??null]);if(td.some(([u,v])=>!same(u,v)))tested++;for(const [u,v] of td)if(u!==null&&v!==null)shift.push(Math.abs(u-v));
  const d=Math.abs(pts(r)-pts(q));dp.push(d);if(d>=.5)moved++;
},{to:to?at(I.day,to):Infinity});
const c=process.cpuUsage(c0),pc=x=>(100*x/n).toFixed(1)+'%';
console.log(dd,file,swArg,'opened',open,'compared from',from,to||'','n',n,'| next level differs',pc(next),'| tested level differs',pc(tested),'| futures points differ by 0.5+',pc(moved),'| 90/99/100% of the difference',[.9,.99,1].map(q=>quant(dp,q).toFixed(2)).join(' '),'| cpu',((c.user+c.system)/1e6).toFixed(0));
