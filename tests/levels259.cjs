'use strict';
// Constructed clocks and prices only. Supply a pre-edit root for exact parity
// and counts of private speed samples and paired balance samples avoided.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
function load(root){
  const w={evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:true},
    future:{speed:0,balance:0},other:{speed:0,balance:0}};
  const code=fs.readFileSync(path.join(root,'apex/static/insight-levels.js'),'utf8')
    .replace('d.hist.push(', '(future?window.future:window.other).speed++;d.hist.push(')
    .replace('d.diff.push(', '(future?window.future:window.other).balance++;d.diff.push(');
  new Function('window',code)(w);
  return w;
}
const current=load(path.resolve(__dirname,'..')),prior=process.argv[2]&&load(process.argv[2]);
const retained=[],counts={views:0,charts:0,cashPairs:0,optionPairs:0,approaches:0,balances:0};
function read(w,s,packet,i){
  w.niftyBreadth=[packet];
  w.observerInputs={state:s};
  if(i===343)w.ApexLevels.interrupt();
  const aux={levelFrame:{}};
  const views=(i%2?['CE','PE']:['PE','CE']).map(side=>w.ApexLevels(s,side,aux).structure);
  const cash=packet.stocks.map(([name,,,t,px])=>w.ApexLevels.cross(s,name,t,px));
  return {views,cash};
}
for(let i=0;i<380;i++){
  // Keep one pair longer than the 15-minute balance history before
  // exercising late stamps, a gap, reconnect, interruption and rewind.
  const phase=i%5,move=[0,0,-1,0,1][phase],t=3*i+(i>=330?9:0)-(i>=365?60:0);
  const {s,packet}=input(t,{f:10+8*move});
  enrich(s,packet,150,t,1);
  s.fut_hi=25020;s.fut_lo=25000;
  const a=packet.anchors,late=i===325?4:0;
  s.fut_trade_stamp_s-=late;
  if(i>=336)a.generation=s.reconnects=1;
  if(i===347)s.fut_age=6;
  if(i===355)s.blackout.on=true;
  for(const [key,mark] of Object.entries(a.marks))if(key!=='FUT'){
    mark[0]=105+4.85*move;
    mark[1]-=late;
  }
  for(const [j,row] of packet.stocks.entries()){
    if(j<20)row[4]=200+j+.5+.47*move;
    row[3]-=late;
  }
  const out=read(current,s,packet,i);
  if(prior){
    const expected=read(prior,s,packet,i);
    assert.deepStrictEqual(out,expected,'levels '+i);
    assert.equal(JSON.stringify(out),JSON.stringify(expected),'ordered fields '+i);
  }
  if(i%37===0)retained.push([out,JSON.stringify(out)]);
  counts.views+=out.views.length;
  counts.charts+=out.cash.length;
  counts.cashPairs+=out.cash.filter(x=>x?.support&&x.resistance).length;
  for(const view of out.views){
    const opt=view.reactions?.['25000|CE'];
    if(opt?.support&&opt.resistance)counts.optionPairs++;
    if(view.facts?.tables[0]?.rows.some(row=>Number.isFinite(row[8])))counts.approaches++;
    if(Number.isFinite(view.facts?.record.balance_5m))counts.balances++;
  }
}
for(const [out,json] of retained)assert.equal(JSON.stringify(out),json,'earlier results stay unchanged');
for(const [k,n] of Object.entries(counts))assert.ok(n>0,k);
assert.ok(current.future.speed>300&&current.future.balance>300);
assert.deepStrictEqual(current.other,{speed:0,balance:0});
if(prior){
  assert.deepStrictEqual(current.future,prior.future);
  assert.ok(prior.other.speed>0&&prior.other.balance>0);
}
console.log(JSON.stringify({counts,futures:current.future,otherBefore:prior?.other,otherAfter:current.other}));
