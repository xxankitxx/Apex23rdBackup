'use strict';
// Isolated tests of shipped browser code. Synthetic data only, no HTTP or engine.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const src = path.join(__dirname, '../../apex/static');
const load = (name,w) => {
  const file=path.join(src, 'insight-' + name + '.js');
  vm.runInNewContext(fs.readFileSync(file,'utf8'),{window:w},{filename:file});
};
const design = fs.readFileSync(path.join(__dirname, '../../output/design/Apex_Seven_Ideas.html'),'utf8');
const reference = vm.runInNewContext(design.match(/<script id="model">([\s\S]*?)<\/script>/)[1] + '\n;assess');
const w = {};
load('model', w);
const {assess, create}=w.ApexEvidence;
const names=['anchor','stocks','flow','position','structure','sellers'];
const full=Array(6).fill(1);
const six=n=>Array(6).fill(n);
const approx=(x,y)=>assert.ok(Number.isFinite(x) && Math.abs(x-y)<1e-8, x+' vs '+y);
const raw=(v,q)=>Object.fromEntries(names.map((id,i)=>[id,{value:v[i],quality:q[i]}]));
let cases=0;
function check(values,q=full,essential=true,pending=false){
  const a=assess(raw(values,q),essential,pending);
  const b=reference(values,q,{essential,pending});
  for(const k of ['score','coverage','grade','lo','hi','contested','p','n','conflict']){
    if(typeof b[k]==='number') approx(a[k],b[k]); else assert.equal(a[k],b[k]);
  }
  for(let j=0;j<6;j++) approx(a.rows[j].points,b.points[j]);
  cases++;
}
const configured=[.9,.6136,1,1,.8,1];
for(let i=0;i<729;i++){
  const v=names.map((_,j)=>100*(Math.floor(i/3**j)%3-1));
  check(v);
  check(v,configured);
}
for(const sign of [1,-1]){
  const a=[80,70,-80,50,60,50].map(x=>sign*x);
  check(a);
  check(a,[1,1,0,1,1,1]);
  check(a,full,false);
  check(six(sign*100),full,true,true);
  check([100,100,0,0,0,0].map(x=>sign*x));
  check([100,99.95,0,0,0,0].map(x=>sign*x));
  check([100,100,70,-100,-20,0].map(x=>sign*x),[1,1,1,1,1,.375]);
  check(six(sign*100),[1,0,1,1,1,.375]);
  check(six(sign*100),[1,0,1,1,1,.37375]);
}
for(const wrong of [false,0,null,undefined,NaN,-1,1.01,'1']){
  const sample=raw(six(100),full); sample.flow.quality=wrong;
  assert.equal(assess(sample,true,false).score,null);
}
for(const wrong of [true,null,undefined,NaN,-101,101,Infinity,'1']){
  const sample=raw(six(100),full); sample.flow.value=wrong;
  assert.equal(assess(sample,true,false).score,null);
}
const configMax=assess(raw(six(100),configured),true,false);
approx(configMax.coverage,87.772);
assert.equal(configMax.grade,'Well supported');
const noAnchor=assess(raw(six(100),[0,...configured.slice(1)]),true,false);
approx(noAnchor.coverage,74.272);
assert.equal(noAnchor.score,null);
console.log('Model agrees with the approved design on '+cases+' score cases.');

// Synthetic factor adapters isolate the entry journal from price formation.
const disk=new Map();
w.sessionStorage={setItem:(k,v)=>disk.set(k,v),getItem:k=>disk.get(k)};
const factor=(s,side)=>({value:(side==='CE'?1:-1)*s.evidence,quality:1,pending:false,detail:s.note});
w.ApexLevels=(s,side)=>({anchor:factor(s,side),structure:factor(s,side)});
w.ApexStocks=factor;
w.ApexFlows=(s,side,aux)=>({flow:{...factor(s,side),strike:aux.strike,essential:aux.qty<=1000},
  position:factor(s,side),sellers:factor(s,side)});
