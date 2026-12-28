'use strict';
// docs 183 findings C-04, H-07 (support and resistance half) and C-01 (levels part), answered in docs 184.
// Constructed publications only. The AVWAP cases feed the page module the producer's OWN records
// (apex/option_swings.py run on generated prices by tests/test_ideas184_avwap_producer.py), so the
// producer and the page are checked together, not each against a hand-written copy of the other.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const root='D:/ApexOptions';
const w={};
new Function('window',fs.readFileSync(path.join(root,'apex/static/insight-levels.js'),'utf8'))(w);
const L=w.ApexLevels;
let SC;
try{
  SC=JSON.parse(execFileSync('py',['-3.13','D:/ApexOptions/tests/test_ideas184_avwap_producer.py'],
    {cwd:root,encoding:'utf8',env:{...process.env,APEX_PORT:process.env.APEX_PORT||'8942'}}));
}catch(e){
  console.error('FAIL ideas184_levels · the producer scenarios could not be generated with py -3.13 ·',e.message);
  process.exit(1);
}
const day='2026-12-22',expiry='2026-12-29',start=100000;
const CALLS=[25000,24950,24900,25050],PUTS=[25000,25050,25100,24950];
const near=(a,b,eps=1e-9)=>assert.ok(Math.abs(a-b)<eps,a+' differs from '+b);
const badges=r=>r.facts.badges.map(b=>b.text).join(' | ');
const tone=(r,re)=>r.facts.badges.find(b=>re.test(b.text))?.tone;
let passed=0,failed=0;
function check(name,fn){
  L.reset();w.niftyBreadth=[];
  try{fn();passed++;console.log('ok',name);}
  catch(e){failed++;console.error('FAIL',name,'·',e.message);}
}

// ---------------------------------------------------------------- C-04 · AVWAP
const sig=()=>[{kind:'high',t:'09:25',known:'09:28',line:103,src:'exchange',rank:6.2},
  {kind:'low',t:'09:40',known:'09:43',line:97,src:'sampled',rank:4.5}];
const state=(clock,over={})=>({now:day+' '+clock+':05',feed:'LIVE',mode:'live',published_s:start,reconnects:1,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1,...over});
// Every call strike carries the scenario's 25000 CE record and every put strike its 25000 PE record.
// `buy` is the side whose premium is above its lines (105) while the other sits under them (95).
function packet(name,buy='CE',edit){
  const sc=SC[name],through=sc['25000|CE'].at,marks={FUT:[buy==='CE'?25015:24985,start]},options={},rows={},days={};
  const put=(k,rr)=>{
    const key=k+'|'+rr,up=rr===buy;
    marks[key]=[up?105:95,start];options[key]=up?[101,100,99]:[99,100,101];
    rows[key]={minutes:45,pivots:[]};
    days[key]={bars:60,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:sig(),sig_at:through,
      stages:JSON.parse(JSON.stringify(sc['25000|'+rr]))};
  };
  for(const k of [24850,24900,24950,25000,25050,25100,25150])for(const rr of ['CE','PE'])put(k,rr);
  const future=buy==='CE'?{today:25010,previous:25000,second:24980,expiry,earlier:[],
      pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990,rank:7.5}]}:
    {today:24990,previous:25000,second:25020,expiry,earlier:[],
      pivots:[{kind:'high',start:'09:46',known:'09:49',line:25010,rank:7.5}]};
  const p={day,made:start,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',
    made:start,marks,options,swings:{through,rows,days},future}};
  if(edit)edit(p.anchors);
  return {p,through};
}
function read(name,side='CE',buy='CE',over={},edit){
  const {p,through}=packet(name,buy,edit);
  w.niftyBreadth=[p];
  return L(state(through,over),side,{}).anchor;
}
const rec=r=>r.facts.record;
check('185 · invalid grid, age, coverage or order cannot earn the chart point',()=>{
  for(const [side,change] of [
    ['CE',s=>s.c5.t='10:25'], ['CE',s=>s.c5.t='10:19'], ['CE',s=>s.c5.one=0],
    ['CE',s=>s.c5.looks=301], ['CE',s=>s.span=4], ['PE',s=>s.run=2], ['PE',s=>s.c15[0][2]=0]
  ]){
    const r=read('aligned_1021','CE','CE',{},a=>{
      for(const k of side==='CE'?CALLS:PUTS)change(a.swings.days[k+'|'+side].stages);
    });
    assert.notEqual(r.confirmation,1,String(change));
    assert.equal(rec(r).chart_confirmed,0,String(change));
  }
});

