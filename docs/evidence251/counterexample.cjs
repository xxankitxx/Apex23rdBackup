'use strict';
// Compare the exact audited scripts with the workspace on one generated contract.
// No tape, server, account, engine or real clock. The input guard is the only difference.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const {input,settings}=require('../../tests/premium232.cjs');
const {base}=require('../../tests/observer187.cjs');
function trial(revision){
  const window={evidenceObserver:true};
  for(const name of ['insight-levels','insight-flows','insight-research','discovery234','execution234','forward234']){
    const rel='apex/static/'+name+'.js';
    const text=revision?execFileSync('git',['show',revision+':'+rel],{cwd:root,encoding:'utf8'}):
      fs.readFileSync(path.join(root,rel),'utf8');
    new Function('window',text)(window);
  }
  const obs=window.ApexForward234.create(settings);
  const rows=[];
  for(let i=0;i<=65;i++){
    const {s,packet}=input(i);
    if(i>=61)s.heroes[0].id=99; // identity changes, identical side and strike
    if(i>=55){s.fut_trade_stamp_s=s.published_s-9;s.fut_trade_age_s=9;}
    const br=i?null:{rr:'CE',strike:25000,signal:base,econ:{why:'generated'}};
    window.niftyBreadth=[packet];
    rows.push(...obs.step(s,null,{},false,br).rows);
  }
  assert.equal(rows.filter(x=>x.kind==='entry').length,1);
  const outcomes=rows.filter(x=>x.kind==='outcome'&&x.h===60);
  assert.equal(outcomes.length,1);
  const {h,net,why,gap}=outcomes[0];
  return {h,net,why,gap};
}
const old=trial('19acc0ff'),fixed=trial(null);
assert.ok(Number.isFinite(old.net));
assert.equal(fixed.net,null);
assert.equal(fixed.gap,true);
console.log(JSON.stringify({generated:true,old,fixed},null,2));
