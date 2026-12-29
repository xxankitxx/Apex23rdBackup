'use strict';
// Idea 3 (docs 181 section 7): tracked price levels, classified queue events,
// full-quantity exit proceeds and the six-model record.
// Constructed publications only. No account, recording, service or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
let envelope=null;
// The real selector lives in insight-levels.js and has its own tests. This
// stand-in returns one anchors envelope so both modules see the same ladders.
const window={ApexLevels:{cross:()=>null,source:()=>({a:envelope,b:null,route:'independent'})}};
for(const name of ['flows','research']){
  const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window},{filename});
}
const flow=window.ApexFlows,R=window.ApexResearch;
let day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000;
const K=25000,SLICE=1755;
const key=(k,rr)=>'NIFTY|OPT|'+day+'|'+k+'|'+rr;
// Values come from another realm. Compare plain copies.
const plain=x=>JSON.parse(JSON.stringify(x));
const leaves=x=>x===null||typeof x!=='object'?[x]:Object.values(x).flatMap(leaves);
const near=(a,b,eps=.002)=>assert.ok(Math.abs(a-b)<=eps,a+' is not '+b);
function make(i,atm=K){
  const t=T+i;
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=atm+n;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:500+Math.floor(i),age_s:.2,depth_age_s:.2,
      bid:100,depth_bid:100,ask:101,depth_bqty:200,bqty:200,aqty:200,sb:1000,ss:1000,sbo:4,sso:5,imb_q:0,imb_o:0,
      iv:15,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-1};
  }));
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm,spot:atm,w0:day,w1:'2026-12-29',heroes,
    reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:K,fut_ask:K+1,
    greek_age_s:.3,lot_size:65,slice_limit:SLICE,book:{capital:14000},chain_stamp_s:T,
    pressure:{chain_age:i,pair_skew_s:2},chain_expiry:day,chain:[K-50,K,K+50].map(k=>[k,100,100])};
}
function hold(s,rr='CE',k=K,qty=1040){
  s.pos={id:2*k+Number(rr==='CE'),rr,strike:k,key:key(k,rr),qty,t_in:s.published_s-1,
    trigger_t:s.published_s-1.5,entry:90,src:'constructed'};
  return s;
}
const hero=s=>s.heroes.find(h=>h.id===s.pos.id);
const read=s=>flow(s,s.pos.rr,{qty:s.pos.qty}).flow;
function warm(n,atm){
  envelope=null;flow.reset();
  for(let i=0;i<n;i++)flow.prepare(make(i,atm));
}
// One anchors envelope carrying a ladder for the held contract.
function carry(s,d,term){
  const p=s.pos,k=p.strike+'|'+p.rr;
  envelope={day,made:s.published_s,expiry:day,generation:s.reconnects,
    context:{depth:d?{[k]:d}:{},terms:{[day]:term?{[k]:term}:{}}}};
}
function view(s,hist=R.create()){
  const t=s.published_s,p=s.pos;
  const current={at:t,side:p.rr,strike:p.strike,qty:p.qty,coverage:0,score:null,net:0,
    rows:[15,20,30,12,15,8].map(budget=>({budget,value:null,quality:0}))};
  return hist.sample(s,{current},null);
}
const ladder=(t,bids,asks=[[101,200,2]],volume=1)=>({received:t,stamp:t,volume,bids,asks});
const deep=t=>ladder(t,[[100,260,3],[99.5,400,4],[99,500,5]]);
let cases=0;
function test(label,fn){
  try{fn();cases++;}catch(e){console.error('FAIL '+label);throw e;}
}
function bounded(f){
  assert.ok(f.badges.length<=10&&f.badges.every(b=>b.text.length<=72&&['plus','minus','need','quiet'].includes(b.tone)));
  assert.ok(f.tables.length<=6&&f.tables.every(t=>t.head.length<=12&&t.rows.length<=60&&t.rows.every(r=>r.length<=t.head.length)));
  assert.ok(Object.keys(f.record).length<=40);
  for(const v of Object.values(f.record))assert.ok(v===null||['number','string','boolean'].includes(typeof v));
  for(const v of leaves(f))assert.ok(v===null||typeof v==='string'||typeof v==='boolean'||Number.isFinite(v),String(v));
  assert.ok(JSON.stringify(f).length<6000);
}
const badge=(f,start)=>f.badges.find(b=>b.text.startsWith(start));