const expiry='2026-12-22';
const strikes=[24900,24950,25000,25050,25100];
const key=(rr,k)=>['NIFTY','OPT',expiry,k,rr].join('|');
const frame=(t,over={})=>({
  now:'2026-12-21 09:36:00',published_s:t,mode:'live',champion:'conductor',feed:'LIVE',health:{lag_s:0},
  reconnects:0,blackout:{on:false,gaps_today:0},w0:expiry,evidence:100,note:'before trigger',
  atm:25000,lot_size:65,book:{capital:100000},heroes:strikes.flatMap(strike=>['CE','PE'].map(rr=>({rr,strike,ask:100}))),
  trades:[],...over
});
const trade=(t,rr='CE',strike=24900,src='noise_brk')=>({
  t_in:t+.1,trigger_t:t,time_in:'09:36:00',rr,strike,key:key(rr,strike),src,qty:650
});
const call=trade(101);
const put=trade(101,'PE',25100);
function cycle(){
  disk.clear();
  const m=create();
  const stream=(t,over={},side='PE',strike=25050)=>m.next(frame(t,over),side,strike);
  return {m,stream};
}
{
  const boundary=assess(raw(six(100),[.9,.615,1,.7,.48,.45]),true,false);
  assert.equal(boundary.coverage,75);
  assert.notEqual(boundary.score,null);
  const {stream}=cycle(), policy={features:['entry','pressure'],policy:'summit'};
  const s=frame(1000);s.heroes.forEach(h=>h.ask=4.91);
  for(let i=0;i<15;i++){
    const r=stream(1000+i*.03,{conductor:policy,heroes:s.heroes,book:{capital:3191.5}});
    assert.equal(r.current.qty,650);
  }
  const p=trade(1000.05);
  const r=stream(1000.5,{conductor:policy,pos:p});
  assert.ok(r.reviews[0].entry);
  assert.equal(stream(1000.6,{conductor:policy,pos:{...p,adjustment:true}}).reviews.length,0);
  assert.equal(stream(1000.7,{conductor:{features:['entry'],policy:'summit'},pos:p}).reviews[0].entry,undefined);
}
function runJournal(){
  const {stream}=cycle();
  stream(100,{evidence:-25});
  stream(100.9);
  stream(101.01,{evidence:-100,note:'after trigger'});
  const first=stream(101.4,{pos:call,evidence:-100,note:'holding'});
  assert.equal(first.current.side,'CE');
  assert.equal(first.current.strike,24900);
  assert.equal(first.current.qty,650);
  assert.equal(first.current.grade,'Poorly supported');
  const frozen=first.reviews[0].entry;
  assert.equal(frozen.grade,'Well supported');
  assert.equal(frozen.at,100.9);
  approx(frozen.lead,.1);
  assert.match(frozen.text,/before trigger/);
  assert.equal(frozen.qty,975); // estimate based on prior ask, independent of the later fill
  for(const pnl_rs of [2000,-2000,0]){
    const closed=stream(102,{trades:[{...call,pnl_rs}],evidence:-40});
    assert.deepEqual(closed.reviews[0].entry,frozen);
    assert.equal(closed.reviews[0].held,false);
  }
  const restored=create().next(frame(104,{trades:[call]}),'CE');
  assert.equal(restored.reviews[0].entry.text,frozen.text);
  assert.equal(create().next(frame(104,{champion:'other',trades:[call]}),'CE').reviews[0].entry,undefined);
  assert.equal(create().next(frame(104,{mode:'sim',trades:[call]}),'CE').reviews[0].entry,undefined);
  assert.equal(create().next(frame(104,{trades:[{...call,src:'other'}]}),'CE').reviews[0].entry,undefined);
  assert.equal(create().next(frame(104,{trades:[trade(102)]}),'CE').reviews[0].entry,undefined);
  assert.equal(create().next(frame(104,{trades:[{...call,t_in:102}]}),'CE').reviews[0].entry,undefined);
  assert.equal(create().next(frame(104,{trades:[put]}),'CE').reviews[0].entry,undefined);
}
runJournal();
{
  const {stream}=cycle();
  stream(100.8,{},'CE');
  const q=stream(101.5,{pos:put,evidence:-100},'CE');
  assert.equal(q.reviews[0].entry.grade,'Poorly supported');
  assert.equal(q.current.grade,'Well supported');
  assert.equal(q.other,null);
  const reused=trade(103,'PE',25100,'apex_edge');
  stream(102.7,{evidence:-90,trades:[put]});
  const again=stream(103.5,{pos:reused,trades:[put]});
  assert.equal(again.reviews[0].entry.grade,'Well supported');
  assert.equal(again.reviews[1].entry.grade,'Poorly supported');
}
for(const invalid of [
  {...call,trigger_t:undefined},{...call,t_in:100},{...call,trigger_t:101.3},
  {...call,rr:'PE'},{...call,strike:25100},{...call,key:'other'},trade(101,'CE',23300)
]){
  const {stream}=cycle();
  stream(100.9);
  assert.equal(stream(101.5,{pos:invalid}).reviews[0].entry,undefined);
}
for(const times of [[],[99.74],[101.01],[100.7,97.9]]){
  const {stream}=cycle();
  for(const t of times) stream(t);
  assert.equal(stream(101.5,{pos:call}).reviews[0].entry,undefined);
}
{
  const {stream,m}=cycle();
  stream(100.9); m.reset();
  assert.equal(stream(101.5,{pos:call}).reviews[0].entry,undefined);
}
{
  const {stream}=cycle();
  stream(100.9);
  const r=stream(101.5,{trades:[call]});
  assert.equal(r.reviews[0].entry.grade,'Well supported'); // closed between publications
}
{
  const {stream}=cycle();
  stream(100.9);
  stream(101.3,{pos:call});
  assert.equal(stream(101.8,{pos:trade(101.6),trades:[call]}).reviews[0].entry,undefined,
    'a trade preceding this trigger invalidated the previous flat account sample');
}
for(const gap of [{reconnects:1},{blackout:{on:false,gaps_today:1}},{w0:'2026-12-29'},
  {now:'2026-12-22 09:36:00'},{champion:'trial_entry'}]){
  const {stream}=cycle();
  stream(100.9);
  assert.equal(stream(101.5,{pos:call,...gap}).reviews[0].entry,undefined,'stream or session changed after the candidate');
}
{
  const {stream}=cycle();
  const provider=w.ApexLevels;
  try {
    w.ApexLevels=()=>{throw new Error('missing SIDE WATCH script');};
    const missing=stream(101.2).current;
    assert.equal(missing.score,null);
    assert.equal(missing.rows[0].value,null);
    assert.equal(missing.rows[1].value,-100);
  } finally {w.ApexLevels=provider;}
  w.sessionStorage.setItem=()=>{throw new Error('storage disabled');};
  stream(102);
  const filled=trade(102.5);
  assert.equal(stream(102.9,{pos:filled}).reviews[0].entry.grade,'Well supported');
  assert.equal(stream(104,{trades:[filled]}).reviews[0].entry.grade,'Well supported');
}
console.log('Journal timing, side, source, strike, account, expiry, stale and restart checks passed.');