const pairRow=(r,i=0)=>r.facts.tables[1].rows[i];

check('C-04 · 183 counterexample · at 10:13 the page says the chart setup is waiting',()=>{
  // Before (docs 182): value 100, quality 1, confirmation +1, pending false while chart=false.
  const r=read('audit_1013');
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[null,null,null,null]);
  near(r.quality,11/15);near(r.breakdown.covered,11);near(rec(r).net,11);near(r.value,100);
  assert.deepEqual([rec(r).sel_state,rec(r).chart_confirmed,rec(r).rolling_seen],['early',0,1]);
  assert.equal(rec(r).sel_wait,'chart candle closes 10:15');
  assert.match(r.reason,/^Early indication \(rolling\) · the chart setup is waiting · chart candle closes 10:15\./);
  assert.match(r.reason,/No point is counted\.$/);
  assert.match(badges(r),/Early indication · chart candle closes 10:15/);
  assert.equal(tone(r,/^Early indication/),'need');
  assert.doesNotMatch(badges(r),/Chart confirmed/);
  assert.equal(pairRow(r)[1],'Early indication (rolling)');assert.equal(pairRow(r)[7],'waiting · chart candle closes 10:15');
  // The four pair points are neither given nor counted as tested: they stay uncovered.
  assert.equal(rec(r).pairs_tested,0);assert.equal(rec(r).setups,0);
});

check('C-04 · no later price or candle close creates an earlier confirmation',()=>{
  // 10:15: the 10:00-10:15 put chart candle has closed under the line. The bounce began at 10:07.
  let r=read('audit_1015');
  assert.equal(rec(r).sel_chart,1);                    // the producer does see a chart candle in the run
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.deepEqual([rec(r).sel_state,rec(r).chart_confirmed,rec(r).rolling_seen],['early',0,1]);
  assert.equal(rec(r).sel_wait,'a 5m chart candle bounce after the 10:15 close');
  assert.match(r.reason,/the 25000 PE 15m chart candle to 10:15 is complete, and no 5m chart candle since has been the bounce/);
  assert.equal(pairRow(r)[2],'10:00–10:15 ✓');assert.equal(pairRow(r)[3],'✗');
  // 10:21: the rolling bounce has aged out. Nothing was ever confirmed.
  r=read('audit_1021');
  assert.equal(rec(r).chart_confirmed,0);assert.equal(rec(r).rolling_seen,0);assert.equal(r.pending,true);
  assert.notEqual(r.confirmation,1);
  // Both candles on the chart grid, in the wrong order: the call's 10:05-10:10 chart candle bounced while the
  // put's 10:00-10:15 chart candle was still open (put under from 09:46). The rolling run is satisfied at 10:15
  // and the chart candle did close under the line. It closed AFTER the bounce began, so it confirms nothing.
  r=read('audit_1015','CE','CE',{},a=>{
    for(const k of CALLS)a.swings.days[k+'|CE'].stages={at:'10:15',span:60,run:0,chart:false,
      c5:{t:'10:10',ref:'prior',follow:true,held:true,looks:300,one:60},bounce:{t:'10:10',ref:'prior',follow:true,held:true,grid:true}};
    for(const k of PUTS)a.swings.days[k+'|PE'].stages={at:'10:15',span:60,run:29,chart:true,since:'09:46',
      c15:[['10:15',900,60]],c5:false,bounce:false};
  });
  assert.deepEqual([rec(r).sel_state,rec(r).chart_confirmed,rec(r).rolling_seen],['early',0,1]);
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[null,null,null,null]);
  assert.equal(rec(r).sel_wait,'a 5m chart bounce starting at or after 10:15');
  assert.match(r.reason,/no 25000 PE 15m chart candle had closed under the line before the 25000 CE 5m chart candle to 10:10 began/);
  assert.equal(pairRow(r)[3],'10:05–10:10 bounce off yesterday’s line');assert.equal(pairRow(r)[2],'–');
});