// ---- Full-quantity exit: top quote against the five-level sweep ----
for(const rr of ['CE','PE']){
  test(rr+' off-band score requires the exact held registry row and ten seconds of matching observations',()=>{
    const original=flow.SWEEP_FROM;
    flow.SWEEP_FROM=day;
    const strike=K+(rr==='CE'?-150:150);
    const point=(i,change=()=>{})=>{
      const s=hold(make(i),rr,strike,390);
      s.pos.t_in=T-1;s.pos.trigger_t=T-2;
      const d=ladder(T+i-.3,[[100,200,2],[99,200,3]],[[101,400,2]],100+i);
      d.rowId=s.pos.id;
      carry(s,d,[100,101,d.received]);
      change(s,d);
      return read(s);
    };
    flow.reset();
    assert.equal(point(0).essential,false);
    for(let i=1;i<10;i++)point(i);
    const known=point(10);
    assert.equal(known.essential,true);
    assert.equal(known.heldQuote.key,key(strike,rr));
    assert.equal(known.exitVerdict,'sweep');
    for(const mutate of [(s,d)=>{d.rowId++},(s,d)=>{d.stamp=T-2},
        (s,d)=>{d.asks[0][0]+=2},()=>{envelope.generation++},()=>{envelope.made++},
        (s,d)=>{s.pos.t_in=T+10.9},(s,d)=>{s.pos.mark_stale=true},
        (s,d)=>{d.bids[0][2]=-1},(s,d)=>{s.heroes[0].id=d.rowId}]){
      assert.equal(point(11,mutate).essential,false);
    }
    flow.SWEEP_FROM=original;
    flow.reset();
  });
  test(rr+' sweep covers what the top bid cannot · arithmetic with charges · size test unchanged',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=260;
    carry(s,deep(T+9.9));
    const f=read(s),e=view(s).queue.exit,gross=260*100+400*99.5+380*99;
    assert.equal(gross,103420);
    // Before and after this change the grade's size test is the top bid alone.
    assert.equal(f.essential,false);assert.equal(f.bidQty,260);assert.equal(f.fullBid,null);
    assert.equal(f.exitVerdict,'sweep');near(f.sweepAvg,gross/1040);
    assert.equal(e.verdict,'sweep');assert.equal(e.source,'Observer ladder');
    assert.deepEqual([e.top.units,e.top.price,e.top.gross,e.top.left],[260,100,26000,780]);
    near(e.top.fees,R.fees(260,26000,false,SLICE));near(e.top.net,26000-R.fees(260,26000,false,SLICE));
    assert.deepEqual([e.sweep.units,e.sweep.levels,e.sweep.left,e.sweep.gross,e.sweep.worst],[1040,3,0,gross,99]);
    near(e.sweep.fees,R.fees(1040,gross,false,SLICE));near(e.sweep.net,gross-R.fees(1040,gross,false,SLICE));
    assert.equal(e.walk,1040*100-gross);assert.equal(e.unfilled,0);
    const rec=f.facts.record;
    assert.deepEqual([rec.exit_verdict,rec.top_units,rec.sweep_units,rec.sweep_gross,rec.walk_cost,rec.size_test_top_only],
      ['sweep',260,1040,gross,580,false]);
    assert.equal(badge(f.facts,'Full exit').text,'Full exit: sweep ₹99.44 avg over 3 levels');
    assert.equal(badge(f.facts,'Top bid covers').text,'Top bid covers 260 of 1,040');
    assert.equal(badge(f.facts,'Size test').text,'Size test for the grade: top bid only · not met');
    const table=f.facts.tables[0];
    assert.match(table.title,/Full-quantity exit/);
    assert.deepEqual(plain(table.rows.map(r=>r[1])),[260,1040,null]);assert.equal(table.rows[2][3],580);
    bounded(f.facts);
    // The older full-size estimate and the new table price the same sweep.
    assert.equal(view(s).rows[0].bid,e.sweep.avg);
  });
  test(rr+' top bid enough',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=2275;
    carry(s,ladder(T+9.9,[[100,2275,9],[99.5,400,4]]));
    const f=read(s);
    assert.equal(f.essential,true);assert.equal(f.exitVerdict,'top');
    assert.equal(badge(f.facts,'Full exit').text,'Full exit: top bid ₹100.00 takes all 1,040');
    assert.equal(badge(f.facts,'Top bid covers'),undefined);
    assert.deepEqual([f.facts.record.walk_cost,f.facts.record.unfilled,f.facts.record.size_test_top_only],[0,0,true]);
  });
  test(rr+' thin book · five visible levels do not take the position',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=260;
    carry(s,ladder(T+9.9,[[100,260,3],[99.5,240,4],[99,200,5]]));
    const f=read(s),e=view(s).queue.exit;
    assert.equal(e.verdict,'short');assert.equal(e.unfilled,340);assert.equal(e.walk,null);
    assert.deepEqual([e.sweep.units,e.sweep.left,e.sweep.gross],[700,340,26000+23880+19800]);
    assert.equal(badge(f.facts,'Full exit').text,'Full exit: 3 visible levels take 700 of 1,040');
    assert.equal(badge(f.facts,'Full exit').tone,'minus');
    assert.equal(f.essential,false);assert.equal(f.sweepAvg,null);
    assert.equal(view(s).rows[0].why,'Insufficient full-size depth');
  });
  test(rr+' depth unknown is said, never filled in',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=260;
    carry(s,null);
    const f=read(s),e=view(s).queue.exit;
    assert.equal(e.verdict,'unknown');assert.equal(e.sweep,null);assert.equal(e.unfilled,null);
    assert.equal(e.source,'Engine top bid');assert.equal(e.top.units,260);
    assert.equal(badge(f.facts,'Full exit').text,'Full exit: deeper levels not visible');
    assert.equal(badge(f.facts,'Price levels').tone,'need');
    assert.equal(f.facts.record.sweep_avg,null);
  });
  test(rr+' stale ladder and stale quote',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=260;
    carry(s,deep(T+6.5));                       // 3.5 s old: outside the 3 s limit
    let e=view(s).queue.exit;
    assert.equal(e.verdict,'unknown');assert.equal(e.why,'Ladder missing, stale or changed');
    assert.equal(read(s).facts.record.level_events,null);
    hero(s).depth_age_s=3.4;                    // engine depth stale as well: no top either
    e=view(s).queue.exit;
    assert.equal(e.top,null);assert.equal(e.verdict,'unknown');
    assert.equal(badge(read(s).facts,'Full exit').tone,'need');
  });
  test(rr+' no look-ahead · a ladder newer than its envelope or the publication is not used',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=260;
    carry(s,deep(T+9.9));envelope.made=T+9.5;   // ladder stamped after the envelope was made
    assert.equal(view(s).queue.exit.verdict,'unknown');
    assert.equal(read(s).exitVerdict,'unknown');
    carry(s,deep(T+9.9));envelope.made=T+10.4;  // envelope from after this publication
    assert.equal(read(s).exitVerdict,'unknown');
    carry(s,deep(T+9.9));s.pos.t_in=T+9.95;     // quote and ladder predate the fill
    assert.equal(view(s).queue.exit.why,'Waiting for a post-fill quote and depth');
    assert.equal(read(s).facts.record.top_bid,null);
  });
  test(rr+' a newer, smaller top cannot borrow an older ladder',()=>{
    warm(10);
    const s=hold(make(10),rr);hero(s).bqty=hero(s).depth_bqty=100;hero(s).age_s=.05;
    carry(s,deep(T+9.9));                       // ladder still shows 260 at the top
    const e=view(s).queue.exit;
    assert.equal(e.why,'Top size fell · waiting for an updated ladder');
    assert.equal(e.sweep,null);assert.equal(e.top.units,100);
  });
  test(rr+' held strike outside ATM ±100 · estimate in the research record only',()=>{
    const dir=rr==='CE'?1:-1,k=K-100*dir;
    warm(10,K+50*dir);
    const s=hold(make(10,K+50*dir),rr,k,390);
    carry(s,ladder(T+10,[[100,200,2],[99,200,3]]),[100,101,T+10]);
    const q=view(s).queue,f=read(s);
    assert.equal(q.offBand,true);assert.equal(q.exit.verdict,'sweep');assert.equal(q.exit.source,'Observer ladder');
    assert.deepEqual([q.exit.top.units,q.exit.sweep.units,q.exit.sweep.gross,q.exit.walk],[200,390,200*100+190*99,190]);
    assert.equal(q.impact.why,'Needs current delta and IV for this contract');
    // The flow row has no hero quote for this strike: no target vote, no exit claim.
    assert.equal(f.essential,false);assert.equal(f.ready,false);assert.equal(f.exitVerdict,'unknown');
    assert.equal(f.facts.record.top_bid,null);assert.equal(f.facts.record.own_class,null);
  });
  test(rr+' reconnect clears queue history and tracked levels',()=>{
    warm(10);
    const hist=R.create(),a=hold(make(10),rr);
    carry(a,ladder(T+9.9,[[100,1000,5],[99.5,100,1]]));view(a,hist);read(a);
    const b=hold(make(11),rr);
    carry(b,ladder(T+10.9,[[100,100,5],[99.5,100,1]]));
    assert.equal(view(b,hist).queue.events.length,1);
    assert.equal(read(b).facts.record.level_events,1);
    const c=hold(make(12),rr);c.reconnects=1;
    carry(c,ladder(T+11.9,[[100,100,5],[99.5,100,1]]));
    const q=view(c,hist).queue,f=read(c);
    assert.equal(q.events.length,0);assert.equal(q.strongest,null);
    assert.equal(f.reason,'Building queue history');assert.equal(f.facts.record.level_events,0);
    assert.equal(f.facts.record.own_class,null);
  });
}

