'use strict';
// The generated expansion account at the reported stress-test indices.
const fs=require('node:fs'), path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const disk=fs.mkdtempSync(path.join(os.tmpdir(),'points-'));
const r=require('../../tests/observer187.cjs').rig({disk,env:{APEX_SR_PAPER:JSON.stringify(require('../../tests/premium232.cjs').settings)}});
const {message}=require('../../research/audits/observer_compare234.cjs');
try {
 const selected=[];
 for(let i=0;i<=848;i++){
  const [t,a,p]=message(i,150);
  r.now=t;r.pipe.emit('line',a);r.pipe.emit('line',p);
  if([516,600,720,724,728,732,736,832,848].includes(i)){
    const snap=r.read();assert.equal(snap.at,t);const b=snap.labExpansion;
    selected.push({i,sequence:snap.health.sequence,signals:snap.premium.breaks,armed:!!b.arm,held:!!b.pos,closed:b.closed});
  }
 }
 console.log(JSON.stringify(selected));
} finally{r.stop();fs.rmSync(disk,{recursive:true,force:true});}