check('C-04 · an eligible later chart-aligned bounce confirms, and only once its 1m candle has closed',()=>{
  let r=read('aligned_1020');
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);assert.equal(rec(r).chart_confirmed,0);
  assert.equal(rec(r).sel_wait,'the 1m candle to 10:21');
  assert.equal(pairRow(r)[4],'pending');
  r=read('aligned_1021');
  near(r.value,100);near(r.quality,1);assert.equal(r.confirmation,1);assert.equal(r.pending,false);
  assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[1,1,1,1]);
  assert.deepEqual([rec(r).sel_state,rec(r).chart_confirmed,rec(r).rolling_seen],['chart',1,1]);
  assert.equal(rec(r).sel_candles,'15m 10:00–10:15 · 5m 10:15–10:20 · 1m 10:20–10:21');
  assert.equal(rec(r).sel_looks,'15m 900/900 · 5m 300/300 · 1m 60/60');
  assert.equal(rec(r).sel_ref,'chart prior 100.00 @10:20 · roll prior 100.00 @10:20');
  assert.match(r.reason,/^Chart confirmed · 25000 PE 15m chart candle to 10:15 wholly under its previous-session line, then 25000 CE bounced in the 5m chart candle to 10:20 off yesterday’s line and the 1m candle to 10:21 held and closed higher\./);
  assert.match(r.reason,/Sampled once a second, not exchange OHLC · looks 15m 900\/900, 5m 300\/300, 1m 60\/60\./);
  assert.match(badges(r),/Chart confirmed · 15m to 10:15, 5m to 10:20, 1m to 10:21/);
  assert.deepEqual(pairRow(r),['ATM 25000/25000','Chart confirmed','10:00–10:15 ✓','10:15–10:20 ✓ off yesterday’s line','✓ 10:21',
    '29m under (needs 21) · 5m to 10:20 off yesterday’s line · 1m ✓','15m 900/900 · 5m 300/300 · 1m 60/60','chart confirmed']);
  // One contribution per pair: four pair points in fifteen, and re-reading adds nothing.
  near(r.breakdown.covered,15);near(rec(r).net,15);
  for(let i=0;i<3;i++)near(read('aligned_1021').breakdown.covered,15);
  // Three minutes on the rolling reading has moved to a newer bounce; the chart reading still names 10:20.
  r=read('aligned_1024');
  assert.equal(r.confirmation,1);assert.equal(rec(r).sel_ref,'chart prior 100.00 @10:20 · roll prior 100.00 @10:21');
});

check('C-04 · puts mirror calls exactly',()=>{
  const call=read('aligned_1021','CE','CE'),put=read('mirror_1021','PE','PE');
  near(put.value,call.value);near(put.quality,call.quality);
  assert.equal(put.confirmation,1);assert.equal(put.pending,false);
  assert.deepEqual(put.breakdown.pairs.map(p=>p.sequence),call.breakdown.pairs.map(p=>p.sequence));
  assert.equal(rec(put).sel_candles,rec(call).sel_candles);
  assert.match(put.reason,/^Chart confirmed · 25000 CE 15m chart candle to 10:15 wholly under.*then 25000 PE bounced in the 5m chart candle to 10:20/);
  // The same market read from the other side: the opposite chart setup, the exact negative.
  const against=read('aligned_1021','PE','CE');
  near(against.value,-call.value);assert.equal(against.confirmation,-1);
  assert.match(badges(against),/Opposite chart setup confirmed/);
  // An early indication mirrors too, and is an early indication from either side.
  const e1=read('audit_1013','CE','CE'),e2=read('audit_1013','PE','CE');
  assert.equal(e2.confirmation,null);assert.equal(e2.pending,true);near(e2.value,-e1.value);near(e2.quality,e1.quality);
  assert.match(e2.reason,/^Early indication for the opposite side \(rolling\)/);
  assert.match(badges(e2),/Opposite early indication · no points/);
});

check('C-04 · a reclaim invalidates, a missing minute and a missing prior line cannot confirm',()=>{
  let r=read('reclaim_1022');
  assert.equal(r.confirmation,0);assert.equal(r.pending,true);
  assert.deepEqual([rec(r).sel_state,rec(r).chart_confirmed,rec(r).rolling_seen],['invalid',0,0]);
  assert.match(r.reason,/Setup invalidated · the opposing premium came back to its line at 10:21 after 29 minutes under it/);
  assert.equal(pairRow(r)[1],'Invalidated');assert.equal(tone(r,/^Invalidated/),'minus');
  // A minute with no looks inside 10:00-10:15: no whole chart candle, so no confirmation of the 10:20 bounce.
  r=read('hole_1021');
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);assert.equal(rec(r).chart_confirmed,0);
  assert.equal(rec(r).sel_state,'wait');assert.equal(rec(r).sel_wait,'chart candle closes 10:30');
  assert.match(r.reason,/25000 PE has 15 of 21 completed minutes wholly under its previous-session line \(its record is 15m long\)/);
  // A minute of 45 looks is accepted, and the screen says how thin the candles were.
  r=read('thin_1021');
  assert.equal(r.confirmation,1);assert.equal(rec(r).sel_looks,'15m 885/900 · 5m 298/300 · 1m 59/60');
  assert.match(badges(r),/Sampled 1\/s, not exchange OHLC · 15m 885\/900 · 5m 298\/300 · 1m 59\/60/);
  assert.match(r.facts.tables[0].note,/One look per second.*other wicks cannot be seen/);
  // No previous-session line: nothing to be under, nothing confirmed, and the page says which line is missing.
  r=read('noprior_1021','CE','CE',{},a=>{for(const k of Object.keys(a.options))a.options[k]=[a.options[k][0],null,null];});
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);assert.equal(rec(r).chart_confirmed,0);
  assert.match(r.reason,/Previous-session 09:15 data missing for 25000 CE and 25000 PE/);
  assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[null,null,null,null]);
});

