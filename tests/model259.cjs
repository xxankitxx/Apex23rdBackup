'use strict';
// Generated depth and prices only. Both models use the same factor source code
// and independent histories. Optional argument is the reference apex/static.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{day,enrich}=require('./rich258.cjs');
const root=path.join(__dirname,'../apex/static'),control=process.argv[2]&&path.resolve(process.argv[2]);
function load(dir){
  const w={evidenceObserver:true},work={contracts:0,dialsInText:0};
  for(const n of ['levels','stocks','flows','model','research']){
    let source=fs.readFileSync(path.join(n==='model'?dir:root,'insight-'+n+'.js'),'utf8');
    if(n==='model'){
      // Test-only counters in the two local helpers. Calls by the standalone
      // display checks below are excluded from the paragraph count.
      const key='const contract = (s, side, k) =>',dial='function dials(a) {';
      assert.ok(source.includes(key)&&source.includes(dial));
      source=source.replace(key,'const contract = (...args)=>{work.contracts++;return derive(...args)}; const derive = (s, side, k) =>')
        .replace(dial,dial+'work.dialsInText++;');
    }
    new Function('window','work',source)(w,work);
  }
  const engine=w.ApexEvidence.create();
  function next({s,packet},i){
    w.niftyBreadth=[packet];
    w.observerInputs={state:s,deferHeldText:!!s.pos && i%2===1};
    const f=engine.next(s,'CE',null,2*i+2,'model',!s.pos && i%2===1);
    const heldCall=w.observerInputs.heldCall;
    w.observerInputs=null;
    const dials=w.ApexEvidence.dials(f.current);
    work.dialsInText--;
    return {...f,candidates:[...f.candidates??[]],heldCall,dials,journal:engine.journal()};
  }
  function restore(s){
    const fresh=w.ApexEvidence.create();
    fresh.merge(s,JSON.parse(JSON.stringify(engine.journal())),false);
    return fresh.journal();
  }
  return {next,restore,work};
}
const after=load(root),before=control&&load(control);
const counts={frames:0,held:0,candidates:0,sweeps:0,exact:0,after:after.work,before:before?.work};
const trades=[];
let pos=null,last;
function check(a,b,label){
  assert.deepStrictEqual(a,b,label);
  assert.equal(JSON.stringify(a),JSON.stringify(b),'Ordered JSON · '+label);
}
for(let i=0;i<160;i++){
  const p=input(i/2,{price:i>=125?107:100,f:Math.sin(i/12)*5});
  const {s,packet}=p;
  enrich(s,packet,150,i,2);
  const t=s.published_s;
  if(i===84||i===128){
    const {id,key,strike,rr,expiry}=s.heroes[i===84?0:3];
    pos={id,key,strike,rr,expiry,src:'apex_edge',t_in:t,trigger_t:t-.5,qty:975,entry:100.25};
  }
  if(i===96||i===140){
    trades.unshift({...pos,t_out:t,exit_trigger_t:t-.5,exit:101.25,pnl_rs:975});
    pos=null;
  }
  Object.assign(s,{champion:'conductor',pos,trades});
  const tail=s.heroes.at(-1);
  if(i===46||i===88)tail.id=2;
  if(i===48||i===134)Object.assign(tail,{rr:'PE',strike:s.heroes[3].strike});
  if(i===52)s.heroes.reverse();
  if(i===54)s.heroes[7].key=s.heroes[5].key;
  if(i===56)delete s.heroes[6].key;
  if(i===90)s.pos={...pos,mark_stale:true};
  // Serialize as on the wire. The two engines never share a state object.
  const raw=JSON.stringify(p),a=after.next(JSON.parse(raw),i);
  if(before){check(a,before.next(JSON.parse(raw),i),'Frame '+i);counts.exact++;}
  if(pos){
    counts.held++;
    assert.equal(a.reviews.length,1);
    if(i===84||i===128)assert.ok(a.reviews[0].entry&&a.reviews[0].stages?.fill);
  }
  counts.frames++;
  counts.candidates+=a.candidates.length;
  for(const [,v] of a.candidates)if(v.exitVerdict==='sweep')counts.sweeps++;
  last=s;
}
const restored=after.restore(last);
assert.equal(restored.entries.length,2);
assert.equal(restored.stages.length,2);
assert.ok(counts.sweeps>0);
assert.equal(after.work.dialsInText,0);
if(before){
  check(restored,before.restore(last),'Journal restore');
  assert.ok(after.work.contracts<=before.work.contracts);
}
console.log(JSON.stringify({...counts,restored:restored.entries.length}));
