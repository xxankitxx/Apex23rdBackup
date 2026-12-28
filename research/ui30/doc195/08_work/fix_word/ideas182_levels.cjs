'use strict';
// Idea 5 · support and resistance. Constructed publications only.
// No stored market sample, account, service or network is read.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-levels.js'),'utf8'))(w);
const L=w.ApexLevels;
const day='2026-12-22',expiry='2026-12-29',T=1e6,BASE=36000; // 10:00:00
const hms=t=>[Math.floor(t/3600),Math.floor(t%3600/60),t%60].map(n=>String(n).padStart(2,'0')).join(':');
const state=(i,px,o={})=>({now:day+' '+hms(BASE+i),mode:'live',feed:'LIVE',published_s:T+i,reconnects:0,w0:expiry,
  blackout:{on:false,gaps_today:0},health:{lag_s:.1},atm:25000,fut_ltp:px,fut:px,fut_age:.1,fut_trade_age_s:.1,
  domino:{sigma15:6},...o});
const read=(i,px,side='CE',o)=>L(state(i,px,o),side,{}).structure;
// One publication per second from `from`. Returns the last reading.
function walk(prices,side='CE',o,from=0){
  let r;
  prices.forEach((p,k)=>{r=read(from+k,p,side,typeof o==='function'?o(from+k):o);});
  return r;
}
const near=(a,b,eps=1e-9)=>assert.ok(Math.abs(a-b)<eps,a+' differs from '+b);
const ladder=r=>r.facts.tables.find(t=>t.title==='Nifty futures levels');
const row=(r,level)=>ladder(r).rows.find(x=>x[0]===level);
const badge=(r,re)=>r.facts.badges.find(b=>re.test(b.text));
// docs 183 H-07 (docs 184): 'Reliability %' is now 'Depth % · testing, not odds'; held, failed and stalled share one
// column and the last resolved test has its own.
const HEAD=['Level','Side','Source','Found','Dist pts','Dist σ','Held / failed / stalled','Last test','Approach pts/s','Score weight',
  'Depth % · testing, not odds','Status'];
// σ15 = 6 gives a zone half-width of 3: leave by 7.5, return within 3,
// escape by 7.5 inside 90 s. A move of 6 through the level is a break.
const HOLD=[25010,25010,25002,25008];            // support at the 25,000 round number
const mirror=p=>50100-p;                         // 25,000 support <-> 25,100 resistance
const response=(travel,delay)=>.35*Math.min(travel/6,1)+.2/(1+delay/45);
let passed=0;
function check(name,fn){
  L.reset();w.niftyBreadth=[];
  try{fn();console.log('ok',name);passed++;}
  catch(e){console.error('FAIL',name,'·',e.message);process.exitCode=1;}
}

check('a candidate is visible with its source but earns no score',()=>{
  for(const side of ['CE','PE']){
    L.reset();
    const r=walk([25040,25040,25040],side,{fut_hi:25060,fut_lo:25020,fut_prev:24980});
    assert.equal(r.value,null);assert.equal(r.quality,0);assert.equal(r.reliability,0);assert.equal(r.covered,0);
    assert.deepEqual(r.depth,{support:null,resistance:null});
    assert.match(r.reason,/^Waiting for a confirmed price retest\. 5 candidate levels are shown without a score/);
    assert.ok(badge(r,/^Candidates only — no tested level yet$/));
    assert.ok(badge(r,/^Support candidate 25,020 · session low · untested · no points$/));
    assert.ok(badge(r,/^Resistance candidate 25,060 · session high · untested · no points$/));
    assert.ok(badge(r,/^Covered budget 0% · 0\.0 of 15 pts · none · 0 resolved tests$/));
    assert.equal(badge(r,/evidence depth|Reliability/),undefined);
    const t=ladder(r);
    assert.deepEqual(t.head,HEAD);
    assert.deepEqual(t.rows.map(x=>x[0]),[25100,25060,25020,25000,24980]);
    assert.deepEqual(t.rows.map(x=>x[2]),['round','session high','session low','round','previous close']);
    for(const x of t.rows){
      assert.equal(x[11],'candidate');assert.equal(x[9],null);assert.equal(x[10],0);assert.equal(x[6],'0 / 0 / 0');assert.equal(x[7],null);
      assert.equal(x[3],'10:00:00');           // discovery time is kept
    }
    assert.equal(r.reactions.FUT.support,null);assert.equal(r.reactions.FUT.resistance,null);
    assert.equal(r.reactions.FUT.candidates,5);
    assert.equal(r.facts.record.candidates,5);assert.equal(r.facts.record.value,null);
    JSON.stringify(r.facts);
    assert.ok(Object.keys(r.facts.record).length<=40&&r.facts.badges.length<=10);
    assert.ok(r.facts.badges.every(b=>b.text.length<=72&&['plus','minus','need','quiet'].includes(b.tone)));
  }
});

