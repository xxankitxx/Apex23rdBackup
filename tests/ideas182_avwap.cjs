'use strict';
// Idea 1 · AVWAP confirmations (docs 179 section 7, 181 section 7).
// Constructed publications only. No feed, timer, stored market sample or engine.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-levels.js'),'utf8'))(w);
const day='2026-12-22',expiry='2026-12-29',start=100000;
const CALLS=['25000|CE','24950|CE','24900|CE','25050|CE'],PUTS=['25000|PE','25050|PE','25100|PE','24950|PE'];
const keys=[...CALLS,...PUTS];
const state=(over={})=>({now:day+' 10:13:05',feed:'LIVE',mode:'live',published_s:start,reconnects:1,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1,...over});
const sig=(high=103,low=97)=>[
  {kind:'high',t:'09:25',known:'09:28',line:high,src:'exchange',rank:6.2,prominence:3.1,reach:44,broke:true},
  {kind:'low',t:'09:40',known:'09:43',line:low,src:'sampled',rank:4.5,prominence:2.2,reach:20,broke:false}];
// docs 183 C-04 / docs 184. The base packet is now CHART-CONFIRMED: the selling side's 09:45-10:00 chart
// candle is wholly under its line and closed before the buying side's 10:05-10:10 chart candle bounced;
// the 10:10-10:11 minute followed through. rolling183() is the audit's 10:13 example: the same pattern on
// rolling minutes only (under from 09:52, bounce 10:07-10:12), which must NOT confirm.
const bounce=()=>({t:'10:10',ref:'prior',follow:true,held:true,grid:true});
const c5=()=>({t:'10:10',ref:'prior',follow:true,held:true,looks:300,one:60});
function rolling183(buy='CE',p=packet(buy)){
  for(const k of keys){
    const up=k.endsWith(buy);
    p.anchors.swings.days[k].stages=up?{at:'10:13',span:58,run:0,chart:false,c5:false,
        bounce:{t:'10:12',ref:'prior',follow:true,held:true,grid:false}}:
      {at:'10:13',span:58,run:21,chart:false,since:'09:52',bounce:false,c5:false};
  }
  return p;
}
// buy = the side that bounced, sell = the side wholly under its previous-session line.
function packet(buy='CE',over={}){
  const t=start,marks={FUT:[buy==='CE'?25015:24985,t]},options={},rows={},days={};
  for(const k of keys){
    const up=k.endsWith(buy);
    marks[k]=[up?105:95,t];
    options[k]=up?[101,100,99]:[99,100,101];
    rows[k]={minutes:45,pivots:[{kind:'high',t:'10:05',known:'10:08',line:104,rank:3}]};
    days[k]={bars:58,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:sig(),sig_at:'10:13',
      stages:up?{at:'10:13',span:58,run:0,chart:false,bounce:bounce(),c5:c5()}:
        {at:'10:13',span:58,run:28,chart:true,since:'09:45',bounce:false,c15:[['10:00',900,60]],c5:false}};
  }
  const future=buy==='CE'?{today:25010,previous:25000,second:24980,expiry,
      pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990,rank:7.5}],
      earlier:[{kind:'high',day:'2026-12-21',start:'11:05',line:25005,rank:9.1,method:'1m HLC3'}]}:
    {today:24990,previous:25000,second:25020,expiry,
      pivots:[{kind:'high',start:'09:46',known:'09:49',line:25010,rank:7.5}],
      earlier:[{kind:'low',day:'2026-12-21',start:'11:05',line:24995,rank:9.1,method:'1m HLC3'}]};
  return {day,made:t,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',
    made:t,marks,options,swings:{through:'10:13',rows,days},future,...over}};
}
const read=(p,side='CE',s=state(),aux={})=>{w.niftyBreadth=[p];return w.ApexLevels(s,side,aux).anchor;};
const near=(a,b,eps=1e-9)=>assert.ok(Math.abs(a-b)<eps,a+' differs from '+b);
const row=(r,name,table=0)=>r.facts.tables[table].rows.find(x=>x[0]===name);
const flag=(r,name)=>row(r,name)[11];
const badges=r=>r.facts.badges.map(b=>b.text).join(' | ');
let passed=0,failed=0;
function check(name,fn){
  w.ApexLevels.reset();w.niftyBreadth=[];
  try{fn();passed++;console.log('ok',name);}
  catch(e){failed++;console.error('FAIL',name,'·',e.message);}
}

