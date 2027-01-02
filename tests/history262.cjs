'use strict';
// Synthetic quotes only. Optional argv[2] is a frozen Doc 261 tree.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2];
function load(dir){
  const w={evidenceObserver:true,ApexLevels:{cross:()=>null}},stats={projects:0};
  const read=(base,name)=>fs.readFileSync(path.join(base,'apex/static/insight-'+name+'.js'),'utf8');
  new Function('window',read(ref||root,'flows'))(w);
  const src=read(dir,'research'),tag='function projected(delta,gamma,call,x,carry,vol){';
  assert.equal(src.split(tag).length,2);
  new Function('window','stats',src.replace(tag,tag+'stats.projects++;')
    .replace('window.ApexResearch={','window.targets=targets;window.ApexResearch={'))(w,stats);
  const history=w.ApexResearch.create();
  return {w,stats,sample(s,f,b){
    w.observerInputs={state:s};
    return history.sample(s,f,b);
  }};
}
const results=[];
for(const width of [8,150]){
  const next=load(root),old=ref&&load(ref);
  let first,rows=0;
  for(let i=0;i<320;i++){
    const {s,packet}=input(i/4);
    enrich(s,packet,width,i,4);
    const t=s.published_s,h=s.heroes[i%2];
    if(i>=80&&i<180)s.pos={key:h.key,rr:h.rr,strike:h.strike,id:h.id,t_in:t-1,qty:975,
      entry:h.ask,true_fill:true,fill_in:'sweep',fill_entry:h.ask,buy_fee:40};
    if(i%13===4)h.iv=.9;
    if(i%17===9)s.greek_age_s=2.1;
    if(i%19===6)h.age_s=4;
    if(i%23===5)delete packet.anchors.context.depth[h.strike+'|'+h.rr];
    if(i%29===13)s.health.lag_s=7;
    const reading=q=>({at:t,strike:q.strike,side:q.rr,qty:975,net:21,coverage:95,essential:true,
      pending:false,score:15,grade:'Well supported',rows:[15,20,30,12,15,8].map(budget=>
        ({quality:1,budget,value:10,points:1,reactions:{FUT:{resistance:{distance:100},support:{distance:100}}}}))});
    const f={current:reading(h),candidates:new Map(s.heroes.slice(0,10).map(q=>[q.key,reading(q)]))};
    const out=next.sample(s,f,packet);
    rows+=out.cost?.filter(r=>r.needs).length||0;
    if(old){
      const expected=old.sample(s,f,packet);
      assert.deepStrictEqual(out,expected);
      assert.equal(JSON.stringify(out),JSON.stringify(expected));
      if(!i)assert.ok(next.stats.projects<old.stats.projects);
    }
    if(!i)first=[old?.stats.projects,next.stats.projects];
  }
  assert.ok(rows>1000);
  if(old)assert.ok(next.stats.projects<old.stats.projects);
  results.push({width,frames:320,rows,first,projects:[old?.stats.projects,next.stats.projects]});
}
// Independent single-target searches check boundary comparisons and rounding.
const {w}=load(root),R=(ref?load(ref).w:w).ApexResearch;
let seed=262;
const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
const cases=12000;
for(let i=0;i<cases;i++){
  const d=i%2?1:-1,qty=65*(1+i%34),slice=i%7?1755:65,bid=1+500*rnd(),debit=qty*(bid+.05);
  const h={rr:d===1?'CE':'PE',delta:d*(i%13?rnd():1),gamma:i%11?.05*rnd():0,
    theta:-10*rnd(),iv:i%7?15:1,vega:25*rnd()};
  const result=w.targets(h,debit,qty,slice,bid);
  for(const [p,base,adverse] of result){
    const c=((debit*(1+p/100)+R.fees(qty,0,false,slice))/qty)/(1-1.18*.0003563-.0015)-bid;
    assert.equal(base,R.required(h,c,5,0));
    assert.equal(adverse,h.iv>1?R.required(h,c,5,-1):null);
  }
}
console.log(JSON.stringify({cases,results}));