// ---- Ten-second class before any points ----
for(const rr of ['CE','PE']){
  const lift=s=>Object.assign(hero(s),{imb_q:.5,imb_o:.5,bid:100.5,depth_bid:100.5,ask:101.5});
  const expected=100*Math.tanh(1)*Math.tanh(.5);
  test(rr+' signed prints not published keeps the earlier rule and says so',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);lift(s);
    const f=read(s);
    assert.equal(f.facts.record.own_class,'unverified');near(f.facts.record.own_response,expected,.006);
    near(f.value,.4*expected/.75,1e-9);
    assert.equal(badge(f.facts,'Signed prints').text,'Signed prints: not published for this row');
  });
  test(rr+' aggression · prints agree with the queue change',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);Object.assign(lift(s),{agg_b:120,agg_s:40,cls_b:'REFILLING',cls_s:'DRAIN-FAST'});
    const f=read(s);
    assert.equal(f.facts.record.own_class,'aggression');near(f.value,.4*expected/.75,1e-9);
    assert.equal(badge(f.facts,'10s queue').text,'10s queue: aggression · buy prints lead');
    assert.equal(badge(f.facts,'Signed prints').text,'Signed prints: buy 120/s · sell 40/s');
    assert.equal(f.facts.record.engine_cls,'REFILLING / DRAIN-FAST');
    assert.ok(f.items.some(x=>x.startsWith('Class of the '+K+rr+' change · aggression')));
  });
  test(rr+' docs 179 counterexample · asks pulled, bid ticks up, one sell prints · no points',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);Object.assign(lift(s),{agg_b:0,agg_s:60,cls_b:'HOLDING',cls_s:'PULLED'});
    let f=read(s);
    assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.value,0);near(f.quality,.75,1e-9);
    hero(s).cls_s='HOLDING';f=read(s);          // prints oppose the change, no engine class
    assert.equal(f.facts.record.own_class,'unknown');assert.equal(f.value,0);
    Object.assign(hero(s),{agg_b:90,agg_s:10,cls_so:'PULLED'});f=read(s);
    assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.value,0);
  });
  test(rr+' falling premium mirrors · sell prints with bids not pulled',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);
    Object.assign(hero(s),{imb_q:-.5,imb_o:-.5,bid:99.5,depth_bid:99.5,ask:100.5,agg_b:10,agg_s:90});
    let f=read(s);
    assert.equal(f.facts.record.own_class,'aggression');near(f.value,-.4*expected/.75,1e-9);
    assert.equal(badge(f.facts,'10s queue').tone,'minus');
    hero(s).cls_bo='PULLED';f=read(s);
    assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.value,0);
  });
  test(rr+' quiet is a valid zero · missing volume is unknown',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);hero(s).ttq=500;
    let f=read(s);
    assert.equal(f.facts.record.own_class,'quiet');assert.equal(f.facts.record.own_response,0);
    assert.equal(f.facts.record.own_volume,0);near(f.quality,.75,1e-9);
    hero(s).ss=400;f=read(s);                   // sellers left with no trade at all
    assert.equal(f.facts.record.own_class,'withdrawal');assert.equal(f.value,0);
    hero(s).ss=1000;hero(s).sb=1600;f=read(s);
    assert.equal(f.facts.record.own_class,'build');
    hero(s).ttq=null;f=read(s);
    assert.equal(f.facts.record.own_class,'unknown');assert.equal(f.facts.record.own_response,null);
    assert.equal(f.ready,false);near(f.quality,.35,1e-9);
  });
  test(rr+' absorption · heavy one-sided prints, price held · shown, no points',()=>{
    warm(10);
    const s=hold(make(10),rr,K,130);Object.assign(hero(s),{ttq:700,agg_b:150,agg_s:20});
    const f=read(s);
    assert.equal(f.facts.record.own_class,'absorption');assert.equal(f.value,0);
    assert.equal(badge(f.facts,'10s queue').text,'10s queue: absorption · price held at the ask');
    hero(s).ttq=560;                            // 50 traded against 200 shown: not heavy
    assert.equal(read(s).facts.record.own_class,'unknown');
  });
}