check('call setup on chart candles · 15m closed before the 5m chart bounce, then the next 1m',()=>{
  const r=read(packet());
  near(r.value,100);near(r.quality,1);
  assert.equal(r.confirmation,1);assert.equal(r.pending,false);
  assert.match(r.reason,/^Chart confirmed · 25000 PE 15m chart candle to 10:00 wholly under its previous-session line, then 25000 CE bounced in the 5m chart candle to 10:10 off yesterday’s line and the 1m candle to 10:11 held and closed higher\. Sampled once a second, not exchange OHLC · looks 15m 900\/900, 5m 300\/300, 1m 60\/60\./);
  assert.equal(r.breakdown.pairs.every(p=>p.sequence===1),true);
  assert.equal(r.facts.record.rule,'chart+rolling21');
  assert.equal(r.facts.record.sel_run,28);assert.equal(r.facts.record.sel_need,23);
  assert.deepEqual([r.facts.record.sel_15,r.facts.record.sel_5,r.facts.record.sel_1,r.facts.record.sel_chart],[1,1,1,1]);
  assert.deepEqual([r.facts.record.sel_state,r.facts.record.chart_confirmed,r.facts.record.rolling_seen],['chart',1,1]);
  assert.equal(r.facts.record.sel_candles,'15m 09:45–10:00 · 5m 10:05–10:10 · 1m 10:10–10:11');
  assert.equal(r.facts.record.sel_looks,'15m 900/900 · 5m 300/300 · 1m 60/60');
  assert.equal(r.facts.record.sel_ref,'chart prior 100.00 @10:10 · roll prior 100.00 @10:10');
  assert.equal(r.facts.record.sel_wait,null);
  assert.match(badges(r),/Chart confirmed · 15m to 10:00, 5m to 10:10, 1m to 10:11/);
  assert.match(badges(r),/Sampled 1\/s, not exchange OHLC · 15m 900\/900 · 5m 300\/300 · 1m 60\/60/);
  assert.doesNotMatch(badges(r),/Early indication/);
});

check('docs 183 C-04 · the 10:13 rolling example is an early indication and the chart setup is waiting',()=>{
  // Was (docs 182): value 100, quality 1, confirmation 1, pending false with chart=false.
  const r=read(rolling183());
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[null,null,null,null]);
  // No pair point and no covered pair budget: 8 option points + 3 futures points of 15.
  near(r.quality,11/15);near(r.breakdown.covered,11);near(r.facts.record.net,11);
  assert.match(r.reason,/^Early indication \(rolling\) · the chart setup is waiting · chart candle closes 10:15\. 25000 PE has been under its previous-session line for 21 completed minutes in a row and 25000 CE bounced over the 5 minutes to 10:12.*That is not the chart confirmation: no 25000 PE 15m chart candle has closed wholly under the line inside this run\. No point is counted\./);
  assert.match(badges(r),/Early indication · chart candle closes 10:15/);
  assert.doesNotMatch(badges(r),/Chart confirmed/);
  assert.deepEqual([r.facts.record.sel_state,r.facts.record.chart_confirmed,r.facts.record.rolling_seen],['early',0,1]);
  assert.equal(r.facts.record.sel_wait,'chart candle closes 10:15');
  assert.equal(r.facts.record.sel_seq,null);assert.equal(r.facts.record.pairs_tested,0);assert.equal(r.facts.record.setups,0);
  assert.deepEqual([r.facts.record.sel_run,r.facts.record.sel_need,r.facts.record.sel_15,r.facts.record.sel_5,r.facts.record.sel_1],[21,21,1,1,1]);
  assert.equal(r.facts.record.sel_ref,'roll prior 100.00 @10:12');assert.equal(r.facts.record.sel_candles,null);
  assert.deepEqual(r.facts.tables[1].rows[0],['ATM 25000/25000','Early indication (rolling)','closes 10:15','✗','–',
    '21m under (needs 21) · 5m to 10:12 off yesterday’s line · 1m ✓',null,'waiting · chart candle closes 10:15']);
  assert.equal(row(r,'25000 CE')[11],'early indication only');assert.match(row(r,'25000 CE')[10],/^early · /);
});