check('one observed retest makes the level demonstrated · calls and puts mirror',()=>{
  const before=walk(HOLD.slice(0,3));
  assert.equal(before.value,null);
  const ce=read(3,25008,'CE'),pe=read(3,25008,'PE');
  // One hold at age 0: travel 8/3 widths, delay 1 s, distance 8 points.
  const strength=Math.round(100*(.2+.25/3+response(8/3,1))/(1+8/18));
  near(ce.value,strength);near(pe.value,-strength);
  near(ce.quality,.5*.6*.5);near(pe.quality,ce.quality);near(ce.reliability,.15);
  const s=ce.reactions.FUT.support;
  assert.equal(s.level,25000);assert.equal(s.count,1);assert.equal(s.failed,0);assert.equal(s.strength,strength);
  assert.equal(s.known,BASE+3);assert.equal(s.found,BASE);assert.equal(s.source,'round');near(s.reliability,.5);near(s.depth,.5);
  assert.equal(s.last,BASE+3);assert.deepEqual(s.lastTest,{t:BASE+3,kind:'held'});assert.equal(s.visit,null);
  near(ce.covered,.15);assert.deepEqual(ce.depth,{support:.5,resistance:null});
  assert.equal(row(ce,25000)[11],'demonstrated');assert.equal(row(ce,25100)[11],'candidate');
  assert.equal(row(ce,25000)[8],4);            // approached at (25010-25002)/2 points a second
  assert.equal(badge(ce,/^Support 25,000/).text,'Support 25,000 · 1 held / 0 failed · '+strength+'/100');
  assert.equal(badge(ce,/^Support 25,000/).tone,'plus');assert.equal(badge(pe,/^Support 25,000/).tone,'minus');
  assert.ok(badge(ce,/^Covered budget 15% · 2\.3 of 15 pts · thin · 1 resolved test$/));
  assert.equal(badge(ce,/^Support evidence depth/).text,'Support evidence depth 50% · 1 test · all held');
  assert.equal(badge(ce,/^Support evidence depth/).tone,'quiet');assert.equal(badge(pe,/^Support evidence depth/).tone,'quiet');
  assert.equal(row(ce,25000)[6],'1 / 0 / 0');assert.equal(row(ce,25000)[7],'10:00:03 held');assert.equal(row(ce,25000)[10],50);
  assert.match(ce.detail,/Covered budget 15% \(thin\)\. Evidence depth counts tests, failed ones too\. Neither is a chance of holding\./);
  assert.equal(ce.facts.record.sup_depth,.5);assert.equal(ce.facts.record.sup_last,'10:00:03');assert.equal(ce.facts.record.covered,.15);
  assert.equal('reliability' in ce.facts.record,false);
  assert.equal(badge(ce,/^Candidates only/),undefined);
  // The reflected path gives a put exactly what the call received.
  L.reset();
  walk(HOLD.slice(0,3).map(mirror));
  const put=read(3,mirror(25008),'PE'),call=read(3,mirror(25008),'CE');
  near(put.value,strength);near(call.value,-strength);near(put.quality,ce.quality);
  assert.equal(put.reactions.FUT.resistance.level,25100);assert.equal(put.reactions.FUT.support,null);
  assert.equal(badge(put,/^Resistance 25,100/).tone,'plus');
});

check('rejection keeps counting after the first sample beyond the band',()=>{
  walk(HOLD);
  const r=walk([25014,25030,25012],'CE',undefined,4);
  // Furthest travel 30 points = 10 widths, capped at 6. Distance now 12.
  assert.equal(r.reactions.FUT.support.strength,Math.round(100*(.2+.25/3+response(10,1))*Math.exp(-3/900)/(1+12/18)));
});

