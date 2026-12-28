'use strict';
// shared harness: loads fixtures of tests/ideas184_model.cjs exactly as tests/ideas185_integrity.cjs does
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const T=require('path').join(__dirname,'fix','tests').replace(/\\/g,'/');
function fixture(file,end,names,dir=T){
  const source=fs.readFileSync(path.join(dir,file+'.cjs'),'utf8');
  assert.ok(source.indexOf(end)>0);
  return new Function('require','__dirname',source.slice(0,source.indexOf(end))+';return {'+names+'}')(require,dir);
}
const F=fixture('ideas184_model','// ---------------------------------------------------------------- C-01','model,panel,packet,fakeDOM,data,pos,held,closedRow,flatWith');
F.run=(...steps)=>{const m=F.model().ApexEvidence.create();for(const s of steps)m.next(s,'CE');return m;};
F.first=m=>m.journal().stages[0]?.[1]||{};
F.brief=st=>Object.fromEntries(Object.entries(st).map(([k,x])=>[k,x.gap?{gap:true,note:x.note,decision_t:x.decision_t,t_out:x.t_out,source:x.source,reason:x.reason}:{at:x.at,decision_t:x.decision_t,t_out:x.t_out,age:x.age,lag:x.lag,source:x.source,reason:x.reason,eligible_t:x.eligible_t,also:x.also?.length,wasGap:x.wasGap,grade:x.grade,net:x.net,coverage:x.coverage}]));
module.exports=F;
