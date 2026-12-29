'use strict';
// Confirm the account state around both Doc 238 eight-option peaks on
// the archived build and today's source. Inputs are generated from scratch.
const fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const assert=require('node:assert/strict');
const {message}=require('./observer_compare234.cjs');
const env={APEX_SR_PAPER:JSON.stringify(require('../../tests/premium232.cjs').settings)};
const selected=[512,516,520,716,720,724,728,732,736];
function check(folder){
  const {rig}=require(path.resolve(folder,'tests/observer187.cjs'));
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'event239-'));
  const rows=[];
  const r=rig({disk,env});
  try{
    for(let i=0;i<=736;i++){
      const [t,a,p]=message(i,8);
      r.now=t;
      r.pipe.emit('line',a);
      r.pipe.emit('line',p);
      if(!selected.includes(i))continue;
      const snap=r.read();
      assert.equal(snap.at,t);
      const b=snap.labExpansion;
      rows.push({i,sequence:snap.health.sequence,primaryHeld:!!snap.held,signals:snap.premium.breaks,
        armed:!!b.arm,held:!!b.pos,closed:b.closed});
    }
  } finally{r.stop();fs.rmSync(disk,{recursive:true,force:true});}
  return rows;
}
const prior=check(process.argv[2]);
assert.deepEqual(check(path.resolve(__dirname,'../..')),prior);
assert.ok(prior.every(x=>!x.primaryHeld&&x.sequence===2*(x.i+1)));
assert.equal(prior[1].armed,false);
assert.equal(prior[4].armed,true);
fs.writeFileSync(process.argv[3],JSON.stringify(prior)+'\n');
