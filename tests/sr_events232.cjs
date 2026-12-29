'use strict';
// Synthetic publications only. Use the real isolated accounts, quote resolver
// and charges. Frozen ranks make any accidental change to their rows visible.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const w={};
for(const file of ['insight-flows','insight-levels','insight-research','sr-level-books'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/'+file+'.js'),'utf8'))(w);
const day='2026-12-29', expiry='2026-12-31', start=Date.parse(day+'T10:20:00+05:30')/1000;
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const clone=x=>JSON.parse(JSON.stringify(x));
function fixture(sign=1,options={}){
  const side=sign===1?'support':'resistance', rr=sign===1?'CE':'PE';
  const books=['level','agree','trap'].map(mode=>w.ApexSRLevelBooks.create({...settings,...options,mode}));
  for(const b of books)b.reset(day);
  function see(i,d,{read=true,tested=true,level=25000,strength=70,score=sign*30,s={},row={},end=false}={}){
    const t=start+i, fut=25000+sign*d, qty=4000, bid=100, ask=101;
    const depth={['25000|'+rr]:{stamp:t-.1,received:t-.1,bids:[[bid,qty]],asks:[[ask,qty]]}};
    const heroes=[{strike:25000,rr,id:2,bid,ask,bqty:qty,aqty:qty,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:qty}];
    w.niftyBreadth=[{day,made:t-.05,anchors:{day,expiry,generation:0,made:t-.05,context:{depth}}}];
    const publication={mode:'live',feed:'LIVE',phase:'CTS',health:{lag_s:0},w0:expiry,reconnects:0,published_s:t,
      now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),atm:25000,heroes,lot_size:65,
      slice_limit:1755,fut_ltp:fut,fut_age:.1,fut_trade_age_s:.1,fut_trade_stamp_s:t-.1,...s};
    const point=Object.freeze({at:t,fut,value:score,quality:.6,
      [side]:level===null?null:Object.freeze({level,strength,tested}),...row});
    const ranks=read?Object.freeze({day,expiry,last:t,rows:Object.freeze([point])}):null;
    for(const b of books)b.observe(publication,ranks,end);
    return books.map(b=>b.snapshot());
  }
  return {see,books};
}
const noRank={read:false}, noLevel={level:null};
{
  const {see}=fixture(1,{entry:'10:21'});
  see(0,10,{s:{fut_trade_age_s:null}});see(1,10);see(2,2);
  see(2,-10);see(1,-10); // reordered and duplicate publications
  for(const x of see(3,8)){
    assert.equal(x.market.gaps,0,'waiting for the first valid observation');
    assert.equal(x.market.counts.break,0);
    assert.equal(x.market.counts.rejection,1,'prices count before paper entry opens');
    assert.equal(x.signals,0);
  }
}
for(const sign of [1,-1]){
  // One market path while the first book holds, the second refuses and the
  // third watches. Price alone does not verify an order-flow interpretation.
  const {see,books}=fixture(sign);
  const run=(i,d,opts)=>see(i,d,{score:-sign*35,...opts});
  assert.equal(run(0,10)[0].market.episodes,0);
  assert.equal(run(1,6)[0].market.last.kind,'approach');
  let [l,a,t]=run(2,3);
  assert.equal(l.pending.episode,1);assert.equal(a.skipped,1);assert.equal(t.signals,0);
  for(let i=3;i<=15;i++)[l,a,t]=run(i,2,{level:25000+sign*(i%2)});
  assert.equal(l.pos.qty,975);assert.equal(l.pos.episode,1);
  assert.deepEqual([l.market.episodes,l.market.counts.touch,l.market.counts.approach],[1,1,1]);
  assert.notEqual(l.market,t.market);assert.deepEqual(l.market,a.market);assert.deepEqual(l.market,t.market);
  assert.equal(l.market.absorption,'unverified');
  assert.equal(books[2].events().length,0,'a market visit does not write account events');
  assert.equal(run(16,7.49)[2].market.counts.rejection,0);
  assert.equal(run(17,7.5)[2].market.last.kind,'rejection');
  [l,a,t]=run(18,2);
  assert.equal(t.market.last.kind,'retest');
  assert.deepEqual([l.signals,a.skipped,t.signals],[1,2,0]);
  assert.deepEqual(t.market.counts,{approach:2,touch:2,rejection:1,break:0,acceptance:0,
    failedBreak:0,reclaim:0,retest:1,invalidation:0});
  [l,a,t]=run(19,-6,noRank);
  assert.equal(l.pending.reason,'Level broken');
  assert.equal(t.watch.state,'broken');
  assert.equal(t.market.last.episode,2);
  assert.match(t.market.status,/Futures only/);
  run(20,-10,noRank);run(21,-7,noRank);
  [l,a,t]=run(22,1);
  assert.deepEqual([t.pending.extreme,t.pending.breakAt,t.pending.episode],[25000-sign*10,start+19,2]);
  assert.deepEqual([t.market.counts.break,t.market.counts.failedBreak,t.market.counts.reclaim],[1,1,1]);
  assert.equal(t.market.last.kind,'reclaim');assert.equal(t.market.last.side,sign===1?'support':'resistance');
  assert.deepEqual(l.market,t.market);assert.deepEqual(a.market,t.market);
  run(23,1);run(24,-10,noRank);run(25,1);
  assert.equal(t.signals,1);assert.equal(t.market.counts.break,1,'same excursion');
  [l,a,t]=run(26,-11,noRank);
  assert.equal(t.pending.reason,'Break low or high passed');
  assert.equal(t.market.last.kind,'invalidation');
  assert.equal(t.market.last.fut,25000-sign*11);
  assert.equal(t.market.episodes,2);
  assert.equal(l.closed,1);assert.equal(a.cash,settings.start);
  run(27,1);run(28,-8);run(29,1);
  assert.equal(t.market.episodes,2,'a failed reclaim cannot rearm inside the band');
  assert.equal(t.signals,1);
  run(30,8);run(31,-8);run(32,1);
  assert.equal(t.market.episodes,3);assert.equal(t.signals,2);
}
{
  const {see}=fixture(), opposite={level:null,row:{resistance:{level:25000,strength:70}}};
  see(0,10);see(1,-7,opposite);see(2,-1,opposite);
  const [l,,t]=see(3,1);
  assert.equal(l.signals,0,'same broken line reported on the other side');
  assert.equal(t.market.episodes,1);assert.equal(t.market.counts.touch,0);
  assert.equal(t.signals,1);
}
// No crossing inferred between samples. A scoreless observation can finish a
// path but cannot be borrowed for an entry when the next score appears.
for(const missing of [noRank,{row:{at:start}},{row:{fut:null}},{row:{value:null}}]){
  let {see}=fixture();
  see(0,10);
  let [l,,t]=see(1,-6,missing);
  assert.equal(t.market.counts.break,1);assert.equal(t.market.counts.touch,0);
  assert.equal(l.watch,null);
  see(2,1,missing);[l,,t]=see(3,2);
  assert.equal(t.market.counts.reclaim,1);assert.equal(t.signals,0);
  assert.equal(l.signals,0);
  ({see}=fixture());
  see(0,10);see(1,1,missing);[l]=see(2,1);
  assert.equal(l.market.counts.touch,1);assert.equal(l.signals,0);
}
// A null exchange age used to compare as zero. An invalid print never triggers
// a break, fills a pending buy or carries an unfinished path through a gap.
for(const bad of [
  ...[null,undefined,NaN,'0',false,-.1,3.1].map(fut_trade_age_s=>({fut_trade_age_s})),
  {fut_age:null},{fut_age:5.1},{fut_trade_stamp_s:null},{fut_trade_stamp_s:start+4},
  {fut_trade_stamp_s:start+1},{fut_trade_stamp_s:start-10}
]){
  const {see}=fixture();
  see(0,10);see(1,2);see(2,2);
  const [l,,t]=see(3,-10,{read:false,s:bad});
  assert.ok(l.pos);assert.equal(l.pending,null);assert.equal(t.watch,null);
  assert.equal(t.market.counts.break,0);assert.equal(t.market.gaps,1);
  assert.equal(t.market.last.kind,'invalidation');assert.equal(t.market.last.fut,null);
  see(4,1);assert.equal(t.signals,0);
  see(5,-10,noRank);assert.equal(l.pending.reason,'Level broken');
}
{
  const {see}=fixture();
  see(0,10);see(1,2);
  const [l]=see(2,2,{s:{fut_trade_age_s:null}});
  assert.equal(l.skipped,1);assert.equal(l.pos,null);
  see(3,-10,{s:{fut_trade_age_s:null}});
  assert.equal(l.market.gaps,1,'a single outage');
  assert.match(l.market.lastGap.reason,/stale/);
}
// Old, unconfirmed zones expire even while other prices keep arriving. A
// continuously observed break retains the full existing 300-second horizon.
{
  const {see}=fixture();
  see(0,10);see(1,5);
  for(let i=5;i<=301;i+=4)see(i,5,noLevel);
  const [l,,t]=see(302,2);
  assert.equal(l.signals,0);assert.equal(t.market.last.kind,'invalidation');
  assert.match(t.market.last.reason,/no longer current/);
}
for(const [elapsed,d,kind] of [[300,0,'reclaim'],[301,-2,'acceptance'],[301,1,'invalidation']]){
  const {see}=fixture();
  see(0,10);see(1,-6,noRank);
  for(let i=5;i<elapsed+1;i+=4)see(i,-3,noRank);
  const [,,t]=see(elapsed+1,d,noLevel);
  assert.equal(t.market.last.kind,kind);
  assert.equal(t.signals,Number(elapsed===300));
  assert.equal(t.market.episodes,1);assert.equal(t.market.gaps,0);
}
// No old level or partial break is re-used across a connection or expiry change.
for(const opts of [{s:{reconnects:1}},{s:{w0:'2027-01-07'}},{s:{blackout:{on:true}}}]){
  const {see}=fixture();
  see(0,10);see(1,-7,noRank);
  const [,,t]=see(2,1,opts);
  assert.equal(t.signals,0);assert.equal(t.market.counts.reclaim,0);assert.equal(t.market.gaps,1);
}
{
  const {see,books}=fixture();
  see(0,10);let [,,t]=see(1,-7,noRank);
  const saved=clone(t);
  books[2].reset(day,clone(saved),saved.at);
  [,,t]=see(2,1);
  assert.equal(t.market.episodes,1);assert.equal(t.market.counts.break,1);
  assert.equal(t.market.gaps,1);assert.match(t.market.lastGap.reason,/restarted/);
  assert.equal(t.signals,0);assert.equal(t.market.counts.reclaim,0);
  for(const spoil of [s=>{delete s.market;},s=>{s.market.counts.break=-1;},s=>{s.market.last.at=start+45;}]){
    const old=clone(saved);spoil(old);books[2].reset(day,old,old.at);t=books[2].snapshot();
    assert.ok(!t.disabled);assert.equal(t.market.episodes,0);assert.match(t.market.lastGap.reason,/unavailable/);
  }
}
{
  const {see,books}=fixture();
  see(0,10,{tested:false});see(1,2,{tested:false});
  assert.equal(books[0].snapshot().market.episodes,0);
  // Bounded summaries, no account events at weak tested levels.
  for(let i=2;i<1002;i++)see(i,i%2?2:8,{strength:30});
  for(const b of books){
    const x=b.snapshot();
    assert.equal(x.market.episodes,500);assert.equal(x.market.counts.retest,499);
    assert.ok(JSON.stringify(x.market).length<800);
    assert.equal(x.revision,0);assert.equal(b.events().length,0);
  }
  assert.equal(see(1002,8,{end:true})[0].market.status,'Session closed');
}
console.log('PASS S/R price episodes · repeated visits, both sides, verified gap prices and extremes, stale inputs, recovery and bounded counters');
