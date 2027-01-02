'use strict';
// Generated observations. A supplied control root changes only the flow module.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),control=process.argv[2];
function load(dir){
  const w={evidenceObserver:true},work={tables:0,parts:0,current:0};
  for(const name of ['levels','stocks','flows','model','research']){
    let src=fs.readFileSync(path.join(name==='flows'?dir:root,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='flows')src=src.replace('function tell(now, old, path, polls, ivs) {','$&work.tables++;')
      .replace('const parts=list.map','work.parts+=list.length;const parts=list.map')
      .replace('const seen=points.map','work.current++;const seen=points.map');
    new Function('window','work',src)(w,work);
  }
  const calc=w.ApexEvidence.create();
  function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];w.observerInputs={state:s,deferHeldText:!!s.pos};
    const f=calc.next(s,'CE',null,2*i+2,'seller263');
    return {...f,candidates:[...f.candidates??[]],journal:calc.journal()};
  }
  return {work,read};
}
for(const width of [8,150]){
  const curr=load(root),prior=control&&load(control);
  let pos,matched=0,held=0,missing=0,unknown=0,stressed=0;
  for(let i=0;i<125;i++){
    const {s,packet}=input(i,{price:100+Math.sin(i/8)*4,f:10*Math.sin(i/13)});
    enrich(s,packet,width,i,1);
    // Different holes on different legs, before and after a possible onset.
    for(const [j,h] of s.heroes.slice(0,10).entries()){
      if((i+7*j)%19===0)h.age_s=8;
      if((i+j)%31===0)h.id+=1000;
    }
    if(i===61)pos={...s.heroes[0],src:'apex_edge',entry:100,qty:975,t_in:s.published_s,trigger_t:s.published_s-1};
    if(i>=61&&i<115){s.pos=pos;held++;}
    if(i>=115)s.trades=[{...pos,t_out:pos.t_in+54,exit_trigger_t:pos.t_in+53,exit:100,pnl_rs:0}];
    const raw=JSON.stringify({s,packet}),a=curr.read(raw,i);
    if(prior){
      const b=prior.read(raw,i);
      assert.deepStrictEqual(a,b,'readings '+width+'/'+i);
      assert.equal(JSON.stringify(a),JSON.stringify(b),'wire order '+width+'/'+i);
      matched++;
    }
    const tables=a.current.rows[5].facts?.tables;
    if(i<60)continue;
    if(i===62||i===93){
      assert.equal(a.current.rows[5].reason,'Contract mismatch');
      assert.equal(tables,undefined);
      continue;
    }
    assert.equal(tables[0].rows.length,12);
    for(const r of tables[0].rows){
      if(r[2]==='Missing leg')missing++;
      if(r[2]==='Stressed')stressed++;
    }
    unknown+=tables[1].rows.filter(r=>r[6]===null).length;
  }
  assert.ok(missing&&unknown&&stressed);
  assert.deepEqual(curr.work,{tables:63,parts:0,current:0});
  if(prior){
    assert.equal(prior.work.tables,curr.work.tables);
    assert.equal(prior.work.parts,26*curr.work.tables);
    assert.ok(prior.work.current>0);
  }
  console.log({width,matched,held,missing,unknown,stressed,before:prior?.work,after:curr.work});
}
