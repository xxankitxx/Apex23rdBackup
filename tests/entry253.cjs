'use strict';
// Generated observations only, using production depth validation, all-in sweep,
// transaction costs and spot/expiry semantics. No market or historical data.
const assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const {input,settings}=require('./premium232.cjs');
const {day,base}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const f of ['insight-levels','insight-flows','insight-model','insight-research','entry253'])require('../apex/static/'+f+'.js');
// A complete, generated 09:45–10:00 opposite chart candle, buying bounce
// at 10:10 and subsequent 1m follow-through. Use the real confirmation,
// evidence frame and market readers for acceptance and refusal tests.
function chart(s,packet,rr,early){
  const t=s.published_s,days={},marks={FUT:[s.fut_ltp,t]},options={};
  for(const right of ['CE','PE'])for(const k of [25000,24950,25050,right==='CE'?24900:25100]){
    const key=k+'|'+right,buy=rr===right;
    marks[key]=[buy?105:95,t];
    options[key]=buy?[101,100,99]:[99,100,101];
    const c={t:'10:10',ref:'prior',follow:true,held:true};
    days[key]={bars:58,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',stages:buy?
      {at:'10:13',span:58,run:0,chart:false,bounce:{...c,grid:true},c5:{...c,looks:300,one:60}}:
      {at:'10:13',span:58,run:28,chart:!early,since:'09:45',bounce:false,c15:early?[]:[['10:00',900,60]],c5:false}};
  }
  const d=rr==='CE'?1:-1;
  Object.assign(packet,{made:t,stream:'cash'});
  Object.assign(packet.anchors,{previous:'2026-12-22',second:'2026-12-21',made:t,marks,options,
    swings:{through:'10:13',rows:{},days},future:{today:25000-d*10,previous:25000-d*20,second:25000-d*40,expiry:day}});
  return window.ApexEvidence.create().next(s,rr,25000,2,'entry253');
}
function setup(rr='CE',ready=true){
  const study=window.ApexEntry253.create(settings), sign=rr==='CE'?1:-1,rows=[];
  function send(i,{offset,support=7,missing=false,sequenceBreak=false,terminal=false,confirmed=true,
      charts=null,alter=()=>{},price=100,qty=4000,spread=.25,age=.1,extra={}}={}){
    const f=offset??[0,10,0,-10][Math.floor(i)%4];
    const {s,packet}=input(i,{rr,f,qty,price,age,spread,extra:{champion:'conductor',spot:25025,...extra}});
    s.eq=Array.from({length:14},(_,j)=>({id:j+4,sym:'S'+j,wn:1,ltp:i<300?100:
      100+sign*Math.floor(i/300)*(j<support?1:-1),age_s:.1}));
    s.eq.push({id:9999,sym:'other',wn:0,ltp:100,age_s:3});
    if(missing)s.eq[13].ltp=0;
    const a={v:1,seq:1,state:'confirmed',qualified:true,prior15:'09:45',bounce:'09:55',follow:true,held:true,
      ce:25000,pe:25000};
    const reading={side:rr,strike:25000,at:s.published_s,quoteId:2,pending:!confirmed,
      rows:[{id:'anchor',confirmation:1,setup:a}]};
    const frame={candidates:new Map([['NIFTY|OPT|'+day+'|25000|'+rr,reading]])};
    alter(s,packet.anchors.context.depth['25000|'+rr],reading);
    window.niftyBreadth=[packet];
    const actual=charts===null?frame:chart(s,packet,rr,charts==='early');
    if(charts==='confirmed')assert.equal(actual.current.rows[0].setup?.qualified,true,actual.current.rows[0].reason);
    const r=study.step(s,actual,{terminal,sequenceBreak,ready});
    rows.push(...r.rows.map(row=>({day,at:s.published_s,...row})));
    return r;
  }
  const through=(a,b,opt)=>{for(let i=a;i<=b;i++)send(i,opt?.(i));};
  return {rows,send,through,of:kind=>rows.filter(r=>r.kind==='fb'+kind),rr};
}
function warm(rr='CE',at=655,ready=true,opts){
  const f=setup(rr,ready);
  f.through(0,at-1,opts);
  return f;
}
function recover(f,opts={},i=655){
  f.send(i,{offset:-15});
  return f.send(i+1,{offset:-5,support:10,...opts});
}
if(process.argv[2]==='--json'){
  const rr=process.argv[3]||'CE';
  assert.ok(['CE','PE'].includes(rr));
  const quiet=rr==='PE'||process.argv.includes('--quiet');
  const f=warm(rr,quiet?780:784);
  if(quiet){
    // Python's independent receipt verifier gets complete events across a
    // real-shaped pause: integer exchange print, fresh receipt, rounded age.
    f.through(780,784,i=>({offset:-15,extra:{fut_trade_stamp_s:base+780,
      fut_trade_age_s:i-780,fut_age:.14}}));
    const pulse=f.send(784.20542,{offset:-15,extra:{fut_trade_stamp_s:base+780,
      fut_trade_age_s:4.205,fut_age:.05}});
    assert.equal(pulse.x.refused.quietWhileWaiting,2);
    f.send(785,{offset:-5,support:10,charts:'confirmed'});
  }else recover(f,{charts:'confirmed'},784);
  f.send(786,{alter(s,depth){depth.asks=[[100.25,65],[100.50,2000]];s.heroes[0].aqty=65;}});
  f.through(787,846,()=>({confirmed:false}));
  f.send(847,{price:105});
  const {x}=f.send(848,{terminal:true,extra:{phase:'CLOSED',feed:'DONE'}});
  assert.equal(x.counts.matched,1);
  assert.equal(x.counts.wins,1);
  const signal=f.of('Signal')[0],control=f.of('Result').find(z=>z.id===signal.control);
  assert.ok(Number.isFinite(control.net));
  process.stdout.write(JSON.stringify({day,base,settings,rows:f.rows,x}));
  return;
}
for(const rr of ['CE','PE'])for(const charts of ['confirmed','early']){
  const f=warm(rr,784);
  recover(f,{charts},784);
  assert.equal(f.of('Signal').length,charts==='confirmed'?1:0,JSON.stringify(f.rows.at(-1)));
}
for(const rr of ['CE','PE']){
  const f=warm(rr);
  const {x}=recover(f);
  const d=f.of('Signal')[0];
  assert.ok(d,JSON.stringify({x,rows:f.rows.slice(-2)}));
  assert.equal(d.strike,25000);assert.equal(d.rr,rr);
  assert.equal(d.level,rr==='CE'?24990:25010);
  assert.equal(d.supportBefore,50);
  assert.equal(d.components.length,14);
  assert.equal(d.trial,true);
  assert.equal(f.of('Fill').some(u=>u.id===d.id),false);
  const candidates=f.of('Control').filter(c=>d.signal-c.signal>=240&&d.signal-c.signal<=900);
  assert.ok(candidates.length>=2);
  const scores=candidates.map(c=>[createHash('sha256').update(d.id+'|'+String(c.signal)).digest('hex'),c.id]).sort();
  assert.equal(d.control,scores[0][1]);assert.equal(d.rank,scores[0][0]);
  f.send(657,{age:1}); // no observable quote after confirmation
  assert.equal(f.of('Fill').some(u=>u.id===d.id),false);
  f.send(658,{alter(s,depth){depth.asks=[[100.25,65],[100.50,2000]];s.heroes[0].aqty=65;}});
  const e=f.of('Fill').find(u=>u.id===d.id);
  assert.ok(e,JSON.stringify(f.rows.slice(-2)));
  assert.equal(e.qty,975);assert.equal(e.fill,base+658);
  assert.equal(e.price,(100.25*65+100.50*910)/975);
  assert.ok(e.nextLotDebit>settings.start&&e.debit<=settings.start);
  assert.deepEqual(e.asks,[[100.25,65],[100.5,2000]]);
  f.through(659,717);
  // No contemporaneous bid. A stale FUT does not hide a fresh option bid.
  f.send(718,{price:140});
  f.send(719,{price:125,qty:65});
  f.send(720,{price:105,extra:{fut_trade_age_s:9,fut_trade_stamp_s:base+711}});
  f.send(721,{price:150});
  const results=f.of('Result').filter(v=>v.id===d.id);
  assert.equal(results.length,1);
  const r=results[0];
  assert.equal(r.exit,base+720);assert.equal(r.price,105);assert.equal(r.verdict,'win');
  const money=x=>Math.round(x*100)/100;
  const debit=money(e.price*975+money(1.18*(20+e.price*975*.0003563)+e.price*975*.00003));
  const paid=money(1.18*(20+105*975*.0003563)+105*975*.0015);
  assert.equal(e.debit,debit);assert.equal(r.fee,paid);
  assert.equal(r.net,money(105*975-paid-debit));
  assert.equal(r.returnPct,100*r.net/debit);
  assert.equal(x.counts.matched,1);assert.equal(x.counts.wins,1);
  console.log(rr,JSON.stringify({breach:d.breach,signal:d.signal,control:d.control,qty:e.qty,debit,net:r.net,exit:r.exit}));
}
for(const [why,opts] of [
  ['avwap',{confirmed:false}],['avwap',{alter(s,d,r){r.rows[0].setup.follow=false;}}],
  ['avwap',{alter(s,d,r){r.rows[0].setup.state='early';}}],['avwap',{alter(s,d,r){r.quoteId=22;}}],
  ['basketChanged',{missing:true}],['basketChanged',{alter(s){s.eq[3].sym='NEW';}}],
  ['basketChanged',{alter(s){s.eq[3].wn=2;}}],['basketChanged',{alter(s){s.eq[3].age_s=5.01;}}],
  ['breadth',{support:8}],['spot',{extra:{spot_range:{age:7}}}],
  ['atmQuote',{extra:{spot:25025.01}}],['pairPriority',{extra:{pos_pending:{}}}],
  ['pairPriority',{extra:{conductor:{policy:'pair',owner:'edge'}}}],
  ['opposing',{offset:15}],['sequence',{sequenceBreak:true}],
  ['futuresPause',{extra:{fut_age:5}}],['hours',{extra:{voice:{buys_until:'10:05'}}}]
]){
  const f=warm('CE',350);
  const {x}=recover(f,opts,350);
  assert.equal(x.counts.signals,0,why);
  assert.ok(x.refused[why],JSON.stringify({why,x}));
}
{
  const f=warm('CE',350);
  f.send(350,{offset:-15,support:9});
  const {x}=f.send(351,{offset:-5,support:10});
  assert.equal(x.refused.improvement,1);
}
{
  const f=warm('PE',350,false);
  const {x}=recover(f,{},350);
  const a=f.of('Signal')[0];assert.equal(a.control,null);
  assert.equal(x.trial,false);assert.match(x.status,/Calibration/);
  f.send(352,{extra:{pos:{rr:'PE'}}});
  assert.equal(f.of('Result').find(v=>v.id===a.id).verdict,'unfilled');
  assert.ok(f.rows.every(v=>v.trial===false));
}
{
  const f=warm('CE',350);
  recover(f,{},350);
  f.through(352,356,()=>({qty:65}));
  assert.equal(f.of('Result').find(v=>v.id===f.of('Signal')[0].id).verdict,'unfilled');
  f.send(357);
  assert.equal(f.of('Fill').some(v=>v.id===f.of('Signal')[0].id),false);
  // Repeated break at the same low, inside the minute.
  const {x}=recover(f,{},358);
  assert.equal(x.refused.duplicate,1);
}
for(const type of ['lost','changed','expired','interrupted','closed']){
  const f=warm('CE',350);
  recover(f,{},350);
  const id=f.of('Signal')[0].id;
  f.through(352,412);
  if(type==='changed')f.send(413,{alter(s){s.heroes[0].id=9;}});
  if(type==='expired')f.through(413,415,()=>({qty:65}));
  if(type==='interrupted')f.send(413,{sequenceBreak:true});
  if(type==='closed')f.send(413,{terminal:true});
  if(type==='lost')f.send(413,{price:95,extra:{pos:{rr:'CE'}}});
  const r=f.of('Result').filter(x=>x.id===id);
  assert.equal(r.length,1,type);
  assert.equal(r[0].verdict,type==='lost'?'loss':'unknown',type);
  if(type==='lost')assert.ok(r[0].overlap&&r[0].net<0);
}
{
  const f=warm('CE',350);
  recover(f,{},350);
  const id=f.of('Signal')[0].id;
  f.send(352);
  f.send(353,{alter(s){s.heroes[0].id=9;}});
  f.through(354,415);
  assert.deepEqual(f.of('Result').filter(v=>v.id===id).map(v=>v.verdict),['unknown']);
}
{
  // Blind assignment. Change every control from a loss to a gain or an
  // unfilled order. The first recovery must still take the same control.
  const assigned=[];
  for(const kind of ['negative','positive','unfilled']){
    const f=warm('CE',655,true,i=>kind==='unfilled'&&i%60>=2&&i%60<=6?{qty:65}:
      kind==='positive'&&i%60===3?{price:105}:{});
    recover(f);
    const d=f.of('Signal')[0],c=f.of('Result').find(v=>v.id===d.control);
    assert.equal(c.verdict,kind==='negative'?'loss':kind==='positive'?'win':'unfilled');
    assigned.push(d.control);
    f.through(657,734);
    // Five-minute low includes the previous breach. A new break must
    // clear that lower mark. Never spend the same control a second time.
    f.send(735,{offset:-20});
    f.send(736,{offset:-10,support:10});
    const next=f.of('Signal')[1];
    assert.ok(next&&next.control&&next.control!==d.control);
  }
  assert.equal(new Set(assigned).size,1);
}
{
  const f=warm('CE',655,true,()=>({spread:.80}));
  recover(f);
  assert.equal(f.of('Signal')[0].control,null,'no replacement with a wider spread');
}
{
  // One minute's level remains frozen while a setup straddles a boundary.
  const f=warm('PE',357);
  f.send(357,{offset:-15});
  f.through(358,362,()=>({offset:-11}));
  f.send(363,{offset:-5,support:10});
  assert.equal(f.of('Signal')[0].level,25010);
}
for(const wait of [30,31]){
  const f=warm('PE',371);
  f.send(371,{offset:-15});
  f.through(372,370+wait,()=>({offset:-12}));
  f.send(371+wait,{offset:-5,support:10});
  assert.equal(f.of('Signal').length,wait===30?1:0,'30-second limit');
}
{
  // Continuous publication, but only six fresh FUT prints each minute.
  // Invalid prices must never enter the extrema, or erase the real bars.
  const f=warm('CE',350,true,i=>i%10===1?{}:{offset:-500,extra:{fut_age:8}});
  recover(f,{},350);
  const a=f.of('Signal')[0];
  assert.ok(a);assert.equal(a.level,24990);
  assert.deepEqual(a.minutes.map(m=>m.n),[6,6,6,6,6]);
  a.minutes.forEach((m,i)=>{
    assert.equal(m.start,base+i*60);assert.equal(m.lo,24990);assert.equal(m.hi,25010);
    assert.ok(m.first>=m.start&&m.last<m.start+60);
  });
}
for(const rr of ['CE','PE'])for(const kind of ['quiet','timeout','staleReceipt','priority','regression','badClock','gap']){
  const f=warm(rr,350);
  f.send(350,{offset:-15});
  const held=i=>({fut_trade_age_s:i-349.9,fut_trade_stamp_s:base+349.9});
  f.through(351,352,i=>({offset:-15,extra:held(i)}));
  const end=kind==='timeout'?380:379;
  f.through(353,end,i=>{
    const extra=held(i);
    if(i===354){
      if(kind==='staleReceipt')extra.fut_age=6;
      if(kind==='priority')extra.pos_pending={};
      if(kind==='regression'){extra.fut_trade_stamp_s--;extra.fut_trade_age_s++;}
      if(kind==='badClock')extra.fut_trade_age_s++;
    }
    return {offset:-5,support:10,extra,sequenceBreak:kind==='gap'&&i===354};
  });
  assert.equal(f.of('Signal').length,0,'stale pulses cannot prove recovery');
  f.send(end+1,{offset:-5,support:10});
  assert.equal(f.of('Signal').length,kind==='quiet'?1:0,rr+' '+kind);
  if(kind==='quiet'){
    assert.equal(f.of('Signal')[0].breach,base+350);
    assert.equal(f.of('Signal')[0].signal,base+380);
  }
}
for(const kind of ['emptyMinute','gap','blackout','stream','missingStart']){
  const f=setup();
  f.through(kind==='missingStart'?30:0,60);
  if(kind!=='gap')f.through(61,120,i=>kind==='emptyMinute'?{extra:{fut_age:7}}:
    kind==='blackout'?{extra:{blackout:{on:true,gaps_today:0}}}:
    kind==='stream'?{sequenceBreak:i===102}:{});
  f.through(121,349);
  recover(f,{},350);
  assert.equal(f.of('Signal').length,0,kind);
}
for(const kind of ['badClock','missingSample','guard','duplicateStamp','delayed']){
  const f=warm('CE',350);
  f.send(350,{offset:-15});
  const extra=kind==='guard'?{blackout:{on:true,gaps_today:1}}:
    kind==='delayed'?{fut_trade_stamp_s:base+349,fut_trade_age_s:2}:
    kind==='duplicateStamp'?{fut_trade_stamp_s:base+349.9,fut_trade_age_s:1.1}:
    {fut_trade_age_s:9};
  if(kind!=='missingSample')f.send(351,{offset:-5,support:10,extra});
  if(kind!=='duplicateStamp')f.send(kind==='missingSample'?356:352,{offset:-5,support:10});
  assert.equal(f.of('Signal').length,0,kind);
}
for(const good of [false,true]){
  // Same count of nine supportive stocks out of 14. The one large
  // constituent swings the test. Unchanged components retain their weight.
  const alter=s=>{s.eq[good?0:13].wn=5;s.eq[11].ltp=100;};
  const f=warm('CE',350,true,()=>({alter}));
  f.send(350,{offset:-15,support:6,alter});
  f.send(351,{offset:-5,support:9,alter});
  assert.equal(f.of('Signal').length,+good);
  if(good)assert.equal(f.of('Signal')[0].supportNow,100*13/18);
}
{
  // No clean first-minute window from a partial observation.
  const f=setup();f.through(1,339);
  recover(f,{},340);
  assert.equal(f.of('Signal').length,0);
}
{
  // Priority while awaiting an offer and exactly at the expiry of an ask.
  const f=warm('CE',350);
  recover(f,{},350);
  f.through(352,355,()=>({qty:65}));
  f.send(356,{extra:{conductor:{policy:'pair',owner:'spot_orb45'}}});
  const r=f.of('Result').find(x=>x.id===f.of('Signal')[0].id);
  assert.equal(r.verdict,'unfilled');assert.equal(r.why,'pairPriority');
}
// 2 Jan audit, finding 2: the market's own close at 15:30 is not broken evidence.
for(const [name,first,breaks] of [
  ['closed only',null,[]],
  ['closing auction',{extra:{phase:'CAS-ENTRY'}},[]],
  ['cash closed',{extra:{phase:'POST'}},[]],
  ['auction with a lost publication',{sequenceBreak:true,extra:{phase:'CAS-ENTRY'}},['noData']],
  ['auction after a pause',{at:360,extra:{phase:'CAS-ENTRY'}},['noData']],
  ['auction on a dead feed',{extra:{phase:'CAS-ENTRY',feed:'STALE'}},['noData']],
  ['feed lost in trading hours',{extra:{feed:'STALE'}},['noData']],
]){
  const f=warm('CE',350);
  recover(f,{},350);                                   // one signal and its controls are still open
  assert.equal(f.of('Signal').length,1,name);
  const at=first?.at??352;
  if(first)f.send(at,first);
  if(first)f.send(at+1,{extra:{phase:'CAS-MATCH'}});
  const {x}=f.send(at+2,{terminal:true,extra:{phase:'CLOSED',feed:'DONE'}});
  assert.deepEqual(f.of('Break').map(r=>r.why),breaks,name);
  assert.equal(x.waiting,0,name);
  assert.ok(x.ended,name);
  const s=f.of('Signal')[0];
  assert.equal(f.of('Result').find(r=>r.id===s.id).verdict,'unknown',name);   // never given a price it did not have
}
// A filled signal whose outcome is not yet due still gets a final unknown
// disposition. No later gap or receipt may make that observation a winner.
{
  const f=warm('CE',350);
  recover(f,{},350);
  const {id}=f.of('Signal')[0];
  assert.ok(f.send(352,{}).x.waiting>0);
  assert.ok(f.of('Fill').some(r=>r.id===id));
  const closing=f.send(353,{extra:{phase:'CAS-ENTRY'}});
  assert.equal(closing.auction,true);
  assert.equal(closing.x.waiting,0);
  f.send(419,{price:150,sequenceBreak:true,extra:{phase:'CAS-MATCH'}});
  const outcomes=f.of('Result').filter(r=>r.id===id);
  assert.equal(outcomes.length,1);
  assert.equal(outcomes[0].verdict,'unknown');
  assert.equal(outcomes[0].net,null);
  assert.equal(outcomes[0].returnPct,null);
}
console.log('PASS strict AVWAP, weighted basket, both recoveries, matching, all-in fees, first prices, invalidations, calibration');
