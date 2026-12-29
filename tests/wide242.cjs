'use strict';
// No live files. Optional argv[2] is Doc 241's apex/static directory.
const fs=require('node:fs'), assert=require('node:assert/strict'),path=require('node:path');
const {message}=require('../research/audits/observer_compare234.cjs');
function load(dir){
  const w={evidenceObserver:true};
  for(const module of ['flows','research']){
    let s=fs.readFileSync(path.join(dir,'insight-'+module+'.js'),'utf8');
    if(module==='research'){
      assert.ok(s.includes('window.ApexResearch={'));
      s=s.replace('window.ApexResearch={','window.heroMap=heroMap;window.ApexResearch={');
    }
    new Function('window',s)(w);
  }
  return w;
}
const after=load(path.resolve(__dirname,'../apex/static'));
const before=process.argv[2]&&load(path.resolve(process.argv[2]));
function check(w,s,a){
  w.ApexLevels={source:()=>({a})};
  const frame=w.observerInputs={state:s};
  const raw=w.ApexFlows.heroRows(s);
  let visits=0;
  const iterator=raw[Symbol.iterator];
  raw[Symbol.iterator]=function*(){
    for(const item of iterator.call(this)){visits++;yield item;}
  };
  const read=w.ApexFlows.prepare(s),quotes=w.heroMap(s);
  const checks=[];
  for(const rr of ['CE','PE'])for(const strike of [s.atm,s.atm-100,s.atm+50,s.atm+300])
    checks.push(read(rr,{strike,qty:65}));
  delete raw[Symbol.iterator];
  if(w===after && raw.size>11){
    assert.ok(frame.heroActive.size<=10);
    assert.deepEqual([...frame.heroActive],[...raw].filter(([,row])=>row!==null));
  }
  w.observerInputs=null;
  return {out:{checks,quotes:[...quotes],rejections:[...raw]},visits};
}
let checked=0;
for(let i=0;i<128;i++){
  const width=i%8===7?8:i%8===6?12:150;
  const [,a,b]=message(i*4,width);
  const s=JSON.parse(b.split('\t')[1]),anchor=JSON.parse(a.split('\t')[1]).anchors;
  const h=s.heroes,first=h[0],last=h.at(-1);
  const key='NIFTY|OPT|'+s.w0+'|25000|CE';
  switch(i%16){
    case 1:last.id=first.id;break;
    case 2:last.key=key;break;
    case 3:h.push({...first});break;
    case 4:h.reverse();break;
    case 5:first.expiry='2000-01-01';break;
    case 8:h.unshift({...last,id:first.id});break;
    case 9:s.atm+=150;break;
    case 10:s.pos={key,strike:25000,id:first.id,rr:'CE',qty:975,t_in:s.published_s-.25,mark_stale:true};break;
    case 11:s.pos={key,strike:25000,id:first.id,rr:'CE',qty:975,t_in:s.published_s-.25};break;
    case 12:h.push({id:first.id,rr:'invalid',strike:0});break;
    case 13:s.atm='25000';break;
    case 14:h.push(null,{id:-1,strike:24950,rr:'PE'});break;
    case 15:h.splice(1);break;
  }
  if(i===33)s.reconnects++;
  const x=check(after,s,anchor),old=before&&check(before,s,anchor);
  if(old)assert.deepEqual(x.out,old.out,'source mismatch at '+i);
  if(!i){
    assert.equal(x.out.rejections.length,150);
    assert.equal(x.out.rejections.filter(([,r])=>r===null).length,140);
    assert.equal(x.visits,0);
    if(old)assert.equal(old.visits,450);
    console.log('Raw-map rows revisited after validation on a fresh 150-row receipt',old?.visits,'→',x.visits);
  }
  checked+=x.out.checks.length;
}
function counted(w){
  let reads=0;
  const quote=new Proxy({rr:'CE',delta:.51,gamma:.001,theta:-.22,vega:3.2},{
    get(o,k){reads++;return o[k];}
  });
  const answer=w.ApexResearch.required(quote,34,5,-1);
  return {answer,reads};
}
const curr=counted(after),orig=before&&counted(before);
assert.equal(curr.reads,5);
if(orig){assert.equal(orig.answer,curr.answer);assert.ok(curr.reads<orig.reads);}
console.log('Quote field reads in one target search',orig?.reads,'→',curr.reads);
let seed=242,checks=0;
const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
for(let i=0;i<12000;i++){
  const d=i%2?1:-1;
  const h={rr:d>0?'CE':'PE',delta:d*(i%11?rnd():1),gamma:i%7?rnd()*.1:0,theta:-rnd()*2,vega:50*rnd()};
  const tau=i%8, iv=(i%3)-1;
  const x=i%4===0?0:i%4===1?d*200:i%4===2&&h.gamma?(d-h.delta)/h.gamma:(rnd()-.5)*500;
  const m=after.ApexResearch.move(h,x,tau,iv);
  if(before)assert.equal(m,before.ApexResearch.move(h,x,tau,iv));
  const cost=i%3===0?m:i%3===1?m+1e-12:rnd()*240-20;
  const need=after.ApexResearch.required(h,cost,tau,iv);
  if(before)assert.equal(need,before.ApexResearch.required(h,cost,tau,iv));
  else assert.ok(need===null||(need>=0&&need<=200));
  checks++;
}
console.log('PASS',checked,'readings and',checks,'Greek moves and target searches',before?'identical to reference':'');