check('put mirrors the call exactly and the mirror is labelled a design choice',()=>{
  const call=read(packet('CE'),'CE'),put=read(packet('PE'),'PE');
  near(call.value,put.value);near(call.quality,put.quality);
  assert.equal(put.confirmation,1);assert.equal(put.pending,false);
  assert.deepEqual(call.breakdown.pairs.map(p=>p.sequence),put.breakdown.pairs.map(p=>p.sequence));
  // The same market read from the other side is the exact negative.
  const against=read(packet('CE'),'PE');
  near(against.value,-call.value);assert.equal(against.confirmation,-1);
  assert.match(badges(against),/Opposite chart setup confirmed/);
  for(const r of [call,put,against]){
    assert.match(badges(r),/mirrors the call rule · design choice/);
    assert.match(r.facts.tables[1].note,/Put mirrors call \(design choice\)/);
  }
  assert.match(call.items.join('|'),/put setup mirrors the call setup; that mirror is a design choice/);
});

check('matrix · futures and eight contracts with source, expiry, time, importance, progress and flag',()=>{
  const r=read(packet()),t=r.facts.tables[0];
  assert.equal(t.rows.length,9);assert.equal(t.head.length,12);
  assert.match(t.title,/options 2026-12-29 · through 10:13/);
  assert.match(t.note,/2026-12-21 and 2026-12-18/);
  assert.match(t.note,/One look per second.*other wicks cannot be seen/);
  assert.ok(r.facts.tables.every(x=>x.title.length<=160 && (x.note||'').length<=320 && x.head.length<=12 && x.rows.length<=60));
  // Earlier-session premium swings: absent is said, present is shown and never scored.
  assert.equal(r.facts.tables.length,2);assert.equal(r.facts.record.earlier,0);
  assert.match(r.items.join('|'),/Earlier-session premium swings · none saved/);
  const e=packet();
  e.anchors.earlier={'25000|CE':[{kind:'high',day:'2026-12-21',t:'13:05',line:120,rank:8.4},
    {kind:'low',day:'2026-12-18',t:'10:40',line:88,rank:5},{kind:'low',day:'2026-12-22',t:'09:20',line:1,rank:99}]};
  const shown=read(e);
  assert.deepEqual(shown.facts.tables[2].rows,[['25000 CE','12-21','high @13:05',120,105,-15,8.4],['25000 CE','12-18','low @10:40',88,105,17,5]]);
  assert.match(shown.facts.tables[2].title,/context only, no points/);
  near(shown.value,r.value);near(shown.quality,r.quality);
  assert.doesNotMatch(shown.items.join('|'),/none saved/);
  const fut=row(r,'Nifty fut');
  assert.equal(fut[1],'Fut 12-29');assert.equal(fut[2],25015);assert.equal(fut[6],'25005.00 @11:05 12-21');
  assert.equal(fut[7],'24990.00 @09:46');assert.equal(fut[8],'H 9.1 · L 7.5');assert.equal(fut[11],'with this side');
  const atm=row(r,'25000 CE');
  assert.deepEqual(atm.slice(1,10),['ATM',105,101,100,99,'103.00 @09:25','97.00 @09:40','H 6.2 · L 4.5','exch turnover · 1s px×vol']);
  assert.equal(atm[10],'chart ✓ 10:11');assert.equal(atm[11],'chart setup ✓');
  assert.equal(t.head[10],'Setup');
  assert.equal(row(r,'24900 CE')[1],'2 ITM · 100-pt ITM');
  assert.equal(row(r,'25000 PE')[10],'under 28m · chart candle');
  assert.equal(r.facts.tables[1].rows.length,4);
  assert.deepEqual(r.facts.tables[1].head,['Pair','State','15m chart candle','5m chart bounce','1m follow','Rolling run','Looks','Result or waiting for']);
  assert.deepEqual(r.facts.tables[1].rows[0],['ATM 25000/25000','Chart confirmed','09:45–10:00 ✓','10:05–10:10 ✓ off yesterday’s line','✓ 10:11',
    '28m under (needs 23) · 5m to 10:10 off yesterday’s line · 1m ✓','15m 900/900 · 5m 300/300 · 1m 60/60','chart confirmed']);
  assert.match(r.facts.tables[1].note,/Only that earns the pair’s points\. A rolling 21-minute run is an early indication: no point\. One look a second, not exchange OHLC/);
  // Bounded and serialisable, as the shared slot requires.
  assert.ok(r.facts.badges.length<=10 && r.facts.badges.every(b=>b.text.length<=72));
  assert.ok(Object.keys(r.facts.record).length<=40);
  assert.ok(JSON.stringify(r.facts).length<6000);
  assert.deepEqual(JSON.parse(JSON.stringify(r.facts)),r.facts);
  assert.ok(Object.values(r.facts.record).every(v=>v===null||['number','string'].includes(typeof v)));
});