check('a broken retest lowers strength and raises evidence depth, and is worded and toned as weaker',()=>{
  // Hold at second 3, new visit at 5, 6 points through at 6, back above at 7.
  const failed=walk([...HOLD,25010,25002,24994,25010]);
  L.reset();
  const clean=walk([...HOLD,25010,25010,25010,25010]);
  const H=Math.exp(-4/900),F=Math.exp(-1/900);
  const base=100*(.2+.25/3+response(10/3,1))*Math.exp(-4/900)/(1+10/18);
  const a=failed.reactions.FUT.support,b=clean.reactions.FUT.support;
  assert.equal(b.strength,Math.round(base));
  assert.equal(a.strength,Math.round(base*H/(H+F)));
  assert.ok(a.strength<b.strength);
  assert.equal(a.count,1);assert.equal(a.failed,1);assert.equal(a.failures,1);assert.equal(b.failed,0);
  near(failed.quality,.3*(1-Math.pow(.5,H+F)));near(clean.quality,.3*(1-Math.pow(.5,H)));
  assert.ok(failed.quality>clean.quality&&failed.value<clean.value);
  assert.ok(badge(failed,/^Support 25,000 · 1 held \/ 1 failed · /));
  assert.equal(row(failed,25000)[6],'1 / 1 / 0');assert.equal(row(failed,25000)[7],'10:00:06 broke');
  // docs 183 H-07: one hold is depth 50 %; one fresh failure more is 75 %. Deeper, and weaker.
  near(a.depth,1-Math.pow(.5,H+F),1e-3);near(b.depth,1-Math.pow(.5,H),1e-3);
  assert.equal(row(failed,25000)[10],75);assert.equal(row(clean,25000)[10],50);
  assert.equal(badge(failed,/^Support evidence depth/).text,'Support evidence depth 75% · 2 tests · 1 failed · weaker');
  assert.equal(badge(failed,/^Support evidence depth/).tone,'need');
  assert.equal(badge(clean,/^Support evidence depth/).text,'Support evidence depth 50% · 1 test · all held');
  assert.equal(badge(clean,/^Support evidence depth/).tone,'quiet');
});

check('a stall counts half a failure',()=>{
  const stay=Array(92).fill(25002);              // touch at 5, still inside the band at 96
  const r=walk([...HOLD,25010,...stay,25010]);
  const s=r.reactions.FUT.support,H=Math.exp(-94/900),S=Math.exp(-1/900);
  assert.equal(s.timeouts,1);assert.equal(s.stalled,1);assert.equal(s.failed,0);assert.equal(s.count,1);
  assert.equal(s.strength,Math.round(100*(.2+.25/3+response(10/3,1))*Math.exp(-94/900)*H/(H+.5*S)/(1+10/18)));
  assert.equal(row(r,25000)[6],'1 / 0 / 1');assert.equal(row(r,25000)[7],'10:01:36 stalled');
  assert.equal(badge(r,/^Support evidence depth/).tone,'need');assert.match(badge(r,/^Support evidence depth/).text,/1 stalled · weaker$/);
  assert.ok(badge(r,/^Support 25,000 · 1 held \/ 0 failed \/ 1 stalled · /));
  L.reset();
  // At 90 s the visit is still open. No verdict has been recorded.
  assert.equal(walk([...HOLD,25010,...Array(91).fill(25002)]).reactions.FUT.support.timeouts,0);
});

check('a hold fades and leaves the record after 2,700 s',()=>{
  walk(HOLD);
  let r;
  for(let i=4;i<=2703;i++){
    r=read(i,25010);
    if(i===1000)assert.equal(r.reactions.FUT.support.strength,
      Math.round(100*(.2+.25/3+response(10/3,1))*Math.exp(-997/900)/(1+10/18)));
    if(i===2702){assert.equal(r.reactions.FUT.support.count,1);assert.ok(r.quality<.02);}
  }
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.value,null);
  assert.equal(row(r,25000)[11],'candidate');assert.equal(row(r,25000)[3],'10:00:00');
});

