'use strict';
const {model,strip,OLDAPP,read}=require('./lib.cjs');
const t=read('D:/ApexOptions/tests/ideas184_model.cjs');
const a=t.indexOf('const muts=['), b=t.indexOf('\n  ];',a)+3;
const others=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
const srcBook='ts_c20_9y',expiry='2026-12-24';
const row=(s,i)=>s.conductor.alignment.rows[i];
const muts=new Function('row','srcBook','expiry',t.slice(a,b+2)+';return muts;')(row,srcBook,expiry);
// extra mutations of my own around expiry / w0 / types
muts.push(s=>{s.w0='2026-12-31';}, s=>{s.w0=undefined;}, s=>{s.w0='';}, s=>{s.w0='2026-12-24 ';}, s=>{s.w0=20261224;},
  s=>{s.w0='2026-12-31';s.pos.key=s.conductor.alignment.key='NIFTY|OPT|2026-12-31|25000|CE';s.pos.expiry='2026-12-31';},
  s=>{s.pos.key=s.conductor.alignment.key='NIFTY|OPT|2026-12-31|25000|CE';s.pos.expiry='2026-12-31';},
  s=>{delete s.pos.expiry;}, s=>{s.pos.source_instance=undefined;}, s=>{s.published_s=101;}, s=>{s.mode='paper';},
  s=>{s.conductor.policy='adaptive';}, s=>{s.conductor.policy='adaptive';s.conductor.members=null;});
function snapshot(){
  const key='NIFTY|OPT|'+expiry+'|25000|CE';
  const p={rr:'CE',key,expiry,strike:25000,qty:65,id:4,t_in:101,trigger_t:100.5,src:srcBook,source_instance:srcBook};
  const alignment={...p,expected:[...others],rows:others.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null}))};
  return {pos:p,champion:'conductor',mode:'live',feed:'LIVE',health:{lag_s:0},now:'2026-12-23 10:10:10',atm:25000,w0:expiry,published_s:102,
    conductor:{policy:'summit',members:[srcBook,...others].map(book=>({book})),features:[],alignment,src:srcBook}};
}
const wn=model(), sn=strip(wn), wo={}, so=strip(wo,OLDAPP);
let n=0,diff=0;const kinds=new Map();
const run=(fns,label)=>{
  const x=snapshot(),y=snapshot();
  for(const f of fns){try{f(x);f(y);}catch{return;}}
  const N=sn.show(x),O=so.show(y);n++;
  if(N.state!==O.state||N.html!==O.html){diff++;
    const w0inv=x.pos&&typeof x.pos.key==='string'&&x.w0&&x.w0!==x.pos.key.split('|')[2];
    const k=O.state+' -> '+N.state+(w0inv?' [w0 != position expiry]':' [OTHER]')+(N.state===O.state?' (html only)':'');
    kinds.set(k,(kinds.get(k)||0)+1); if(!w0inv&&kinds.get(k)<4)console.log('  other diff:',label,'\n    old:',O.text,'\n    new:',N.text);}
};
muts.forEach((f,i)=>run([f],'single '+i));
for(let i=0;i<muts.length;i++)for(let j=0;j<muts.length;j++)if(i!==j)run([muts[i],muts[j]],'pair '+i+'+'+j);
for(let i=0;i<muts.length;i+=3)for(let j=1;j<muts.length;j+=4)for(let k=2;k<muts.length;k+=5)if(i!==j&&j!==k&&i!==k)run([muts[i],muts[j],muts[k]],'triple '+i+'+'+j+'+'+k);
console.log(n+' old-strip vs new-strip comparisons, '+diff+' differ');
for(const [k,v] of kinds)console.log('  ',v,k);