check('every missing strike carries its own reason and earns nothing',()=>{
  const p=packet(),a=p.anchors;
  delete a.marks['24950|CE'];
  a.marks['24900|CE'][1]=start-6;
  delete a.options['25050|CE'];
  a.options['25100|PE']=[99,null,null];
  delete a.swings.days['24950|PE'];
  const r=read(p);
  assert.equal(r.scope,'5/8 · Fut');
  assert.equal(flag(r,'24950 CE'),'no trade print for this strike in the packet');
  assert.equal(flag(r,'24900 CE'),'last trade print 6.0 s old (limit 5 s)');
  assert.equal(flag(r,'25050 CE'),'no exchange average and volume, so no AVWAP line');
  assert.match(flag(r,'25100 PE'),/no previous-session line/);
  assert.match(flag(r,'24950 PE'),/candles · no completed minute yet/);
  assert.match(badges(r),/3 of 8 contracts missing · reasons in the table/);
  // Missing legs leave their budget unused: nothing is carried or assumed.
  // 24950 PE has no candle record, so its swing half-point is uncovered too.
  near(r.quality,(4.5+1+3)/15);
  assert.deepEqual(r.breakdown.pairs.map(q=>q.sequence),[1,null,null,null]);
  assert.match(r.forStrike(24950,false).reason,/1 ITM pair needs fresh prices.*24950 CE · no trade print/);
  assert.match(r.forStrike(25050,false).reason,/Previous-session 09:15 data missing|needs fresh prices/);
  // No futures print: the futures row says why and its three points stay uncovered.
  delete a.marks.FUT;
  const none=read(p);
  assert.match(none.scope,/No fut/);assert.equal(flag(none,'Nifty fut'),'no fresh futures print in the packet');
  near(none.quality,5.5/15);assert.equal(none.pending,true);
  assert.match(none.reason,/Futures confirmation is unavailable/);
});

check('reconnect, sampling gap and a late minute summary withhold the sequence',()=>{
  // Another connection's packet is never read.
  const old=read(packet(),'CE',state({reconnects:2}));
  assert.equal(old.value,null);assert.equal(old.facts.record.available,0);
  assert.match(old.facts.badges[0].text,/Waiting for a fresh AVWAP price snapshot/);
  // After a reconnect the producer restarts continuity: completed minutes stay, the run does not.
  const p=packet();
  for(const k of keys){
    const d=p.anchors.swings.days[k];
    d.why='feed reconnected';d.breaks=1;d.holes=1;
    d.stages={at:'10:13',span:4,run:k.endsWith('PE')?4:0,chart:false,bounce:null};
  }
  const r=read(p);
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.deepEqual(r.breakdown.pairs.map(q=>q.sequence),[null,null,null,null]);
  near(r.quality,11/15);
  assert.match(r.reason,/25000 PE has 4 of 15 completed minutes wholly under its previous-session line \(its record is 4m long\)/);
  assert.equal(r.facts.record.min_span,4);assert.equal(r.facts.record.holes,8);
  // A contract with no stage at all names the producer's own reason.
  for(const k of keys)delete p.anchors.swings.days[k].stages;
  assert.match(read(p).reason,/interrupted · feed reconnected/);
  assert.match(flag(read(p),'25000 CE'),/candles · feed reconnected/);
  // Stages stamped for an earlier minute are not the current completed minute.
  const late=packet();
  for(const k of keys)late.anchors.swings.days[k].stages.at='10:12';
  assert.equal(read(late).confirmation,null);
  // The whole summary one minute behind the clock: no sequence either way.
  const behind=read(packet(),'CE',state({now:day+' 10:14:05'}));
  assert.equal(behind.confirmation,null);assert.equal(behind.pending,true);
});