check('a gap or reconnect restarts rolling inputs and keeps the dated record',()=>{
  // An open visit cannot be resolved by a price seen after a gap.
  walk(HOLD.slice(0,3));
  let r=read(12,25008);
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.facts.record.gaps,1);assert.equal(r.facts.record.watch_s,0);
  assert.ok(badge(r,/^Watch restarted 10:00:12 after a gap/));
  L.reset();walk(HOLD.slice(0,3));
  assert.equal(read(3,25008,'CE',{reconnects:1}).reactions.FUT.support,null);
  L.reset();walk(HOLD.slice(0,3));
  assert.equal(read(3,25008,'CE',{blackout:{on:false,gaps_today:1}}).reactions.FUT.support,null);
  // A level already demonstrated survives all three.
  for(const [at,o] of [[20,{}],[5,{reconnects:1}],[5,{blackout:{on:false,gaps_today:1}}]]){
    L.reset();walk([...HOLD,25010]);
    r=read(at,25010,'CE',o);
    assert.equal(r.reactions.FUT.support.count,1);assert.equal(r.facts.record.gaps,1);
    assert.equal(r.facts.record.speed,null);     // the ten-second pace restarts too
  }
  // Distrusted publications pause the desk. The record returns afterwards.
  L.reset();walk([...HOLD,25010]);
  const off=L(state(5,25010,{blackout:{on:true,gaps_today:0}}),'CE',{}).structure;
  assert.equal(off.value,null);assert.equal(off.facts,undefined);
  r=read(6,25010);
  assert.equal(r.reactions.FUT.support.count,1);assert.equal(r.facts.record.gaps,1);
  // Found below a defended level after a gap: broken while unobserved.
  L.reset();walk([...HOLD,25010]);
  r=read(30,24990);
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.value,null);
  assert.equal(row(r,25000)[1],'resistance');assert.equal(row(r,25000)[11],'candidate · broke 10:00:30');
  // Another expiry or day is another chart altogether.
  L.reset();walk([...HOLD,25010]);
  assert.equal(read(5,25010,'CE',{w0:'2027-01-05'}).reactions.FUT.support,null);
});

check('room to the next obstacle in the trade direction',()=>{
  let ce=walk([25040,25040]),pe=read(1,25040,'PE');
  assert.equal(badge(ce,/^Room/).text,'Room up 60 pts (10.0σ) to 25,100 · candidate');
  assert.equal(badge(pe,/^Room/).text,'Room down 40 pts (6.7σ) to 25,000 · candidate');
  assert.equal(ce.facts.record.room_pts,60);assert.equal(ce.facts.record.room_sigma,10);
  assert.equal(ce.facts.record.room_level,25100);assert.equal(ce.facts.record.room_status,'candidate');
  assert.equal(pe.facts.record.room_pts,40);assert.equal(pe.facts.record.room_level,25000);
  assert.equal(ce.facts.record.room_tested_pts,null);
  assert.deepEqual(ce.reactions.FUT.up,{level:25100,distance:60,sigma:10,tested:false,source:'round'});
  near(row(ce,25100)[4],60);near(row(ce,25100)[5],10);near(row(ce,25000)[5],40/6);
  // A nearer level takes over. A level price has reached is not ahead.
  ce=read(2,25040,'CE',{fut_hi:25048.5});
  assert.equal(badge(ce,/^Room/).text,'Room up 8.5 pts (1.4σ) to 25,049 · candidate');
  ce=read(3,25048.5,'CE',{fut_hi:25048.5});
  assert.equal(ce.facts.record.room_level,25100);near(ce.facts.record.room_pts,51.5);
  // A tested support is the room for a put, and says so.
  L.reset();walk(HOLD.slice(0,3));
  pe=read(3,25008,'PE');
  assert.equal(badge(pe,/^Room/).text,'Room down 8.0 pts (1.3σ) to 25,000 · tested');
  assert.equal(pe.facts.record.room_tested_pts,8);
  assert.equal(pe.reason,'The nearest tested futures support is 8.00 points away.');
  assert.equal(read(3,25008,'CE').reason,'The next futures barrier is an untested candidate at 25100.00, 92.00 points away.');
});

check('missing volatility leaves distances in points only',()=>{
  const r=walk([25040,25040],'CE',{domino:{}});
  assert.equal(badge(r,/^Room/).text,'Room up 60 pts to 25,100 · candidate');
  assert.equal(r.facts.record.sigma15,null);assert.equal(r.facts.record.room_sigma,null);
  assert.equal(r.facts.record.room_pts,60);
  assert.ok(ladder(r).rows.every(x=>x[5]===null&&x[4]>0));
  assert.match(ladder(r).note,/volatility unavailable, distances in points only · zone half-width 3\.00/);
  assert.equal(r.reactions.FUT.up.sigma,null);
});