check('C-04 · ATM remap · each new pair is judged from its own two contracts, nothing is carried',()=>{
  const at25000=read('aligned_1021');
  // ATM moves to 25050. The 25000 call is now 1 ITM and pairs with the 25100 put.
  const moved=read('aligned_1021','CE','CE',{atm:25050},a=>{
    // The 25100 put never had a chart candle under its line; 25050 put did.
    const s=a.swings.days['25100|PE'].stages;delete s.c15;s.run=4;s.since='10:17';s.chart=false;
  });
  const by=Object.fromEntries(moved.breakdown.pairs.map(p=>[p.label,p]));
  assert.deepEqual([by.ATM.ce,by.ATM.pe,by['1 ITM'].ce,by['1 ITM'].pe],[25050,25050,25000,25100]);
  assert.equal(by.ATM.sequence,1);
  assert.equal(by['1 ITM'].sequence,0);                // 25000 CE bounced, but ITS put was not under for 15m
  assert.equal(by['1 ITM'].fwd.state,'none');
  assert.equal(at25000.breakdown.pairs[0].sequence,1); // the old 25000/25000 pairing was confirmed and is not remembered
  // Reading again after the remap, and back, depends on the packet alone.
  assert.equal(read('aligned_1021').breakdown.pairs[0].sequence,1);
});

check('C-04 · a held strike outside the eight · no points, and a rolling state changes nothing',()=>{
  const pos={strike:25150,rr:'CE',expiry,key:'NIFTY|OPT|'+expiry+'|25150|CE'};
  const flat=read('audit_1013');
  // Its own pair (25150 CE / 24850 PE) shows the rolling pattern only.
  const early=read('audit_1013','CE','CE',{pos});
  near(early.value,flat.value);near(early.quality,flat.quality);near(rec(early).covered,rec(flat).covered);
  assert.equal(early.confirmation,null);assert.equal(early.pending,true);
  assert.deepEqual([rec(early).sel,rec(early).sel_outside,rec(early).sel_state,rec(early).chart_confirmed],['25150 CE',1,'early',0]);
  assert.match(early.reason,/^25150 CE is outside the eight scored contracts, so it adds no points\..*Early indication \(rolling\)/);
  // The same held strike with no pattern at all: also pending, also no confirmation. The rolling state withheld nothing extra.
  const none=read('audit_1021','CE','CE',{pos});
  assert.equal(none.pending,true);assert.notEqual(none.confirmation,1);assert.notEqual(none.confirmation,-1);
  // Only its own chart confirmation can set confirmation, and it still adds no points.
  const flatChart=read('aligned_1021');
  const chart=read('aligned_1021','CE','CE',{pos});
  assert.equal(chart.confirmation,1);assert.equal(chart.pending,false);
  near(chart.value,flatChart.value);near(chart.quality,flatChart.quality);near(rec(chart).covered,15);
  assert.equal(chart.facts.tables[1].rows.length,5);assert.equal(chart.facts.tables[1].rows[4][0],'Held 25150/24850');
});