check('held strike outside the eight gets its own pair, an explicit reason and no points',()=>{
  const pos={strike:25300,rr:'CE',expiry,key:'NIFTY|OPT|'+expiry+'|25300|CE'};
  const base=read(packet());
  const bare=read(packet(),'CE',state({pos}));
  near(bare.value,base.value);near(bare.quality,base.quality);
  assert.equal(bare.confirmation,null);
  assert.match(bare.reason,/25300 CE is outside the eight scored contracts, so it adds no points.*25300 CE · no trade print for this strike in the packet/);
  assert.equal(bare.facts.tables[0].rows.length,11);
  assert.equal(flag(bare,'25300 CE'),'no trade print for this strike in the packet');
  assert.equal(row(bare,'25300 CE')[1],'Held · no points');assert.equal(row(bare,'24700 PE')[1],'Mirror · no points');
  assert.match(badges(bare),/25300 CE is outside the eight · no points/);
  assert.equal(bare.facts.record.sel_outside,1);
  // With data for both legs it is confirmed from its own candles.
  const p=packet(),a=p.anchors;
  a.marks['25300|CE']=[12,start];a.options['25300|CE']=[11,10,9];
  a.marks['24700|PE']=[3,start];a.options['24700|PE']=[4,5,6];
  a.swings.days['25300|CE']={...a.swings.days['25000|CE'],sig:sig(11.5,9.5)};
  a.swings.days['24700|PE']={...a.swings.days['25000|PE'],sig:sig(5.5,3.5)};
  const held=read(p,'CE',state({pos}));
  near(held.value,base.value);near(held.quality,base.quality);
  assert.equal(held.confirmation,1);assert.equal(held.pending,false);
  assert.match(held.reason,/outside the eight.*Chart confirmed · 24700 PE 15m chart candle to 10:00/);
  assert.equal(row(held,'25300 CE')[11],'chart setup ✓');
  assert.deepEqual(held.facts.tables[1].rows[4].slice(0,2),['Held 25300/24700','Chart confirmed']);
  // The same for a held put.
  const q=packet('PE'),b=q.anchors,putPos={strike:24700,rr:'PE',expiry,key:'NIFTY|OPT|'+expiry+'|24700|PE'};
  b.marks['24700|PE']=[12,start];b.options['24700|PE']=[11,10,9];
  b.marks['25300|CE']=[3,start];b.options['25300|CE']=[4,5,6];
  b.swings.days['24700|PE']={...b.swings.days['25000|PE']};
  b.swings.days['25300|CE']={...b.swings.days['25000|CE']};
  const heldPut=read(q,'PE',state({pos:putPos}));
  assert.equal(heldPut.confirmation,1);near(heldPut.value,base.value);
  // A selected strike inside the eight is never treated as outside.
  assert.equal(base.forStrike(24950,false).facts.record.sel_outside,0);
});

