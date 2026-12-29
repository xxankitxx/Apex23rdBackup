'use strict';
// Isolated publications, optional baseline JS. No engine, market input or disk journal.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=path.resolve(__dirname,'../apex/static');
function build(dir){
  const w={evidenceObserver:true,niftyBreadth:[]};
  for(const name of ['levels','stocks','flows','model']){
    const code=fs.readFileSync(path.join(dir,'insight-'+name+'.js'),'utf8');
    new Function('window',code)(w);
  }
  return w.ApexEvidence.create();
}
const test=build(src),base=process.argv[2] && build(path.resolve(process.argv[2]));
const expiry='2027-01-05',seconds=Date.parse('2026-12-30T10:00:00+05:30')/1000;
const leg={id:3,key:'NIFTY|OPT|'+expiry+'|25000|CE',rr:'CE',strike:25000,expiry,
  bid:100,ask:100.25,age_s:.1,bqty:1000,aqty:1000,depth_age_s:.1,depth_bid:100,depth_bqty:1000};
const mate={...leg,id:4,key:leg.key.replace(/CE$/,'PE'),rr:'PE'};
const state=(i,px,extra={})=>({
  now:'2026-12-30 10:00:'+String(Math.floor(i)).padStart(2,'0'),mode:'live',champion:'conductor',
  feed:'LIVE',published_s:seconds+i,reconnects:0,w0:expiry,blackout:{on:false,gaps_today:0},
  health:{lag_s:.1},atm:25000,fut_ltp:px,fut:px,fut_age:.1,fut_trade_age_s:.1,
  domino:{sigma15:6},conductor:{policy:'summit',features:[]},trades:[],heroes:[leg,mate],
  lot_size:65,book:{capital:100000},...extra});
let seq=0;
function step(t,px,extra,side='CE',brief=false){
  const s=state(t,px,extra),args=[s,side,null,seq+=2,'unit',brief];
  const out=test.next(...args);
  if(base) {
    const prev=base.next(...args);
    assert.deepEqual(out,prev);
    assert.equal(JSON.stringify(out),JSON.stringify(prev));
  }
  return out;
}
function tables(result){
  const [a,b]=[result.current,result.other].map(r=>r.rows[4].facts.tables[0]);
  assert.ok(a?.rows?.length>0);
  assert.deepEqual(a,b);
  assert.notEqual(a,b);assert.notEqual(a.head,b.head);assert.notEqual(a.rows,b.rows);
  assert.notEqual(a.rows[0],b.rows[0]);
  return a;
}
const candidate=tables(step(0,25010));
const snapshot=JSON.stringify(candidate);
step(.25,25009,{},'PE',true);
step(1,25010);
step(2,25002);
const defended=step(3,25008);
assert.equal(defended.current.rows[4].reactions.FUT.support.count,1);
assert.equal(defended.current.rows[4].value,-defended.other.rows[4].value);
assert.notEqual(JSON.stringify(tables(defended)),snapshot);
assert.equal(JSON.stringify(candidate),snapshot);
const atLevel=step(4,25000);
assert.equal(tables(atLevel).rows.find(r=>r[0]===25000)[1],'support');
step(5,24990,{},'PE');
step(6,24998);
const back=step(7,24990);
assert.equal(back.current.rows[4].reactions.FUT.resistance.count,1);
tables(back);
step(8,24998,{fut_trade_stamp_s:seconds+6,fut_trade_age_s:2});
step(9,25007,{reconnects:1});
step(10,25010,{blackout:{on:true,gaps_today:1}});
step(11,25015,{reconnects:1,blackout:{on:false,gaps_today:1}});
step(12,25015,{fut_age:6});
for(const heroes of [[leg,mate,leg],[leg,{...mate,id:leg.id}],[null,mate],[]]){
  const v=step(seq/2+1,25018,{heroes});
  assert.equal(v.current.quoteId,undefined);
  assert.equal(v.current.qty,null);
}
const latest=step(21,25019);
assert.equal(latest.current.quoteId,leg.id);
assert.equal(latest.current.qty,975);
console.log('PASS S/R levels, both directions, interruption, quote identity and size'+
  (base?' · identical to baseline':''));
