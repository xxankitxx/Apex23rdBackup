'use strict';
// Generated publications only. Optional argument is a frozen pre-edit root.
// Keep all dependencies except the model and flow modules identical.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]&&path.resolve(process.argv[2]);
function load(folder,observer){
  const w={evidenceObserver:observer,ApexSwitches:{CANCELLED_QUEUE_RULE:true}};
  const work={calls:0,compact:0,discardedFacts:0,metadataCopies:0,bidFormats:0};
  // Count work in the loaded copy only. Avoid timing thresholds.
  const obj=Object.create(Object);
  obj.assign=(target,...rest)=>{
    if(rest[0] && Object.hasOwn(rest[0],'ready') && Object.hasOwn(rest[0],'strike'))work.metadataCopies++;
    return Object.assign(target,...rest);
  };
  for(const name of ['levels','stocks','flows','model','research']){
    const dir=name==='model'||name==='flows'?folder:reference||root;
    let src=fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='flows'){
      const line="const sign = (x, d = 1) => (x > 0 ? '+' : '') + x.toFixed(d);";
      assert.ok(src.includes(line));
      src=src.replace(line,"const sign = (x, d = 1) => {if(d===2)work.bidFormats++;return (x > 0 ? '+' : '') + x.toFixed(d);};");
      new Function('window','work','Object',src)(w,work,obj);
    }else new Function('window',src)(w);
  }
  const prepare=w.ApexFlows.prepare;
  w.ApexFlows.prepare=s=>{
    const evaluate=prepare(s);
    return (side,aux)=>{
      const result=evaluate(side,aux);
      work.calls++;
      if(aux.slim){
        work.compact++;
        if(result.flow.facts)work.discardedFacts++;
      }
      return result;
    };
  };
  const calc=w.ApexEvidence.create();
  function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];
    if(observer)w.observerInputs={state:s};
    const result=calc.next(s,i%2?'CE':'PE',i%9===3?s.atm-50:null,2*i+2,'generated',observer&&i%2===0);
    return {...result,candidates:[...result.candidates??[]],journal:calc.journal()};
  }
  return {work,read};
}
function generated(i){
  const {s,packet}=input(i/2,{price:100+Math.sin(i/8),f:.25*i});
  enrich(s,packet,i<150?8:150,i,2);
  const h=s.heroes[0];
  if(i>=92&&i<99){
    s.pos={id:h.id,key:h.key,strike:h.strike,rr:h.rr,expiry:s.w0,src:'apex_edge',entry:100,qty:975,
      t_in:s.published_s-(i-92)/2,trigger_t:s.published_s-(i-91)/2};
  }
  if(i>=100)for(const [j,q] of s.heroes.slice(0,8).entries()){
    if(j===1)q.ttq=10000;
    if(j===2){delete q.agg_b;delete q.agg_s;}
    if(j===3)q.cls_s='PULLED';
    if(j===4)q.imb_q=2;
    if(j===5){q.sb=0;q.cls_b='UP';q.cls_s='DOWN';}
    if(j===6){q.agg_b=80;q.agg_s=0;}
  }
  if(i===127)s.blackout.on=true;
  if(i===130)s.heroes[1]=null;
  if(i===132)s.heroes.push({...h});
  if(i===134)s.heroes[4].age_s=20;
  if(i===155)s.heroes.at(-1).id=h.id;
  if(i===157)s.heroes.reverse();
  if(i>=160)s.reconnects=packet.anchors.generation=1;
  return JSON.stringify({s,packet});
}
const summary=[];
for(const observer of [true,false]){
  const next=load(root,observer),prior=reference&&load(reference,observer);
  let exact=0,eight,proof=0;
  for(let i=0;i<180;i++){
    const raw=generated(i),a=next.read(raw,i);
    if(prior){
      const b=prior.read(raw,i);
      assert.deepStrictEqual(a,b,'complete readings '+i);
      assert.equal(JSON.stringify(a),JSON.stringify(b),'journal order '+i);
      exact++;
    }
    for(const [,c] of a.candidates)if(!c.context){
      assert.equal(c.rows[2].facts,undefined);
      if(c.flowProof)proof++;
    }
    if(i===89){
      assert.equal(next.work.calls,90*8);
      eight={before:prior&&{...prior.work},after:{...next.work}};
      if(prior){
        assert.equal(prior.work.discardedFacts,prior.work.compact);
        assert.equal(prior.work.metadataCopies,prior.work.calls);
        assert.ok(prior.work.bidFormats>next.work.bidFormats);
      }
    }
  }
  assert.ok(proof>0&&next.work.compact>0);
  assert.equal(next.work.discardedFacts,0);assert.equal(next.work.metadataCopies,0);
  if(prior)assert.equal(prior.work.calls,next.work.calls);
  summary.push({observer,exact,proof,eight,all:next.work});
}
console.log(JSON.stringify(summary));
