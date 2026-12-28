'use strict';
// Use only constructed exchange snapshots. Does not connect to a brokerage account.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../..'),w={};
for(const name of ['stocks','levels']){
  const p=path.join(root,'apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(p,'utf8'),{window:w},{filename:p});
}
const roster=fs.readFileSync(path.join(root,'apex/rules/nifty50_20261125.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
const day='2026-12-22', t=Date.parse(day+'T10:00:00+05:30')/1000;
const snap=i=>({published_s:t+i,now:day+' 10:01:00',mode:'live',w0:day,feed:'LIVE',atm:25600,blackout:{on:false},
  reconnects:0,fut_age:.2,fut_trade_age_s:.4,fut_ltp:25280,
  eq:roster.slice(0,14).map(([sym],id)=>({id,sym,wn:1,wtag:'estimate',ltp:101+i*.01,age_s:.2}))});
function report(i){
  const made=t+i;
  const rows={},options={},marks={FUT:[25280,made-.3]};
  for(const side of ['CE','PE']) for(const step of [0,1,2,-1]) {
    const key=(25600+(side==='CE'?-50:50)*step)+'|'+side;
    const base=100+step*30+(side==='CE'?2:4);
    const rising=(side==='CE')!==(step===-1);
    options[key]=[base-1,base,base+1];
    marks[key]=[base+(rising?9:-8),made-.3];
    rows[key]={minutes:40,timing:{prior:!rising,latest:!rising,bounce:rising && step!==1,follow:rising},
      pivots:[{kind:'high',t:'09:47',known:'09:50',line:base+4.8},
      {kind:'low',t:'09:55',known:'09:58',line:base-4.8}]};
  }
  return {made,day,asof:'2026-11-25',verified:'2026-12-21',resolved:50,status:'Streaming',stream:'only',
    stocks:roster.map(([sym,,wt,group])=>[sym,+wt,group,made-.4,100+i*.01]),
    anchors:{made,day,previous:'2026-12-21',second:'2026-12-18',expiry:day,
      swings:{through:i>=60?'10:01':'10:00',rows},
      marks,generation:0,options:{...options,'25500|CE':[105,106,107],'25700|PE':[111,112,113]},
      future:{expiry:'2026-12-29',today:25222,previous:25235,second:25260,
        pivots:[{kind:'low',start:'09:45',known:'09:48',line:25100},{kind:'high',start:'10:00',known:'10:03',line:25333}],
        methods:{'2026-12-21':'1m HLC3 to 15:30'}}}};
}
function update(i,b=report(i),side='CE'){
  w.niftyBreadth=[b];return w.ApexStocks(snap(i),side);
}
module.exports={report,snap};
if(require.main===module){
assert.equal(update(0).value,null);
const call=update(60),put=update(60,report(60),'PE');
assert.equal(call.scope,'50/50 scored');
assert.ok(Math.abs(call.quality-.60)<1e-9 && Math.abs(call.value-100)<1e-9);
assert.equal(put.value,-call.value);
const missing=report(60);
missing.stocks[48][3]-=15;
const partial=update(60,missing);
assert.equal(partial.scope,'49/50 scored');
assert.ok(Math.abs(partial.quality-.60*(1-roster[48][2]/100))<1e-8);
const fallback=report(60);
fallback.stocks[0][3]=null;
const paired=update(60,fallback);
assert.equal(paired.scope,'50/50 scored');
assert.ok(Math.abs(paired.quality-.60)<1e-9); // one name gets exactly one weight
assert.ok(paired.items.some(x=>x.startsWith('Primary at both')));
const opposite=snap(60);
opposite.eq[0].ltp=100.5; // higher than the old candle (100), lower than the old primary (101)
assert.ok(w.ApexStocks(opposite,'CE').detail.includes('49 support and 1 oppose'));
opposite.eq[0].id=1001;
assert.equal(w.ApexStocks(opposite,'CE').scope,'49/50 scored');
opposite.eq[0].id=0; opposite.eq[0].age_s=11; // a stock price may be ten seconds old (was five)
assert.equal(w.ApexStocks(opposite,'CE').scope,'49/50 scored');
const duplicate=report(60);
duplicate.stocks[49]=duplicate.stocks[0];
assert.equal(update(60,duplicate).scope,'14/50 fresh');
assert.equal(update(60,report(61)).scope,'14/50 fresh');
assert.equal(update(60,report(49)).scope,'14/50 scored'); // candles 11.4 s old by their own stamp: fresh primary pairs only
const reset=report(60);reset.stream='reconnected';
assert.equal(update(60,reset).scope,'50/50 scored'); // candles of the same name and weight date cross a candle reconnect
const noPrimary={...snap(60),eq:[]};
assert.equal(w.ApexStocks(noPrimary,'CE').scope,'50/50 scored'); // the candles alone still pair across that reconnect
w.niftyBreadth=[report(61),report(60)];
assert.equal(w.ApexStocks(snap(60),'CE').scope,'50/50 scored');
// A new main-feed connection no longer clears the separate candle history.
const again=w.ApexStocks({...snap(60),reconnects:1},'CE');
assert.equal(again.scope,'50/50 scored');
assert.ok(!again.items.some(x=>x.startsWith('Primary at both')));
const reading=()=>w.ApexLevels(snap(60),'CE',{}).anchor.forStrike(25500);
const show=()=>reading().items.join(' ');
const matrix=reading().matrix;
assert.equal(matrix.selected,'25500 CE');
assert.equal(matrix.rows.length,9);
assert.equal(matrix.rows.find(r=>r[0]==='25500 CE').join('|'),'25500 CE|105|106|107');
assert.equal(matrix.rows.find(r=>r[0]==='25700 PE').join('|'),'25700 PE|111|112|113');
assert.equal(matrix.rows[0].join('|'),'Nifty fut|25222|25235|25260');
const swings=matrix.swings.rows;
assert.equal(Object.keys(swings).length,8);
for(const rr of ['CE','PE']) for(const n of [0,1,2,-1]){
  const k=25600+n*(rr==='CE'?-50:50);
  const r=swings[k+'|'+rr];
  assert.equal(r.role,({0:'ATM',1:'1 ITM',2:'2 ITM','-1':'1 OTM'})[n]);
  assert.ok(r.low.line<r.high.line && r.low.known==='09:58');
}
const putRows=w.ApexLevels(snap(60),'PE',{}).anchor.matrix.swings.rows;
assert.equal(Object.keys(putRows)[0],'25600|PE');
assert.equal(putRows['25600|PE'].high.line,108.8);
const shifted=w.ApexLevels({...snap(60),atm:25650},'CE',{}).anchor.matrix.swings.rows;
assert.equal(shifted['25650|CE'].role,'ATM');
assert.equal(shifted['25650|CE'].high.line,swings['25650|CE'].high.line);
assert.equal(shifted['25700|CE'].minutes,null);
const sw=w.niftyBreadth[1].anchors.swings;
const watched={ok:true,day,expiry:day,made:t+60,t:'10:01',call:{strike:25500},
  samples:{t:'10:01',CE:{side:'CE',strike:25500,pivots:[{kind:'low',t:'09:48',known:'09:51',line:123.45}]}}};
const ref=()=>w.ApexLevels(snap(60),'CE',{sideWatch:watched}).anchor.matrix.swings.rows['25500|CE'];
assert.equal(ref().low.line,123.45);
assert.equal(ref().high.line,swings['25500|CE'].high.line);
watched.call.strike=25550;
assert.equal(ref().low.line,swings['25500|CE'].low.line);
sw.rows['25600|CE'].pivots[0].known='10:02';
sw.rows['25500|CE'].minutes=4;
assert.equal(reading().matrix.swings.rows['25600|CE'].high,undefined);
assert.equal(reading().matrix.swings.rows['25500|CE'].low,undefined);
sw.through='10:02';
assert.equal(reading().matrix.swings,undefined);
sw.through='09:59';
assert.equal(reading().matrix.swings,undefined);
sw.through='10:01';
assert.match(show(),/25100.00/);
assert.doesNotMatch(show(),/25333.00/); // not yet confirmed
w.niftyBreadth[1].anchors.expiry='2026-12-29';
assert.equal(reading().matrix.rows.length,1);
assert.equal(reading().matrix.swings,undefined);
w.niftyBreadth[1].anchors.made=t+40;
assert.equal(reading().matrix,undefined);
console.log('PASS 50 stocks, sign, weights, stale and duplicate coverage, no mixed price sources, both option sides, weekly expiry and confirmed futures anchors.');
}
