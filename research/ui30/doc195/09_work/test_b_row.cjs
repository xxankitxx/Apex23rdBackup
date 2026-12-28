'use strict';
// Patch B, on the observer's own rig (tests/observer187.cjs, constructed publications). Run from a tree that holds the patched files:
//   node <tree>/tests/test_b_row.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'observer187.cjs'),'utf8');
const {rig,base}=new Function('require','__dirname',js.slice(0,js.indexOf('let passed=0'))+';return {rig,base}')(require,__dirname);
const real=Date.now,r=rig(); let seq=0;
const fut=(t,back,age=.1)=>({fut_ltp:25010+t%3,fut:25010,fut_age:age,fut_trade_stamp_s:Math.floor(base+t)-back,fut_trade_age_s:+(t+base-Math.floor(base+t)+back).toFixed(3)});
try{
  for(const t of [0,1,2,3,4,5])r.send(seq+=2,t,fut(t,1));
  r.send(seq+=2,6,fut(6,3));                    // a trade stamped two seconds earlier than the last
  r.send(seq+=2,7,fut(7,1)); r.send(seq+=2,8,fut(8,1));
  r.send(seq+=2,9,fut(9,7));                    // quotes come, the last trade is 7 s old
  r.send(seq+=2,10,fut(10,1));
  r.send(seq+=2,11,fut(11,1,null));             // one publication without a quote age
  r.send(seq+=2,12,fut(12,1));
  r.send(seq+=2,19,fut(19,1));                  // nothing arrived for 7 s
  const x=r.rows(), last=x.at(-1).restarts;
  assert.ok(x.every(v=>v.restarts),'every row carries it'); console.log(JSON.stringify(x.map(v=>v.restarts)).slice(0,1500));
  const {last:l,...n}=last; assert.deepEqual(n,{late:1,quiet:1,quote:1,gap:1}); assert.equal(l.why,'gap'); assert.equal(l.lost,0);
  assert.equal(x[6].restarts.last.why,'late'); assert.equal(x[6].restarts.last.lost,5);  // watched from second 35,999 to 36,004
  assert.equal(x[6].restarts.last.from-x[6].restarts.last.to,1);
  console.log('PASS the row says why the chart restarted, and what it cost');
}finally{r.stop();Date.now=real;}