check('no future pivot, summary or packet is ever read',()=>{
  const p=packet(),d=p.anchors.swings.days['25000|CE'];
  d.sig=[{kind:'high',t:'10:12',known:'10:15',line:120,src:'exchange',rank:99},...sig()];
  let r=read(p);
  assert.equal(row(r,'25000 CE')[6],'103.00 @09:25');
  // A pivot must be exactly three minutes old when confirmed.
  d.sig=[{kind:'high',t:'10:00',known:'10:01',line:120,src:'exchange',rank:99},...sig()];
  assert.equal(row(read(p),'25000 CE')[6],'103.00 @09:25');
  // A ranking stamped after the current summary is ignored: the swing columns stay empty.
  d.sig=sig();d.sig_at='10:14';
  r=read(p);
  assert.equal(row(r,'25000 CE')[6],null);
  assert.equal(r.matrix.swings.rows['25000|CE'].high,undefined);
  // Future futures pivots and earlier-session lines dated today or later are not anchors.
  const f=packet();
  f.anchors.future.pivots=[{kind:'low',start:'10:12',known:'10:15',line:24000,rank:50}];
  f.anchors.future.earlier=[{kind:'high',day,start:'11:05',line:26000,rank:50},{kind:'high',day:'2026-12-23',start:'09:20',line:26000,rank:50}];
  r=read(f);
  assert.equal(row(r,'Nifty fut')[6],null);assert.equal(row(r,'Nifty fut')[7],null);
  // A packet made after the publication, or a mark stamped after its packet, is refused.
  const ahead=packet();ahead.made=ahead.anchors.made=start+1;
  assert.equal(read(ahead).value,null);
  const mark=packet();mark.anchors.marks['25000|CE'][1]=start+.5;
  assert.equal(flag(read(mark),'25000 CE'),'trade print fails the time check');
  // A bounce cannot be confirmed by a minute that has not closed.
  const pend=packet();
  for(const k of CALLS)Object.assign(pend.anchors.swings.days[k].stages,{bounce:{t:'10:10',ref:'prior',follow:null,held:true,grid:true},
    c5:{t:'10:10',ref:'prior',follow:null,held:true,looks:300,one:null}});
  r=read(pend);
  assert.equal(r.confirmation,null);assert.equal(r.facts.record.sel_1,null);
  assert.match(r.reason,/Waiting for the next completed minute/);
  assert.equal(r.facts.tables[1].rows[0][4],'pending');
  assert.equal(r.facts.record.sel_wait,'the 1m candle to 10:11');assert.equal(r.facts.record.sel_state,'wait');
});

check('invalidated and failed setups are shown, never counted as consent',()=>{
  // The put came back to its line after its fifteen minutes.
  const p=packet();
  for(const k of PUTS)p.anchors.swings.days[k].stages={at:'10:13',span:58,run:0,chart:false,bounce:false,
    prev:{len:19,to:'10:10',why:'reclaimed'}};
  let r=read(p);
  assert.equal(r.confirmation,0);assert.equal(r.pending,true);
  assert.match(r.reason,/Setup invalidated · the opposing premium came back to its line at 10:10 after 19 minutes/);
  assert.match(badges(r),/Invalidated · the opposing premium came back to its line at 10:10/);
  assert.match(flag(r,'25000 CE'),/invalidated/);
  assert.match(r.facts.tables[1].rows[0][7],/^invalidated · /);assert.equal(r.facts.tables[1].rows[0][1],'Invalidated');
  assert.equal(r.facts.record.sel_state,'invalid');
  near(r.quality,1);near(r.value,100*11/15);
  // A sampling gap is not an invalidation: the test simply cannot be made.
  for(const k of PUTS)p.anchors.swings.days[k].stages={at:'10:13',span:2,run:2,chart:false,bounce:null,
    prev:{len:19,to:'10:10',why:'gap'}};
  r=read(p);
  assert.equal(r.confirmation,null);assert.equal(r.facts.record.sel_invalid,null);
  assert.match(r.reason,/A sampling gap at 10:10 ended an earlier run/);
  // No 1m follow-through, and a bounce that lost its line.
  const q=packet();
  for(const k of CALLS)Object.assign(q.anchors.swings.days[k].stages,{bounce:{...bounce(),follow:false},c5:{...c5(),follow:false}});
  r=read(q);
  assert.equal(r.confirmation,0);assert.match(r.reason,/no 1m follow-through after the 10:10 bounce/);
  for(const k of CALLS)Object.assign(q.anchors.swings.days[k].stages,{bounce:{...bounce(),held:false},c5:{...c5(),held:false}});
  assert.match(read(q).reason,/the bounce lost its line after 10:10/);
  // The bounce came before the opposing fifteen minutes were complete.
  const early=packet();
  // The 09:45-10:00 candle left in the packet is outside the present run and is ignored.
  for(const k of PUTS)Object.assign(early.anchors.swings.days[k].stages,{run:17,since:'09:56'});
  r=read(early);
  assert.equal(r.confirmation,0);assert.equal(r.facts.record.sel_15,0);assert.equal(r.facts.record.chart_confirmed,0);
  assert.match(r.reason,/17 of 23 completed minutes.*bounce to 10:10 came before the 15m test was complete/);
  // Live prices that have left the setup since the bounce.
  const gone=packet();
  for(const k of CALLS)gone.anchors.marks[k][0]=99.5;
  r=read(gone);
  assert.equal(r.breakdown.pairs[0].sequence,0);
  assert.match(r.reason,/prices have left the setup since the 10:10 bounce/);
  assert.equal(r.facts.record.chart_confirmed,0);assert.equal(r.facts.record.sel_state,'invalid');
});

