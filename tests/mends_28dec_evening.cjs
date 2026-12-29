'use strict';
// 28 Dec 2026, evening: the mends made after the audit of docs 215 to 220. Hand-built readings only.
// No recorded data, no timers, no network, no engine.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const f of ['insight-flows','insight-levels','insight-research','sr-history','sr-paper'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/'+f+'.js'),'utf8'))(w);
const day='2026-12-28',expiry='2026-12-29',base=Date.parse(day+'T10:15:00+05:30')/1000;
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
let passed=0;
const test=(name,f)=>{f();passed++;console.log('PASS '+name);};
function rig(){
  const h=w.ApexSRHistory.create(), b=w.ApexSRPaper.create(settings);
  b.reset(day);
  function see(i,value,quality=.5,bid=99){
    const t=base+i,ask=bid+1,qty=2000,age=.1;
    const d={stamp:t-age,received:t-age,bids:[[bid,qty]],asks:[[ask,qty]]};
    w.niftyBreadth=[{day,made:t-.05,anchors:{day,expiry,generation:0,made:t-.05,context:{depth:{'25000|CE':d}}}}];
    const hero={strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:age,depth_age_s:age,depth_bid:bid,depth_bqty:qty};
    const s={mode:'live',feed:'LIVE',phase:'CTS',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
      w0:expiry,health:{lag_s:0},heroes:[hero],lot_size:65,slice_limit:1755,atm:25000,
      fut_ltp:25000+i,fut_age:.1,fut_trade_stamp_s:t-.1,fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},
      published_s:t,reconnects:0,book:{capital_exact:1},pos:{key:'unrelated',qty:1}};
    const r={id:'structure',budget:15,value,quality,points:15*quality*value/100};
    h.observe(s,{side:'CE',at:t,rows:[null,null,null,null,r]});
    b.observe(s,h.snapshot(),false);
    return {ranks:h.snapshot(),book:b.snapshot()};
  }
  return {see,h,b};
}

test('a reading on under a fifth of the evidence is never ranked, however large (28 Dec: +68 on 1.9 %)',()=>{
  const {see}=rig();
  let x=see(0,68,.019);
  assert.equal(x.ranks.support.length,0);
  x=see(1,56,.19);
  assert.equal(x.ranks.support.length,0);
  x=see(2,31,.2);
  assert.deepEqual(x.ranks.support.map(p=>p.value),[31]);
  x=see(3,-62,.012);
  assert.equal(x.ranks.resistance.length,0);
  // the header's current reading is still carried, whatever its coverage
  assert.equal(x.ranks.last,base+3);
});

test('a snapshot with thin-evidence readings left out still restores after a restart',()=>{
  const {see}=rig();
  see(0,68,.019);see(1,31,.5);see(2,40,.5);
  const saved=JSON.parse(JSON.stringify(see(3,75,.05).ranks));
  const again=w.ApexSRHistory.create();
  const s={mode:'live',feed:'LIVE',phase:'CTS',now:day+' 10:15:04',w0:expiry,published_s:base+4};
  assert.ok(again.restore(saved,s));
  assert.deepEqual(again.snapshot().support.map(p=>p.value),[40,31]);
});

test('the paper book does not arm until five scores stand on that side, and then only on one that enters them',()=>{
  const {see}=rig();
  see(0,40);
  let x=see(1,.02);                                   // was: armed and bought a CALL on +0.02
  assert.equal(x.book.arm,null);
  assert.equal(x.book.pos,null);
  for(let k=0;k<2;k++)x=see(2+k,41+k);                // four stand: 40, 0.02, 41, 42
  assert.equal(x.book.arm,null);
  x=see(5,.01);                                       // the fifth, and the weakest of them: it beat nothing
  assert.equal(x.book.arm,null);
  x=see(6,.005);                                      // weaker than all five: not an insertion
  assert.equal(x.book.arm,null);
  x=see(7,55);
  assert.equal(x.book.arm.rr,'CE');
  assert.equal(x.book.arm.score,55);
});

test('every distinct warning of the day is kept (newest three), not only the first',()=>{
  const src=fs.readFileSync(path.join(__dirname,'../apex/static/sr-paper.js'),'utf8');
  const body=src.slice(src.indexOf('function warn(msg){'),src.indexOf('function validBuy('));
  const x={warning:''};
  const warn=new Function('x',body+';return warn;')(x);
  warn('Exit delayed');warn('Exit delayed');
  assert.equal(x.warning,'Exit delayed');
  warn('Observation gap while holding');warn('Unresolved holding at session close');warn('Fourth');
  assert.equal(x.warning,'Observation gap while holding | Unresolved holding at session close | Fourth');
});

test('the observer can be started without the paper book, and a bad setting cannot stop the observer',()=>{
  const py=fs.readFileSync(path.join(__dirname,'../apex/evidence_recorder.py'),'utf8');
  assert.match(py,/APEX_SR_PAPER_ON", "1"\)\.strip\(\) != "0"/);
  // The two closing receipts now refresh the paired cards. Check actual
  // rows and sample counts instead of relying on the spelling of a guard.
  const {rig}=require('./observer187.cjs');
  for(const env of [{},{APEX_SR_PAPER:'invalid'}]){
    const r=rig({env});
    try{
      r.send(2,0);
      r.send(4,1,{phase:'CLOSED',feed:'DONE'});
      assert.equal(r.rows().length,1,'the close alone adds no row to the day record');
      assert.equal(r.read().analysis.counts.n,1);
      assert.equal(r.read().srPaper,undefined);
      assert.equal(r.read().srPaperWeighted,undefined);
    }finally{r.stop();}
  }
});

console.log(`PASS ${passed} evening mends of 28 Dec`);