check('C-04 · stale mark, other expiry and old connection give no reading; record stays within the journal limit',()=>{
  let r=read('aligned_1021','CE','CE',{},a=>{a.marks['25000|PE'][1]=start-6;});
  assert.equal(r.breakdown.pairs[0].sequence,null);assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  assert.match(r.reason,/25000 PE · last trade print 6\.0 s old \(limit 5 s\)/);
  r=read('aligned_1021','CE','CE',{},a=>{a.expiry='2027-01-05';});
  assert.equal(r.confirmation,null);assert.deepEqual(r.breakdown.pairs.map(p=>p.sequence),[null,null,null,null]);
  r=read('aligned_1021','CE','CE',{reconnects:2});
  assert.equal(r.value,null);assert.equal(r.pending,true);
  // A record stamped for an earlier minute is not the present completed minute.
  r=read('aligned_1021','CE','CE',{now:day+' 10:22:05'});
  assert.equal(r.confirmation,null);assert.equal(r.pending,true);
  for(const name of Object.keys(SC)){
    const f=read(name).facts;
    assert.ok(Object.keys(f.record).length<=40,name+' record has '+Object.keys(f.record).length+' keys');
    assert.ok(Object.values(f.record).every(v=>v===null||typeof v==='number'||(typeof v==='string'&&v.length<=60)),name);
    assert.ok(f.badges.length<=10&&f.badges.every(b=>b.text.length<=72),name);
    assert.ok(f.tables.every(t=>t.head.length<=12&&(t.note||'').length<=320&&t.rows.length<=60),name);
    assert.deepEqual(JSON.parse(JSON.stringify(f)),f);
  }
});

// ------------------------------------------------- H-07 and C-01 · support and resistance
const T=1e6,BASE=36000;
const hms=t=>[Math.floor(t/3600),Math.floor(t%3600/60),t%60].map(n=>String(n).padStart(2,'0')).join(':');
const fut=(i,px,o={})=>({now:day+' '+hms(BASE+i),mode:'live',feed:'LIVE',published_s:T+i,reconnects:0,w0:expiry,
  blackout:{on:false,gaps_today:0},health:{lag_s:.1},atm:25000,fut_ltp:px,fut:px,fut_age:.1,fut_trade_age_s:.1,
  domino:{sigma15:6},...o});
const sr=(i,px,side='CE',o)=>L(fut(i,px,o),side,{}).structure;
const walk=(prices,side='CE',o,from=0)=>{let r;prices.forEach((p,k)=>{r=sr(from+k,p,side,o);});return r;};
const HOLD=[25010,25010,25002,25008];            // leaves, returns to and escapes the 25,000 round number
const mirror=p=>50100-p;
const ladder=r=>r.facts.tables.find(t=>t.title==='Nifty futures levels');
const lrow=(r,level)=>ladder(r).rows.find(x=>x[0]===level);
const screen=r=>[r.detail,r.reason,r.scope,...r.items,...r.facts.badges.map(b=>b.text),
  ...r.facts.tables.flatMap(t=>[t.title,t.note||'',...t.head,...t.rows.flat().filter(c=>typeof c==='string')])].join(' | ');

check('H-07 · one hold is depth 50 %, one fresh failure more is 75 % · deeper and weaker, never "reliable"',()=>{
  for(const [side,path,level,name] of [['CE',p=>p,25000,'Support'],['PE',mirror,25100,'Resistance']]){
    L.reset();
    const clean=walk([...HOLD,25010,25010,25010,25010].map(path),side);
    L.reset();
    const failed=walk([...HOLD,25010,25002,24994,25010].map(path),side);
    const k=name.toLowerCase(),a=failed.reactions.FUT[k],b=clean.reactions.FUT[k];
    // The arithmetic docs 183 describes, unchanged: 1 - 0.5^(H+F+T/2).
    const H=Math.exp(-4/900),F=Math.exp(-1/900);
    near(b.depth,1-Math.pow(.5,H),1e-3);near(a.depth,1-Math.pow(.5,H+F),1e-3);
    assert.equal(Math.round(100*b.depth),50);assert.equal(Math.round(100*a.depth),75);
    assert.equal(a.reliability,a.depth);             // old field name kept, same number
    // The directional claim moved the other way.
    assert.ok(a.strength<b.strength&&failed.value<clean.value&&failed.quality>clean.quality);
    // Wording and colour keep the two apart.
    const re=new RegExp('^'+name+' evidence depth');
    assert.equal(failed.facts.badges.find(x=>re.test(x.text)).text,name+' evidence depth 75% · 2 tests · 1 failed · weaker');
    assert.equal(tone(failed,re),'need');
    assert.equal(clean.facts.badges.find(x=>re.test(x.text)).text,name+' evidence depth 50% · 1 test · all held');
    assert.equal(tone(clean,re),'quiet');
    assert.equal(tone(failed,new RegExp('^'+name+' 25,')),'plus');   // the level still helps this side; its depth badge is the caution
    assert.equal(lrow(failed,level)[6],'1 / 1 / 0');assert.equal(lrow(failed,level)[7],'10:00:06 broke');
    assert.equal(lrow(failed,level)[10],75);assert.equal(lrow(clean,level)[10],50);
    assert.equal(ladder(failed).head[10],'Depth % · testing, not odds');
    // Covered budget is a third, separate number: the share of the 15 points that tested levels cover.
    near(failed.covered,.3*a.depth,1e-3);near(failed.quality,failed.covered);
    assert.match(badges(failed),/Covered budget 22% · 3\.4 of 15 pts · partial · 2 resolved tests/);
    assert.match(failed.detail,/Covered budget 22% \(partial\)\. Evidence depth counts tests, failed ones too\. Neither is a chance of holding\./);
    assert.deepEqual([failed.facts.record[k.slice(0,3)+'_depth'],failed.facts.record[k.slice(0,3)+'_last']],[.749,'10:00:03']);   // hold 4 s old, failure 1 s old
    assert.ok(Object.keys(failed.facts.record).length<=40);
    for(const r of [clean,failed]){
      // Never a probability: the only mentions of a chance of holding are the two denials.
      assert.doesNotMatch(screen(r),/reliab|probab|likel|% sure/i);
      assert.equal((screen(r).match(/chance of holding/g)||[]).length,(screen(r).match(/(not a|Neither is a) chance of holding/g)||[]).length);
      assert.doesNotMatch(JSON.stringify(Object.keys(r.facts.record)),/reliab/i);
    }
  }
});