check('futures conflict keeps a seen sequence pending',()=>{
  const p=packet();
  p.anchors.marks.FUT=[24950,start];
  const r=read(p);
  assert.equal(r.confirmation,1);assert.equal(r.pending,true);
  assert.match(r.reason,/options and futures point in opposite directions/);
  assert.match(badges(r),/Conflict · futures against the options/);
  assert.equal(flag(r,'Nifty fut'),'conflict');assert.equal(r.facts.record.conflict,1);
  near(r.facts.record.fut_pts,-3);near(r.value,100*9/15);
  // One opposing contract is flagged on its own row.
  const one=packet();
  one.anchors.marks['24950|CE']=[90,start];
  assert.match(flag(read(one),'24950 CE'),/conflict/);
});

check('decay · lines both mirrored premiums sit under are left out on any day',()=>{
  const p=packet(),a=p.anchors;
  // Both legs under yesterday's and the day-before lines, both above today's.
  for(const k of keys){a.marks[k]=[95,start];a.options[k]=[94,100,101];
    a.swings.days[k].sig=[];a.swings.days[k].stages={at:'10:13',span:58,run:30,chart:true,since:'09:43',bounce:false};}
  const r=read(p);
  assert.equal(r.facts.record.shared,16);
  assert.match(badges(r),/16 earlier-session lines left out · decay or IV/);
  assert.match(flag(r,'25000 CE'),/decay, not direction.*2 earlier lines left out/);
  // Today's own lines still count: calls +0.5 each, puts -0.5 each, so the options net nothing.
  near(r.facts.record.opt_pts,0);
  assert.deepEqual(r.breakdown.pairs.map(q=>q.sequence),[0,0,0,0]);
  assert.equal(r.facts.record.sel_tilt,1);
  assert.match(r.reason,/both been under their previous-session lines for 15 minutes or more.*decay or falling volatility, not direction/);
  // The same suppression when both sit above an earlier line (a volatility rise).
  for(const k of keys){a.marks[k]=[105,start];a.options[k]=[106,100,99];}
  assert.equal(read(p).facts.record.shared,16);
  // Before this change the suppression applied on expiry day only.
  assert.notEqual(day,expiry);
});

check('a swing line inside its own rounding bound is not a direction',()=>{
  const p=packet(),d=p.anchors.swings.days['25000|CE'];
  const pts=r=>r.breakdown.pairs[0].call.swing;
  d.sig=[{kind:'high',t:'09:25',known:'09:28',line:104.7,src:'exchange',rank:6,err:.4}];
  near(pts(read(p)),0);
  assert.equal(row(read(p),'25000 CE')[9],'exch ±0.40');
  d.sig[0].err=.2;
  near(pts(read(p)),.5);
  delete d.sig[0].err;d.sig[0].line=104.96;
  near(pts(read(p)),0);
});

