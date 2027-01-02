'use strict';
// Synthetic publications only. Optional argument is a reference project root.
// Use the same factor code and independent histories to isolate the model.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
// Optional allocation probe. Run each arm in a fresh process and sum the
// allocated= fields, including startup and the final test-only collection.
// node --trace-gc-nvp --expose-gc tests/model264.cjs --alloc [project root]
// Fixed factors isolate the model. This probe cannot measure worker latency.
if(process.argv[2]==='--alloc'){
  assert.ok(global.gc,'Use --expose-gc for the allocation probe');
  const dir=process.argv[3]?path.resolve(process.argv[3]):root;
  const {s,packet}=input(1);
  enrich(s,packet,150,1,5);
  const t=s.published_s,fact={value:32,quality:1,scope:'unit'};
  s.trades=Array.from({length:3},(_,j)=>({...s.heroes[j],t_in:t-50-j,trigger_t:t-51-j,src:'apex_edge',t_out:t-5-j}));
  const w={evidenceObserver:true,ApexStocks:()=>fact,ApexLevels:()=>({anchor:{...fact,pending:false},structure:fact}),
    ApexFlows:(s,rr,aux)=>({flow:{...fact,strike:aux.strike,essential:true,ready:true,bidQty:3000},
      sellers:fact,position:fact})};
  new Function('window',fs.readFileSync(path.join(dir,'apex/static/insight-model.js'),'utf8'))(w);
  const engine=w.ApexEvidence.create();
  let candidates=0;
  for(let i=1;i<=2200;i++){
    s.published_s=t+i/5;
    w.observerInputs={state:s};
    candidates+=engine.next(s,'CE',null,i,'model',true).candidates.size;
  }
  assert.equal(candidates,2200*16);
  global.gc();
  return;
}
const reference=process.argv[2]&&path.resolve(process.argv[2]);
const counts={frames:0,paired:0,held:0,candidates:0,postSale:0,checks:0,priorChecks:0};
function load(dir,observer){
  const writes=[],probe={checks:0};
  const w={evidenceObserver:observer,sessionStorage:{getItem:()=>null,setItem:(k,v)=>writes.push([k,v])}};
  for(const name of ['levels','stocks','flows','model','research']){
    let src=fs.readFileSync(path.join(name==='model'?dir:root,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='model'){
      const fn='function matchesFill(s,p) {';
      assert.ok(src.includes(fn));
      src=src.replace(fn,fn+'probe.checks++;');
    }
    new Function('window','probe',src)(w,probe);
  }
  const engine=w.ApexEvidence.create();
  // Public and paused scores have no quote fields, even with extra raw inputs.
  const standalone=w.ApexEvidence.assess({side:'PE',flow:{value:5,quality:.8}},false,true);
  for(const k of ['side','qty','at','clock','exitVerdict'])assert.ok(!Object.hasOwn(standalone,k));
  function next(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];
    if(observer)w.observerInputs={state:s,deferHeldText:i%2===1};
    probe.checks=0;
    const f=engine.next(s,i%2?'CE':'PE',null,i*2+2,'model',observer&&!s.pos&&i%5!==0);
    const checks=probe.checks;
    const state={...f,candidates:[...f.candidates??[]],heldCall:w.observerInputs?.heldCall,
      rows:w.observerInputs?.candidateRows,journal:engine.journal(),reviewsAll:engine.review(s),
      revision:engine.stageRevision(),recovery:engine.recovery(),writes:writes.splice(0)};
    return {checks,state};
  }
  return {standalone,next};
}
function compare(a,b,label){
  assert.deepStrictEqual(a,b,label);
  assert.equal(JSON.stringify(a),JSON.stringify(b),'Ordered JSON '+label);
}
for(const observer of [true,false]){
  const current=load(root,observer),prior=reference&&load(reference,observer);
  if(prior)compare(current.standalone,prior.standalone,'standalone');
  let pos,sale,start;
  for(let i=0;i<65;i++){
    const p=input(i/5,{price:100+Math.sin(i/6)}),{s,packet}=p;
    enrich(s,packet,150,i,5);
    start??=s.published_s;
    const time=n=>start+n/5;
    const fill=(j,trigger_t,t_in)=>{
      const {key,rr,id,strike,expiry}=s.heroes[j];
      return {key,rr,id,strike,expiry,src:'apex_edge',trigger_t,t_in,qty:975,entry:100.25};
    };
    const closed=(j,t)=>({...fill(j,t,time(22)),t_out:time(23),exit_trigger_t:time(22),exit:101,pnl_rs:731.25});
    if(i===9)pos=fill(0,time(8),time(9));
    if(i===21){
      sale={...pos,t_out:time(21),exit_trigger_t:time(20),exit:101,pnl_rs:731.25};
      delete sale.id;
      pos=null;
    }
    Object.assign(s,{champion:'conductor',pos,trades:sale?[sale]:[]});
    if(i===15)s.pos={...pos,mark_stale:true};
    // First post-sale frame is 21. A skipped trade must still consume
    // a slot, an adjustment does not, and the fourth trade cannot pin.
    if(i===24||i===25){
      s.trades.push({adjustment:true},{...sale,trigger_t:null});
      if(i===24)s.trades.push(closed(1,time(21)-.001));
      s.trades.push(closed(2,time(21)));
    }
    // Frame 21 remains through 46, is read before eviction at 47, and
    // must not be selectable at 48. Use distinct contracts each time.
    if(i===47||i===48)s.trades.push(closed(i===47?3:4,time(21)));
    if(i===30)delete s.heroes;
    if(i===31)s.heroes[0]=null;
    if(i===32)s.heroes[149].id=s.heroes[3].id;
    if(i===33)s.heroes[149]={...s.heroes[2]};
    if(i===34)delete s.heroes[2].ask;
    if(i===35)s.heroes.reverse();
    if(i===36)s.heroes[3].expiry='mismatch';
    if(i===50)s.feed='DOWN';
    if(i===51)s.health.lag_s=6;
    if(i===52)s.blackout.on=true;
    if(i===64){s.phase='CLOSED';s.feed='DONE';}
    const raw=JSON.stringify(p),a=current.next(raw,i);
    counts.frames++;counts.checks+=a.checks;
    counts.candidates+=a.state.candidates.length;
    if(pos)counts.held++;
    if(sale)counts.postSale++;
    if(prior){
      const b=prior.next(raw,i);
      compare(a.state,b.state,[observer,i].join('/'));
      counts.paired++;counts.priorChecks+=b.checks;
    }
    if(i===21)assert.ok(a.state.journal.stages[0][1].close);
    if(i===24||i===25||i===47||i===48){
      const entries=a.state.journal.entries;
      assert.equal(entries.length,i===24?1:i===25?2:3);
      if(i!==24)assert.equal(entries.at(-1)[1].at,time(21));
    }
    if(i===50)assert.ok(!Object.hasOwn(a.state.current,'qty'));
    if(observer&&i===40)assert.equal(a.checks,0);
  }
}
if(reference)assert.ok(counts.checks<counts.priorChecks);
console.log(JSON.stringify(counts));