check('H-07 · a candidate alone never earns defence credit; an open visit is shown as unresolved',()=>{
  let r=walk([25040,25040,25040],'CE',{fut_hi:25060,fut_lo:25020,fut_prev:24980});
  assert.equal(r.value,null);assert.equal(r.quality,0);assert.equal(r.covered,0);
  assert.deepEqual(r.depth,{support:null,resistance:null});
  assert.ok(ladder(r).rows.every(x=>x[11]==='candidate'&&x[9]===null&&x[10]===0&&x[6]==='0 / 0 / 0'&&x[7]===null));
  assert.match(badges(r),/Support candidate 25,020 · session low · untested · no points/);
  assert.match(badges(r),/Covered budget 0% · 0\.0 of 15 pts · none · 0 resolved tests/);
  assert.match(r.reason,/^Waiting for a confirmed price retest\. 5 candidate levels are shown without a score/);
  // Price leaves 25,000 and comes back into its band: a visit is open, nothing is credited yet.
  L.reset();
  r=walk(HOLD.slice(0,3));
  assert.equal(r.value,null);
  assert.equal(lrow(r,25000)[11],'candidate · visit open 10:00:02');
  assert.match(badges(r),/Visit open at 25,000 since 10:00:02 · unresolved, no credit yet/);
  r=sr(3,25008);
  assert.equal(lrow(r,25000)[11],'demonstrated');assert.equal(lrow(r,25000)[7],'10:00:03 held');
  assert.doesNotMatch(badges(r),/Visit open/);
  // The opposing barrier for a call is named with its distance and whether it was ever tested.
  assert.match(badges(r),/Room up 92 pts \(15\.3σ\) to 25,100 · candidate/);
});

check('C-01 · interrupt() keeps a completed level and cancels an open visit; reset() keeps nothing',()=>{
  assert.equal(typeof L.interrupt,'function');
  // A completed, dated level survives the interruption, with its time.
  walk([...HOLD,25010]);
  w.ApexLevels.interrupt?.();
  let r=sr(5,25010);
  assert.equal(r.reactions.FUT.support.count,1);assert.equal(r.reactions.FUT.support.last,BASE+3);
  assert.equal(r.facts.record.gaps,1);assert.equal(r.facts.record.watch_s,0);assert.equal(r.facts.record.speed,null);
  assert.match(badges(r),/Watch restarted 10:00:05 after a gap · levels kept, retests restart/);
  // The same publication second, no reconnect count and no time gap: only the call marks the interruption.
  L.reset();walk(HOLD.slice(0,3));               // visit open at second 2
  const before=sr(2,25002);
  assert.equal(lrow(before,25000)[11],'candidate · visit open 10:00:02');
  w.ApexLevels.interrupt?.();
  r=sr(3,25008);                                   // would have completed the retest
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.value,null);
  assert.equal(lrow(r,25000)[11],'candidate');
  // Without the interruption the very same prices do settle it.
  L.reset();walk(HOLD.slice(0,3));
  assert.equal(sr(3,25008).reactions.FUT.support.count,1);
  // A defended level found clearly through after the interruption was broken while unobserved.
  L.reset();walk([...HOLD,25010]);
  w.ApexLevels.interrupt?.();
  r=sr(5,24990);
  assert.equal(r.reactions.FUT.support,null);assert.equal(lrow(r,25000)[11],'candidate · broke 10:00:05');
  // Calling it twice, or with nothing to interrupt, is harmless and counts one gap.
  L.reset();w.ApexLevels.interrupt?.();walk([...HOLD,25010]);
  w.ApexLevels.interrupt?.();w.ApexLevels.interrupt?.();
  r=sr(5,25010);
  assert.equal(r.facts.record.gaps,1);assert.equal(r.reactions.FUT.support.count,1);
  // reset() wipes everything: the level is a fresh, untested candidate found now.
  L.reset();walk([...HOLD,25010]);
  w.ApexLevels.reset();
  r=sr(5,25010);
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.value,null);assert.equal(r.facts.record.gaps,0);
  assert.equal(lrow(r,25000)[11],'candidate');assert.equal(lrow(r,25000)[3],'10:00:05');assert.equal(lrow(r,25000)[6],'0 / 0 / 0');
});

