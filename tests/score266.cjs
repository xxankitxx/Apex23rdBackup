'use strict';
// Generated publications only. Count visits inside the model's raw index
// and contract scan, separately from the full validation in ApexFlows.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir,control){
  const w={evidenceObserver:true},work={index:0,scan:0};
  for(const name of ['levels','stocks','flows','model','research']){
    const base=['model','flows'].includes(name)?dir:reference;
    let src=fs.readFileSync(path.join(base,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='model'){
      const index='const row=rows[i];',scan='for(const row of s.heroes){';
      assert.ok(src.includes(index)&&src.includes(scan));
      src=src.replace(index,index+'work.index++;').replace(scan,scan+'work.scan++;');
    }
    new Function('window','work',src)(w,work);
  }
  // Without a frozen root, exercise the independent model scan by
  // withholding just the flow proof from one of the two observers.
  if(control&&!process.argv[2]){
    const prepare=w.ApexFlows.prepare;
    w.ApexFlows.prepare=s=>{
      const batch=prepare(s);
      if(w.observerInputs)delete w.observerInputs.uniqueHeroes;
      return batch;
    };
  }
  const engine=w.ApexEvidence.create();
  function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];
    w.observerInputs=i===50?null:{state:s};
    const start=work.index+work.scan;
    const f=engine.next(s,i%2?'PE':'CE',i===46?s.heroes.at(-2).strike:null,2*i+2,'generated',i%3===0);
    return {visits:work.index+work.scan-start,state:{...f,candidates:[...f.candidates??[]],
      journal:engine.journal(),rows:w.observerInputs?.candidateRows}};
  }
  return {read,work};
}
const before=load(reference,true),after=load(root,false);
let fill,closed,held=0,candidates=0,exact=0;
for(let i=0;i<80;i++){
  const {s,packet}=input(i,{price:100+Math.sin(i/6)});
  enrich(s,packet,i===48?151:i===49?8:150,i,1);
  const first=s.heroes[0],tail=s.heroes.at(-1),t=s.published_s;
  if(i===12){
    const {id,rr,key,expiry,strike}=first;
    fill={id,rr,key,expiry,strike,qty:975,entry:100.25,src:'apex_edge',t_in:t,trigger_t:t-1};
  }
  if(i===30){
    closed={...fill,t_out:t,exit_trigger_t:t-1,exit:101.25,pnl_rs:975};
    fill=null;
  }
  Object.assign(s,{champion:'conductor',pos:fill,trades:closed?[closed]:[]});
  switch(i){
    case 16:case 40:tail.id=first.id;break;
    case 17:case 41:Object.assign(tail,first);break;
    case 18:case 42:tail.rr='XX';tail.id=first.id;break;
    case 19:case 43:tail.key=first.key;break;
    case 20:case 44:s.heroes.reverse();break;
    case 21:case 45:s.atm+=250;break;
    case 22:case 47:first.id=null;break;
    case 23:s.pos={...fill,mark_stale:true};break;
    case 51:delete first.key;delete first.expiry;delete first.id;break;
    case 52:tail.expiry='invalid';break;
    case 53:s.heroes[17]=null;break;
    case 54:tail.id=-0;first.id=0;break;
    case 55:s.reconnects++;break;
  }
  const raw=JSON.stringify({s,packet}),a=before.read(raw,i),b=after.read(raw,i);
  assert.deepStrictEqual(b.state,a.state,'publication '+i);
  assert.equal(JSON.stringify(b.state),JSON.stringify(a.state),'ordered JSON '+i);
  if([1,12,13,24,30,44,51,55,79].includes(i)){
    assert.ok(a.visits>=150);
    assert.equal(b.visits,0);
  }
  if([16,17,18,40,41,42,48,50,52,53,54].includes(i))assert.ok(b.visits>=150);
  if([16,17,18,40,42,54].includes(i))assert.equal(b.state.current.quoteId,undefined);
  if(i===46)assert.equal(b.state.current.quoteId,s.heroes.at(-2).id);
  if(fill)held++;
  candidates+=b.state.candidates.length;
  exact++;
}
assert.ok(after.work.index<before.work.index && after.work.scan<before.work.scan);
console.log(JSON.stringify({exact,held,candidates,before:before.work,after:after.work}));
