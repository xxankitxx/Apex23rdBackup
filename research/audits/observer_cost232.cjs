'use strict';
// Bounded microbenchmark. Generated quotes only. No engine, data files,
// disk writes, gateway, browser, subscriptions or simulated market session.
const {input,settings}=require('../../tests/premium232.cjs');
const {day}=require('../../tests/observer187.cjs');
const assert=require('node:assert/strict');
global.window={evidenceObserver:true};
for(const name of ['insight-levels','insight-flows','insight-research','sr-paper','premium-lab'])
  require('../../apex/static/'+name+'.js');
function run(count){
  const lab=window.ApexPremiumLab.create(settings);
  const books=window.ApexPremiumLab.modes.map(name=>window.ApexSRPaper.createResearch(settings,lab.strategy(name)));
  books.forEach(b=>b.reset(day));lab.reset(day);
  const timings=[],eventTimes=[];
  let written=0,largest=0;
  for(let i=0;i<7200;i++){
    const {s,packet}=input(i/10,{f:20*Math.sin(i/150)+i/150,price:100+(i%100)/20});
    for(let j=1;j<count;j++)s.heroes.push({...s.heroes[0],id:2+j,strike:25000+j*50});
    const frame={current:{at:s.published_s,side:'CE',strike:25000,
      rows:['flow','stocks','structure'].map(id=>({id,value:60,quality:.9}))}};
    window.niftyBreadth=[packet];
    const t=process.hrtime.bigint();
    lab.advance(s,frame,false);
    books.forEach(b=>b.observe(s,null,false));
    const has=books.some(b=>b.events().length)||lab.events().length;
    let bytes=0;
    if(has)bytes+=Buffer.byteLength(JSON.stringify(lab.events()));
    lab.logged();
    for(const b of books){
      if(b.events().length)bytes+=Buffer.byteLength(JSON.stringify({account:b.snapshot(),events:b.events()}));
      b.logged();
    }
    if(i%10===0)largest=Math.max(largest,Buffer.byteLength(JSON.stringify([lab.snapshot(),...books.map(b=>b.snapshot())])));
    const us=Number(process.hrtime.bigint()-t)/1000;
    if(i>=1800){timings.push(us);if(has)eventTimes.push(us);}
    written+=bytes;
  }
  assert.equal(lab.snapshot().seen,7200);assert.ok(lab.snapshot().breaks>0&&eventTimes.length);
  assert.ok(books.every(b=>!b.snapshot().disabled));
  function stats(a){
    a.sort((x,y)=>x-y);
    const v=p=>Number(a[Math.floor((a.length-1)*p)].toFixed(2));
    return {n:a.length,p50_us:v(.5),p95_us:v(.95),p99_us:v(.99),max_us:v(1)};
  }
  console.log(JSON.stringify({options:count,publications:lab.snapshot().seen,measurements:stats(timings),
    eventCalls:stats(eventTimes),largestAddedSnapshotBytes:largest,encodedEventBytes:written}));
}
run(8);run(150);
