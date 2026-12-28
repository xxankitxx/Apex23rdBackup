'use strict';
// Doc 198/199. Only generated publications, an isolated observer pipe and temporary files.
// Run from the project root with node research/ui30/check199/observer.cjs.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const home=path.join(__dirname,'../../../tests');
const source=fs.readFileSync(path.join(home,'observer187.cjs'),'utf8');
const cut=source.indexOf('let passed=0');
assert.ok(cut>0);
const {rig,base}=new Function('require','__dirname',source.slice(0,cut)+';return {rig,base};')(require,home);
const realNow=Date.now;
let passed=0;
function test(name,fn){
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apex-observer199-'));
  let r;
  try{
    r=rig({disk});
    let seq=0;
    function publish(dt,spot,fut,extra={}){
      r.send(seq+=2,dt,{spot,spot_range:{age:0},fut_ltp:fut,fut_age:0,
        fut_trade_age_s:0,fut_trade_stamp_s:base+dt,...extra});
      const x=r.read();
      assert.equal(x.health.failures,0,r.err.join('\n'));
      assert.ok(fs.statSync(r.snap).size<1500000);
      assert.equal(Object.keys(x).at(-1),'worker');
      return x;
    }
    fn(r,publish);
    assert.ok(!r.err.some(s=>/failure \d+ |encoder differs|encoder stopped/.test(s)),r.err.join('\n'));
    ++passed;console.log('PASS',name);
  }finally{
    r?.stop();Date.now=realNow;
    assert.equal(path.dirname(disk),path.resolve(os.tmpdir()));
    assert.ok(path.basename(disk).startsWith('apex-observer199-'));
    fs.rmSync(disk,{recursive:true,force:true});
  }
}
// Controlled raw factor inputs for validating orchestration independently of zone construction.
function supplyScore(){
  const levels=window.ApexLevels;
  window.ApexLevels=Object.assign((s,side,opts)=>{
    const inputs=levels(s,side,opts);
    if(typeof s.levelTest==='number')inputs.structure={value:side==='CE'?s.levelTest:-s.levelTest,
      quality:.4,remainingFor:4.5,remainingAgainst:4.5};
    return inputs;
  },levels);
}
test('actual retest creates a persistent score, and restoration retains the original time and prices',(r,pub)=>{
  const frames=[25010,25010,25002,25008].map((f,i)=>pub(i+.25,24980+i,f));
  assert.equal(frames[0].extremes,null);
  const first=frames.at(-1),high=first.extremes.high;
  assert.equal(high.at,base+3.25);
  assert.equal(high.clock,'10:00:03.250');
  assert.equal(high.spot,24983);
  assert.equal(high.fut,25008);
  assert.ok(high.value>0);
  assert.equal(high.value,r.rows().at(-1).detail[4][2]);
  assert.equal(high.points,r.rows().at(-1).detail[4][3]);
  const candidate=first.candidates.find(([key])=>key.endsWith('|CE'))?.[1];
  if(candidate)assert.equal(high.value,candidate.rows[4].value);
  r.start();
  const restarted=pub(5,24600,24605);
  assert.equal(restarted.health.starts,2);
  assert.equal(restarted.health.restoreFailures,0);
  assert.deepEqual(restarted.extremes,first.extremes);
});
test('a higher score between writes reaches the next snapshot, with no extra journal line',(r,pub)=>{
  supplyScore();
  const a=pub(.125,24999,25001,{levelTest:10});
  assert.equal(a.extremes.high.value,10);
  const b=pub(.875,25001,25005,{levelTest:77});
  assert.equal(b.at,a.at);
  assert.equal(r.rows().length,1);
  const c=pub(1.125,24980,24989,{levelTest:-35});
  assert.equal(r.rows().length,2);
  assert.equal(c.extremes.n,3);
  assert.deepEqual([c.extremes.high.value,c.extremes.high.spot,c.extremes.high.fut,c.extremes.high.clock],[77,25001,25005,'10:00:00.875']);
  assert.deepEqual([c.extremes.low.value,c.extremes.low.spot,c.extremes.low.fut,c.extremes.low.clock],[-35,24980,24989,'10:00:01.125']);
});
test('only times strictly inside the IST window count. The next day starts empty',(r,pub)=>{
  supplyScore();
  assert.equal(pub(-2700,25001,25002,{levelTest:90}).extremes,null);
  pub(-2699.875,25003,25004,{levelTest:25});
  const before=pub(17999.875,24998,25000,{levelTest:-10}).extremes;
  assert.equal(before.n,2);
  assert.equal(before.high.clock,'09:15:00.125');
  assert.equal(before.low.clock,'14:59:59.875');
  assert.deepEqual(pub(18000,26000,26010,{levelTest:100}).extremes,before);
  r.start();supplyScore();
  assert.deepEqual(pub(18001,23999,24010,{levelTest:-100}).extremes,before);
  assert.equal(pub(86400-2700,25990,26000,{levelTest:99}).extremes,null);
  const next=pub(86400-2699,26000,26010,{levelTest:7}).extremes;
  assert.equal(next.n,1);
  assert.equal(next.day,'2026-12-24');
  assert.equal(next.high.value,7);
  assert.deepEqual(next.high,next.low);
});
test('stale prices are not borrowed from a later tied observation. Pauses cannot set records',(r,pub)=>{
  supplyScore();
  const x=pub(2,25001,25002,{levelTest:50,spot_range:{age:10},fut_trade_age_s:10}).extremes;
  assert.equal(x.high.spot,null);assert.equal(x.high.fut,null);
  assert.deepEqual(pub(3,25100,25105,{levelTest:50}).extremes.high,x.high);
  const held=pub(4,25200,25205,{levelTest:99,blackout:{on:true,gaps_today:1}}).extremes;
  assert.deepEqual(held.high,x.high);
  assert.equal(held.n,2);
});
test('put-side scoring during a hold preserves one common upward market scale',(r,pub)=>{
  supplyScore();
  const pos={key:'NIFTY|OPT|2026-12-24|25000|PE',t_in:base+2,trigger_t:base+1.5,rr:'PE',strike:25000,src:'test',qty:65,entry:100};
  const before=pub(1,24999,25020,{levelTest:12});
  const held=pub(2.25,25000,25021,{levelTest:12,pos});
  assert.equal(held.held.side,'PE');
  assert.equal(held.held.rows[4].value,-12);
  assert.deepEqual(held.extremes.high,before.extremes.high);
  assert.deepEqual(held.extremes.low,before.extremes.low);
  const fall=pub(3.375,24970,24980,{levelTest:-40,pos});
  assert.equal(fall.held.rows[4].value,40);
  assert.deepEqual(fall.extremes.high,before.extremes.high);
  assert.deepEqual([fall.extremes.low.value,fall.extremes.low.spot,fall.extremes.low.fut,fall.extremes.low.clock],[-40,24970,24980,'10:00:03.375']);
});
test('a corrupt extrema snapshot cannot substitute a false timestamp or corrupt the journal',(r,pub)=>{
  supplyScore();
  const saved=pub(3,24999,25020,{levelTest:35});
  saved.extremes.high.clock='09:20:00.111';
  fs.writeFileSync(r.snap,JSON.stringify(saved));
  r.start();supplyScore();
  const next=pub(4,24988,25010,{levelTest:2});
  assert.equal(next.health.starts,2);
  assert.equal(next.health.restoreFailures,1);
  assert.equal(next.extremes.n,1);
  assert.equal(next.extremes.high.value,2);
  assert.equal(next.extremes.high.clock,'10:00:04.000');
  assert.equal(r.rows().length,2);
});
console.log(passed+' observer checks passed.');
