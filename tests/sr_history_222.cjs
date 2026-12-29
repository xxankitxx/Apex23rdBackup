'use strict';
// Pure display model unit tests, no app startup, network, or taped data.
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const win={};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/sr-history.js'),'utf8'))(win);
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-extremes.js'),'utf8'))(win);
const {create}=win.ApexSRHistory;
const cutoff=Date.parse('2026-12-28T15:00:00+05:30')/1000;
const day='2026-12-28', midnight=Date.parse(day+'T00:00:00+05:30')/1000;
const open=midnight+9*3600+15*60, end=midnight+15*3600+30*60, base=open+60;
const copy=x=>JSON.parse(JSON.stringify(x));
const stamp=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
function state(t,extra={}){
  return {mode:'live',w0:'2026-12-29',now:stamp(t),published_s:t,feed:'LIVE',phase:'CTS',
    spot:25123.45,spot_range:{age:.2},fut_age:.2,fut_ltp:25175.70,fut_trade_age_s:.5,fut_trade_stamp_s:t-.5,
    health:{lag_s:.4},blackout:{on:false},...extra};
}
function reading(s,value=6.75,side='CE',extra={}){
  const q=.42;
  const fut={price:25175.70,support:{level:25168.2,count:2,strength:61},
    resistance:{level:25191.55,count:1,strength:23},up:{level:25178, tested:false}};
  return {at:s.published_s,side,rows:[null,null,null,null,
    {id:'structure',budget:15,value,quality:q,points:15*q*value/100,reactions:{FUT:fut},...extra}]};
}
function see(h,s,...args){return h.observe(s,reading(s,...args));}
function zones(h,i,support,resistance,value=6.75,quality=.42,side='CE'){
  const s=state(base+i,{spot:25100+i,fut_ltp:25175+i});
  const raw=side==='PE'?-value:value;
  const z=pair=>pair&&{level:pair[0],strength:pair[1],count:2};
  return see(h,s,raw,side,{quality,points:15*quality*raw/100,
    reactions:{FUT:{support:z(support),resistance:z(resistance)}}});
}
let passed=0;
function test(name,check){
  try{ check(); passed++; }catch(err){console.error('FAIL '+name);throw err;}
}

