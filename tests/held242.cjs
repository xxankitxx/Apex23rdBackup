'use strict';
// In-memory generated publications. Optional argument is the Doc 241 checkout.
// Check the detached sampler and full tab separately. Compare every exposed
// reading, journal, review and storage write, including continuity breaks.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{base,day}=require('./observer187.cjs');
const fill={id:2,src:'apex_edge',rr:'CE',strike:25000,expiry:day,key:'NIFTY|OPT|'+day+'|25000|CE',
  qty:975,entry:100.25,t_in:base+.8,trigger_t:base+.5};
function inspect(root,observer,width){
  const probe={matches:0,ids:0,scans:0},writes=[],states=[];
  const fact={value:32,quality:1,scope:'unit'};
  const w={evidenceObserver:observer,sessionStorage:{getItem:()=>null,setItem:(k,v)=>writes.push([k,v])},
    ApexStocks:()=>fact,ApexLevels:()=>({anchor:{...fact,pending:false},structure:fact}),
    ApexFlows:(s,rr,aux)=>({flow:{...fact,strike:aux.strike,essential:true,ready:true,bidQty:3000},
      sellers:fact,position:fact})};
  const source=fs.readFileSync(path.join(root,'apex','static','insight-model.js'),'utf8')
    .replace('function matchesFill(s,p) {','function matchesFill(s,p) {probe.matches++;')
    .replace('const identity = p => JSON.stringify([p.key, p.t_in, p.src, p.trigger_t]);',
      'const identity = p => (probe.ids++,JSON.stringify([p.key, p.t_in, p.src, p.trigger_t]));');
  new Function('window','probe',source)(w,probe);
  const calc=w.ApexEvidence.create();
  let seq=0;
  function send(t,pos,change=()=>{}){
    const {s}=input(t,{price:100+t,extra:{pos:pos&&{...pos},champion:'conductor',trades:[]}});
    for(let i=1;i<width;i++)s.heroes.push({...s.heroes[0],id:2+i,rr:i%2?'PE':'CE',strike:25000+50*(i>>1)});
    change(s);
    Object.defineProperty(s.heroes,'some',{value:function(fn){probe.scans++;return Array.prototype.some.call(this,fn);}});
    if(observer)w.observerInputs={state:s,deferHeldText:true};
    probe.matches=probe.ids=probe.scans=0;
    const f=calc.next(s,'CE',null,++seq,observer?'observer':'tab');
    const counters={...probe};
    states.push(JSON.stringify([f.current,f.other,f.reviews,[...(f.candidates||[])],
      calc.journal(),calc.recovery(),calc.stageRevision(),calc.review(s),writes.splice(0)]));
    return {counters,current:f.current};
  }
  send(0,null);send(.5,null);
  const first=send(1,fill);
  assert.equal(first.current.essential,true);
  assert.equal(calc.journal().entries.length,1);
  assert.ok(calc.journal().stages[0][1].fill);
  const held=send(1.25,fill);
  send(1.25,fill);
  for(const row of [{id:2},{id:2,rr:'PE',strike:25000},{id:999,rr:'CE',strike:25000}]){
    const bad=send(2,fill,s=>{s.heroes[width-1]=row;});
    assert.equal(bad.current.essential,false,'tail conflict');
  }
  send(2.1,fill,s=>s.heroes.reverse());
  send(2.2,fill,s=>{s.heroes[0].id=999;});
  send(2.3,fill,s=>{delete s.heroes[0].id;});
  send(2.4,{...fill,id:undefined},s=>{delete s.heroes[0].id;});
  send(2.5,fill,s=>{s.heroes[0].expiry='expired';});
  send(2.6,fill,s=>{s.heroes[0]=null;});
  send(2.7,fill,s=>{s.conductor.src='another';});
  send(2.8,{...fill,trigger_t:base+3});
  send(2.9,{...fill,mark_stale:true});
  send(3,{...fill,adjustment:true});
  send(3.1,fill,s=>{s.blackout.on=true;});
  send(3.2,fill,s=>{s.reconnects=1;});
  send(9,fill);
  send(9.1,null);
  send(9.2,null,s=>{s.trades=[{...fill,t_out:base+9.1,exit_trigger_t:base+9,exit:109,pnl_rs:8531.25,reason:'sale'}];});
  assert.ok(calc.journal().stages[0][1].close);
  return {states,first:first.counters,held:held.counters};
}
for(const observer of [true,false])for(const width of [8,10,150]){
  const after=inspect(path.resolve(__dirname,'..'),observer,width);
  if(observer)for(const key of ['first','held'])assert.deepEqual(after[key],{matches:1,ids:1,scans:0});
  const prior=process.argv[2]&&inspect(path.resolve(process.argv[2]),observer,width);
  if(prior)after.states.forEach((s,i)=>assert.ok(s===prior.states[i],'drift at '+[observer,width,i]));
  console.log({observer,width,checked:after.states.length,first:after.first,held:after.held,
    prior:prior&&[prior.first,prior.held]});
}
