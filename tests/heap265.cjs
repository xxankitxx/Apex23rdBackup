'use strict';
// Generated 150-contract publications. Optional argument is a frozen project
// root. Count distinct objects reachable from the private depth histories,
// excluding all other state. This is not a measurement of bytes or latency.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
function rig(dir,observer){
  const w={evidenceObserver:observer,ApexLevels:{cross:()=>null},
    ApexFlows:{heroRows:s=>new Map(s.heroes.map(h=>[h.strike+h.rr,h]))}};
  const src=fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8');
  assert.equal(src.split('return {sample};').length,2);
  new Function('window',src.replace('return {sample};','return {sample,history:()=>hist};'))(w);
  const engine=w.ApexResearch.create();
  function next(raw){
    const {s,packet}=JSON.parse(raw);
    if(observer)w.observerInputs={state:s};
    const current={side:'CE',strike:s.atm,at:s.published_s,qty:975,net:12,score:51,coverage:90,
      rows:Array.from({length:6},()=>({value:12,quality:1,budget:15}))};
    return engine.sample(s,{current},packet);
  }
  function retained(){
    const seen=new Set(),history=engine.history();
    function visit(x){
      if(!x||typeof x!=='object'||seen.has(x))return;
      seen.add(x);
      for(const key of Reflect.ownKeys(x))visit(x[key]);
    }
    for(const p of history)visit(p.depth);
    return {samples:history.length,objects:seen.size};
  }
  return {next,retained};
}
const prior=rig(process.argv[2]||root,!!process.argv[2]),current=rig(root,true);
let start,receipts,before,after,matched=0;
for(let i=0;i<=216;i++){
  const {s,packet}=input(i/2,{price:100+i*.05});
  enrich(s,packet,150,i,2);
  start??=s.published_s;
  const c=packet.anchors.context,k='25000|CE',first=c.depth[k];
  c.oiClock='field';c.oi={[day]:{[k]:[90000-i,s.published_s-.1]}};
  if(i===2)first.asks[0][0]=1;                 // crossed
  if(i===3)first.bids[0][2]=-1;              // sale still valid
  if(i===4)delete first.asks;                // bid-only sale
  if(i===5)first.received=s.published_s+1;   // skip late receipt
  if(i===6)first.bids[4][0]=999;             // invalid fifth bid
  if(i===7)first.asks[4][0]=0;               // invalid fifth ask
  if(i===200){
    s.conductor.parallel=[0,1,2,3,4,5,7].map(j=>({
      active:true,book:'generated-'+j,accounting:{pending:{key:s.heroes[0].key,
        qty:(j===1?300:120)*65,depth_buy:99,t_in:start-2,exit_trigger_t:start+j/2-.15,t_out:start+5}}
    }));
  }
  const raw=JSON.stringify({s,packet}),a=prior.next(raw),b=current.next(raw);
  assert.deepStrictEqual(b,a,'frame '+i);
  assert.equal(JSON.stringify(b),JSON.stringify(a),'ordered JSON '+i);
  assert.equal(b.books.length>0,true);
  if(b.writers[0]?.volume>0)matched++;
  if(i===200){
    receipts=b.ledger;
    before=prior.retained();after=current.retained();
    assert.equal(after.samples,201);
    assert.ok(after.objects<before.objects);
    assert.equal(receipts[0].observedAt,start);
    assert.ok(receipts[0].price>0);
    assert.equal(receipts[1].reason,'First observed book too thin');
    for(const j of [2,5,6])assert.equal(receipts[j].reason,'First observed book invalid');
    assert.equal(receipts[5].observedAt,start+3);
    for(const j of [3,4])assert.ok(receipts[j].price>0);
  }
}
assert.ok(matched>0);
console.log(JSON.stringify({frames:217,matched,receipts:receipts.length,before,after}));
