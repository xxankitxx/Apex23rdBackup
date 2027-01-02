'use strict';
// Generated frames only, IPC and disk are isolated from the application.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {rig,day}=require('./observer187.cjs');
const {settings,input}=require('./premium232.cjs');
const root=fs.mkdtempSync(path.join(os.tmpdir(),'observer-257-'));
const ctx=rig({disk:root,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
try{
  const real=window.ApexLearning254;
  let steps=0;
  window.ApexLearning254={...real,create(...args){
    const lab=real.create(...args);
    return {...lab,step(...a){
      if(++steps===3)throw Error('single malformed publication');
      return lab.step(...a);
    }};
  }};
  for(let i=0;i<8;i++){
    const {s,packet}=input(i,{extra:i===7?{phase:'CLOSED',feed:'DONE'}:{}});
    ctx.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    ctx.send((i+1)*2,i,s);
  }
  const rows=fs.readFileSync(path.join(root,'evolution-'+day+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
  assert.equal(steps,8);
  assert.equal(rows.at(-1).kind,'finish');
  assert.equal(rows.at(-1).coverage.frameFailures,1);
  assert.equal(rows.at(-1).coverage.failures,1);
  assert.equal(rows.at(-1).accounts.gaps,1);
  assert.equal(rows.at(-1).breaks,1);
  assert.equal(rows.filter(r=>r.kind==='break').length,1);
  assert.equal(ctx.read().srObserver.publications,8);
  assert.ok(ctx.err.some(x=>x.includes('Evolution observation failed')));
  console.log('PASS · one thrown frame recorded · seven valid research frames · eight independent observer publications');
}finally{ctx.stop();fs.rmSync(root,{recursive:true,force:true});}
