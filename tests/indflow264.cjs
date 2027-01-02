'use strict';
// Compare a warm observer with a full row validation outside the observer.
// A supplied reference directory also checks the original poll handling.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir,repair){
  const w={ApexSwitches:{REPEATED_OI_POLL_REPAIR:repair}};
  new Function('window',fs.readFileSync(path.join(dir,'apex/static/insight-flows.js'),'utf8'))(w);
  return w;
}
const cold=load(reference),warm=load(root);
let frames=0,late=0;
function compare(s){
  const f=warm.observerInputs={state:s};
  const a=cold.ApexFlows.heroRows(s),b=warm.ApexFlows.heroRows(s);
  assert.deepStrictEqual([...b.keys()],[...a.keys()]);
  for(const [key,r] of a)assert.equal(b.get(key),r);
  if(s.heroes.length>11 && a.size>11)assert.deepStrictEqual([...f.heroActive],[...a].filter(([,r])=>r!==null));
  else assert.equal(f.heroActive,null);
  // A caller may discard or alter both maps after this publication.
  b.clear(); f.heroActive?.clear();
  frames++;
}
for(const width of [11,12,149,150,151]){
  const {s,packet}=input(0);enrich(s,packet,width,0,1);
  const seed=JSON.stringify({atm:s.atm,w0:s.w0,heroes:s.heroes});
  for(const change of [
    (a,z)=>{z.id=a.id;}, (a,z)=>{z.key=a.key;}, (a,z)=>{a.expiry='2027-01-12';},
    (a,z)=>Object.assign(z,a), (a,z)=>{z.rr='XX';z.id=a.id;},
    (a,z)=>{a.id=0;z.id=-0;}, (a,z)=>{delete a.id;delete z.id;},
    (a,z)=>{z.strike=a.strike;z.rr=a.rr;delete z.key;},
    (a,z)=>{z.strike='25000';z.rr='CE';z.id=a.id;},
    (a,z)=>{a.bid=7;z.ask=null;}
  ]){
    const x=JSON.parse(seed);
    compare(x);
    // Reuse the same row objects in a new observer frame. The identity
    // cache must not follow a mutated input object into the next frame.
    change(x.heroes[0],x.heroes.at(-1));
    compare(x);
    compare(JSON.parse(seed));
    const y=JSON.parse(seed);y.atm=y.heroes.at(-1).strike;
    compare(y);
    compare({...y,atm:null});
  }
}
for(const repair of [true,false]){
  const a=load(reference,repair),b=load(root,repair),retained=[];
  // Repeated figures under distinct receipts become stale only with repair.
  const counts=repair ? [1,2,2,2,2,3] : [1,2,3,4,5,6];
  counts.push(0,1,0,1,0,1,1);
  for(const sec of [0,4,64,124,184,185,186,187,188,189,190,191,192]){
    const {s,packet}=input(sec);enrich(s,packet,12,sec,1);
    s.chain_stamp_s=s.published_s-.1;s.pressure.chain_age=.1;
    for(const pair of s.chain)pair[1]=pair[2]=sec<4?900:sec<=184?901:900+sec;
    if(sec===186)s.chain_stamp_s-=.5;
    if(sec===188)s.pressure.pair_skew_s=6;
    if(sec===190)s.chain_stamp_s-=1.5;
    if(sec===192)s.chain_expiry=s.w0='2027-01-12';
    function reader(w){
      const state=structuredClone(s);
      w.observerInputs={state};
      return w.ApexFlows.prepare(state);
    }
    const frozen=reader(a),query=reader(b);
    retained.push([frozen,query,sec]);
  }
  a.ApexFlows.reset();b.ApexFlows.reset();
  // Preserve evaluation order on both sides. The prior lean requires a
  // previously evaluated poll, even in the original implementation.
  for(const [frozen,query,sec] of retained.reverse()){
    const got=query('CE'),expected=frozen('CE');
    assert.equal(got.position.facts.record.oi_polls,counts.pop(),'poll window at '+sec);
    assert.deepStrictEqual(got,expected);
    assert.equal(JSON.stringify(got),JSON.stringify(expected));
    late++;
  }
}
console.log({frames,late,reference:!!process.argv[2]});