test('D229 points ranking is independent, capped, immutable and round-trips',()=>{
  const h=create();
  [99,96,94,90,87,-99,-96,-94,-90,-87].forEach((v,i)=>zones(h,i,null,null,v,.2));
  const top=zones(h,10,null,null,60,1,'PE');
  const x=zones(h,11,null,null,-60,1);
  assert.equal(x.support[0].value,99);
  assert.equal(x.resistance[0].value,-99);
  assert.equal(x.supportPoints.length,5);
  assert.equal(x.resistancePoints.length,5);
  assert.equal(x.supportPoints[0],top.rows[0]);
  assert.deepEqual([x.supportPoints[0].points,x.supportPoints[0].spot,x.supportPoints[0].fut],[9,25110,25185]);
  assert.equal(x.resistancePoints[0].points,-9);
  assert.equal(zones(h,12,null,null,75,.8).supportPoints[0],top.rows[0]);
  const fresh=create();assert.ok(fresh.restore(copy(x),state(base+12)));
  assert.deepEqual(fresh.snapshot(),x);
  const forged=copy(x);forged.supportPoints.reverse();
  assert.equal(create().restore(forged,state(base+12)),false);
  assert.equal(see(fresh,state(cutoff),100,'CE',{quality:1,points:15}).supportPoints[0].at,base+10);
});
test('one market orientation, no handoff of support and resistance on PUT',()=>{
  const h=create(),s=state(base+.125);
  const x=see(h,s,-6.75,'PE'),r=x.rows[0];
  assert.deepEqual([r.at,r.clock,r.value,r.quality,r.points,r.spot,r.fut],
    [s.published_s,'09:16:00.125',6.75,.42,15*.42*6.75/100,25123.45,25175.70]);
  assert.deepEqual([r.support,r.resistance],[{level:25168.2,strength:61},{level:25191.55,strength:23}]);
  assert.equal(see(h,s,6.75),x);
  assert.equal(see(h,s,80,'PE'),x);
  assert.equal(see(h,state(base),10),x);
  assert.equal(h.snapshot().rows.length,1);
});
test('the live header refreshes every verified publication, ranks retain first displayed marks',()=>{
  const h=create(),first=zones(h,0,[25090,30],null,6.751,.42);
  const second=zones(h,9,[25100,60],[25250,20],6.754,.77,'PE');
  assert.equal(second.v,3);
  assert.equal(second.support,first.support);
  assert.equal(second.support[0],first.rows[0]);
  assert.deepEqual([second.support[0].at,second.support[0].spot,second.support[0].fut],[base,25100,25175]);
  assert.equal(second.quality,.77);
  assert.equal(second.rows.length,1);
  assert.deepEqual([second.last,second.rows[0].at,second.rows[0].spot,second.rows[0].quality],
    [base+9,base+9,25109,.77]);
  assert.equal(second.rows[0].support.strength,60);
  assert.equal(second.support[0].support.strength,30);
  const more=zones(h,10,null,null,-7.4);
  assert.equal(more.resistance[0],more.rows[0]);
  assert.equal(more.resistance[0].resistance,null);
  const repeat=zones(h,11,null,null,6.75);
  assert.equal(repeat.support,first.support);
  assert.ok(Object.isFrozen(more)&&Object.isFrozen(more.rows)&&Object.isFrozen(more.support));
  assert.ok(Object.isFrozen(more.resistance)&&Object.isFrozen(more.support[0].support));
  assert.throws(()=>{more.support[0].support.level=1},TypeError);
});
test('rank the five strongest signed scores even with no tested levels, unaffected by weaker scores',()=>{
  const h=create();
  const input=[-10,15,-17,4,33,-40,16,-1,12,-16,20,-9,9,-17,33.002,2,0,-.004,.004];
  input.forEach((v,i)=>zones(h,i,null,null,v,.6,i%2?'PE':'CE'));
  const x=h.snapshot();
  assert.deepEqual(x.support.map(p=>p.value),[33,20,16,15,12]);
  assert.deepEqual(x.resistance.map(p=>p.value),[-40,-17,-16,-10,-9]);
  assert.deepEqual(x.support.map(p=>p.at),[4,10,6,1,8].map(i=>base+i));
  assert.deepEqual(x.resistance.map(p=>p.at),[5,2,9,0,11].map(i=>base+i));
  for(const p of x.support.concat(x.resistance)){
    assert.equal(p.spot,25100+p.at-base);
    assert.equal(p.fut,25175+p.at-base);
    assert.equal(p.support,null);
    assert.equal(p.resistance,null);
  }
  assert.equal(x.rows[0].value,.004);
  assert.equal(x.last,base+input.length-1);
  const y=zones(h,19,[25090,99],[25250,100],1);
  assert.equal(y.support,x.support);
  assert.equal(y.resistance,x.resistance);
});
test('zero and rounded zero are eligible header values only',()=>{
  const h=create();
  for(const [i,v] of [0,.004,-.004].entries()){
    const x=see(h,state(base+i),v);
    assert.deepEqual(x.support,[]);
    assert.deepEqual(x.resistance,[]);
    assert.equal(x.rows[0].value,v);
    assert.equal(create().restore(copy(x),state(base+i)),true);
  }
  assert.equal(see(h,state(base+3),-.006).resistance.length,1);
  assert.equal(see(h,state(base+4),.006).support.length,1);
});
test('daily rank leaders match existing extrema through strict 09:15 and 15:00 boundaries',()=>{
  const h=create(),ext=win.ApexExtremes.create();
  for(const [t,v,side] of [[open,100,'CE'],[open+.01,-4,'CE'],[base,-5,'PE'],[base+1,8,'PE'],
    [base+2,-5,'PE'],[cutoff-.001,23,'CE'],[cutoff,99,'CE'],[cutoff+1,-100,'CE']]){
    const s=state(t),a=reading(s,v,side);
    h.observe(s,a);ext.observe(s,a);
  }
  const x=h.snapshot(),daily=ext.snapshot();
  assert.deepEqual(x.support.map(p=>p.value),[23,5]);
  assert.deepEqual(x.resistance.map(p=>p.value),[-8,-4]);
  for(const [mark,record] of [[x.support[0],daily.high],[x.resistance[0],daily.low]]){
    for(const key of ['value','clock','at','spot','fut','quality','points'])assert.equal(mark[key],record[key]);
  }
  assert.equal(x.rows[0].value,-100);
  assert.equal(x.last,cutoff+1);
  const y=see(h,state(end-.01),-95);
  assert.equal(y.support,x.support);
  assert.equal(y.resistance,x.resistance);
  assert.equal(see(h,state(end),100),y);
  assert.equal(see(h,state(end+1,{phase:'CAS-ENTRY'}),-80),y);
  assert.equal(see(h,state(end-.001),1),y);
});
test('mixed signed score rankings agree with independent first-occurrence sorting after restores',()=>{
  const h=create(),dst=create(),seen=new Map();
  for(let i=0;i<90;i++){
    const v=((i*17)%41-20)*1.31+(i%4)*.001;
    const x=zones(h,i,null,null,v,.7,i%3?'CE':'PE');
    const score=Number(v.toFixed(2));
    if(!seen.has(score))seen.set(score,base+i);
    for(const [key,sign] of [['support',1],['resistance',-1]]){
      const best=[...seen.keys()].filter(a=>a*sign>0).sort((a,b)=>(b-a)*sign).slice(0,5);
      assert.deepEqual(x[key].map(p=>p.at),best.map(a=>seen.get(a)));
    }
    if(i%3===0||i%13===0||i===89){
      assert.equal(dst.restore(copy(x),state(base+i)),true);
      assert.deepEqual(dst.snapshot(),x);
    }
  }
});
test('explicit derivatives extension keeps verified non-expiry scores without recycling spot',()=>{
  const h=create(), more={fo_close:'15:45',phase:'CAS-ENTRY'};
  assert.equal(see(h,state(end,{...more,w0:'2026-12-28'}),30),null);
  const first=see(h,state(end+1,more),38);
  assert.equal(first.rows[0].value,38);assert.equal(first.rows[0].spot,null);
  assert.deepEqual(first.support,[]);
  assert.deepEqual(first.resistance,[]);
  const last=see(h,state(end+899,{...more,phase:'CAS-MATCH'}),3);
  assert.equal(last.rows[0].value,3);
  assert.equal(see(h,state(end+900,{...more,phase:'CAS-MATCH'}),5),last);
  assert.equal(create().restore(last,state(end+900,{...more,phase:'CLOSED'})),true);
  const dirty=copy(last);dirty.rows[0].spot=25175;
  assert.equal(create().restore(dirty,state(end+900,{...more,phase:'CLOSED'})),false);
  assert.equal(create().restore(last,state(end+900,{phase:'CLOSED'})),false);
});
test('bad, stale, unconfirmed or out-of-order publications do not refresh the value',()=>{
  const h=create(),x=see(h,state(base));
  let t=base;
  for(const patch of [{blackout:{on:true}},{phase:'PRE'},{phase:'POST'},{phase:'CLOSED'},{phase:undefined},
    {feed:'DEAD'},{feed:'DONE'},{feed_age_ms:4501},{engine_age_ms:null},{health:{lag_s:6}},
    {health:{lag_s:-6}},{health:{}},{conductor:{inputs:{paused:true}}},{pos:{stale:true}},
    {pos:{adjustment:true}},{pos:{unresolved:true}}])
    assert.equal(see(h,state(++t,patch),50),x);
  for(const patch of [{value:NaN},{value:101},{quality:0},{quality:1.1},{id:'anchor'},
                      {budget:14},{points:-15},{points:Infinity}])
    assert.equal(see(h,state(++t),50,'CE',patch),x);
  let s=state(++t);
  assert.equal(see(h,{...s,gateway_time_s:t+6},50),x);
  assert.equal(see(h,state(++t),50,'bad'),x);
  assert.equal(h.observe(state(++t),reading(s)),x);
  assert.equal(see(h,state(base+1),50),x);
  assert.equal(see(h,state(t+1,{now:'2026-02-31 09:20:20'})),null);
  assert.equal(see(h,state(t+1,{w0:'2026-02-31'})),null);
  assert.equal(h.snapshot(),x);
});
test('publication and engine clocks stay inside continuous trading and one scope',()=>{
  const h=create();
  assert.equal(see(h,state(open+.25,{now:stamp(open-1)})),null);
  const x=see(h,state(base));
  const other=state(base,{w0:'2027-01-05'});
  assert.equal(see(h,other,-22),null);
  assert.equal(h.restore(see(create(),other,-22),other),false);
  assert.equal(see(h,state(end-.4,{now:stamp(end)}),-54),x);
  assert.equal(h.snapshot(),x);
});
test('freshness cutoffs are inclusive and invalid metadata never advances last',()=>{
  const h=create(),s=state(base,{gateway_time_s:base+4.5,health:{lag_s:-5},
    feed_age_ms:4500,engine_age_ms:4500,fut_age:5,fut_trade_age_s:5,fut_trade_stamp_s:base-5,spot_range:{age:5}});
  const x=see(h,s,100,'PE');
  assert.deepEqual([x.rows[0].value,x.rows[0].spot,x.rows[0].fut],[-100,s.spot,s.fut_ltp]);
  const b=base+10;
  const y=see(h,state(b,{gateway_time_s:b-.25,health:{lag_s:5}}),-100,'PE');
  assert.equal(y.rows[0].value,100);
  assert.equal(see(h,state(b+1,{gateway_time_s:b+.749})),y);
  assert.equal(see(h,state(b+2,{gateway_time_s:b+6.501})),y);
  assert.equal(see(h,state(b+3,{engine_age_ms:4500.01})),y);
  assert.equal(see(h,state(b+4,{feed_age_ms:-1})),y);
});
test('stale or future prices are missing, never borrowed or replaced',()=>{
  const h=create();
  for(const [i,patch] of [{fut_age:6},{fut_trade_age_s:-1},{fut_trade_stamp_s:base+40},
                          {fut_trade_stamp_s:base-8},{fut_trade_age_s:null},{fut_ltp:0}].entries()){
    const x=see(h,state(base+i,{spot_range:{age:10},fut:25200,...patch}),i);
    assert.deepEqual([x.rows[0].spot,x.rows[0].fut],[null,null]);
  }
  const y=see(h,state(base+10),5);
  assert.deepEqual([y.rows[0].spot,y.rows[0].fut],[25123.45,25175.7]);
  assert.deepEqual([y.support[0].spot,y.support[0].fut],[null,null]);
  const z=see(h,state(base+11,{spot:0}),6);
  assert.deepEqual([z.rows[0].spot,z.rows[0].fut],[null,25175.7]);
});
test('option-only scores and untested candidates do not invent futures zones',()=>{
  const h=create();
  let x=see(h,state(base),-7,'CE',{reactions:{'25200|CE':{support:{level:101,strength:45}}}});
  assert.deepEqual([x.rows[0].support,x.rows[0].resistance],[null,null]);
  x=see(h,state(base+1),0,'CE',{reactions:{FUT:{up:{level:25001},down:{level:24999},
    support:{level:24999,strength:45,count:0},resistance:{level:25001,strength:110}}}});
  assert.deepEqual([x.rows[0].support,x.rows[0].resistance],[null,null]);
  assert.equal(see(h,state(base+2),6,'CE',{reactions:{FUT:{support:{level:11,strength:42},
    resistance:{level:9,strength:51}}}}),x);
});
test('same-day, mode and expiry restore only, source rows copied and immutable',()=>{
  const h=create();for(let i=0;i<7;i++)see(h,state(base+i),i);
  const x=copy(h.snapshot()), y=create(), ref=state(base+10);
  assert.equal(y.restore(x,state(base+5)),false);
  assert.equal(y.restore(x,ref),true);
  const k=y.snapshot();
  assert.deepEqual(k,x);
  x.rows[0].support.level=3;
  assert.equal(k.rows[0].support.level,25168.2);
  assert.equal(y.restore(x,ref),false);
  assert.equal(y.snapshot(),k);
  assert.equal(y.restore(k,state(base+11,{w0:'2027-01-05'})),false);
  assert.equal(y.restore(k,state(base+11,{mode:'test'})),false);
  assert.equal(y.restore(k,state(base+86400)),false);
  assert.equal(see(y,state(base+86400)).support.length,1);
  assert.equal(see(y,state(base+2)),null);
  assert.equal(y.snapshot().day,'2026-12-29');
  assert.equal(see(y,state(base+86401,{w0:'2027-01-05'})).rows.length,1);
  assert.equal(see(y,state(base+86402,{mode:'test',w0:'2027-01-05'})).rows.length,1);
  y.reset();assert.equal(y.snapshot(),null);
});
test('corrupt ranks, conflicting timestamps, invalid times and oversized snapshots fail atomically',()=>{
  const h=create();
  [4,-8,-12,20,35].forEach((v,i)=>see(h,state(base+i),v));
  const good=h.snapshot(),ref=state(base+10);
  function rescore(p,value){p.value=value;p.points=15*p.quality*value/100;}
  for(const mutate of [
    x=>x.v=2,x=>x.side='PE',x=>x.last=base+11,x=>x.last=base-1,x=>x.rows.unshift(x.rows[0]),
    x=>x.rows=[],x=>x.rows[0].spot=-1,x=>x.rows[0].fut='25005',x=>x.quality=1,
    x=>x.rows[0].support.strength=101,x=>x.rows[0].resistance.level=1,
    x=>x.rows[0].points++,x=>x.rows[0].clock='bad',x=>x.rows[0].side='CE',
    x=>x.rows[0].quality=null,x=>x.rows[0].at=NaN,x=>x.rows[0]=null,
    x=>delete x.resistance,x=>x.support=null,x=>x.resistance[1]=null,x=>x.support.reverse(),
    x=>x.resistance.reverse(),x=>x.support.push(...x.support),x=>x.support.shift(),
    x=>x.support[0].spot++,x=>x.support[0].fut=null,x=>x.resistance[1].points++,
    x=>x.support[2].support.strength=99.9,x=>x.support[2].clock='00:00:00.000',
    x=>rescore(x.support[2],0),x=>rescore(x.resistance[1],-.004),x=>rescore(x.support[2],-1),
    x=>rescore(x.resistance[1],4),x=>rescore(x.support[2],20.001),
    x=>Object.assign(x.resistance[1],{at:x.support[1].at,clock:x.support[1].clock}),
    x=>Object.assign(x.support[2],{at:open,clock:'09:15:00.000'}),
    x=>Object.assign(x.support[1],{at:base+5,clock:'09:16:05.000'})]){
    const x=copy(good);mutate(x);const y=create();
    assert.equal(y.restore(x,ref),false,String(mutate));
    assert.equal(y.snapshot(),null);
  }
  const atClose=copy(see(h,state(cutoff),95));
  assert.equal(create().restore(atClose,state(cutoff)),true);
  atClose.support.unshift(atClose.rows[0]);
  assert.equal(create().restore(atClose,state(cutoff)),false);
});
test('restore protects first-time marks while permitting better ranks in any position',()=>{
  const src=create(),dst=create();
  [8,2,-6,25,13,-7,40].forEach((v,i)=>see(src,state(base+i),v));
  const a=src.snapshot();
  assert.equal(dst.restore(copy(a),state(base+6)),true);
  const before=dst.snapshot();
  const b=see(src,state(base+7),20);
  assert.deepEqual(b.support.map(p=>p.value),[40,25,20,13,8]);
  for(const mutate of [
    x=>x.support[0].spot++,x=>x.resistance[1].fut++,x=>x.resistance.pop(),
    x=>x.support[4]=a.support[4],x=>x.support[3]=a.support[4],
    x=>Object.assign(x.support[0],{at:base+6.25,clock:'09:16:06.250'}),
    x=>Object.assign(x.resistance[0],{at:base+1.5,clock:'09:16:01.500'})]){
    const bad=copy(b);mutate(bad);
    assert.equal(dst.restore(bad,state(base+7)),false,String(mutate));
    assert.equal(dst.snapshot(),before);
  }
  assert.equal(dst.restore(copy(b),state(base+7)),true);
  assert.equal(dst.restore(copy(a),state(base+8)),false);
  const duplicate=copy(see(src,state(base+9,{spot:26000}),40));
  duplicate.support[0]=duplicate.rows[0];
  assert.equal(dst.restore(duplicate,state(base+9)),false);
  assert.equal(dst.restore(copy(src.snapshot()),state(base+9)),true);
  assert.equal(dst.snapshot().support[0].at,base+6);
  assert.equal(dst.snapshot().rows[0].spot,26000);
  const after=src.snapshot();
  assert.equal(dst.restore(after,state(end+500,{phase:'CLOSED'})),true);
  assert.equal(see(dst,state(end-1),18),dst.snapshot());
  assert.equal(dst.snapshot().last,after.last);
});
console.log('PASS',passed,'S/R history checks');
