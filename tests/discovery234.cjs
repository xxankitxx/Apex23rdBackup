'use strict';
// Generated contracts and clocks through the real hero, queue and evidence code.
// No files, exchange, historical market data or engine.
const assert=require('node:assert/strict');
global.window={evidenceObserver:true};
for(const n of ['levels','stocks','flows','model','research','extremes'])require('../apex/static/insight-'+n+'.js');
require('../apex/static/discovery234.js');
const day='2026-12-30', expiry='2027-01-05', base=Date.parse(day+'T10:30:00+05:30')/1000;
const rrList=['CE','PE'];
function input(i,rr,cover=false){
  const t=base+i, d=rr==='CE'?1:-1;
  const delta=cover ? .2*i : i<=40 ? -.3*i : -12+.3*(i-40);
  const heroes=rrList.map((r,j)=>{
    const sign=r===rr?1:-1, bid=100+sign*delta/2,imb=sign*(i/200-.5);
    return {rr:r,id:j+2,strike:25000,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:5000,
      bid,ask:bid+.2,bqty:5000,aqty:5000,sb:20000,ss:20000,sbo:80,sso:80,imb_o:imb,imb_q:imb,
      ttq:10000+100*i,agg_b:r===rr?180:20,agg_s:r===rr?20:180};
  });
  const s={now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),published_s:t,mode:'live',
    phase:'CTS',feed:'LIVE',health:{lag_s:.01},reconnects:0,blackout:{on:false,gaps_today:0},w0:expiry,
    fut_ltp:25000+d*delta,fut_age:.1,fut_trade_age_s:.1,fut_trade_stamp_s:t-.1,spot:25000,
    conductor:{policy:'pair'},champion:'conductor',lot_size:65,slice_limit:1755,
    book:{capital_exact:100000},trades:[],atm:25000,heroes};
  if(cover&&i>=40){
    const poll=i>=130?130:40;
    s.chain_stamp_s=base+poll;s.chain_expiry=expiry;
    s.pressure={chain_age:i-poll,pair_skew_s:.4};
    s.chain=[[25000,...rrList.map(r=>r===rr&&poll>40?90000:100000)]];
  }
  return s;
}
function collect(rr,cover=false,edit=()=>{},real=false){
  const discovery=window.ApexDiscovery234.create({}),events=[];
  window.ApexFlows.reset();
  const calc=real?window.ApexEvidence.create():null;
  for(let i=0;i<=(cover?148:70);i+=2){
    const s=input(i,rr,cover);
    // Negatives isolate one failure each. For the positive cases all
    // evidence, including current/other eligibility, is built by the worker's model.
    const view=(r,j)=>({side:r,strike:25000,at:base+i,flowReady:true,quoteId:j+2,
      rows:[{id:'flow',quality:.75,value:50}]});
    const f=real?calc.next(s,'CE',null,i+2,'generated',i%4===0):
      {current:view('CE',0),other:view('PE',1)};
    if(edit(s,f,i)===false)continue;
    const before=JSON.stringify(s);
    const out=discovery.step(s,f);
    assert.equal(JSON.stringify(s),before);
    assert.ok(out.status&&out.candidates.length<=1);
    if(out.candidates.length){
      assert.equal(discovery.step(s,f).candidates.length,0,'same publication twice');
      events.push({...out.candidates[0],at:i});
    }
  }
  return events;
}
module.exports={input};
if(require.main===module){
let failuresChecked=0;
for(const rr of rrList){
  const [turn,...tail]=collect(rr,false,undefined,true);
  assert.equal(turn.kind,'rotation');assert.equal(turn.rr,rr);assert.equal(tail.length,0);
  assert.equal(turn.at,60);assert.equal(turn.turnAt,base+40);assert.equal(turn.regained,50);
  assert.equal(turn.bidLift,2.8);assert.equal(turn.oppositeFall,2.8);
  assert.ok(turn.flow>0&&turn.signedRate>0);
  const [cover,...echo]=collect(rr,true,undefined,true);
  assert.equal(cover.kind,'covering');assert.equal(cover.rr,rr);assert.equal(echo.length,0);
  assert.equal(cover.oiDrop,10000);assert.equal(cover.priorOI,100000);
  assert.ok(cover.stressAt<cover.oiFrom&&cover.oiFrom<cover.oiTo&&cover.oiTo<base+cover.at);
  assert.equal(cover.at,132,'new OI requires later quote, depth and futures confirmation');
  assert.ok(cover.flow>0&&cover.volume>0);
  // Repeat the two cases through the worker's slim intra-second path. On
  // :00 the rotation is still unconfirmed and the new poll has just arrived.
  for(const covering of [false,true]){
    window.ApexFlows.reset();
    const calc=window.ApexEvidence.create(), detector=window.ApexDiscovery234.create({});
    const events=[];
    for(let i=0;i<=(covering?133:63);i+=.25){
      const s=input(i,rr,covering), brief=!Number.isInteger(i);
      if(i===60&&!covering)s.heroes.find(x=>x.rr===rr).agg_b=0;
      const frame=calc.next(s,'CE',null,8*i+2,'generated',brief);
      const out=detector.step(s,frame,brief?undefined:window.ApexFlows.heroRows(s));
      for(const c of out.candidates)events.push([c.rr,c.kind,i]);
    }
    assert.deepEqual(events,[[rr,covering?'covering':'rotation',covering?130.25:60.25]]);
  }
  const h=s=>s.heroes.find(q=>q.rr===rr),x=s=>s.heroes.find(q=>q.rr!==rr);
  for(const [name,edit] of Object.entries({
    staleDepth:s=>{h(s).depth_age_s=3.1;},
    idReuse:s=>{x(s).id=h(s).id;},
    badExpiry:s=>{h(s).expiry=day;},
    badKey:s=>{h(s).key='NIFTY|OPT|'+expiry+'|25050|'+rr;},
    duplicate:s=>s.heroes.push({...h(s)}),
    unknownFlow:(_,f)=>{f.current=f.other=null;},
    oldFlow:(_,f)=>{f.current.at--;f.other.at--;},
    mixedId:(_,f)=>{f.current.quoteId++;f.other.quoteId++;},
    noPrints:s=>{h(s).ttq=10000;},
    staleRates:(s,_,i)=>{if(i>=50)h(s).ttq=15000;},
    queuePulled:(s,_,i)=>{h(s).ss=200000-1000*i;},
    signedAgainst:s=>{h(s).agg_b=0;},
    noRates:s=>{delete h(s).agg_s;},
    pulled:s=>{h(s).cls_s='PULLED';},
    paused:s=>{s.conductor.inputs={paused:true};},
    occupied:s=>{s.pos_pending={};},
    reconnect:(s,_,i)=>{if(i>=36)s.reconnects++;},
    gap:(s,_,i)=>i<50||i>=56,
    clock:(s,_,i)=>{if(i>=50)s.fut_trade_stamp_s=base+1;},
    rollover:(s,_,i)=>{if(i>=50)s.w0='2027-01-12';},
    malformed:s=>{s.w0='incorrect';}
  })){
    for(const test of [false,true]){
      assert.deepEqual(collect(rr,test,edit),[],name);
      failuresChecked++;
    }
  }
  for(const [name,edit] of Object.entries({
    noOI:s=>{delete s.chain;},
    duplicate:s=>{if(s.chain)s.chain.push([...s.chain[0]]);},
    echo:s=>{if(s.chain)s.chain[0]=[25000,100000,100000];},
    wrongExpiry:s=>{s.chain_expiry=day;},
    staleReceipt:(s,_,i)=>{if(i>=130)s.pressure.chain_age=500;},
    unmatched:(s,_,i)=>{if(i>=130)s.chain[0][0]=24950;},
    badSkew:s=>{if(s.pressure)s.pressure.pair_skew_s=7;},
    future:(s,_,i)=>{if(i>=130)s.chain_stamp_s=base+i+3;},
    reissue:(s,_,i)=>{if(i>=130){s.chain_stamp_s=base+40;s.pressure.chain_age=i-40;}},
    late:(s,_,i)=>{if(i>=130&&i<136){s.chain_stamp_s=base+40;s.pressure.chain_age=i-40;}},
    noEarlyPressure:(s,_,i)=>{if(i<40)s.fut_ltp=25000;},
    revisedSameStamp:(s,_,i)=>{if(i>130)s.chain[0][rr==='CE'?1:2]++;},
    movingATM:(s,_,i)=>{if(i>130)s.atm+=50;},
    lostStrike:(s,_,i)=>{if(i>130)s.chain[0][0]=25050;},
    staleTurn:(s,_,i)=>{if(i===36)h(s).age_s=4;},
    differentId:(s,_,i)=>{if(i<40)h(s).id+=10;}
  })){
    assert.deepEqual(collect(rr,true,edit),[],name);failuresChecked++;
  }
  assert.deepEqual(collect(rr,false,s=>{x(s).bid=100;x(s).ask=100.2;x(s).depth_bid=100;}),[]);
  assert.deepEqual(collect(rr,false,s=>{x(s).age_s=8;}),[]);
  failuresChecked+=2;
}
console.log('PASS CE and PE rotation and possible covering through evidence model on full and repeat frames, '+failuresChecked+' blocked negative cases');
}
