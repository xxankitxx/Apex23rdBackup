'use strict';
// Synthetic observer publications only. Each case has its own real directory.
const assert=require('node:assert/strict');
const {test}=require('node:test');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {rig}=require('./observer187.cjs');
const {snapshotWriter}=require('../apex/session_evidence.cjs');

function onDisk(name,run){
  test(name,()=>{
    const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-atomic265-'));
    let r;
    const rename=fs.renameSync;
    try{
      const state={file:null,refuse:0};
      fs.renameSync=function(file,to){
        if(to===path.join(dir,'current.json')){
          state.file=file;
          if(state.refuse>0){
            state.refuse--;
            throw Object.assign(Error('synthetic reader'),{code:'EPERM'});
          }
        }
        return rename(file,to);
      };
      run(dir,state,()=>r=rig({disk:dir,timers:true}));
    }finally{
      r?.stop();
      fs.renameSync=rename;
      fs.rmSync(dir,{recursive:true,force:true});
    }
  });
}

const other='{"owner":"other"}';
for(const code of ['EPERM','EBUSY','EACCES']){
  onDisk('transient metadata lock '+code+' follows the same retry path',(dir,state,start)=>{
    const stat=fs.lstatSync;
    let remaining=0;
    fs.lstatSync=function(file,...args){
      if(remaining>0 && typeof file==='string' && file.endsWith('.tmp')){
        remaining--;throw Object.assign(Error('busy metadata'),{code});
      }
      return stat.call(this,file,...args);
    };
    try{
      const r=start();
      r.send(2,0);
      remaining=4;r.send(4,1);
      assert.equal(r.read().health.sequence,2);
      assert.equal(remaining,1);
      assert.equal(r.queue.length,6);
      r.runTimers();
      assert.equal(r.read().health.sequence,4);
      r.send(6,2);
      assert.equal(r.read().health.snapshotFailures,0);
    }finally{fs.lstatSync=stat;}
  });
}
const contents=p=>fs.readFileSync(p,'utf8');
function replace(p){
  fs.renameSync(p,p+'.moved');
  fs.writeFileSync(p,other,{flag:'wx'});
}

for(const mode of ['write','close','late open']){
  onDisk('prepared path replaced before '+mode,(dir)=>{
    const primary=path.join(dir,'primary.tmp'),current=path.join(dir,'current.json');
    let spare,complete,handle;
    const writer=snapshotWriter({...fs,open(p,flags,cb){
      spare=p;handle=fs.openSync(p,flags);
      complete=()=>{complete=null;cb(null,handle);};
    }},primary,true);
    function publish(value,terminal){
      const target=writer.write(Buffer.from(value),{});
      writer.place(target,current);
      writer.placed(target,terminal);
    }
    try{
      publish('initial',false);
      if(mode!=='late open')complete();
      replace(spare);
      if(mode==='write'){publish('next',true);assert.equal(contents(current),'next');}
    }finally{writer.close();complete?.();}
    assert.throws(()=>fs.fstatSync(handle),{code:'EBADF'});
    assert.equal(contents(spare),other);
  });
}

onDisk('pre-existing primary survives idle EOF and a new publication',(dir,state,start)=>{
  const r=start();
  r.send(2,0);r.stop();
  const pathUsed=state.file;
  fs.writeFileSync(pathUsed,other,{flag:'wx'});
  r.start();r.stop();
  assert.equal(contents(pathUsed),other);
  r.start();r.send(4,1);
  assert.equal(contents(pathUsed),other);
  assert.equal(r.read().health.sequence,4);
  fs.unlinkSync(pathUsed);
  r.send(6,2);
  assert.equal(r.read().health.sequence,6);
});

for(const action of ['retry','EOF','supersede']){
  onDisk('staged file replaced while waiting for '+action,(dir,state,start)=>{
    const r=start();
    r.send(2,0);
    const prior=contents(r.snap);
    state.refuse=3;r.send(4,1);
    assert.equal(r.queue.length,6);
    const file=state.file;
    replace(file);
    if(action==='retry')r.runTimers();
    if(action==='supersede')r.send(6,2);
    r.stop();
    assert.equal(contents(file),other);
    if(action==='supersede')assert.equal(r.read().health.sequence,6);
    else assert.ok(contents(r.snap)===prior);
  });
}

for(const action of ['timer','EOF']){
  onDisk('day change cancels prior swap before '+action,(dir,state,start)=>{
    const r=start();
    r.send(2,0);
    const prior=contents(r.snap);
    state.refuse=3;r.send(4,1);
    assert.equal(r.queue.length,6);
    // First publication on day two returns early with no sample to close.
    r.send(6,86400,{phase:'CLOSED',feed:'DONE'});
    if(action==='timer')for(const h of r.queue)h.fn(); // already dispatched
    r.stop();
    assert.ok(contents(r.snap)===prior);
    assert.ok(r.queue.every(h=>h.off));
  });
}

onDisk('partial staging file after refusal is dropped, next publication succeeds',(dir,state,start)=>{
  const r=start();
  r.send(2,0);
  const prior=contents(r.snap);
  state.refuse=3;r.send(4,1);
  fs.truncateSync(state.file,19);
  r.runTimers();
  assert.ok(contents(r.snap)===prior);
  r.send(6,2);
  const view=r.read();
  assert.equal(view.health.sequence,6);
  assert.equal(view.health.snapshotFailures,1);
  assert.equal(r.rows().length,3);
});

onDisk('reader still blocking at EOF leaves a diagnostic and no staging file',(dir,state,start)=>{
  const r=start();
  r.send(2,0);
  const prior=contents(r.snap);
  state.refuse=4;r.send(4,1);
  const before=r.err.length;
  r.stop();
  assert.equal(state.refuse,0);
  assert.ok(contents(r.snap)===prior);
  assert.ok(!fs.existsSync(state.file));
  assert.match(r.err.slice(before).join(''),/snapshot.*synthetic reader/i);
});
