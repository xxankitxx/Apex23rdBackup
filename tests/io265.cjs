'use strict';
// Generated observer input on an isolated disk. Keep the real journal and
// snapshot operations, injecting failures only on the worker's staging path.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const assert=require('node:assert/strict');
const {rig,day,base}=require('./observer187.cjs');
const {snapshotWriter}=require('../apex/session_evidence.cjs');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'observer-io265-'));
const original={openSync:fs.openSync,writeSync:fs.writeSync,closeSync:fs.closeSync,renameSync:fs.renameSync};
const open=new Set();
let r,fault='',writes=0,swaps=0,openAtSwap=0,denials=0,code='EPERM',checks=0,reader;
const staged=p=>typeof p==='string'&&path.dirname(p)===dir&&/^snapshot-.*\.tmp$/.test(path.basename(p));
function fail(code){throw Object.assign(Error('generated '+code),{code});}
fs.openSync=function(p,...args){
  if(!staged(p))return original.openSync(p,...args);
  if(fault==='open')fail('ENOSPC');
  const fd=original.openSync(p,...args);
  open.add(fd);
  return fd;
};
fs.writeSync=function(fd,bytes,offset,length,...args){
  if(!open.has(fd))return original.writeSync(...arguments);
  writes++;
  if(fault==='short'||fault==='partial'&&writes===1)length=Math.min(127,length);
  else if(fault==='partial')fail('ENOSPC');
  else if(fault==='zero'){
    if(writes>1)fail('EIO'); // bound a broken writer's loop
    return 0;
  }
  return original.writeSync(fd,bytes,offset,length,...args);
};
fs.closeSync=function(fd){
  const staged=open.delete(fd);
  original.closeSync(fd);
  if(staged&&fault==='close')fail('EIO');
};
fs.renameSync=function(p,to){
  if(staged(p)){
    swaps++;
    if(open.size)openAtSwap++;
    if(denials>0){denials--;fail(code);}
  }
  return original.renameSync(p,to);
};
function prepared(){
  // Hold only the completion callback. The descriptor and path are real.
  const primary=path.join(dir,'snapshot-2.tmp'),spare=path.join(dir,'snapshot-2.ready.tmp');
  const current=path.join(dir,'prepared.json'),queue=[];
  const io={...fs,open(p,mode,callback){
    let fd,error;
    try{fd=fs.openSync(p,mode);}catch(e){error=e;}
    queue.push(()=>callback(error,fd));
  }};
  const writer=snapshotWriter(io,primary,true);
  function publish(s,file,terminal=false){
    const t={},target=writer.write(Buffer.from(s),t);
    assert.equal(target,file);
    assert.equal(t.preparedMs>=0,file===spare);
    fs.renameSync(target,current);
    writer.placed(target,terminal);
    assert.equal(fs.readFileSync(current,'utf8'),s);
  }
  try{
    publish('first',primary);
    assert.equal(fs.statSync(spare).size,0);
    publish('still opening',primary);
    assert.equal(queue.length,1);
    queue.shift()();
    publish('ready',spare);
    queue.shift()();
    assert.equal(writer.write(Buffer.from('refused'),{}),spare);
    publish('superseded',primary);
    queue.shift()();
    writes=0;fault='partial';
    assert.throws(()=>writer.write(Buffer.alloc(512),{}),{code:'ENOSPC'});
    fault='';
    assert.equal(fs.readFileSync(current,'utf8'),'superseded');
    publish('recovered',primary);
    writer.close();
    assert.equal(queue.length,1);
    queue.shift()(); // successful open reported after shutdown
    assert.equal(open.size,0);
    assert.ok(!fs.existsSync(spare));
    assert.throws(()=>writer.write(Buffer.from('stale'),{}),/closed/i);
  }finally{writer.close();for(const finish of queue.splice(0))finish();}

  fs.writeFileSync(spare,'other owner');
  const collision=snapshotWriter(io,primary,true);
  try{
    collision.placed(primary,false);
    queue.shift()();
    assert.equal(collision.write(Buffer.from('last'),{}),primary);
    fs.renameSync(primary,current);
    collision.placed(primary,true);
  }finally{collision.close();for(const finish of queue.splice(0))finish();}
  assert.equal(fs.readFileSync(spare,'utf8'),'other owner');
  assert.equal(fs.readFileSync(current,'utf8'),'last');
  assert.equal(open.size,0);
}
try{
  r=rig({disk:dir,timers:true});
  const bytes=()=>fs.readFileSync(r.snap);
  let seq=0,sec=0,failures=0;
  function send(at){writes=swaps=0;r.send(seq+=2,at);}
  function check(at){
    const file=bytes(),snap=JSON.parse(file),h=snap.health;
    assert.ok(file.equals(Buffer.from(JSON.stringify(snap))));
    assert.equal(snap.at,base+at);
    assert.equal(h.sequence,seq);
    assert.equal(h.snapshotFailures,failures);
    assert.equal(h.failures,failures);
    for(const key of ['detailFailures','gaps','skipped','reordered','inputRejected','ageRejected'])assert.equal(h[key],0,key);
    assert.ok(h.detailLogged);
    assert.equal(h.bytes,fs.statSync(path.join(dir,day+'.jsonl')).size);
    assert.deepEqual(r.rows().map(x=>x.at-base),Array.from({length:sec+1},(_,i)=>i));
    assert.equal(open.size,0);
    assert.equal(openAtSwap,0);
    checks++;
  }
  send(sec);check(sec);
  fault='short';send(++sec);assert.ok(writes>1);check(sec);
  for(const kind of ['open','partial','close','zero']){
    const prior=bytes();
    fault=kind;send(++sec);
    assert.ok(bytes().equals(prior),kind);
    assert.equal(swaps,0,kind);
    assert.equal(open.size,0,kind);
    if(kind==='partial')assert.equal(writes,2);
    if(kind==='zero')assert.equal(writes,1);
    failures++;
    fault='';send(sec+.25);check(sec+.25); // same-second retry keeps the one detail row
  }
  for(code of ['EPERM','EBUSY','EACCES','ENOSPC']){
    const prior=bytes();
    denials=code==='EBUSY'?9:4;
    send(++sec);
    assert.equal(swaps,code==='ENOSPC'?1:3);
    assert.ok(bytes().equals(prior));
    r.runTimers();
    if(code==='EBUSY'||code==='ENOSPC'){
      assert.equal(swaps,code==='EBUSY'?9:1);
      assert.ok(bytes().equals(prior));
      failures++;denials=0;send(sec+.25);check(sec+.25);
    }else{assert.equal(swaps,5);check(sec);}
  }
  // An already dispatched callback must never publish a newer partial file.
  const prior=bytes();
  code='EPERM';denials=3;send(++sec);
  const stale=r.queue.slice();
  assert.equal(stale.length,6);
  fault='partial';send(sec+.25);failures++;
  for(const h of stale)h.fn();
  assert.ok(bytes().equals(prior));
  assert.equal(swaps,0);
  fault='';send(sec+.5);check(sec+.5);
  for(const h of stale)h.fn();
  assert.equal(swaps,1);
  r.runTimers();
  // Native handle behavior varies by filesystem. The old handle must
  // always see the old complete file, even if replacement is permitted.
  const saved=bytes();
  reader=fs.openSync(r.snap,'r');
  send(++sec);
  const refused=swaps===3;
  assert.ok(fs.readFileSync(reader).equals(saved));
  if(refused)assert.ok(bytes().equals(saved));
  fs.closeSync(reader);reader=undefined;
  r.runTimers();check(sec);
  denials=3;send(++sec);
  r.stop();check(sec);
  assert.equal(fs.readdirSync(dir).filter(name=>staged(path.join(dir,name))).length,0);
  prepared();
  console.log(JSON.stringify({checks,publications:seq/2,detailRows:r.rows().length,failures,readerRefused:refused,prepared:true}));
}finally{
  if(reader!==undefined)fs.closeSync(reader);
  r?.stop();
  Object.assign(fs,original);
  for(const fd of open)fs.closeSync(fd);
  fs.rmSync(dir,{recursive:true,force:true});
}
