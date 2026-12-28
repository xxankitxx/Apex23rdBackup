'use strict';
// Page and stock-row fixtures only. No engine, recordings, feeds or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8');
const stop=src.indexOf("test('fold closed: word");
assert.ok(stop>0);
const {page,memory,data,pos,heldOf,sideFiles,source}=new Function('require','__dirname',
  src.slice(0,stop)+';return {page,memory,data,pos,heldOf,sideFiles,source}')(require,__dirname);

// A scalar moves HDFCBANK alone. A vector exercises rankings with unequal
// index weights, using the production stock calculation in both cases.
function stock(t,rr,move,observer=false){
  const w={evidenceObserver:observer};
  new Function('window',source('insight-stocks.js'))(w);
  const sample=(at,d)=>({...data(at,at===t?pos:null),
    eq:Array.from({length:50},(_,i)=>({sym:i?'NAME'+i:'HDFCBANK',id:i+1,
      wn:Array.isArray(move)?[3,1][i]??2:2,ltp:100+(Array.isArray(d)?d[i]??0:i?0:d),age_s:.1}))});
  w.ApexStocks(sample(t-60,0),rr);
  return w.ApexStocks(sample(t,move),rr);
}
const up=stock(102,'CE',.20),down=stock(102,'PE',.20);
assert.equal(up.facts.tradeVotes.length,50);
assert.ok(up.facts.tradeVotes[0][2]>.2);
assert.equal(down.facts.tradeVotes[0][2],-up.facts.tradeVotes[0][2]);
assert.deepEqual(JSON.parse(JSON.stringify(up)),JSON.parse(JSON.stringify(stock(102,'CE',.20,true))));

function tab(){
  const q=page(memory(),false), panels=q.w.apexPanelData=sideFiles();
  const show=(t,move,opts={})=>{
    const s=opts.flat?data(t):heldOf(t);
    if(opts.put) Object.assign(s.pos,{rr:'PE',key:pos.key.replace(/CE$/,'PE')});
    if(opts.fill) s.pos.t_in=opts.fill;
    if(opts.pause) s.feed='DOWN';
    if(opts.forecast)s.forecast=opts.forecast;
    if(opts.voice)s.voice=opts.voice;
    const row=stock(t,s.pos?.rr||'CE',move,opts.observer);
    if(opts.stale) row.facts.tradeVotes[0][5]=t-11;
    if(opts.source) row.facts.tradeVotes[0][4]=opts.source;
    q.w.ApexStocks=()=>row;
    q.w.ApexInsights.update(s);
    return q.view();
  };
  return {show,panels};
}
const {show,panels}=tab();
let v=show(102,.20), e=v.stockEvent;
assert.equal(e.kind,'leader');
assert.equal(e.tone,'for');
assert.equal(e.symbol,'HDFCBANK');
assert.equal(v.rows.length,9);
assert.equal(v.rows.filter(r=>r.counted).reduce((n,r)=>n+r.points,0),Number(v.shown.replace('−','-')));
assert.equal(show(103,.01).stockEvent,undefined);
e=show(104,-.20).stockEvent;
assert.equal(e.kind,'change');
assert.equal(e.at,104);
assert.equal(e.tone,'against');
assert.match(e.line,/turned against CALL/);
assert.equal(show(105,-.20).stockEvent.at,104);
assert.equal(show(106,.20,{fill:105.8}).stockEvent.kind,'leader');
assert.equal(show(107,.20,{flat:true}).stockEvent,undefined);
assert.equal(show(108,-.20).stockEvent.kind,'leader');
assert.equal(show(109,.20,{pause:true}).stockEvent,undefined);
assert.equal(show(110,.20).stockEvent.kind,'leader');
assert.equal(show(111,-.20,{source:'candle'}).stockEvent.kind,'leader');
assert.equal(show(113,.20,{stale:true}).stockEvent,undefined);
assert.equal(show(114,.20,{put:true}).stockEvent.tone,'against');
assert.match(show(115,-.20,{put:true}).stockEvent.line,/turned for PUT/);
assert.equal(show(116,-.20,{observer:true}).stockEvent.kind,'leader');
assert.match(show(117,.20,{observer:true}).stockEvent.detail,/top 12/);
assert.equal(show(122,-.20,{observer:true}).stockEvent.kind,'leader');
panels.hold.events=[];
panels.card.desks=[{readings:[{verdict:'more'},{verdict:'fewer'}]}];
panels.lab.path=[{h:120,mu:1,sd:10}];
const rows=show(123,0).rows, row=id=>rows.find(r=>r.id===id);
assert.equal(row('premium').counted,false);
assert.equal(row('premium').hint,'No active flag');
assert.equal(row('desks').hint,'1 fewer · 1 more');
assert.equal(row('lab').hint,'2m · No lean');
for(const id of ['desks','lab']) assert.equal(row(id).points,0);
panels.hold.events=[{active:true,side:'CE'},{active:true,side:'PE'}];
panels.lab.path=[{h:60,mu:-5,sd:10}];
v=show(124,0);
assert.equal(v.rows.find(r=>r.id==='premium').hint,'Both sides');
assert.equal(v.rows.find(r=>r.id==='lab').hint,'1m · Nifty down');