check('C-01 · nothing survives an expiry, day or mode change, with or without interrupt()',()=>{
  for(const change of [{w0:'2027-01-05'},{now:'2026-12-23 '+hms(BASE+5)},{mode:'sim'}]){
    L.reset();walk([...HOLD,25010]);
    w.ApexLevels.interrupt?.();
    const r=sr(5,25010,'CE',change);
    assert.equal(r.reactions.FUT.support,null,JSON.stringify(change));
    assert.equal(lrow(r,25000)[6],'0 / 0 / 0');assert.equal(r.facts.record.gaps,0);
  }
  // A clock that runs backwards starts the chart again as well.
  L.reset();walk([...HOLD,25010]);
  assert.equal(sr(1,25010).reactions.FUT.support,null);
});

check('C-01 · premium charts and the cross-market reader follow the same rule',()=>{
  const pkt=(i,px)=>({day,made:T+i,stream:'cash',anchors:{day,expiry,generation:0,previous:'2026-12-21',second:'2026-12-18',
    made:T+i,marks:{'25000|CE':[px,T+i]},options:{},future:{today:25030,previous:25075,second:24950,expiry,pivots:[]}}});
  const prem=(i,px)=>{w.niftyBreadth=[pkt(i,px)];return L(fut(i,25040,{fut_ltp:undefined}),'CE',{}).structure;};
  [102,102,100.3].forEach((px,i)=>prem(i,px));     // visit open on the 25000 CE premium at Rs 100
  w.ApexLevels.interrupt?.();
  assert.equal(prem(3,101.5).reactions['25000|CE']?.support??null,null);
  L.reset();
  [102,102,100.3,101.5,102].forEach((px,i)=>prem(i,px));
  w.ApexLevels.interrupt?.();
  assert.equal(prem(5,102).reactions['25000|CE'].support.count,1);
  w.ApexLevels.reset();
  assert.equal(prem(6,102).reactions['25000|CE']?.support??null,null);
  // Cross-market desks are kept outside the main map and are interrupted and reset with it.
  L.reset();
  let z;
  [100.31,100.45,100.32].forEach((px,i)=>{z=L.cross(fut(i,25040),'cash:X',T+i,px);});
  w.ApexLevels.interrupt?.();
  z=L.cross(fut(3,25040),'cash:X',T+3,100.45);
  assert.equal(z.support,null);
  L.reset();
  [100.31,100.45,100.32,100.45,100.46].forEach((px,i)=>{z=L.cross(fut(i,25040),'cash:X',T+i,px);});
  assert.equal(z.support.count,1);
  w.ApexLevels.interrupt?.();
  assert.equal(L.cross(fut(5,25040),'cash:X',T+5,100.46).support.count,1);
  w.ApexLevels.reset();
  assert.equal(L.cross(fut(6,25040),'cash:X',T+6,100.46).support,null);
});