// Load all four shipped modules together, including per-contract entry snapshots.
// This is a constructed movement pattern to exercise reachability, not a trading result.
const real={};
for(const name of ['levels','flows','stocks','model']) load(name,real);
function bar(t,close,bounce=false){
  return {t,close,high:close,line:100,below:close<100,stayed_below:close<100,stayed_above:close>100,bounce};
}
const CE={strike:24900,want:24900,side:'CE',line:100,today:101,px:109,prior:bar('09:30',105),latest:bar('09:30',105),
  five:bar('09:35',108,true),one:bar('09:36',109)};
const PE={strike:25100,want:25100,side:'PE',line:100,today:99,px:95,prior:bar('09:30',95),latest:bar('09:30',95),
  five:bar('09:35',95),one:bar('09:36',95)};
real.apexSideWatch={ok:true,day:'2026-12-21',t:'09:36',expiry,asof:'2026-12-18',made:1090,call:CE,put:PE,
  samples:{CE,PE,t:'09:36'}};
const weights=[10.38,9.05,7.58,5.1,4.2,3.79,3.37,3.35,2.93,2.52,2.52,2.52,2.20,1.85];
function market(i){
  const s=frame(1000+i,{now:new Date(Date.UTC(2026,11,21,9,34,30+i)).toISOString().slice(0,19).replace('T',' ')});
  const d=i>=90 ? 1 : 0;
  for(const h of s.heroes){
    const shift=h.rr==='CE'?d:-d;
    Object.assign(h,{ttq:1000+Math.floor(i)*65,age_s:.1,depth_age_s:.1,iv:15+(h.strike===25050 && h.rr==='CE'?d*3:0),vega:3,
      depth_bid:99.9+shift,depth_bqty:2000,bid:99.9+shift,ask:100+shift,imb_q:shift,imb_o:shift,sbo:5+shift,sso:5-shift,bqty:2000,aqty:2000});
  }
  Object.assign(s,{
    fut_age:.1,fut_trade_age_s:.1,greek_age_s:.1,
    fut_ltp:[25050,25050,25031,25037,25069,25062][i%6],fut_hi:25070,fut_lo:25030,fut_prev:25000,
    domino:{sigma15:4},fut_bid:25049.9+d,fut_ask:25050+d,fut_depth_age_s:.1,
    fut_book:{ttq:1000+Math.floor(i)*65,imb_q:d,imb_o:d,sbo:5+d,sso:5-d},
    chain_expiry:expiry,chain_stamp_s:1000+i-i%90,pressure:{chain_age:i%90},chain:Array.from({length:21},(_,j)=>[24500+j*50,1000,1000+500*d]),
    eq:weights.map((wn,id)=>({id,wn,wtag:id<10?'exact':'estimate',sym:'S'+id,age_s:.1,ltp:100+d}))
  });
  return s;
}
const live=real.ApexEvidence.create();
for(let i=0;i<90;++i) live.next(market(i),'CE',24900);
const anchorReport=require('./live_avwap.cjs').observer(market(90));
anchorReport.anchors.swings.rows['25000|CE'].timing.bounce=false;
real.niftyBreadth=[anchorReport];
const high=live.next(market(90),'CE',24900).current;
// docs 183 E-02 (docs 184). Was approx(high.coverage,81.3632): five rows cover 72.3632 and support and
// resistance covered a flat 9. Since 23 Dec each completed hold fades with its own age (e-folding 900 s),
// so the 9 is derived here from the exact times instead of widening the tolerance. market(i) is second i
// from 09:34:30. The futures path repeats every six seconds: 25030 is held at seconds 3, 9, ... and 25070
// at 5, 11, ... A level keeps its last twelve holds: seconds 21..87 and 23..89. This reading is second 90.
const evidenceDepth=first=>1-Math.pow(.5,Array.from({length:12},(_,j)=>Math.exp(-(90-first-6*j)/900)).reduce((a,b)=>a+b,0));
const structureShare=.5*.6*(evidenceDepth(21)+evidenceDepth(23));
{
  const f=high.rows[4].reactions.FUT;
  assert.deepEqual([f.support.level,f.support.count,f.support.known,f.support.last],[25030,12,34470+21,34470+87]);
  assert.deepEqual([f.resistance.level,f.resistance.count,f.resistance.known,f.resistance.last],[25070,12,34470+23,34470+89]);
  approx(high.rows[4].quality,structureShare);
  approx(high.rows.reduce((sum,r,i)=>i===4?sum:sum+r.quality*r.budget,0),72.3632);
}
approx(high.coverage,72.3632+15*structureShare);
approx(high.coverage,81.36018864777061);
approx(high.rows[0].points,14);
assert.match(high.text,/8\/8.*Nifty futures.*24900 CE/);
assert.equal(high.grade,'Well supported');
const against=live.next(market(90),'PE',25100).current;
assert.equal(against.grade,'Poorly supported');
const atm=live.next(market(90),'CE',25000).current;
approx(atm.coverage,high.coverage);
approx(atm.rows[0].points,high.rows[0].points);
assert.equal(atm.grade,'Mixed');
assert.equal(atm.pending,true);
const p=market(91);
p.pos=trade(1090.5);
real.niftyBreadth=[require('./live_avwap.cjs').observer(p)];
real.niftyBreadth[0].anchors.marks.FUT[0]=24940;
p.heroes.find(r=>r.rr==='CE'&&r.strike===24900).bqty=1;
const short=live.next(p,'CE');
assert.equal(short.current.score,null);
assert.equal(short.current.essential,false);
assert.equal(short.reviews[0].entry.grade,'Well supported');
assert.match(short.reviews[0].entry.text,/25060.00/);
assert.match(short.current.text,/24940.00/);
const gap=market(92);
gap.blackout.on=true;
assert.equal(live.next(gap,'CE',24900).current.score,null);
// docs 183 E-02: retention AND invalidation through the shared model, not the module alone.
{
  const fut=r=>r.current.rows[4].reactions?.FUT;
  const step=(i,px,o={})=>{const s=market(i);s.fut_ltp=px;Object.assign(s,o);return live.next(s,'CE',24900);};
  // Retention: the first fresh reading after the blackout still holds both levels with their dated tests.
  let f=fut(step(93,25050));
  assert.deepEqual([f.support.level,f.support.count,f.support.last],[25030,12,34470+87]);
  assert.deepEqual([f.resistance.level,f.resistance.count,f.resistance.last],[25070,12,34470+89]);
  // Invalidation: a visit to 25030 opens, a blackout follows, and the escape seen after it settles nothing.
  step(94,25050);step(95,25031);
  step(96,25031,{blackout:{on:true,gaps_today:0}});
  f=fut(step(97,25037));
  assert.equal(f.support.last,34470+87);
  // The same visit and escape with no interruption between them is a thirteenth hold.
  step(98,25050);step(99,25031);
  f=fut(step(100,25037));
  assert.equal(f.support.last,34470+100);
}
console.log('Integrated synthetic six-factor readings reached '+high.coverage.toFixed(3)+' covered points. Insufficient bid size withheld the score.');
module.exports={market,trade,sideWatch:real.apexSideWatch,anchorReport};

