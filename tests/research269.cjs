'use strict';
// Generated publications only. Optional argv[2] is the frozen Doc 268 root.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2],far='2027-01-12',monthly='2027-01-26';
const source=dir=>fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8');
function rig(dir){
  const w={evidenceObserver:true,ApexLevels:{cross:()=>null},
    ApexFlows:{heroRows:s=>new Map(s.heroes.map(h=>[h.strike+h.rr,h]))}};
  const work={keys:0,projects:0};
  const src=source(dir).replace("const id=(k,rr)=>k+'|'+rr;","const id=(k,rr)=>(work.keys++,k+'|'+rr);")
    .replace('function projected(delta,gamma,call,x,carry,vol){','$&work.projects++;');
  new Function('window','work',src)(w,work);
  const R=w.ApexResearch,history=R.create();
  return {work,R,sample(s,f,p){
    w.observerInputs={state:s};
    return history.sample(s,f,p);
  }};
}
const next=rig(root),old=ref&&rig(ref);
function match(a,b){
  if(!old)return;
  assert.deepStrictEqual(a,b);
  assert.equal(JSON.stringify(a),JSON.stringify(b));
}
// The old loop could never advance on these inputs. Run only the new
// reader in a time-limited context, including a grid that stalls partway.
const extreme=vm.runInNewContext(source(root)+
  ";[1e30,-1e30,Infinity,-Infinity,Number.MAX_VALUE,2**59,'25000','1000000000000'].map(k=>window.ApexResearch.termView({oi:{a:{}}},10,k))",
  {window:{}},{timeout:1000});
assert.equal(JSON.stringify(extreme),'[[],[],[],[],[],[],[],[]]');
const valid={'25000|CE':[100,10],'25000|PE':[101,10]};
const pair=next.R.termView({made:10,oi:{missing:null,present:valid}},10,25000);
assert.deepStrictEqual(pair,next.R.termView({made:10,oi:{present:valid}},10,25000));
assert.equal(pair[0].pairs,1);
next.work.keys=0;
let bounded=0,partial=0;
for(let i=0;i<240;i++){
  const {s,packet}=input(i);
  enrich(s,packet,10,i,1);
  // Force different floors for the same long and short contract.
  for(const [j,h] of s.heroes.entries()){
    h.bid=i?(.01+(i+j)%16):100;
    h.ask=h.bid+(i%7+1)*.25;
    if(i%11===4&&j===0)h.age_s=3.0001;
    if(i%11===5&&j===1)h.gamma=-1;
    if(i%11===6&&j===4)h.vega=Number.MAX_VALUE;
    if(i%11===7&&j===2)h.ask=null;
  }
  if(i%11===8)s.greek_age_s=2.0001;
  if(i%11===9)s.published_s=Date.parse(day+'T15:25:00+05:30')/1000+(i%2)/1000;
  const map=new Map(s.heroes.map(q=>[q.strike+'|'+q.rr,q]));
  if(i%11===10)map.delete('25000|CE');
  const args=[s,map,null,{px:s.fut_ltp+(i%2?5:-5),t:s.published_s-60}];
  const a=next.R.scenarios(...args);
  match(a,old?.R.scenarios(...args));
  if(!i){
    assert.equal(next.work.projects,24);
    assert.equal(next.work.keys,6);
    if(old)assert.equal(old.work.projects,44);
  }
  bounded+=a.result.filter(r=>r.why==='Projection outside spread bounds').length;
  partial+=a.result.filter(r=>r.why==='Missing fresh leg').length;
}
assert.ok(bounded&&partial);
const scenarios={before:old&&{...old.work},after:{...next.work}};
let held=0,sold=0,shifts=0,calendars=0,malformed=0,position=null;
for(let i=0;i<104;i++){
  const {s,packet}=input(i,{price:100+Math.sin(i/4)});
  enrich(s,packet,10,i,1);
  const t=s.published_s,c=packet.anchors.context,h=s.heroes[0];
  const key='25000|CE',at=t-.1;
  s.w1=far;c.monthly=monthly;c.oiClock='field';c.oi={};
  c.terms[far]={[key]:[120,121,at]};
  for(const expiry of [day,far,monthly]){
    if(expiry!==day&&i%4===1)continue;
    const quotes=c.oi[expiry]={};
    for(let n=-10;n<=10;n++)for(const rr of ['CE','PE'])
      quotes[(s.atm+50*n)+'|'+rr]=[5000+n+(expiry===day?-i:i),at];
    if(i%7===2)quotes[key]=null;
    if(i%7===3)quotes[key][1]=t-5.001;
    if(i%7===4)quotes[key][0]=-1;
  }
  if(i%9===3){packet.stocks[7]=null;malformed++;}
  if(i%9===6)c.depth[key].asks[0][2]=-1;
  if(i===12)position={rr:h.rr,strike:h.strike,id:h.id,key:h.key,t_in:t,entry:h.ask,qty:975,
    true_fill:true,fill_in:'sweep',fill_entry:h.ask,buy_fee:40};
  if(i>=12&&i<76){s.pos=position;held++;}
  if(i>=76){s.trades=[{...position,t_out:position.t_in+64}];sold++;}
  const f={current:{at:t,side:h.rr,strike:h.strike,qty:975,coverage:90,net:10,
    rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10}))}};
  const a=next.sample(s,f,packet);
  match(a,old?.sample(s,f,packet));
  assert.equal(a.market.stocks.length,i%9===3?49:50);
  shifts+=a.matched.shifts.length;calendars+=a.matched.calendars.length;
}
assert.ok(shifts&&calendars&&held&&sold&&malformed);
if(old)for(const k of ['projects','keys'])assert.ok(next.work[k]<old.work[k]);
console.log(JSON.stringify({scenarios,bounded,partial,held,sold,shifts,calendars,malformed,before:old?.work,after:next.work}));