// ---- Absolute price levels through repricing ----
const step=(state,d,t,signed)=>{
  const out=R.bookEvents({depth:{'25000|CE':d}},state.prev,state.events,t,t,signed&&new Map([['25000|CE',signed]]));
  state.prev=out.now;return out.rows[0];
};
const fresh=()=>({prev:new Map(),events:new Map()});
test('a wall that steps up one tick is one event, then is followed until traded through',()=>{
  const st=fresh();
  step(st,ladder(T,[[100,1000,5],[99.9,100,1],[99.8,100,1]],[[100.1,100,1],[100.2,100,1]],10),T);
  let row=step(st,ladder(T+1,[[100.1,1000,5],[100,100,1],[99.9,100,1],[99.8,100,1]],[[100.2,100,1]],10),T+1);
  assert.equal(row.pulses.length,1);
  let p=row.pulses[0];
  assert.deepEqual([p.side,p.cls,p.mark,p.from,p.size,p.traded,p.state,p.confidence],[0,'repriced',100.1,100,1000,false,'resting','medium']);
  near(p.rel,1000/400);
  row=step(st,ladder(T+2,[[100.1,1000,5],[100,100,1],[99.9,100,1],[99.8,100,1]],[[100.2,100,1]],10),T+2);
  assert.deepEqual([row.pulses.length,row.pulses[0].age,row.pulses[0].state,row.pulses[0].now],[1,1,'resting',1000]);
  // The market trades through the wall: the best bid changes and the level is still followed.
  row=step(st,ladder(T+3,[[100,100,1],[99.9,100,1],[99.8,100,1]],[[100.1,500,3],[100.2,100,1]],1010),T+3);
  p=row.pulses.find(x=>x.side===0&&x.mark===100.1);
  assert.deepEqual([p.cls,p.through,p.size,p.volume,p.explained,p.state,p.confidence],
    ['aggression',true,-1000,1000,1,'traded through','medium']);
  assert.equal(row.strongest.mark,100.1);
  // With seller-initiated prints leading, the same loss is high confidence.
  const signed=fresh();
  step(signed,ladder(T+2,[[100.1,1000,5],[100,100,1]],[[100.2,100,1]],10),T+2);
  p=step(signed,ladder(T+3,[[100,100,1]],[[100.1,500,3]],1010),T+3,{buy:5,sell:400}).pulses.find(x=>x.side===0);
  assert.deepEqual([p.cls,p.confidence,p.prints],['aggression','high',1]);
});
test('each class from size, volume and signed prints',()=>{
  const base=()=>ladder(T,[[100,400,4],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],100);
  const next=(bids,asks,volume,signed,st=fresh())=>{
    step(st,base(),T);
    return step(st,ladder(T+1,bids,asks,volume),T+1,signed).pulses;
  };
  // withdrawal: size fell and nothing traded.
  let p=next([[100,100,1],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],100);
  assert.deepEqual([p.length,p[0].cls,p[0].confidence,p[0].size,p[0].delta],[1,'withdrawal','high',-300,-3]);
  // withdrawal: trades explain under a quarter of the loss.
  p=next([[100,100,1],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],150);
  assert.deepEqual([p[0].cls,p[0].confidence],['withdrawal','medium']);
  // unknown: volume could explain it but nothing says which side traded.
  p=next([[100,100,1],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],400);
  assert.deepEqual([p[0].cls,p[0].confidence,p[0].explained],['unknown','low',1]);
  // unknown: prints were mostly on the other side.
  p=next([[100,100,1],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],400,{buy:300,sell:10});
  assert.equal(p[0].cls,'unknown');
  // aggression: seller-initiated prints explain the loss at a bid that still rests.
  p=next([[100,100,1],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],400,{buy:10,sell:300});
  // docs/183 H-06: the averaged rates are the only support here (no crossed price), so one step below high.
  assert.deepEqual([p[0].cls,p[0].confidence,p[0].through,p[0].state,p[0].rateOnly,p[0].attributed],['aggression','medium',false,'resting',true,300]);
  // build: new resting size with no trade.
  p=next([[100,400,4],[99.9,100,1]],[[100.1,900,9],[100.2,100,1]],100);
  assert.deepEqual([p[0].side,p[0].cls,p[0].confidence,p[0].size],[1,'build','high',500]);
  // absorption: the best ask was hit for more than half its size and held.
  p=next([[100,400,4],[99.9,100,1]],[[100.1,380,4],[100.2,100,1]],400,{buy:300,sell:10});
  assert.deepEqual([p.length,p[0].side,p[0].cls,p[0].basis,p[0].volume,p[0].defences],[1,1,'absorption','volume',300,1]);
  // The same volume without signed prints is not called anything.
  assert.equal(next([[100,400,4],[99.9,100,1]],[[100.1,380,4],[100.2,100,1]],400).length,0);
});
test('replenishment is judged on its own interval and does not inherit a volume flag',()=>{
  const st=fresh(),signed={buy:10,sell:300};
  step(st,ladder(T,[[100,400,4],[99.9,100,1]],[[100.1,400,4]],100),T);
  let p=step(st,ladder(T+1,[[100,50,1],[99.9,100,1]],[[100.1,400,4]],450),T+1,signed).pulses;
  assert.deepEqual([p[0].cls,p[0].traded],['aggression',true]);
  p=step(st,ladder(T+2,[[100,400,4],[99.9,100,1]],[[100.1,400,4]],450),T+2,signed).pulses;
  assert.equal(p.length,1);                     // one description per price
  assert.deepEqual([p[0].cls,p[0].traded,p[0].volume,p[0].after,p[0].defences,p[0].size],
    ['replenishment',false,0,'aggression',1,350]);
  // Sixteen seconds later the event has expired.
  assert.equal(step(st,ladder(T+3,[[100,400,4],[99.9,100,1]],[[100.1,400,4]],450),T+3).pulses.length,1);
  for(let i=4;i<=18;i+=2)step(st,ladder(T+i,[[100,400,4],[99.9,100,1]],[[100.1,400,4]],450),T+i);
  assert.equal(step(st,ladder(T+19,[[100,400,4],[99.9,100,1]],[[100.1,400,4]],450),T+19).pulses.length,0);
});
test('a price scrolling into or out of the five visible levels is not an event',()=>{
  const five=[[100,100,1],[99.9,100,1],[99.8,100,1],[99.7,100,1],[99.6,100,1]];
  let st=fresh();
  step(st,ladder(T,five,[[100.2,100,1]],5),T);
  let p=step(st,ladder(T+1,[[100.1,300,1],...five.slice(0,4)],[[100.2,100,1]],5),T+1).pulses;
  assert.deepEqual(plain(p.map(x=>[x.mark,x.cls])),[[100.1,'build']]);
  st=fresh();
  step(st,ladder(T,five,[[100.2,100,1]],5),T);
  p=step(st,ladder(T+1,[...five.slice(1),[99.5,100,1]],[[100.2,100,1]],5),T+1).pulses;
  assert.deepEqual(plain(p.map(x=>[x.mark,x.cls,x.state])),[[100,'withdrawal','gone']]);
});
test('gaps, reordered receipts and falling volume break tracking instead of guessing',()=>{
  const big=[[100,400,4],[99.9,100,1]],small=[[100,50,1],[99.9,100,1]];
  for(const mutate of [d=>{d.stamp=d.received=T+4.5;},d=>{d.volume=90;},d=>{d.received=T-.1;},d=>{d.volume=NaN;}]){
    const st=fresh();
    step(st,ladder(T,big,undefined,100),T);
    const d=ladder(T+1,small,undefined,100);mutate(d);
    const t=Math.max(T+1,d.stamp);
    const out=R.bookEvents({depth:{'25000|CE':d}},st.prev,st.events,t,t);
    assert.equal(out.rows[0]?.pulses.length??0,0);assert.equal(st.events.size,0);
  }
  // A two-to-four second hole keeps the event but lowers its confidence.
  const st=fresh();
  step(st,ladder(T,big,undefined,100),T);
  assert.equal(step(st,ladder(T+3,small,undefined,100),T+3).pulses[0].confidence,'medium');
  // No look-ahead: a ladder stamped after the envelope was made is skipped.
  const late=R.bookEvents({depth:{'25000|CE':ladder(T+1,small)}},new Map(),new Map(),T+1,T+.5);
  assert.equal(late.rows.length,0);
});
test('the flow row shows the strongest tracked level with size, age and confidence',()=>{
  for(const rr of ['CE','PE']){
    warm(10);
    const wall=[[100,200,2],[99.5,3000,9],[99,100,1]],gone=[[100,200,2],[99.5,100,1],[99,100,1]];
    const a=hold(make(10),rr,K,130);carry(a,ladder(T+9.9,wall,[[101,200,2]],500));read(a);
    const b=hold(make(11),rr,K,130);carry(b,ladder(T+10.9,gone,[[101,200,2]],500));read(b);
    const c=hold(make(15),rr,K,130);carry(c,ladder(T+14.9,gone,[[101,200,2]],500));
    for(const i of [12,13,14]){const s=hold(make(i),rr,K,130);carry(s,ladder(T+i-.1,gone,[[101,200,2]],500));read(s);}
    const f=read(c);
    assert.equal(badge(f.facts,'Strongest').text,'Strongest: bid withdrawal 2.6× depth · 4s ago · high');
    const rec=f.facts.record;
    assert.deepEqual([rec.strong_class,rec.strong_side,rec.strong_price,rec.strong_age_s,rec.strong_conf,rec.strong_state,rec.level_events],
      ['withdrawal','bid',99.5,4,'high','resting',1]);
    near(rec.strong_rel,2900/1100);
    const table=f.facts.tables.find(t=>/Tracked price levels/.test(t.title));
    assert.equal(table.rows.length,1);assert.equal(table.rows[0][0],'bid @ 99.50');
    assert.ok(f.facts.tables.some(t=>/Queue change classes/.test(t.title)&&t.rows.length===9));
    bounded(f.facts);
  }
});

