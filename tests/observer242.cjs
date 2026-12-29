'use strict';
// Independent generated cases. No production state, network, or market history.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {rig,base}=require('./observer187.cjs');
const src=fs.readFileSync(require.resolve('../apex/session_evidence.cjs'),'utf8');
const code=src.slice(src.indexOf('function recorder('),src.indexOf('  const idOf=p=>',src.indexOf('function recorder(')));
const near=new Function(code+'return near;}return recorder();')();
let checks=0;
for(const d of [0,1,2,3,4]){
  const check=x=>{
    assert.ok(Object.is(near(x,d),Number.isFinite(x)?Number(x.toFixed(d)):null),String(x));
    checks++;
  };
  for(const v of [0,-0,undefined,null,true,'1',{},[],NaN,Infinity,-Infinity,Number.MAX_VALUE,
                   Number.MIN_VALUE,-Number.MIN_VALUE,1798577000.12345,1e12-.25])check(v);
  for(const v of [0,.5,.49989,.49999,.50001,.50011])
    for(const n of [0,1,8,10,999,1e6,1e10,1e11-1,1e11,1e12,1e14])
      for(const k of [1,-1])check(k*(v+n)/10**d);
  for(let i=-2000;i<=2000;++i){
    check((i+.5)/10**d);
    check(i/307);
  }
}
console.log('PASS',checks,'rounding values including signed zero and half steps');
{
  let t=1n,d=0n;
  const r=rig({hrtime:()=>t+=d});
  const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:base+1,trigger_t:base+.5,rr:'CE',strike:25000,src:'test',qty:65,entry:100};
  const wide=Array.from({length:150},(_,i)=>({strike:24000+i*50,rr:'PE',id:i+1000}));
  try{
    d=50000000n;r.send(2,0);
    d=4000000n;r.send(4,1,{pos});
    d=3000000n;r.send(6,2,{pos,heroes:wide});
    d=2000000n;r.send(8,3,{pos});
    d=6000000n;r.send(10,4,{pos:{...pos,t_in:base+4,trigger_t:base+3.5}});
    d=7000000n;r.send(12,5);
    d=5000000n;r.send(14,6,{pos});
    assert.equal(r.read().health.failures,0);
  }finally{r.stop();}
  const log=r.err.find(s=>s.includes('work over'));
  assert.match(log,/slowest publication 350 ms · peak seq 2/);
  assert.match(log,/first held 42.00 ms \(0 rows\) · peak seq 10 /);
  assert.match(log,/continuing 21.00 ms \(150 rows\) · peak seq 6 /);
  assert.match(log,/wide 21.00 ms \(150 rows\) · peak seq 6 /);
  assert.equal(log.split('scores/books/record ').length,4);
  assert(!log.includes(pos.key));
  console.log('PASS startup, first held, changed fill, continuing and wide phases');
}

{
  // At a trigger timestamp, the recorded receipt still determines whether
  // the sample qualifies as "before". The two stage labels must survive.
  const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:base+3.2,trigger_t:base+3,rr:'CE',strike:25000,src:'test',qty:65,entry:100};
  const state=bid=>({heroes:[{key:pos.key,rr:'CE',strike:25000,bid,ask:bid+.25,age_s:.1,depth_age_s:.1}]});
  for(const delay of [0,.0009,.002,.15]){
    const r=rig();
    try{
      r.send(2,2.75,state(99));
      r.send(4,3,state(100),3+delay);
      r.send(6,3.25,{...state(101),pos});
      const stages=r.rows().flatMap(x=>x.vectors||[]);
      const bids=stage=>stages.filter(x=>x.stage===stage).map(x=>x.quote?.bid);
      assert.deepEqual(bids('before'),[delay>.001?99:100]);
      assert.deepEqual(bids('signal'),[100]);
      assert.deepEqual(bids('fill'),[101]);
    }finally{r.stop();}
  }
  console.log('PASS distinct before/signal/fill records and receipt deadline on four trigger cases');
}
