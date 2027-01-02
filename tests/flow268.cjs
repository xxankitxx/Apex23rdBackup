'use strict';
// Generated publications only. A supplied frozen root changes just the flow
// reader. With no argument, compare against recomputing each candidate.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2];
function rig(control){
  const w={evidenceObserver:true,ApexLevels:{source:()=>({a:w.anchors}),cross:()=>null}};
  const work={peers:0,futureFormats:0,sellerMapWrites:0};
  for(const name of ['flows','research']){
    const dir=name==='flows'&&!control?root:ref||root;
    let src=fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='flows'){
      if(control&&!ref)src=src.replace('const peersOnly=allPeers','const peersOnly=false')
        .replace('common.future??=','');
      src=src.replace('const same=peer.rr===side;','work.peers++;$&')
        .replace('sign(adjustedFuture,0)','(work.futureFormats++,$&)')
        .replace('legs.set(leg,row);','work.sellerMapWrites++;$&');
    }
    new Function('window','work',src)(w,work);
  }
  function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.observerInputs={state:s};w.anchors=packet.anchors;
    const evaluate=w.ApexFlows.prepare(s),out={flows:[]};
    function take(h,slim){
      const {flow,position,sellers}=evaluate(h.rr,{strike:h.strike,qty:975,slim,omitQueueFacts:slim});
      out.flows.push(flow);
      if(!slim)out[h.rr]={position,sellers};
    }
    if(s.pos)take(s.pos,false);
    else{
      // Vary the order of full and compact views. Include the other two
      // observable queues outside the eight peer slots and six rejected
      // targets, then request their full signed-rate diagnostics.
      const order=Array.from({length:16},(_,n)=>n);
      if(i%2)order.reverse();
      for(const j of order)take(s.heroes[j],j>=2);
      for(const j of [10,11])take(s.heroes[j],false);
    }
    return out;
  }
  return {read,work,reset:w.ApexFlows.reset};
}
const before=rig(true),after=rig(false);
let pre=0,held=0,sold=0,views=0,details=0,partial=0;
for(const hz of [2,4,5]){
  before.reset();after.reset();
  let pos;
  // Seed one minute's endpoints, then sample every tick around the sale.
  for(let i=0;i<=68*hz;i+=i<50*hz?5*hz:1){
    const sec=i/hz,{s,packet}=input(sec,{f:12*Math.sin(sec/9),price:100+Math.sin(sec/4)});
    enrich(s,packet,150,i,hz);
    if(sec===58){
      const {id,key,strike,rr,expiry}=s.heroes[0];
      pos={id,key,strike,rr,expiry,qty:975,t_in:s.published_s};
    }
    if(sec<58)pre++;
    else if(sec<61){s.pos=pos;held++;}
    else{s.trades=[{...pos,t_out:pos.t_in+3}];sold++;}
    if(sec>=50)switch(i%11){
      case 1:s.heroes[3].age_s=6;break;
      case 2:s.heroes.at(-1).id=s.heroes[5].id;break;
      case 3:s.fut_depth_age_s=8;break;
      case 4:for(const h of s.heroes)h.depth_age_s=8;break;
      case 5:s.atm+=50;break;
      case 6:s.heroes[0].depth_bid=null;break;
      case 7:delete s.heroes[7].agg_s;break;
      case 8:for(const h of s.heroes)h.imb_q=0;break;
    }
    const raw=JSON.stringify({s,packet}),a=before.read(raw,i),b=after.read(raw,i);
    assert.deepStrictEqual(b,a,'readings '+hz+' Hz '+i);
    assert.equal(JSON.stringify(b),JSON.stringify(a),'ordered bytes '+hz+' Hz '+i);
    views+=b.flows.length;
    const rows=b.CE.sellers.facts?.tables[1]?.rows;
    if(rows){
      const keys=rows.map(row=>row[0]);
      assert.deepStrictEqual(keys,[...new Set(keys)].sort());
      details+=keys.length;
      if(keys.length<10)partial++;
    }
  }
}
assert.ok(pre&&held&&sold&&details&&partial);
for(const k of ['peers','futureFormats'])assert.ok(after.work[k]>0&&after.work[k]<before.work[k]);
assert.equal(after.work.sellerMapWrites,0);
if(ref)assert.equal(before.work.sellerMapWrites,details);
console.log(JSON.stringify({pre,held,sold,views,details,partial,frozen:!!ref,before:before.work,after:after.work}));
