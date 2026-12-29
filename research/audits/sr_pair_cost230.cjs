'use strict';
// Observer-only microbenchmark. One generated quote and position, advancing
// timestamps, no tapes, no broker, no disk in the timed region. Reports the
// marginal work of the weighted account, not the trading engine or gateway.
const path=require('node:path'),assert=require('node:assert/strict');
global.window={};
for(const name of ['insight-flows','insight-levels','insight-research','sr-history','sr-paper'])
  require(path.join(__dirname,'../../apex/static/'+name+'.js'));
const day='2026-12-29', base=Date.parse(day+'T09:25:00+05:30')/1000;
const params={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const books=['raw','weighted'].map(ranking=>window.ApexSRPaper.create({...params,ranking}));
const history=window.ApexSRHistory.create();
const depth={bids:[[99,4000]],asks:[[100,4000]]};
const anchors={day,expiry:day,generation:0,context:{depth:{'25000|CE':depth}}};
const file={day,anchors};
window.niftyBreadth=[file];
const hero={strike:25000,rr:'CE',id:2,bqty:4000,aqty:4000,age_s:.1,depth_age_s:.1,depth_bqty:4000};
const market={mode:'live',phase:'CTS',feed:'LIVE',w0:day,health:{lag_s:0},heroes:[hero],
  lot_size:65,slice_limit:1755,atm:25000,fut_age:.1,fut_trade_age_s:.1,reconnects:0};
function prepare(offset,bid,value){
  const t=base+offset;
  market.now=new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
  market.published_s=t;market.fut_ltp=25000+offset;market.fut_trade_stamp_s=t-.1;
  anchors.made=file.made=t-.05;depth.received=depth.stamp=t-.1;
  hero.bid=hero.depth_bid=depth.bids[0][0]=bid;hero.ask=depth.asks[0][0]=bid+1;
  const row={id:'structure',budget:15,value,quality:.8,points:15*.8*value/100};
  return history.observe(market,{side:'CE',at:t,rows:[null,null,null,null,row]});
}
for(const book of books)book.reset(day);
for(let i=-5;i<=2;i++){
  const ranks=prepare(i,i<1?99:102,i<0?60-i:85);
  for(const b of books){b.observe(market,ranks,false);b.logged();}
}
const [raw,weighted]=books;
assert.equal(raw.snapshot().pos.qty,910);
assert.deepEqual(raw.snapshot().pos,weighted.snapshot().pos);
const results=[[],[]], N=10000;
for(let i=-1000;i<N;i++){
  const ranks=prepare(3+(i+1000)*.1,102,85);
  const first=i&1;
  const start=process.hrtime.bigint();
  books[first].observe(market,ranks,false);
  const mid=process.hrtime.bigint();
  books[1-first].observe(market,ranks,false);
  const end=process.hrtime.bigint();
  if(i>=0){results[0].push(Number(first?mid-start:end-mid)/1000);results[1].push(Number(end-start)/1000);}
}
for(const b of books){
  assert.ok(Number.isFinite(b.snapshot().pos.net));
  assert.equal(b.snapshot().warning,'');
  assert.equal(b.events().length,0);
}
for(const [i,name] of ['weighted alone','both accounts'].entries()){
  const times=results[i].sort((a,b)=>a-b);
  const stats=[.5,.95,.99,1].map(q=>times[Math.ceil(q*N)-1].toFixed(2)).join(' / ');
  console.log(name,N,'calls · microseconds p50 / p95 / p99 / max',stats);
}