check('prominence ranking replaces the newest-wiggle rule and the watched pair gets no precedence',()=>{
  const p=packet(),d=p.anchors.swings.days['25000|CE'];
  // Producer order is not trusted: the more important swing of each kind is used.
  d.sig=[{kind:'high',t:'10:05',known:'10:08',line:104,src:'exchange',rank:2.1},
    {kind:'high',t:'09:25',known:'09:28',line:103,src:'exchange',rank:6.2}];
  const watch={ok:true,day,expiry,made:start,generation:1,t:'10:13',call:{strike:25000},
    samples:{t:'10:13',CE:{side:'CE',strike:25000,pivots:[{kind:'high',t:'10:07',known:'10:10',line:104.5,rank:9}]}}};
  const r=read(p,'CE',state(),{sideWatch:watch});
  const got=r.matrix.swings.rows['25000|CE'];
  assert.equal(got.high.t,'09:25');assert.equal(got.ranked,'prominence');assert.equal(got.low,undefined);
  // A swing older than 45 minutes is kept.
  assert.equal(row(r,'25000 CE')[6],'103.00 @09:25');
  // An older producer (no day history) still reads under the original 45-bar clock rule.
  const legacy=packet();delete legacy.anchors.swings.days;
  const old=read(legacy,'CE',state(),{sideWatch:watch});
  assert.equal(old.matrix.swings.rows['25000|CE'].high.t,'10:07');
  assert.equal(old.facts.record.rule,'clock45');assert.equal(old.confirmation,null);
  near(old.quality,11/15);
  for(const k of keys)legacy.anchors.swings.rows[k].timing=k.endsWith('CE')?
    {latest:false,prior:false,bounce:true,follow:true}:{latest:true,prior:true,bounce:false,follow:false};
  const timed=read(legacy);
  assert.equal(timed.confirmation,1);near(timed.quality,1);
  assert.deepEqual([timed.facts.tables[1].rows[0][1],timed.facts.tables[1].rows[0][7]],['Chart confirmed','confirmed (45-bar clock rule)']);
  assert.equal(timed.facts.record.sel_state,'chart');
});

check('one vote per role · repeats, reselection and re-reads never add points',()=>{
  const p=packet(),first=read(p);
  for(let i=0;i<5;i++){
    const again=read(p);
    near(again.value,first.value);near(again.quality,first.quality);
    assert.equal(again.breakdown.covered,15);
  }
  for(const k of [25000,24950,24900,25050,25300,24000]){
    const f=first.forStrike(k,false);
    near(f.value,first.value);near(f.quality,first.quality);near(f.facts.record.covered,15);
  }
  // Extra swings from the producer stay inside the one half-point swing family.
  const many=packet();
  for(const k of keys)many.anchors.swings.days[k].sig=[...sig(),...sig(102,98).map(x=>({...x,rank:x.rank-1}))];
  near(read(many).breakdown.covered,15);
  // Earlier-session futures swings join the one futures swing family: still three points.
  near(first.breakdown.future.capacity,3);
  const noEarlier=packet();noEarlier.anchors.future.earlier=[];
  near(read(noEarlier).breakdown.future.capacity,3);
  // A partial, tiny budget reads as low quality, never as conviction.
  const thin=packet();
  for(const k of keys.slice(1))delete thin.anchors.marks[k];
  delete thin.anchors.marks.FUT;
  const t=read(thin);
  near(t.quality,1/15);assert.equal(t.pending,true);assert.equal(t.confirmation,null);
});

check('a producer record for the owner sequence is read end to end',()=>{
  // Shape copied from OptionSwings.view() for tests/test_ideas182_avwap_producer.py::owner at 10:13.
  const made={
    '25000|PE':{bars:58,breaks:0,wicks:0,first:'09:15',holes:0,seen:60,sig:[],sig_at:'10:13',
      stages:{at:'10:13',span:58,run:21,chart:false,since:'09:52',c5:false,bounce:false}},
    '25000|CE':{bars:58,breaks:0,wicks:0,first:'09:15',holes:0,seen:60,sig:[],sig_at:'10:13',
      stages:{at:'10:13',span:58,run:0,chart:false,c5:false,bounce:{t:'10:12',ref:'prior',follow:true,held:true,grid:false}}}};
  const p=packet();
  Object.assign(p.anchors.swings.days,made);
  const r=read(p);
  // Was sequence 1 (docs 182). The producer's own 10:13 record has no chart candle: early indication, no point.
  assert.equal(r.breakdown.pairs[0].sequence,null);assert.equal(r.breakdown.pairs[0].fwd.state,'early');
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.equal(row(r,'25000 CE')[6],null);assert.equal(row(r,'25000 CE')[9],null);
  // No significant swing yet for these two (a half-point each) and no pair point: 13 of 15 covered.
  near(r.breakdown.covered,13);
});

console.log(passed+' checks passed, '+failed+' failed');
if(failed){console.log('FAIL ideas182_avwap');process.exit(1);}
console.log('PASS ideas182_avwap');
