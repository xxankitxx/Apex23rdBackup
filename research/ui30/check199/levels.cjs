'use strict';
// Isolated Doc 198 checks. Constructed publications only, no market files.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:true},niftyBreadth:[]};
new Function('window',fs.readFileSync(path.join(__dirname,'../../../apex/static/insight-levels.js'),'utf8'))(w);
const L=w.ApexLevels,day='2026-12-24',expiry='2026-12-29';
const start=Date.parse(day+'T10:00:00+05:30')/1000;
const base=(sec,px,over={})=>({
  mode:'live',feed:'LIVE',health:{lag_s:0},blackout:{on:false,gaps_today:0},reconnects:0,
  w0:expiry,atm:25000,published_s:start+sec,fut_ltp:px,fut_age:.1,
  fut_trade_stamp_s:start+sec,fut_trade_age_s:0,
  now:new Date((start+sec+19800)*1000).toISOString().slice(0,19).replace('T',' '),...over
});
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,a+' != '+b);
let checks=0;
const check=(label,run)=>{L.reset();w.niftyBreadth=[];run();checks++;console.log('ok',label);};
const read=(sec,px,over={})=>{
  const s=base(sec,px,over);
  const [call,put]=['CE','PE'].map(side=>L(s,side,{}).structure);
  for(const r of [call,put]){
    const {remainingFor:f,remainingAgainst:a,quality:q}=r;
    assert.ok(f>=0&&f<=7.5&&a>=0&&a<=7.5);
    near(f+a,15*(1-q));
    const {missing,untested,shallow}=r.facts.gaps;
    assert.ok(missing>=0&&untested>=0&&shallow>=0);
    near(missing+untested+shallow,f+a);
    // Even a perfect completion of the missing slots cannot breach either half.
    const net=.15*q*(r.value??0);
    assert.ok(net+f<=7.5+1e-9&&net-a>=-7.5-1e-9);
  }
  near(call.quality,put.quality);
  near(call.remainingFor,put.remainingAgainst);
  near(call.remainingAgainst,put.remainingFor);
  if(call.value!==null)near(call.value,-put.value);
  else assert.equal(put.value,null);
  return call;
};
const hold=()=>[25010,25010,25002,25008].map((px,i)=>read(i,px)).at(-1);
check('Missing quotes and fresh untested quotes both remain directionless',()=>{
  const missing=read(0,null),untested=read(1,25010);
  assert.equal(missing.value,null);assert.equal(untested.value,null);
  assert.deepEqual(missing.facts.gaps,{missing:15,untested:0,shallow:0});
  near(untested.facts.gaps.missing,6);near(untested.facts.gaps.untested,9);
  near(untested.remainingFor,7.5);near(untested.remainingAgainst,7.5);
});
check('One futures support hold only fills the supporting half for a call',()=>{
  const r=hold();
  near(r.remainingFor,5.25);near(r.remainingAgainst,7.5);
  near(r.facts.gaps.untested,4.5);near(r.facts.gaps.shallow,2.25);
  near(r.value,r.reactions.FUT.support.strength);
  assert.equal(r.reactions.FUT.support.count,1);
  const dup=read(3,25008);near(dup.remainingFor,r.remainingFor);
  assert.equal(dup.reactions.FUT.support.count,1);
});
check('Futures resistance reverses the uncertainty without inventing support',()=>{
  const r=[25090,25090,25098,25092].map((px,i)=>read(i,px)).at(-1);
  assert.ok(r.value<0);near(r.remainingFor,7.5);near(r.remainingAgainst,5.25);
});
check('Prior AVWAP sessions can be missing while eight verified premium marks stay usable',()=>{
  let r;
  [102,102,100.3,101.5].forEach((px,i)=>{
    const marks={};
    for(const rr of ['CE','PE'])for(const delta of [0,1,2,-1]){
      const strike=25000+(rr==='CE'?-50:50)*delta;
      marks[strike+'|'+rr]=[rr==='CE'?px:102,start+i];
    }
    w.niftyBreadth=[{day,made:start+i,anchors:{day,made:start+i,generation:0,expiry,marks}}];
    r=read(i,null);
  });
  near(r.facts.gaps.missing,9);near(r.facts.gaps.untested,4.5);
  near(r.facts.gaps.shallow,.75);near(r.remainingFor,6.75);near(r.remainingAgainst,7.5);
  assert.ok(r.value>0);assert.equal(r.facts.record.premiums_tested,4);
  assert.equal(L(base(3,null),'CE',{}).anchor.value,null);
  assert.equal(read(4,null,{reconnects:1}).value,null);
  assert.equal(read(4,null,{w0:'2027-01-05'}).value,null);
  assert.equal(read(8,null).value,null);
});
check('A late print cannot erase or create a hold, and a genuine clock rewind cannot borrow it',()=>{
  const r=hold();
  const late=read(4,24970,{fut_trade_stamp_s:start+2,fut_trade_age_s:2});
  near(late.value,r.value);near(late.quality,r.quality);
  assert.equal(late.facts.continuity.late,1);assert.equal(late.reactions.FUT.price,25008);
  const earlier=read(2,25002);
  assert.equal(earlier.value,null);assert.equal(earlier.facts.continuity.cause,'clock rewind');
});
check('A late print during an interruption cannot settle the visit or discard existing holds',()=>{
  hold();L.interrupt();
  assert.equal(read(4,25010,{fut_trade_stamp_s:start+2,fut_trade_age_s:2}).value,null);
  const resumed=read(5,25010);
  assert.equal(resumed.facts.continuity.cause,'interruption');
  assert.equal(resumed.facts.continuity.at,36005);
  assert.equal(resumed.reactions.FUT.support.count,1);
});
check('The first publication starts the watch, so even a first-to-second quote gap counts',()=>{
  read(0,25010);
  const later=read(7,25010);
  assert.equal(later.facts.record.gaps,1);assert.equal(later.facts.record.watch_s,0);
});
check('Expiry, trading day and mode boundaries reset the trial independently',()=>{
  for (const over of [{w0:'2027-01-05'},{now:'2026-12-28 10:00:04'},{mode:'fixture'}]){
    L.reset();hold();
    const changed=read(4,25010,over);
    assert.equal(changed.value,null);assert.equal(changed.facts.continuity.cause,'session');
  }
});
check('The installed consolidated scorer uses the correct half on each side and keeps the original bounds',()=>{
  new Function('window',fs.readFileSync(path.join(__dirname,'../../../apex/static/insight-model.js'),'utf8'))(w);
  assert.equal(w.ApexSwitches.LEVEL_HISTORY_REPAIR,true);
  const other=Object.fromEntries(['anchor','stocks','flow','position','sellers'].map(k=>[k,{quality:1,value:0}]));
  const call=hold(),put=L(base(3,25008),'PE',{}).structure;
  for(const structure of [call,put]){
    const a=w.ApexEvidence.assess({...other,structure},true,true);
    near(a.directionLo,a.net-structure.remainingAgainst);
    near(a.directionHi,a.net+structure.remainingFor);
    near(a.hi-a.net,12.75);near(a.net-a.lo,12.75);
    assert.equal(a.grade,'Mixed');
  }
});
console.log(checks+' checks passed');
