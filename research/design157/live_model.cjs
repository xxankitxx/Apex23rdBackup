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
  now:'2026-12-21 09:36:00',published_s:t,mode:'live',champion:'conductor',feed:'LIVE',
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
approx(high.coverage,81.3632);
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
console.log('Integrated synthetic six-factor readings reached '+high.coverage.toFixed(3)+' covered points. Insufficient bid size withheld the score.');
module.exports={market,trade,sideWatch:real.apexSideWatch,anchorReport};
