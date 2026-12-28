'use strict';
// Constructed quotes and sampled chart summaries only. No broker or tape access.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
function observer(s){
  const day=s.now.slice(0,10),made=s.published_s;
  const marks={FUT:[25060,made-.2]},options={},rows={};
  for(const rr of ['CE','PE'])for(const step of [0,1,2,-1]){
    const k=s.atm+step*(rr==='CE'?-50:50),key=k+'|'+rr,call=rr==='CE';
    marks[key]=[call?109:95,made-.2];
    options[key]=[101,100,99];
    rows[key]={minutes:21,pivots:[{kind:'high',t:'09:20',known:'09:23',line:104},
      {kind:'low',t:'09:25',known:'09:28',line:97}],
      timing:{latest:!call,prior:!call,bounce:call,follow:call}};
  }
  return {day,made,anchors:{day,made,expiry:s.w0,previous:'2026-12-18',second:'2026-12-17',
    marks,options,generation:s.reconnects,swings:{through:'09:36',rows},
    future:{expiry:'2026-12-29',today:25000,previous:24995,second:24990,pivots:[
      {kind:'high',start:'09:22',known:'09:25',line:25030},
      {kind:'low',start:'09:26',known:'09:29',line:24975}]}}};
}
module.exports={observer};
if(require.main===module){
  const w={};
  for(const name of ['levels','model']){
    const p=path.join(__dirname,'../../apex/static/insight-'+name+'.js');
    vm.runInNewContext(fs.readFileSync(p,'utf8'),{window:w},{filename:p});
  }
  const s={now:'2026-12-21 09:36:00',published_s:1090,w0:'2026-12-22',mode:'live',feed:'LIVE',
    reconnects:0,atm:25000,blackout:{on:false},fut_age:.1,fut_trade_age_s:.2,fut_ltp:25060};
  const read=(b=observer(s),side='CE',state=s,k=25000,aux={})=>{
    w.niftyBreadth=[b];
    return w.ApexLevels(state,side,aux).anchor.forStrike?.(k);
  };
  const points=(...args)=>{const r=read(...args);return r?.value==null?null:r.value*r.quality*15/100;};
  const close=(x,y)=>assert.ok(Math.abs(x-y)<1e-8, x+' vs '+y);
  const all=observer(s);
  close(points(all),15);close(points(all,'PE'),-15);
  assert.equal(read(all).pending,false);
  const otherFive=Object.fromEntries(['stocks','flow','position','structure','sellers'].map(name=>[name,{value:100,quality:1}]));
  const conflict=w.ApexEvidence.assess({...otherFive,anchor:read(all,'PE')},true,false);
  assert.equal(conflict.grade,'Mixed');
  close(conflict.score,70);
  assert.equal(conflict.counter,true);
  const noSwings=observer(s);
  for(const row of Object.values(noSwings.anchors.swings.rows)) row.pivots=[];
  noSwings.anchors.future.pivots=[];
  close(points(noSwings),9.5);close(read(noSwings).quality,9.5/15);
  const noPrior=observer(s);
  for(const lines of Object.values(noPrior.anchors.options)) {lines[1]=null;lines[2]=null;}
  close(points(noPrior),11);
  assert.equal(read(noPrior).pending,true);
  for(const k of [24900,24950,25000,25050]){
    assert.equal(read(all,'CE',s,k).pending,false);
    close(points(all,'CE',s,k),15);
  }
  assert.equal(read(all,'CE',s,25100).pending,true);
  close(points(all,'CE',s,25100),15);
  const keys=Object.keys(all.anchors.options);
  for(const key of keys){
    const b=observer(s);
    b.anchors.marks[key][0]=key.endsWith('CE')?95:109;
    close(points(b),12); // -2 for reversing one leg, -1 for breaking its sequence
    close(points(b,'PE'),-12);
    delete b.anchors.marks[key];
    close(points(b),13);close(read(b).quality,13/15);
    assert.equal(read(b).scope,'7/8 · Fut');
    const stale=observer(s);
    stale.anchors.marks[key][1]-=6;
    close(points(stale),13);
    stale.anchors.marks[key][1]=s.published_s+1;
    close(points(stale),13);
  }
  const duplicate=observer(s);
  duplicate.anchors.options['25000|CE']=[100,100,100];
  duplicate.anchors.swings.rows['25000|CE'].pivots.push(...duplicate.anchors.swings.rows['25000|CE'].pivots);
  duplicate.anchors.future.pivots.push(...duplicate.anchors.future.pivots);
  duplicate.anchors.options['25100|CE']=[40,50,60];
  duplicate.anchors.marks['25100|CE']=[80,1089];
  close(points(duplicate),15);
  duplicate.anchors.swings.rows['25000|CE'].pivots.forEach(p=>p.line=100);
  close(points(duplicate),14.5);
  const equal=observer(s);
  for(const key of keys) equal.anchors.marks[key][0]=109;
  close(points(equal),3); // broad inflation in both premiums cancels
  const against=observer(s);
  against.anchors.marks.FUT[0]=24940;
  close(points(against),9);
  assert.equal(read(against).pending,true);
  assert.match(read(against).reason,/opposite directions/);
  const split=w.ApexEvidence.assess({anchor:read(against)},false,true);
  close(split.p,12);close(split.n,3);close(split.coverage,15);
  assert.ok(split.p+split.n<=15);
  const noFuture=observer(s);
  delete noFuture.anchors.marks.FUT;
  close(points(noFuture),12);close(read(noFuture).quality,.8);
  assert.equal(read(noFuture).pending,true);
  const partial=observer(s);
  delete partial.anchors.swings.rows['25000|CE'].timing;
  close(points(partial),14);assert.equal(read(partial).pending,true);
  assert.equal(read(partial,'CE',s,24950).pending,false);
  const directed=observer(s), pair=directed.anchors.swings.rows;
  pair['25000|PE'].timing.follow=null;
  pair['25000|CE'].timing.latest=null;
  close(points(directed),15);
  close(points(directed,'PE'),-15);
  assert.equal(read(directed).pending,false);
  pair['25000|PE'].timing.prior=null;
  close(points(directed),14);
  close(read(directed).quality,14/15);
  assert.equal(read(directed).pending,true);
  for(const field of ['latest','prior','bounce','follow']){
    const b=observer(s);
    b.anchors.swings.rows[['latest','prior'].includes(field)?'25000|PE':'25000|CE'].timing[field]=false;
    close(points(b),14);
    assert.equal(read(b).pending,true);
    assert.equal(read(b).quality,1);
  }
  const changed=observer(s);
  changed.anchors.generation=1;
  assert.equal(points(changed),null);
  changed.anchors.generation=0;
  changed.anchors.expiry='2026-12-29';
  close(points(changed),3);
  assert.equal(points(all,'CE',{...s,pos:{rr:'CE',strike:25000,expiry:'2026-12-29'}}),null);
  assert.equal(points(all,'CE',{...s,published_s:1096}),null);
  const other=observer(s);
  other.anchors.future.expiry='2026-12-18';
  close(points(other),12);
  assert.match(read(all).detail,/8\/8.*Nifty futures/);
  assert.match(read(all).reason,/25000 PE.*25000 CE/);
  const still=observer(s);
  still.anchors.marks.FUT[1]=s.published_s-6;
  close(points(still),12);
  close(points(all,'CE',{...s,fut_age:8}),12);
  const empty=observer(s);
  empty.anchors.marks={};
  assert.equal(points(empty),null);
  const delayed=observer(s);
  delayed.anchors.swings.through='09:37';
  close(points(delayed),7);
  assert.equal(read(delayed).pending,true);
  // Non-visible entry candidates use the identical score and explanation.
  w.niftyBreadth=[all];
  const a=w.ApexLevels(s,'CE',{}).anchor;
  for(const k of [24900,24950,25000,25050]) {
    const before=a.forStrike(k,false), shown=a.forStrike(k,true);
    for(const prop of ['value','quality','reason','detail','pending','overlap'])
      assert.equal(before[prop],shown[prop]);
  }
  console.log('PASS eight independent contracts, futures, mirrored scores, caps, cancellation, selection, sequence and stale/reconnect guards.');
}
