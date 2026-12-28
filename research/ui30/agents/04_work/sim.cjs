'use strict';
const fs=require('fs');global.window={evidenceObserver:true};
require('D:/ApexOptions/apex/static/insight-model.js');const E=window.ApexEvidence;
const H=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const pc=(a,b)=>(100*a/b).toFixed(2)+'%';
const calls={};
for(const d of ['23','24']){
 const R=fs.readFileSync(__dirname+'/in'+d+'.jsonl','utf8').trim().split('\n').map(JSON.parse);
 const T=new Map();for(const r of R){const k=r.trade.join();if(!T.has(k))T.set(k,[]);T.get(k).push(r);}
 const day='2026-12-'+d,tot={};const add=(k,v)=>tot[k]=(tot[k]||0)+v;
 let why={};const read={},noev={same:0,all:0,abs:0,none:0};
 for(const [k,X] of T){
  const t0=X[0].trade[1],end=X.at(-1).at,side=X[0].contract[1],strike=X[0].contract[0];
  let firstScore=null,firstTotal=null,firstCall=null,buckets={},flips=0,pb=null;const tots=[];
  for(const r of X){
   const [net,cov,sc,g,ess,pend]=r.reading;
   const ready=r.own!=null&&r.top!=null;
   const raw={};['anchor','stocks','flow','position','structure','sellers'].forEach((n,i)=>{const q=r.detail[i];raw[n]=q[1]?{value:q[2],quality:q[1]}:null;});
   const A=r.halted?{score:null,net:0,coverage:0}:E.assess(raw,ess||ready,true);
   if(!r.halted&&Math.abs(A.net-net)>1e-6)add('netmismatch',1);
   r.sc=A.score; r.net=net; r.cov=cov;
   if(sc==null&&A.score!=null)add('gained_by_sweep',1);
   if(A.score==null){const w=r.halted?'pause':cov<75&&!(ess||ready)?'both':cov<75?'coverage':'fill/size';why[w]=(why[w]||0)+1;}
   const m=r.m, s={mode:'live',now:day+' '+H(r.at),published_s:r.at,pos:{key:r.trade[0],t_in:r.trade[1],src:r.trade[3]},voice:{},forecast:{rows:[]}};
   const x={agree:r.a+r.d?{agree:Array(r.a).fill(1),disagree:Array(r.d).fill(1)}:null};
   if(m){ s.voice.now=m.now; if(m.held?.key===r.trade[0]){s.voice.hold={cond:{readings:(m.held.conditions||[]).map(c=>({dir:c[1]}))}};s.pos.win_chance=m.held.win_chance;}
    const f=m.forecast?.[side]; if(f)s.forecast.rows=[{side,tag:'exe',strike:f.strike,up:f.up,down:f.down}];
    if(m.watch)x.side={ok:true,day,made:r.at,calls:m.watch.CE,puts:m.watch.PE};
    if(m.premium)x.hold={ok:true,day,events:['CE','PE'].flatMap(q=>Array(m.premium[q]).fill({active:true,side:q}))};
    if(m.lab)x.lab={plain:{rows:[{k:'way',text:m.lab}]}};}
   const a={side,strike,net:r.halted?0:net,coverage:r.halted?0:cov};
   const c=r.c=E.callTotal(s,a,x);
   const c2=E.callTotal(s,{...a,coverage:0},x);
   if(!r.halted){noev.all++;if(c2.bucket===c.bucket)noev.same++;if(c2.bucket==='none')noev.none++;else noev.abs+=Math.abs(c2.total-c.total);}
   for(const q of c.rows){const z=read[q.id]??={null:0,zero:0,said:0,flips:0,was:null};const st=q.x==null?'null':q.x===0?'zero':'said';z[st]++;if(z.was!==null&&(z.was==='null')!==(st==='null'))z.flips++;z.was=st;}
   if(firstScore==null&&A.score!=null)firstScore=r.at-t0;if(firstTotal==null&&c.n>0)firstTotal=r.at-t0;if(firstCall==null&&c.bucket!=='none')firstCall=r.at-t0;
   if(!r.halted){buckets[c.badge]=(buckets[c.badge]||0)+1;if(pb&&pb!==c.badge)flips++;pb=c.badge;if(c.total!=null)tots.push(c.total);}
   for(const [k2,,mk] of r.marks)if(mk&&(k2!=='fill'||r.at-t0<1))(calls[H(r.at)+k2]??={rec:mk,sim:{b:c.bucket,total:c.total&&+c.total.toFixed(1),n:c.n,of:c.of,x:Object.fromEntries(c.rows.map(q=>[q.id,q.x&&+q.x.toFixed(2)]))}});
  }
  // second by second, as the page would hold it
  const keep={},ages=[];let i=-1,secs=0,o={P0:0,P1:0,P2:0,N:0,NA:0,C:0,CP:0,CF:0,CA:0},maxAge=0,blank=[],sw={},was={};
  let seen=-1,kScore=null,kCall=null,kNet=null,kTot=null;
  for(let t=t0;t<=end+1e-6;t+=1){
   while(i+1<X.length&&X[i+1].at<=t+1e-6)i++;
   secs++;const r=X[i],age=t-r.at,pause=r.halted||age>4.5;
   if(pause)kScore=kCall=null;
   const step=(key,v)=>{o[key]+=v?1:0;if(was[key]!==undefined&&was[key]!==!!v)sw[key]=(sw[key]||0)+1;was[key]=!!v;};
   step('P0',!pause&&r.reading[2]!=null);step('P1',!pause&&r.sc!=null);
   if(!pause){const q=E.steady(kScore,1,r.at,r.sc!=null?r.sc:null);kScore=q.keep;step('P2',q.value!=null);
    const c=E.steady(kCall,1,r.at,r.c.bucket!=='none'?r.c:null);kCall=c.keep;step('C',c.value!=null);}
   else{step('P2',0);step('C',0);}
   const fresh=!pause&&r.cov>=25;if(fresh)kNet=r.at;step('N',fresh);step('NA',fresh||kNet!=null&&t-kNet<=60);
   const f2=!pause&&r.c.n>=1;if(f2)kTot=r.at;step('CF',f2);step('CA',f2||kTot!=null&&t-kTot<=60);
   if(!f2)maxAge=Math.max(maxAge,kTot==null?999:t-kTot);
  }
  add('secs',secs);for(const q in o)add(q,o[q]);for(const q in sw)add('sw_'+q,sw[q]);
  tots.sort((a,b)=>a-b);
  console.log(d,X[0].trade[0].slice(-8),X[0].trade[3],'secs',secs,'| first score',firstScore,'total',firstTotal,'call',firstCall,'|',JSON.stringify(o),'sw',JSON.stringify(sw),'maxAge',maxAge.toFixed(0));
  if(d==='24')console.log('    total min/med/max',tots[0]?.toFixed(0),tots[tots.length>>1]?.toFixed(0),tots.at(-1)?.toFixed(0),JSON.stringify(buckets),'badge changes',flips);
 }
 console.log('TOTAL',d,Object.entries(tot).map(([k,v])=>k+' '+v+(k!=='secs'&&!k.startsWith('sw')?' '+pc(v,tot.secs):'')).join(' | '));
 console.log('why no score, present code',why,'rows',R.length);
 console.log('without evidence row',noev.same,noev.all,'none',noev.none,'mean abs change',(noev.abs/(noev.all-noev.none)).toFixed(1));
 for(const k in read)console.log('   ',k,JSON.stringify({...read[k],was:undefined}));
}
for(const k in calls)console.log(k,JSON.stringify(calls[k].rec),'\n      SIM',JSON.stringify(calls[k].sim));