check('202 · independent same-candle reference has its own follow and hold',()=>{
  const run=(update)=>read('aligned_1021','CE','CE',{},a=>{
    const key='25000|CE',b=a.swings.days[key].stages;
    a.options[key]=[100,104,99];a.marks[key][0]=103;
    b.c5_alt={...b.c5,ref:'today'};
    update?.(b);
  });
  const x=run();assert.equal(x.setup.qualified,true);assert.equal(x.setup.ref,'today');
  assert.equal(x.setup.bounce,'10:20');console.log('SETUP_BYTES',Buffer.byteLength(JSON.stringify(x.setup)),JSON.stringify(x.setup));assert.equal(x.setup.state,'confirmed');
  for(const edit of [b=>delete b.c5_alt,b=>b.c5_alt.held=false,b=>b.c5_alt.follow=false,
    b=>b.c5_alt.t='10:15',b=>b.c5_alt.looks=299,b=>b.c5_alt.one=59,b=>b.c5_alt.ref='prior']){
    const bad=run(edit);assert.equal(bad.setup.qualified,false);assert.equal(bad.pending,true);
  }
});
check('202 · equality is never wholly below, a displayed tie may conceal a strict difference',()=>{
  const run=v=>read('aligned_1021','CE','CE',{},a=>{
    a.marks['25000|PE'][0]=100;a.exactLines={'25000|PE':[99,v]};
  });
  assert.equal(run(100).pending,true);
  assert.equal(run(99.999).pending,true);
  assert.equal(run(100.004).setup.qualified,true);
  assert.equal(run(102).pending,true);
});
check('202 · same candle and alignment proof for a side, reverse, and missing data',()=>{
  const aligned=read('aligned_1021');
  assert.equal(aligned.setup.qualified,true);
  assert.deepEqual(aligned.setup.looks,[900,300,60]);
  assert.equal(read('aligned_1021','PE','CE').setup.state,'opposite');
  assert.equal(read('aligned_1021','PE','CE').setup.qualified,false);
  assert.equal(read('aligned_1020').setup.state,'forming_1');
  const change=(key,patch)=>read('aligned_1021','CE','CE',{},a=>Object.assign(a.swings.days['25000|'+key].stages,patch));
  assert.equal(change('PE',{c15:[]}).setup.state,'unverified_15');
  assert.equal(change('CE',{span:3,c5:false}).setup.state,'missing_5');
  assert.equal(change('PE',{run:0,quiet:true,c15:[]}).setup.state,'quiet_15');
  assert.equal(change('CE',{c5:false}).setup.next5,'10:25');
  assert.equal(read('aligned_1021','CE','CE',{},a=>{delete a.marks.FUT}).setup.state,'missing_futures');
  assert.equal(read('aligned_1021','CE','CE',{},a=>{a.marks.FUT[0]=24980}).setup.state,'futures_disagree');
  assert.equal(read('aligned_1021','CE','CE',{},a=>{a.options['25000|PE'][1]=null}).setup.state,'missing_anchor');
  assert.equal(read('aligned_1021','CE','CE',{},a=>{delete a.marks['25000|PE']}).setup.state,'missing_price');
  assert.equal(read('aligned_1021','CE','CE',{},a=>{delete a.swings.days['25000|PE'].stages}).setup.state,'missing_history');
});
check('202 · rolling failure cannot hide a valid 15m while waiting for a 5m grid bounce',()=>{
  const x=read('aligned_1021','CE','CE',{},a=>{
    const st=a.swings.days['25000|CE'].stages;
    st.bounce.follow=false;st.c5=false;st.miss5=['10:20','never touched','never touched'];
  });
  assert.equal(x.pending,true);assert.equal(x.setup.state,'need_5');assert.equal(x.setup.closed15,'10:15');
  assert.equal(x.facts.record.sel_invalid,null);assert.match(x.reason,/never touched/);
  assert.equal(x.setup.qualified,false);console.log('SETUP_BYTES',Buffer.byteLength(JSON.stringify(x.setup)),JSON.stringify(x.setup));
});
check('202 · status and exact pair survive weighting through to the live copy',()=>{
  const win={};
  new Function('window',fs.readFileSync(path.join(root,'apex/static/insight-model.js'),'utf8'))(win);
  const E=win.ApexEvidence;
  for(const [r,word,detail] of [
    [read('aligned_1021'),/Setup confirmed/,/aligned/],
    [read('aligned_1021','PE','CE'),/Opposite setup confirmed/,/against this option/],
    [read('aligned_1020'),/waiting for 1m/,/10:21/],
    [read('aligned_1021','CE','CE',{},a=>{delete a.marks['25000|PE']}),/Pair price unavailable/,/unconfirmed/]
  ]){
    const a=E.assess({anchor:r},false,r.pending);
    assert.equal(a.rows[0].setup,r.setup);
    assert.match(E.setupWord(a),word);assert.match(E.setupNote(a),detail);
    assert.match(E.setupNote(a),/25000 CE \/ 25000 PE/);
  }
});
console.log(passed+' checks passed, '+failed+' failed');
if(failed){console.log('FAIL ideas184_levels');process.exit(1);}
console.log('PASS ideas184_levels · chart confirmation, early indication, invalidation, evidence depth, interrupt and reset');