// Signed stock points, not raw price moves. The 3% name outranks the 1%
// name despite its smaller rise. Changing the option reverses both lists.
const pair=tab(), moves=[.07,.13,.065,-.075,-.09,-.01,.001];
const first=pair.show(102,moves), drivers=first.stockDrivers;
const symbols=xs=>xs.map(x=>x.symbol);
assert.equal(drivers.scope,'local');
assert.equal(drivers.matched,50);
assert.deepEqual(symbols(drivers.support),['HDFCBANK','NAME2']);
assert.deepEqual(symbols(drivers.oppose),['NAME4','NAME3']);
assert.equal(drivers.support[0].weight,3);
assert.ok(drivers.support.every(r=>r.points>0 && r.delta===null));
assert.ok(drivers.oppose.every(r=>r.points<0 && r.delta===null));
const opposite=[-.07,...moves.slice(1)];
const turn=pair.show(103,opposite);
assert.equal(turn.stockEvent.kind,'change');
assert.equal(turn.stockDrivers.oppose[0].symbol,'HDFCBANK');
const delta=turn.stockDrivers.oppose[0].points-drivers.support[0].points;
assert.equal(turn.stockDrivers.oppose[0].delta,delta);
assert.equal(pair.show(103,opposite).stockDrivers.oppose[0].delta,delta);
const put=pair.show(104,moves,{put:true}).stockDrivers;
assert.deepEqual(symbols(put.support),symbols(drivers.oppose));
assert.deepEqual(symbols(put.oppose),symbols(drivers.support));
assert.ok(put.oppose.every(r=>r.delta===null));
const partial=pair.show(105,moves,{stale:true}).stockDrivers;
assert.equal(partial.matched,49);
assert.ok(!symbols(partial.support).includes('HDFCBANK'));
assert.equal(pair.show(106,moves,{pause:true}).stockDrivers,undefined);
assert.ok(pair.show(107,moves).stockDrivers.support.every(r=>r.delta===null));
assert.equal(pair.show(108,moves,{flat:true}).stockDrivers,undefined);
const borrowed=pair.show(109,moves,{observer:true}).stockDrivers;
assert.equal(borrowed.scope,'top12');
assert.equal(borrowed.matched,12);
const quiet=pair.show(110,.01);
assert.equal(quiet.stockEvent,undefined);
assert.equal(quiet.stockDrivers.support.length,1);
assert.equal(quiet.stockDrivers.oppose.length,0);
assert.equal(pair.show(111,.02,{source:'candle'}).stockDrivers.support[0].delta,null);
assert.equal(pair.show(112,.02,{fill:111.8}).stockDrivers.support[0].delta,null);

// Explain the exact current inputs. Other strikes, old files and unrelated
// comparisons must not stand in for a missing reading.
const explain=tab();
const forecast={horizon_s:300,barrier_pct:10,t:102,rows:[
  {side:'CE',strike:25050,tag:'exe',up:.98,down:.01},
  {side:'CE',strike:25000,tag:'held',up:.42,down:.27}]};
const voice={t:102,hold:{cond:{readings:[{dir:1},{dir:1},{dir:0},{dir:-1}]}},now:{side:'PE',score:-3}};
explain.panels.agree={agree:[{held:true},{held:false}],disagree:[{held:true}]};
explain.panels.side.call={strike:24900};
explain.panels.side.put={strike:25100};
const snapshot=explain.show(102,moves,{forecast,voice});
const reason=(v,id)=>v.rows.find(r=>r.id===id).say;
assert.match(reason(snapshot,'evidence'),/net .* points on .*% coverage/);
assert.match(reason(snapshot,'forecast'),/25000 CALL over 5 min.*42%.*10% gain first.*27%.*10% loss first/);
assert.match(reason(snapshot,'conditions'),/2 checks in favour, 1 against and 1 neutral/);
assert.match(reason(snapshot,'sidenow'),/favours puts with strength 3 out of 4/);
assert.match(reason(snapshot,'books'),/2 on the same side and 1 opposite.*already sold/);
assert.match(reason(snapshot,'sidewatch'),/24900 CALL and 25100 PUT charts support the CALL/);
explain.show(105,moves,{forecast,voice});
explain.show(108,moves,{forecast,voice});
const late=explain.show(110,moves,{forecast,voice});
assert.match(reason(late,'forecast'),/no current premium forecast/);
assert.doesNotMatch(reason(late,'forecast'),/42%/);
assert.equal(late.rows.find(r=>r.id==='forecast').counted,false);
assert.match(reason(late,'conditions'),/no current reading/);
console.log('PASS · weighted stock leaders, changes, continuity and nine live score explanations');