check('a swing is unknown until two later 15 s buckets have closed',()=>{
  const lows=[25060,25055,25040,25055,25060,25060];
  let r;
  for(let i=0;i<=75;i++){
    r=read(i,lows[Math.floor(i/15)]);
    // The low printed from second 30 to 44. Nothing may use it before 75.
    if(i<75)assert.equal(row(r,25040),undefined,'second '+i);
  }
  assert.equal(row(r,25040)[2],'swing low');assert.equal(row(r,25040)[3],'10:01:15');
  assert.equal(row(r,25040)[11],'candidate');assert.equal(row(r,25040)[9],null);
  // Untested, it leaves after 900 s.
  for(let i=76;i<=975;i++){
    r=read(i,25060);
    if(i===974)assert.ok(row(r,25040));
  }
  assert.equal(row(r,25040),undefined);
});

check('open-interest walls and peaks are candidates only while the chain is current',()=>{
  const oi={spot:25030,fut:25040,chain_expiry:expiry,pressure:{chain_age:10,walls_up:[[25100,9e5]],walls_dn:[[24950,8e5]]},
    chain:[[24950,1e5,8e5,0,0],[25000,2e5,3e5,0,0],[25050,7e5,1e5,0,0],[25100,9e5,5e4,0,0]]};
  let r=walk([25040,25040],'CE',oi);
  // Index strikes move to the futures chart by the 10-point basis.
  assert.equal(row(r,25110)[2],'OI wall 25100 CE + call OI peak 25100');
  assert.equal(row(r,24960)[2],'OI wall 24950 PE + put OI peak 24950');
  assert.equal(row(r,25110)[11],'candidate');assert.equal(r.value,null);
  assert.doesNotMatch(ladder(r).note,/OI walls/);
  for(const bad of [{pressure:{...oi.pressure,chain_age:136}},{chain_expiry:day},{spot:undefined},
      {pressure:{...oi.pressure,chain_rejected:'old'}},{spot_range:{age:6}}]){
    r=read(2,25040,'CE',{...oi,...bad});
    assert.equal(row(r,25110),undefined);assert.equal(row(r,24960),undefined);
    L.reset();walk([25040,25040],'CE',oi);
  }
  r=read(2,25040,'CE',{...oi,pressure:{chain_age:136}});
  assert.match(ladder(r).note,/Not available now · OI walls/);
  assert.match(ladder(r).note,/prior-session high and low \(not published\)/);
});

const packet=(i,o={})=>({day,made:T+i,stream:'cash',anchors:{day,expiry,generation:0,previous:'2026-12-21',second:'2026-12-18',
  made:T+i,marks:{FUT:[25040,T+i]},options:{},future:{today:25030,previous:25075,second:24950,expiry,
    pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990}]},...o}});
check('AVWAP lines and resting depth become candidates, never scores',()=>{
  const depth=i=>({'NIFTY|FUT':{stamp:T+i,received:T+i,volume:1,
    bids:[[25039,5000,3],[25038.9,100,1],[25038.8,100,1],[25038.7,100,1],[25038.6,100,1]],
    asks:[[25040.1,100,1],[25040.2,100,1],[25040.3,100,1],[25040.4,100,1],[25040.5,100,1]]}});
  let r;
  for(let i=0;i<20;i++){
    w.niftyBreadth=[packet(i,{context:{depth:depth(i)}})];
    r=read(i,25040);
    // Twenty separate seconds of a large resting size are required first.
    if(i===18)assert.equal(row(r,25039),undefined);
  }
  assert.equal(row(r,25039)[2],'resting bids');assert.equal(row(r,25039)[3],'10:00:19');
  assert.equal(row(r,25030)[2],'AVWAP today');assert.equal(row(r,25075)[2],'AVWAP prior session');
  assert.equal(row(r,24950)[2],'AVWAP two sessions back');assert.equal(row(r,24990)[2],'AVWAP from swing');
  assert.equal(r.value,null);assert.ok(ladder(r).rows.every(x=>x[11]==='candidate'));
  assert.doesNotMatch(ladder(r).note,/AVWAP lines|futures depth/);
  // A line that has moved leaves the level it created.
  const moved=packet(20);moved.anchors.future.today=25010;
  w.niftyBreadth=[moved];r=read(20,25040);
  assert.equal(row(r,25030),undefined);assert.equal(row(r,25010)[2],'AVWAP today');
  assert.equal(row(r,25010)[3],'10:00:20');
  assert.match(ladder(r).note,/futures depth/);
  // A swing anchor confirmed after the present minute is not yet known.
  L.reset();
  const early=packet(0);early.anchors.future.pivots[0].known='10:03';
  w.niftyBreadth=[early];
  assert.equal(row(read(0,25040),24990),undefined);
});

