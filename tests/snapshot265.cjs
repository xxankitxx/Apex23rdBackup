'use strict';
// A deliberately delayed *open callback*, never a claim about a physical
// Windows disk. Force the new ready path even on a non-Windows test host.
// The observer itself, its synchronous fallback, disk and rename are real.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const assert=require('node:assert/strict'),{setTimeout:wait}=require('node:timers/promises');
const {rig}=require('./observer187.cjs');
async function exercise(){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex265-open-'));
  const script=path.join(dir,'instrumented.cjs');
  const source=fs.readFileSync(path.join(__dirname,'../apex/session_evidence.cjs'),'utf8');
  assert.equal(source.split("process.platform==='win32'").length,2);
  fs.writeFileSync(script,source.replace("process.platform==='win32'","true"));
  const orig={open:fs.open,renameSync:fs.renameSync};
  const log=[],seen=[],deferred=[];
  let first=true,waiting=false,r,readyCount=0,heldFor;
  fs.open=function(p,flags,cb){
    if(!String(p).endsWith('.ready.tmp'))return orig.open.apply(this,arguments);
    assert.equal(flags,'wx');
    const hold=first;
    first=false;
    const start=performance.now();
    const complete=new Promise((resolve,reject)=>{
      waiting=true;
      orig.open.call(this,p,flags,(e,fd)=>{
        const proceed=()=>{
          waiting=false;
          if(hold)heldFor=performance.now()-start;
          if(e){reject(e);return;}
          try{cb(null,fd);resolve();}catch(ex){reject(ex);}
        };
        if(hold)setTimeout(proceed,1387);else proceed();
      });
    });
    deferred.push(complete);
  };
  fs.renameSync=function(p,q){
    const out=orig.renameSync.apply(this,arguments);
    if(q===path.join(dir,'current.json')){
      log.push({reserved:p.endsWith('.ready.tmp'),waiting});
      if(log.at(-1).reserved)readyCount++;
    }
    return out;
  };
  try{
    r=rig({script,disk:dir,timers:true,hrtime:()=>process.hrtime.bigint()});
    function publication(i){
      const t=performance.now();
      r.send(2*i,i);
      const elapsed=performance.now()-t;
      const view=r.read();
      assert.equal(view.health.sequence,2*i);
      for(const k of ['inputRejected','snapshotFailures','detailFailures','gaps','skipped','reordered','failures'])
        assert.equal(view.health[k],0,k);
      seen.push(+elapsed.toFixed(3));
    }
    publication(1);
    assert.ok(waiting);
    for(let i=2;i<=7;i++){await wait(140);publication(i);}
    await deferred[0];
    assert.ok(log[1].waiting && !log[1].reserved);
    publication(8);
    assert.ok(log.at(-1).reserved);
    await deferred.at(-1);
    publication(9);
    assert.ok(log.at(-1).reserved);
    assert.equal(r.rows().length,9);
    r.stop();r=null;
    await Promise.all(deferred);
    assert.ok(!fs.readdirSync(dir).some(f=>f.endsWith('.tmp')));
    console.log(JSON.stringify({injectedDelayMs:1387,heldForMs:+heldFor.toFixed(2),
      beforeOpenReturned:log.filter(x=>x.waiting).length,readyCount,publications:seen.length,handlerMs:seen}));
  }finally{
    r?.stop();await Promise.allSettled(deferred);Object.assign(fs,orig);
    fs.rmSync(dir,{recursive:true,force:true});
  }
}
exercise().catch(e=>{console.error(e);process.exitCode=1;});