// docs/184 second pass (183 §8.A: "record the first numeric and first qualified reading after each case").
// The same six-factor stream, unbroken and broken at second 95 in four ways, all through the real modules and the
// shared calculator. Stock prices in this fixture are main-feed quotes, the slowest case (60 s); candle ends
// return sooner (tests/ideas184_stocks.cjs). The AVWAP report is rebuilt each second from that second's state.
{
  const QUALIFIED=75,BREAK=95;
  const run=kind=>{
    const c=real.ApexEvidence.create(),out=new Map();
    real.niftyBreadth=undefined;
    for(let i=0;i<90;++i) c.next(market(i),'CE',24900);
    for(let i=90;i<=200;++i){
      const s=market(i);
      if(kind==='reconnect' && i>=BREAK) s.reconnects=(s.reconnects||0)+1;
      if(kind==='counted gap' && i>=BREAK) s.blackout={on:false,gaps_today:1};
      if(kind==='silence' && i>=BREAK && i<BREAK+5) continue;
      if(kind==='blackout' && i>=BREAK && i<BREAK+5) s.blackout={on:true,gaps_today:0};
      const report=require('./live_avwap.cjs').observer(s);
      report.anchors.swings.rows['25000|CE'].timing.bounce=false;
      real.niftyBreadth=[report];
      const a=c.next(s,'CE',24900).current;
      out.set(i,{coverage:a.coverage,numeric:a.rows.map(r=>r.value!==null),score:a.score});
    }
    return out;
  };
  const base=run('none');
  assert.ok(base.get(BREAK).coverage>=QUALIFIED && base.get(BREAK).numeric.every(Boolean),'the unbroken stream is qualified at the break');
  const table=[];
  for(const [kind,resume] of [['reconnect',95],['counted gap',95],['silence',100],['blackout',100]]){
    const got=run(kind),after=[...got].filter(([i])=>i>=resume);
    const firstRow=j=>(after.find(([,a])=>a.numeric[j])||[])[0];
    const rows=names.map((_,j)=>firstRow(j));
    const all=(after.find(([,a])=>a.numeric.every(Boolean))||[])[0];
    const qualified=(after.find(([,a])=>a.coverage>=QUALIFIED)||[])[0];
    // kept evidence: OI and support/resistance are numeric on the first publication after the break
    assert.equal(rows[3],resume,kind+': open interest returns at once');
    assert.equal(rows[4],resume,kind+': support and resistance returns at once');
    assert.equal(rows[0],resume,kind+': AVWAP returns at once (it reads the current report)');
    // windows that must not be bridged: queue 10 s, stocks (main-feed quotes) and sellers 60 s
    assert.equal(rows[2],resume+10,kind+': queue response needs a fresh 10 s window');
    assert.equal(rows[1],resume+60,kind+': a main-feed stock quote never pairs across the break');
    assert.equal(rows[5],resume+60,kind+': seller IV needs a fresh 60 s window');
    assert.equal(all,resume+60,kind+': all six numeric 60 s after the first publication behind the break');
    // nothing is invented meanwhile, and once whole the reading is the unbroken stream's reading
    for(const [i,a] of after){
      assert.ok(a.coverage<=base.get(i).coverage+1e-9,kind+' second '+i+': never more covered than the unbroken stream');
      if(i<all) assert.ok(a.coverage<QUALIFIED && a.score===null,kind+' second '+i+': not qualified while windows refill');
      // not exactly equal: a level visit that was open at the break is never settled, so support and
      // resistance can stand one hold short (about 0.00001 of a point here). Never above the unbroken stream.
      else assert.ok(base.get(i).coverage-a.coverage<1e-3,kind+' second '+i+': '+a.coverage+' vs unbroken '+base.get(i).coverage);
    }
    if(kind==='blackout') for(let i=BREAK;i<resume;++i) assert.equal(got.get(i).coverage,0,'nothing scored while dark');
    const expectQ=([...base].find(([i,a])=>i>=all && a.coverage>=QUALIFIED)||[])[0];
    assert.equal(qualified,expectQ,kind+': first qualified reading is the first one the unbroken stream itself qualifies at');
    table.push(kind+': numeric by row +'+rows.map(x=>x-resume).join('/')+' s, all six +'+(all-resume)+' s, qualified '+(qualified===undefined?'not again in this fixture (the unbroken stream is under 75 by then too)':'+'+(qualified-resume)+' s'));
  }
  console.log('After a break at second 95 (rows AVWAP/stocks/queue/OI/S-R/sellers): '+table.join('; ')+'.');
}