check('a volume node needs five minutes of watched futures volume',()=>{
  let r,ttq=1000;
  for(let i=0;i<=305;i++){
    const px=25040+5*Math.min(5,Math.floor(i/50));
    ttq+=px===25050?100:10;
    r=read(i,px,'CE',{fut_book:{ttq}});
    if(i===299)assert.ok(!ladder(r).rows.some(x=>/volume node/.test(x[2])));
  }
  assert.equal(row(r,25050)[2],'volume node');assert.equal(row(r,25050)[11],'candidate');
  assert.doesNotMatch(ladder(r).note,/volume nodes/);
});

const band={CE:[25000,24950,24900,25050],PE:[25000,25050,25100,24950]};
check('premium retests score inside the band · a held strike outside it is shown unscored',()=>{
  const run=pos=>{
    L.reset();
    let out;
    [102,102,100.3,101.5].forEach((px,i)=>{
      const marks={};
      for(const rr of ['CE','PE'])for(const k of band[rr])if(rr==='CE')marks[k+'|'+rr]=[px,T+i];
      if(pos)marks[pos.strike+'|'+pos.rr]=[px,T+i];
      w.niftyBreadth=[packet(i,{marks})];
      const s=state(i,25040,{fut_ltp:undefined,pos});
      out={CE:L(s,'CE',{}).structure,PE:L(s,'PE',{}).structure};
    });
    return out;
  };
  const flat=run(null);
  // Four calls each hold once above ₹100: four of sixteen premium sides.
  near(flat.CE.quality,4*.5*.05*.5);near(flat.PE.value,-flat.CE.value);assert.ok(flat.CE.value>0);
  assert.match(flat.CE.scope,/^4\/8 fresh · 4 tested · No fut$/);
  assert.ok(badge(flat.CE,/^Futures price not fresh — levels paused$/));
  const t=flat.CE.facts.tables.find(x=>/^Option premium levels/.test(x.title));
  assert.equal(t.rows.length,4);assert.deepEqual(t.rows[0].slice(0,4),['25000 CE',101.5,100,'1 / 0']);
  near(t.rows[0][4],flat.CE.value);assert.equal(t.rows[0][5],null);
  for(const pos of [{rr:'CE',strike:25300,expiry},{rr:'PE',strike:24700,expiry}]){
    const held=run(pos),side=pos.rr;
    near(held[side].quality,flat[side].quality);near(held[side].value,flat[side].value);
    const rows=held[side].facts.tables.find(x=>/^Option premium levels/.test(x.title)).rows;
    assert.equal(rows.length,5);assert.equal(rows[4][0],pos.strike+' '+pos.rr+' · held, unscored');
    assert.equal(held[side].reactions[pos.strike+'|'+pos.rr].support.count,1);
  }
  // A contract from another expiry is never read as the held chart.
  const other=run({rr:'CE',strike:25300,expiry:'2027-01-05'});
  assert.equal(other.CE.reactions['25300|CE'],undefined);
});

check('missing futures and the cross-market reader keep their contracts',()=>{
  const r=L(state(0,25040,{fut_age:9}),'CE',{}).structure;
  assert.equal(r.value,null);assert.match(r.scope,/No fut/);assert.equal(r.reactions.FUT,undefined);
  assert.equal(r.reason,'Fresh option and futures prices are unavailable.');
  let z;
  [100.31,100.45,100.32,100.45].forEach((px,i)=>{z=L.cross(state(i,25040),'cash:X',T+i,px);});
  assert.deepEqual(Object.keys(z),['price','support','resistance']);
  assert.deepEqual(Object.keys(z.support),['level','count','strength']);
  assert.equal(z.support.count,1);assert.equal(z.resistance,null);
  assert.equal(L.cross(state(9,25040),'cash:X',T+3,100),null);   // older than five seconds
});

if(process.exitCode)console.error('FAILED');
else console.log('PASS '+passed+' support and resistance checks · candidates, retests, failures, gaps, room, sources');