// ---- Six models: applicability and evidence, no points ----
test('square-root impact is a stated what-if with an assumed coefficient',()=>{
  for(const rr of ['CE','PE']){
    warm(10);
    const s=hold(make(10),rr,K,130);carry(s,deep(T+9.9));
    const q=view(s).queue,m=q.impact;
    const sigma=.5*15/100*K/Math.sqrt(252),volume=510*22500/2710,unit=sigma*Math.sqrt(130/volume);
    assert.equal(m.assumed,true);assert.equal(m.Y,1);assert.equal(m.formula,'Y × σday × √(Q ÷ Vday)');
    near(m.sigmaDay,sigma);assert.equal(m.volumeDay,Math.round(volume));
    near(m.perUnit,unit);near(m.total,unit*130,.07);near(m.share,100*130/volume);
    assert.equal(m.observedWalk,0);assert.equal(m.caution,null);
    const names=q.models.map(x=>x.name);
    assert.deepEqual(plain(names),['Kyle lambda','Roll spread','Square-root impact','Almgren–Chriss','Avellaneda–Stoikov','Glosten–Milgrom']);
    assert.deepEqual(plain(q.models.map(x=>x.status)),['Not valid now','Not valid now','What-if · coefficient assumed',
      'Not applicable','Not identifiable','Not identifiable']);
    assert.match(q.models[2].evidence,/Y=1 assumed, not fitted/);
    assert.ok(q.models.every(x=>!('points' in x)&&typeof x.evidence==='string'&&x.evidence.length>20));
    assert.equal(q.gate,'Top bid only');
    hero(s).iv=null;
    assert.equal(view(s).queue.impact.perUnit,null);
    assert.equal(view(s).queue.models[2].status,'Not available now');
  }
  const early=make(10);early.now=day+' 09:20:00';early.published_s=Date.parse(day+'T09:20:00+05:30')/1000;
  assert.equal(R.impact(early,early.heroes[4],130).why,'Needs 15 minutes of session volume');
  const big=make(10);
  assert.match(R.impact(big,big.heroes[4],1300).caution,/over 10%/);
});
test('Kyle and Roll publish their sample counts and the reason when invalid',()=>{
  const points=n=>Array.from({length:n},(_,i)=>({t:T+i,px:i%2?K+1:K,vol:100+10*i,bid:K,ask:K+1,quoteAt:T+i}));
  let h=points(40),m=R.micro(h.at(-1),h);
  assert.deepEqual([m.n,m.paired,m.rollPairs,m.midPairs,m.need,m.window],[39,39,38,39,20,90]);
  assert.equal(m.roll,2);assert.equal(m.rollWhy,null);
  assert.equal(m.lambda,100);assert.equal(m.lambdaR2,1);
  assert.equal(m.lambdaMid,0);                  // the midpoint never moved: the bounce is not impact
  assert.equal(R.models(m,null)[0].value,0);assert.match(R.models(m,null)[0].evidence,/midpoint/);
  h=points(12);m=R.micro(h.at(-1),h);
  assert.deepEqual([m.roll,m.lambda,m.lambdaMid],[undefined,undefined,undefined]);
  assert.deepEqual([m.rollWhy,m.lambdaWhy,m.lambdaMidWhy],
    ['Fewer than 20 adjacent trade changes','Fewer than 20 signed pairs','Fewer than 20 signed pairs']);
  h=Array.from({length:40},(_,i)=>({t:T+i,px:K+i,vol:100+10*i,bid:K+i-.5,ask:K+i+.5,quoteAt:T+i}));
  m=R.micro(h.at(-1),h);
  assert.equal(m.roll,undefined);assert.equal(m.rollWhy,'Serial covariance is not negative');
  assert.equal(R.models(m,null)[1].status,'Not valid now');
});
test('walk and proceeds reject malformed ladders and keep partial fills honest',()=>{
  assert.equal(R.walk([[100,10],[100,10]],15,false),null);
  assert.equal(R.walk([[100,0]],5,false),null);
  assert.deepEqual(plain(R.walk([[100,10],[99,10]],15,false)),{filled:15,left:0,money:1495,levels:2,last:99,shown:2});
  assert.deepEqual(plain(R.walk([[100,10],[99,10]],25,false)),{filled:20,left:5,money:1990,levels:2,last:99,shown:2});
  const six=[[100,1],[99,1],[98,1],[97,1],[96,1],[95,100]];
  assert.equal(R.walk(six,10,false).filled,5);  // never deeper than five levels
  assert.equal(R.proceeds(null,130,SLICE,true).verdict,'unknown');
  assert.equal(R.proceeds([[100,200]],130,null,false).top.fees,null);
  assert.equal(R.sweep([[100,10],[99,10]],15,false),1495/15);
});
for(const rr of ['CE','PE'])test(rr+' independent envelope through the real selector and shared model',()=>{
  const page={evidenceObserver:true};
  for(const name of ['levels','research','flows','model']){
    const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
    vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window:page},{filename});
  }
  page.ApexFlows.SWEEP_FROM=day;
  const shared=page.ApexEvidence.create();
  for(let i=0;i<13;i++){
    const s=hold(make(i),rr,K+(rr==='CE'?-150:150),390);
    s.pos.t_in=T-1;s.pos.trigger_t=T-2;
    const d=ladder(T+i-.3,[[100,200,2],[99,200,3]],[[101,400,2]],100+i);
    d.rowId=s.pos.id+(i===12?1:0);
    carry(s,d,[100,101,d.received]);
    page.niftyBreadth=[{day,made:s.published_s,anchors:envelope}];
    const a=shared.next(s,rr,undefined,i+1,'observer').current;
    if(i===0||i===12)assert.equal(a.essential,false);
    if(i===10||i===11){
      assert.equal(a.essential,true);
      assert.equal(a.quoteId,s.pos.id);
      assert.equal(a.heldQuote.key,s.pos.key);
      assert.equal(a.exitVerdict,'sweep');
    }
    assert.equal(s.heroes.length,10);
  }
});
day='2026-12-29';T=Date.parse(day+'T10:00:00+05:30')/1000;
for(const rr of ['CE','PE']){
  test(rr+' D229 off-band quote verifies continuity but never adds its 40% to coverage',()=>{
    flow.reset();
    let f;
    for(let i=0;i<=10;i++){
      const s=hold(make(i),rr,K+(rr==='CE'?-150:150),390);
      s.pos.t_in=T-1;s.pos.trigger_t=T-2;
      const d=ladder(T+i-.3,[[100,200,2],[99,200,3]],[[101,400,2]],100+i);
      d.rowId=s.pos.id;
      carry(s,d,[100,101,d.received]);
      f=read(s);
    }
    assert.equal(f.ready,true);assert.equal(f.essential,true);
    assert.ok(f.quality>0&&f.quality<=.600001);
    assert.match(f.face,/quote only/);
  });
  test(rr+' D229 grade requires full visible size, not a partial or unknown exit',()=>{
    for(const verdict of ['unknown','short','sweep','top']){
      warm(10);
      const s=hold(make(10),rr,K,390);
      const bids=verdict==='top'?[[100,400,3]]:[[100,200,3],[99.5,verdict==='short'?50:300,4]];
      if(verdict==='top') Object.assign(hero(s),{bqty:400,depth_bqty:400});
      carry(s,verdict==='unknown'?null:ladder(T+9.9,bids));
      const f=read(s), met=['top','sweep'].includes(verdict);
      assert.equal(f.exitVerdict,verdict);assert.equal(f.essential,met);
      assert.equal(f.facts.record.size_test_met,met);
      assert.equal(badge(f.facts,'Size test').tone,met?'plus':'need');
    }
  });
}
console.log('PASS '+cases+' queue, price-level, full-exit and model cases (ideas182_queue)');
