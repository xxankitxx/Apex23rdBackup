'use strict';
// Generated frames only. To compare every journal row with an earlier
// learning254.js, pass --control PATH. No production settings or disk I/O.
const assert=require('node:assert/strict'),crypto=require('node:crypto'),fs=require('node:fs');
const {settings,input}=require('./premium232.cjs'),{base,day}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254'])
  require('../apex/static/'+file+'.js');
const updated=window.ApexLearning254;
const i=process.argv.indexOf('--control');
if(i>=0)new Function('window',fs.readFileSync(process.argv[i+1],'utf8'))(window);
const prior=i>=0?window.ApexLearning254:null;
window.ApexLearning254=updated;
const original=window.ApexResearch;
let requests=0;
window.ApexResearch={...original,shadowQuote(...args){requests++;return original.shadowQuote(...args);}};
const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
  'labExpansion','labContinuation','labProtection'];
const key=(strike,rr)=>'NIFTY|OPT|'+day+'|'+strike+'|'+rr;
const event=(book,strike=25000,rr='CE')=>({book,leg:{strike,rr,key:key(strike,rr),expiry:day}});
const group=books.map(name=>event(name));
const mixed=books.map((name,j)=>event(name,25000+(j%3-1)*50,j%2?'CE':'PE'));
function generate(t,width,faults){
  const {s,packet}=input(t,{f:0,iv:15+t/1000,extra:{champion:'conductor',w0:day,spot:25000}});
  const first=s.heroes[0],depth=packet.anchors.context.depth;
  const candidates=new Map();
  s.heroes=[];
  for(const rr of ['CE','PE'])for(const offset of [0,1,2,-1]){
    const strike=25000+(rr==='CE'?-50:50)*offset;
    const h={...first,strike,rr,id:2+s.heroes.length,delta:rr==='CE'?.55:-.55,agg_b:20,agg_s:10,ttq:1000+t};
    if(faults&&t===43&&h.id===2)h.id+=500;
    if(faults&&t===26)h.bqty=65;
    if(faults&&t===35)h.age_s=6;
    s.heroes.push(h);
    depth[strike+'|'+rr]={...depth['25000|CE'],bids:[[100,4000],[99,4000]],asks:[[100.25,4000],[101,4000]]};
    const factor={at:s.published_s,strike,side:rr,quoteId:h.id,flowReady:true,pending:false,score:12,
      rows:[{id:'anchor'},{id:'stocks',quality:1,value:16},{id:'flow',quality:.8,value:12},
        {id:'oi'},{id:'structure',quality:1,value:10}]};
    candidates.set(key(strike,rr),factor);
  }
  for(let j=8;j<width;j++)s.heroes.push({...first,strike:26000+j*50,id:100+j});
  // Same normalized key and token, different strike type. A valid source
  // quote must never fund the malformed lead, regardless of probe order.
  if(faults&&(t===1||t===28))s.pos={...event('lead').leg,id:2,src:'apex_edge',
    t_in:s.published_s,strike:t===1?'25000':null};
  if(faults&&t===60)s.w0='2026-12-24';
  if(faults&&t===71)s.greek_age_s=4;
  if(faults&&t>=6&&t<=9)s.pos_pending=true;
  const events=faults?(t%27===1?mixed:[]):(t%200<4&&t<=603?group:[]);
  return {s,packet,f:{candidates},opts:{events,sequenceBreak:!!(faults&&t===13)}};
}
function measure(width,faults){
  const methods=prior?[prior,updated]:[updated],n=faults?400:1212;
  const runs=methods.map(api=>({lab:api.create(settings,day,'generated','test'),ms:[],count:0,calls:0,
    hash:crypto.createHash('sha256')}));
  let coverage,far=0;
  for(let tick=0;tick<=n;tick++){
    const {s,packet,f,opts}=generate(faults?tick/2:tick,width,faults);
    if(tick===n){s.phase='CLOSED';s.feed='DONE';opts.terminal=true;}
    window.niftyBreadth=[packet];
    const current=tick%2?[...runs].reverse():runs;
    let expected;
    for(const v of current){
      // Each implementation gets its own cache for this publication.
      window.observerInputs={state:s};
      opts.heroes=window.ApexFlows.heroRows(s);
      requests=0;
      const start=performance.now();
      const rows=v.lab.step(s,f,opts);
      v.ms.push(performance.now()-start);
      v.calls+=requests;v.count+=rows.length;
      const serialized=JSON.stringify(rows);
      if(expected!==undefined)assert.equal(serialized,expected,'receipt mismatch at '+tick);
      expected=serialized;
      v.hash.update(serialized);
      if(v===runs.at(-1)){
        far+=rows.filter(r=>r.kind==='horizon').length;
        if(opts.terminal)coverage=rows.at(-1).coverage;
      }
    }
  }
  assert.equal(Object.keys(coverage.bySlot).length,8);
  if(!faults){
    assert.equal(coverage.capacity,32);
    // Four 32-probe bursts: 8 over the short cap per burst, then 96
    // funded probes competing for 48 simultaneous extended slots.
    assert.equal(coverage.extendedCapacity,48);
    assert.ok(far>0);
    if(prior)assert.ok(runs[1].calls<runs[0].calls);
  }
  const result=runs.map((v,j)=>{
    const times=v.ms.slice(20).sort((a,b)=>a-b),q=k=>+times[Math.ceil(k*times.length)-1].toFixed(5);
    return {build:methods[j]===updated?'current':'control',calls:v.calls,rows:v.count,hash:v.hash.digest('hex'),
      median:q(.5),p95:q(.95),p99:q(.99),max:q(1)};
  });
  return {width,faults,frames:n+1,capacity:coverage.capacity,extendedCapacity:coverage.extendedCapacity,far,result};
}
console.log(JSON.stringify([measure(8,false),measure(150,false),measure(150,true)]));
