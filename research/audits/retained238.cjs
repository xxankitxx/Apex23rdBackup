'use strict';
// Isolated retention experiment, deliberately separate from all latency
// trials. Keep the observer reachable and count live parsed quote objects.
const assert=require('node:assert/strict'),path=require('node:path'),os=require('node:os');
const fs=require('node:fs'),crypto=require('node:crypto');
const {message}=require('./observer_compare234.cjs');
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'compact238-'));
async function count(root, n){
  const {rig}=require(path.join(root,'tests/observer187.cjs'));
  const original=fs.readFileSync(path.join(root,'apex/session_evidence.cjs'),'utf8');
  const key='function note(s,f,x,sequence,received,recovery){';
  assert.equal(original.split(key).length,2);
  const script=path.join(dir,'retention.cjs');
  fs.writeFileSync(script,original.replace(key,key+
    'global.refs238.push(s.heroes.map(r=>new WeakRef(r)));'));
  global.refs238=[];
  const r=rig({script});
  try{
    for(let i=0;i<41;i++){
      const [t,a,p]=message(i,n);r.now=t;r.pipe.emit('line',a);r.pipe.emit('line',p);
    }
    await new Promise(resolve=>setImmediate(resolve));
    global.gc();
    const retained=global.refs238.map(rows=>rows.filter(ref=>!!ref.deref()).length);
    assert.equal(retained.length,41,root+' '+r.err.slice(-3).join(' '));
    const log=r.logs.replace(/"scoreBuild":"[0-9a-f]{24}"/g,'"scoreBuild":"checked separately"');
    assert.equal(r.read().health.sequence,82);
    return {width:n,total:retained.reduce((a,b)=>a+b,0),retained,
      snapshot:sha(r.stored.get(r.snap)),log:sha(log)};
  }finally{r.stop();delete global.refs238;}
}
(async()=>{
  try{
    const results=[];
    for(const n of [150,10,8]){
      const before=await count(path.resolve(process.argv[2]),n);
      const after=await count(path.resolve(__dirname,'../..'),n);
      assert.equal(after.snapshot,before.snapshot);
      assert.equal(after.log,before.log);
      assert.ok(after.total<=before.total);
      if(n===150)assert.ok(after.total<before.total/2);
      results.push({before,after});
    }
    console.log(JSON.stringify(results));
  }finally{fs.rmSync(dir,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exitCode=1;});
