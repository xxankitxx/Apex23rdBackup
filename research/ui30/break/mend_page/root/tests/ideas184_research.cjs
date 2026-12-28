'use strict';
// docs/183 H-06 and the research rows of C-02 (response: docs/184).
//   H-06  one traded-volume change must not explain several losses of size.
//   C-02  held figures use what the ACCOUNT paid, the booked buy charge once.
// Constructed publications only. No account, recording, service or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
let envelope=null;
const window={ApexLevels:{cross:()=>null,source:()=>({a:envelope,b:null,route:'independent'})}};
for(const name of ['flows','research']){
  const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window},{filename});
}
const flow=window.ApexFlows,R=window.ApexResearch;
const day='2026-12-23',T=Date.parse(day+'T10:00:00+05:30')/1000,K=25000,SLICE=1755;
const plain=x=>JSON.parse(JSON.stringify(x));
const near=(a,b,eps=.006)=>assert.ok(Number.isFinite(a)&&Math.abs(a-b)<=eps,a+' is not '+b);
let cases=0;
function test(label,fn){
  try{fn();cases++;}catch(e){console.error('FAIL '+label);throw e;}
}
const ladder=(t,bids,asks=[[101,200,2]],volume=1)=>({received:t,stamp:t,volume,bids,asks});
const fresh=()=>({prev:new Map(),events:new Map()});
function step(state,d,t,signed,k='25000|CE'){
  const out=R.bookEvents({depth:{[k]:d}},state.prev,state.events,t,t,signed&&new Map([[k,signed]]));
  state.prev=out.now;return out.rows[0];
}
// Volume the tracker says was executed in the interval ending at `t`:
// every `attributed` plus each shared group once.
function claimed(row,t){
  const now=row.pulses.filter(p=>p.at===t),groups=new Map();
  for(const p of now)if(p.shared)groups.set(p.shared.id,p.shared.volume);
  return now.reduce((v,p)=>v+(p.attributed||0),0)+[...groups.values()].reduce((v,x)=>v+x,0);
}

// ---------------------------------------------------------------- H-06
// 183's counterexample, on both sides of the book and for a call and a put.
for(const k of ['25000|CE','25000|PE'])for(const side of [1,0]){
  test(k+' '+(side?'offers':'bids')+' · two prices each lose 500 on 500 of volume → one shared event, never 1,000',()=>{
    const st=fresh(),two=[[100.1,600,6],[100.2,600,6]],cut=[[100.1,100,1],[100.2,100,1]];
    const mirror=rows=>rows.map(([p,q,n])=>[+(200.1-p).toFixed(2),q,n]);   // 100.1→100, 100.2→99.9
    const quiet=side?[[100,400,4]]:[[100.1,400,4]];
    const book=(t,rows,volume)=>side?ladder(t,quiet,rows,volume):ladder(t,mirror(rows),quiet,volume);
    const rates=side?{buy:300,sell:10}:{buy:10,sell:300};
    step(st,book(T,two,1000),T,rates,k);
    const row=step(st,book(T+1,cut,1500),T+1,rates,k),p=row.pulses;
    assert.equal(p.length,2);
    // Before the fix both were ['aggression','high'] with volume 500 and explained 1 each.
    for(const e of p){
      assert.deepEqual([e.side,e.cls,e.kind,e.size,e.attributed,e.alone,e.volume,e.explained],[side,'shared','shared',-500,null,'aggression',500,.5]);
      assert.notEqual(e.confidence,'high');
      assert.deepEqual(plain(e.shared),{id:k+'#'+(T+1),volume:500,levels:2,loss:1000});
      assert.equal(e.words,'volume 500 across 2 levels · allocation unknown');
      assert.equal(e.execution,'shared · allocation unknown');
    }
    assert.equal(row.shared.length,1);
    assert.deepEqual([row.shared[0].volume,row.shared[0].levels,row.shared[0].loss,row.shared[0].confidence],[500,2,1000,'low']);
    assert.equal(row.shared[0].words,'volume 500 across 2 levels · allocation unknown');
    assert.deepEqual(plain(row.budget),{at:T+1,volume:500,attributed:0,shared:500,unattributed:0,gap:1});
    assert.equal(claimed(row,T+1),500);
  });
}
test('volume that covers every loss is attributed in full, and still never more than it',()=>{
  const st=fresh(),rates={buy:300,sell:10};
  step(st,ladder(T,[[100,400,4]],[[100.1,600,6],[100.2,600,6]],1000),T,rates);
  const row=step(st,ladder(T+1,[[100,400,4]],[[100.1,100,1],[100.2,100,1]],2200),T+1,rates);
  assert.deepEqual(plain(row.pulses.map(p=>[p.cls,p.attributed,p.shared,p.execution])),
    [['aggression',500,null,'consistent with volume'],['aggression',500,null,'consistent with volume']]);
  assert.deepEqual([row.budget.volume,row.budget.attributed,row.budget.shared,row.budget.unattributed],[1200,1000,0,200]);
  assert.equal(row.shared.length,0);
});
test('a crossed price is kept apart from volume alone · one claim takes the budget, the other gets none',()=>{
  // No signed rates. The best offer is gone and the bid reached its price. The second offer only shrank.
  const st=fresh();
  step(st,ladder(T,[[100,400,4]],[[100.1,500,5],[100.2,600,6]],1000),T);
  const row=step(st,ladder(T+1,[[100.1,300,3],[100,400,4]],[[100.2,100,1]],1500),T+1);
  const gone=row.pulses.find(p=>p.side===1&&p.mark===100.1),cut=row.pulses.find(p=>p.side===1&&p.mark===100.2);
  assert.deepEqual([gone.cls,gone.through,gone.execution,gone.attributed,gone.confidence,gone.rateOnly,gone.rateBasis],
    ['aggression',true,'shown by a crossed price',500,'medium',false,null]);
  assert.match(gone.words,/execution shown by a crossed price · volume 500 of 500 lost/);
  assert.deepEqual([cut.cls,cut.attributed,cut.execution,cut.shared],['unknown',0,null,null]);
  assert.ok(claimed(row,T+1)<=500);
});
test('the averaged rates are named, and alone they cost one step of confidence',()=>{
  const base=()=>ladder(T,[[100.1,1000,5],[100,100,1]],[[100.2,100,1]],10);
  // Crossed price and sell-led rates together: high.
  let st=fresh();step(st,base(),T);
  let p=step(st,ladder(T+1,[[100,100,1]],[[100.1,500,3]],1010),T+1,{buy:5,sell:400}).pulses.find(x=>x.side===0&&x.mark===100.1);
  assert.deepEqual([p.cls,p.confidence,p.rateOnly,p.execution],['aggression','high',false,'shown by a crossed price']);
  assert.match(p.rateBasis,/^averaged buy\/sell rate · 10 s half-life · not exact for this interval$/);
  // The same loss with the bid still resting: only the averaged rates say which side traded.
  st=fresh();step(st,base(),T);
  p=step(st,ladder(T+1,[[100.1,100,1],[100,100,1]],[[100.2,100,1]],1010),T+1,{buy:5,sell:400}).pulses.find(x=>x.side===0);
  assert.deepEqual([p.cls,p.confidence,p.rateOnly,p.execution,p.attributed],['aggression','medium',true,'consistent with volume',900]);
  // Absorption rests on the averaged rates alone as well.
  st=fresh();step(st,ladder(T,[[100,400,4],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],100),T);
  p=step(st,ladder(T+1,[[100,400,4],[99.9,100,1]],[[100.1,380,4],[100.2,100,1]],500),T+1,{buy:300,sell:10}).pulses;
  assert.deepEqual([p.length,p[0].cls,p[0].confidence,p[0].rateOnly,p[0].attributed],[1,'absorption','low',true,400]);
});
test('repricing and unchanged volume attribute nothing',()=>{
  let st=fresh();
  step(st,ladder(T,[[100,1000,5],[99.9,100,1],[99.8,100,1]],[[100.1,100,1],[100.2,100,1]],10),T);
  let row=step(st,ladder(T+1,[[100.1,1000,5],[100,100,1],[99.9,100,1],[99.8,100,1]],[[100.2,100,1]],10),T+1);
  assert.deepEqual(plain(row.pulses.map(p=>[p.cls,p.from,p.attributed,p.execution])),[['repriced',100,0,null]]);
  assert.deepEqual([row.budget.volume,row.budget.attributed,row.budget.shared],[0,0,0]);
  st=fresh();
  step(st,ladder(T,[[100,400,4],[99.9,400,4]],[[100.1,400,4]],100),T);
  row=step(st,ladder(T+1,[[100,100,1],[99.9,100,1]],[[100.1,400,4]],100),T+1,{buy:10,sell:300});
  assert.deepEqual(plain(row.pulses.map(p=>[p.cls,p.confidence,p.attributed,p.words])),
    [['withdrawal','high',0,'size left · no volume'],['withdrawal','high',0,'size left · no volume']]);
  assert.equal(claimed(row,T+1),0);
});
test('a refill counts a defence only after an execution that was identified',()=>{
  const start=()=>ladder(T,[[100,400,4],[99.9,400,4]],[[100.1,400,4]],100),sell={buy:10,sell:300};
  const full=t=>ladder(t,[[100,400,4],[99.9,400,4]],[[100.1,400,4]],9999);
  // After aggression at one price.
  let st=fresh();step(st,start(),T);
  let p=step(st,ladder(T+1,[[100,50,1],[99.9,400,4]],[[100.1,400,4]],450),T+1,sell).pulses;
  assert.deepEqual([p[0].cls,p[0].attributed],['aggression',350]);
  let d=full(T+2);d.volume=450;
  p=step(st,d,T+2,sell).pulses;
  assert.deepEqual([p[0].cls,p[0].after,p[0].defences,p[0].volume,p[0].attributed],['replenishment','aggression',1,0,0]);
  // After a withdrawal.
  st=fresh();step(st,start(),T);
  step(st,ladder(T+1,[[100,50,1],[99.9,400,4]],[[100.1,400,4]],110),T+1,sell);
  d=full(T+2);d.volume=110;
  p=step(st,d,T+2,sell).pulses;
  assert.deepEqual([p[0].cls,p[0].after,p[0].defences],['replenishment','withdrawal',0]);
  // After a shared loss the price that traded is unknown, so no defence is counted at either.
  st=fresh();step(st,start(),T);
  p=step(st,ladder(T+1,[[100,50,1],[99.9,50,1]],[[100.1,400,4]],450),T+1,sell).pulses;
  assert.deepEqual(plain(p.map(x=>[x.cls,x.attributed])),[['shared',null],['shared',null]]);
  d=full(T+2);d.volume=450;
  p=step(st,d,T+2,sell).pulses;
  assert.deepEqual(plain(p.map(x=>[x.cls,x.after,x.defences])),[['replenishment','shared',0],['replenishment','shared',0]]);
});
test('two-sided changes share one budget · the rates pick at most one side',()=>{
  const start=()=>ladder(T,[[100,400,4],[99.9,100,1]],[[100.1,400,4],[100.2,100,1]],100);
  const both=v=>ladder(T+1,[[100,50,1],[99.9,100,1]],[[100.1,50,1],[100.2,100,1]],v);
  // No rates, nothing crossed: volume alone says nothing about either side.
  let st=fresh();step(st,start(),T);
  let row=step(st,both(450),T+1);
  assert.deepEqual(plain(row.pulses.map(p=>[p.cls,p.attributed])),[['unknown',0],['unknown',0]]);
  assert.equal(row.budget.unattributed,350);
  // Sell-led rates: the bid loss takes the volume, the ask loss gets none of it.
  st=fresh();step(st,start(),T);
  row=step(st,both(450),T+1,{buy:10,sell:300});
  const bid=row.pulses.find(p=>p.side===0),ask=row.pulses.find(p=>p.side===1);
  assert.deepEqual([bid.cls,bid.attributed,ask.cls,ask.attributed],['aggression',350,'unknown',0]);
  assert.equal(claimed(row,T+1),350);
  // The best offer absorbs while the next offer shrinks: both would need the same 400.
  st=fresh();step(st,ladder(T,[[100,400,4]],[[100.1,400,4],[100.2,600,6]],100),T);
  row=step(st,ladder(T+1,[[100,400,4]],[[100.1,380,4],[100.2,100,1]],500),T+1,{buy:300,sell:10});
  assert.deepEqual(plain(row.pulses.map(p=>[p.mark,p.cls,p.alone,p.attributed,p.defences,p.confidence]).sort((x,y)=>x[0]-y[0])),
    [[100.1,'shared','absorption',null,0,'low'],[100.2,'shared','aggression',null,0,'low']]);
  assert.deepEqual([row.shared[0].volume,row.shared[0].levels,row.shared[0].loss],[400,2,500]);
  assert.equal(claimed(row,T+1),400);
});
test('price movement, order counts and execution are separate fields · orders are never people',()=>{
  const st=fresh();
  step(st,ladder(T,[[99,1000,9]],[[100,1200,7]],100),T);
  const row=step(st,ladder(T+1,[[99,300,1],[98,1000,5]],[[100,1200,7]],100),T+1);
  const at=p=>row.pulses.find(x=>x.side===0&&x.mark===p);
  // docs/183 E-02: −8 orders at ₹99, +5 at ₹98, −3 across the bid book.
  assert.deepEqual([at(99).orderDelta,at(98).orderDelta,at(99).sideOrderDelta,at(98).sideOrderDelta],[-8,5,-3,-3]);
  assert.deepEqual([at(99).delta,at(99).depthDelta],[-8,-3]);       // the older names keep their meaning
  assert.deepEqual([at(99).cls,at(99).size,at(98).cls,at(98).size],['withdrawal',-700,'build',1000]);
  for(const p of row.pulses){
    assert.equal(p.orderNote,'order counts · not participants');
    assert.equal(p.priceMove,p.move);assert.equal(p.execution,null);
    assert.doesNotMatch(JSON.stringify(p),/trader|buyers|sellers|people|participants? (left|joined)/i);
  }
  // The legacy single `pulse` is the event at the best bid, not the larger change one level down.
  assert.equal(row.pulses[0].mark,98);
  assert.deepEqual([row.pulse.mark,row.pulse.side,row.pulse.best,row.pulse.delta],[99,0,true,-8]);
  assert.equal(row.strongest.mark,98);
});
test('invariant · attributed volume never exceeds observed volume over 4,000 generated intervals',()=>{
  let seed=184;
  const rnd=n=>{seed=(seed*1103515245+12345)%2147483648;return Math.floor(seed/65536)%n;};   // high bits: the low bits of this generator repeat
  const side=(best,dir)=>{
    const rows=[];let p=best;
    for(let i=0,n=1+rnd(5);i<n;i++){rows.push([+p.toFixed(2),50*(1+rnd(30)),1+rnd(9)]);p+=dir*.1*(1+rnd(2));}
    return rows;
  };
  let seen={shared:0,aggression:0,absorption:0,intervals:0,full:0};
  for(const k of ['25000|CE','24950|PE']){
    const st=fresh();let volume=1000,t=T;
    for(let i=0;i<2000;i++){
      t+=1+rnd(2);
      const dv=[0,0,50,200,500,1000,3000][rnd(7)];volume+=dv;
      const bid=100+.1*rnd(3),ask=bid+.1*(rnd(3));   // ask may meet the bid: a crossed price
      const before=st.prev.get(k);
      // One step in four keeps the last ladder and only trims a top size, so a held price can absorb.
      const kept=before&&!rnd(4)?before.books.map(rows=>rows.map((r,j)=>j?[...r]:[r[0],Math.max(50,r[1]-10*rnd(3)),r[2]])):null;
      const d=kept?ladder(t,kept[0],kept[1],volume):ladder(t,side(bid,-1),side(ask,1),volume);
      const rates=[null,{buy:300,sell:10},{buy:10,sell:300},{buy:50,sell:50}][rnd(4)];
      const row=step(st,d,t,rates,k);
      if(!row||!before||d.stamp-before.stamp>4)continue;
      seen.intervals++;
      const sum=claimed(row,t);
      assert.ok(sum<=dv+1e-9,'interval '+i+' claims '+sum+' of '+dv);
      const b=row.budget;
      assert.deepEqual([b.at,b.volume],[t,dv]);
      assert.ok(b.attributed>=0&&b.shared>=0&&b.unattributed>=0&&b.attributed+b.shared+b.unattributed===dv);
      assert.ok(sum<=b.attributed+b.shared);     // trimming to eight events can only remove claims
      for(const p of row.pulses.filter(x=>x.at===t)){
        assert.equal(p.attributed===null,p.cls==='shared');
        assert.equal(!!p.shared,p.cls==='shared');
        if(p.cls==='shared'){assert.notEqual(p.confidence,'high');seen.shared++;}
        else assert.ok(p.attributed>=0&&p.attributed<=Math.max(dv,0));
        if(!['aggression','absorption','shared'].includes(p.cls))assert.equal(p.attributed,0);
        if(p.cls==='aggression'){assert.ok(p.attributed<=-p.size);seen.aggression++;}
        if(p.cls==='absorption')seen.absorption++;
        if(p.rateOnly)assert.notEqual(p.confidence,'high');
      }
      if(sum===dv&&dv)seen.full++;
    }
  }
  // The generator really reaches each branch.
  if(process.env.IDEAS184_COUNTS)console.log(JSON.stringify(seen));
  assert.ok(seen.intervals>3000&&seen.shared>20&&seen.aggression>20&&seen.absorption>5&&seen.full>20,JSON.stringify(seen));
});
test('no look-ahead · a later ladder never rewrites an earlier interval’s attribution',()=>{
  const st=fresh(),rates={buy:300,sell:10};
  step(st,ladder(T,[[100,400,4]],[[100.1,600,6],[100.2,600,6]],1000),T,rates);
  const first=plain(step(st,ladder(T+1,[[100,400,4]],[[100.1,100,1],[100.2,100,1]],1500),T+1,rates).pulses);
  // Far more volume arrives afterwards, with a change on the other side of the book.
  const later=step(st,ladder(T+2,[[100,100,1]],[[100.1,100,1],[100.2,100,1]],9000),T+2);
  assert.deepEqual(plain(later.pulses.filter(p=>p.at===T+2).map(p=>[p.side,p.cls,p.attributed])),[[0,'unknown',0]]);
  const strip=p=>{const {response,age,state,now,...rest}=p;return rest;};
  assert.deepEqual(plain(later.pulses.filter(p=>p.at===T+1)).map(strip),first.map(strip));
  assert.equal(later.budget.at,T+2);assert.equal(later.budget.volume,7500);
  // The earlier shared group is still listed once while its rows are on screen, then leaves with them.
  assert.deepEqual(plain(later.shared.map(g=>[g.at,g.volume,g.levels])),[[T+1,500,2]]);
  let last=later;
  for(let i=3;i<=18;i++)last=step(st,ladder(T+i,[[100,100,1]],[[100.1,100,1],[100.2,100,1]],9000),T+i);
  assert.deepEqual([last.pulses.length,last.shared.length],[0,0]);
  // A ladder stamped after the envelope was made is not read at all.
  assert.equal(R.bookEvents({depth:{k:ladder(T+1,[[100,50,1]])}},new Map(),new Map(),T+1,T+.5).rows.length,0);
});

// ---- The display tracker earns no score points ----
function make(i,atm=K){
  const t=T+i;
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=atm+n;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:500+Math.floor(i),age_s:.2,depth_age_s:.2,
      bid:100,depth_bid:100,ask:101,depth_bqty:200,bqty:200,aqty:200,sb:1000,ss:1000,sbo:4,sso:5,imb_q:0,imb_o:0,
      iv:15,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-1,agg_b:300,agg_s:10};
  }));
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm,spot:atm,w0:day,w1:'2026-12-30',heroes,
    reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:K,fut_ask:K+1,
    greek_age_s:.3,lot_size:65,slice_limit:SLICE,book:{capital:14000},chain_stamp_s:T,
    pressure:{chain_age:i,pair_skew_s:2},chain_expiry:day,chain:[K-50,K,K+50].map(k=>[k,100,100])};
}
const key=(k,rr)=>'NIFTY|OPT|'+day+'|'+k+'|'+rr;
function hold(s,rr='CE',k=K,qty=130,extra={}){
  s.pos={id:2*k+Number(rr==='CE'),rr,strike:k,key:key(k,rr),qty,t_in:s.published_s-1,
    trigger_t:s.published_s-1.5,entry:90,src:'constructed',...extra};
  return s;
}
function carry(s,d,term){
  const p=s.pos,k=p.strike+'|'+p.rr;
  envelope={day,made:s.published_s,expiry:day,generation:s.reconnects,
    context:{depth:d?{[k]:d}:{},terms:{[day]:term?{[k]:term}:{}}}};
}
for(const rr of ['CE','PE'])test(rr+' tracked events change the drill-down only · value, quality and size test are identical',()=>{
  const run=moving=>{
    envelope=null;flow.reset();
    for(let i=0;i<10;i++)flow.prepare(make(i));
    let out;
    for(const i of [10,11]){
      const s=hold(make(i),rr);
      const asks=moving&&i===11?[[101,100,1],[101.5,100,1]]:[[101,600,6],[101.5,600,6]];
      carry(s,ladder(T+i-.1,[[100,200,2],[99.5,400,4]],asks,1000+(moving&&i===11?500:0)));
      out=flow(s,rr,{qty:130}).flow;
    }
    return out;
  };
  const still=run(false),moved=run(true);
  assert.equal(still.facts.record.level_events,0);
  assert.equal(moved.facts.record.level_events,2);
  assert.equal(moved.facts.record.strong_class,'shared');
  assert.deepEqual([moved.value,moved.quality,moved.essential,moved.ready,moved.reason],
    [still.value,still.quality,still.essential,still.ready,still.reason]);
});

// ---------------------------------------------------------------- C-02
// docs/183 worked example. Source 97 → 103 on 975 units reads +5,850. The
// account paid 650 × 100 + 325 × 100.50 = 97,662.50 plus a 67.59 buy charge
// and can sell 650 @ 99 + 325 @ 98.50 = 96,362.50 less 208.66: −1,576.25.
const QTY=975,PAID=650*100+325*100.5,BUY_FEE=67.59,SALE=650*99+325*98.5;
const TRUE={entry:97,fill_entry:PAID/QTY,buy_fee:BUY_FEE,true_fill:true,fill_in:'sweep'};
function heldCase(rr,extra=TRUE,bids=[[99,650,5],[98.5,325,3]]){
  const s=hold(make(10),rr,K,QTY,{entry:97,...extra});
  const h=s.heroes.find(x=>x.id===s.pos.id);
  Object.assign(h,{bid:bids[0][0],depth_bid:bids[0][0],bqty:bids[0][1],depth_bqty:bids[0][1],ask:bids[0][0]+.5,aqty:500,ttq:40000});
  carry(s,ladder(T+9.9,bids,[[bids[0][0]+.5,500,4]],10));
  return s;
}
function view(s,hist=R.create()){
  const t=s.published_s,p=s.pos;
  const current={at:t,side:p.rr,strike:p.strike,qty:p.qty,coverage:0,score:null,net:0,
    rows:[15,20,30,12,15,8].map(budget=>({budget,value:null,quality:0}))};
  return hist.sample(s,{current},null);
}
test('the charges in the worked example are the module’s own',()=>{
  near(R.fees(QTY,PAID,true,SLICE),67.59);near(R.fees(QTY,SALE,false,SLICE),208.66);
  near(SALE-208.66-(PAID+67.59),-1576.25,.001);
});
for(const rr of ['CE','PE']){
  test(rr+' before the fix: the source entry in the held formula gave +1,512.64 · now named as an estimate',()=>{
    // No true fill published (an older session): the present estimate stays and carries its basis.
    const d=view(heldCase(rr,{entry:97})),r=d.rows[0];
    near(r.netRs,1512.64);near(r.sourceNetRs,1512.64);
    assert.match(r.basis,/^basis: source reference price, modelled charges/);
    assert.deepEqual([r.basisKind,r.trueFill,r.buy,r.sourceBuy],['source',false,97,97]);
    assert.match(d.costBasis,/source reference price, modelled charges/);
    assert.match(d.cost[0].basis,/^basis: source reference price, modelled charges/);
    assert.equal(d.peak.basisKind,'source');near(d.peak.netRs,1512.64);
  });
  test(rr+' true fill: the held figure is the account’s loss of 1,576.25 · paid price and booked charge once',()=>{
    const d=view(heldCase(rr)),r=d.rows[0];
    near(r.netRs,-1576.25);                      // was +1,512.642 on the present code
    assert.ok(r.netRs<0&&r.netPct<0);
    near(r.buy,100.167,.001);near(r.debit,PAID+BUY_FEE,.001);near(r.buyFee,BUY_FEE,.001);
    // Proceeds are kept apart from profit.
    near(r.proceeds,SALE,.001);near(r.sellFees,208.66);near(r.proceedsNet,SALE-208.66);
    near(r.netRs,r.proceedsNet-r.debit,.002);
    near(r.netPct,100*-1576.25/(PAID+BUY_FEE),.002);
    assert.equal(r.basis,'basis: account fill (order-book sweep), buy charge as booked, modelled sell charges');
    assert.deepEqual([r.basisKind,r.trueFill,r.fillIn,r.unpriced,r.sourceBuy],['account',true,'sweep',false,97]);
    // Both figures side by side: the source reference at the same sale, without and with modelled charges.
    near(r.sourceRs,SALE-97*QTY,.001);near(r.sourceNetRs,1512.64);
    // Best observed value and the queue result are on the same basis.
    near(d.peak.netRs,-1576.25);assert.equal(d.peak.basis,r.basis);near(d.peak.sourceNetRs,1512.64);near(d.peak.proceeds,SALE,.001);
    const q=d.queue;
    assert.equal(q.exit.verdict,'sweep');assert.match(q.exit.basis,/not profit/);
    near(q.exit.sweep.gross,SALE,.001);near(q.exit.sweep.net,SALE-208.66);
    assert.deepEqual([q.result.via,q.result.basisKind,q.result.why],['sweep','account',null]);
    near(q.result.netRs,-1576.25);near(q.result.netRs,q.exit.sweep.net-(PAID+BUY_FEE),.002);
    assert.match(d.costBasis,/^Account fill and booked buy charge/);
    assert.ok(d.warnings.every(w=>!/unavailable/.test(w)));
  });
  test(rr+' the source reference still reconciles to +5,850 at 103 while the account figure stays its own',()=>{
    const d=view(heldCase(rr,TRUE,[[103,975,9]])),r=d.rows[0];
    assert.equal(r.sourceRs,5850);
    const sell=R.fees(QTY,103*QTY,false,SLICE);
    near(r.netRs,103*QTY-sell-(PAID+BUY_FEE));
    near(d.queue.result.sourceRs,5850,.001);assert.equal(d.queue.result.via,'top');
  });
  test(rr+' percent to target is on the account’s debit',()=>{
    const paid=view(heldCase(rr)).cost[0],legacy=view(heldCase(rr,{entry:97})).cost[0];
    const charge=R.fees(QTY,99*QTY,false,SLICE),debit=PAID+BUY_FEE;
    near(paid.nowPct,100*(99*QTY-charge-debit)/debit,.002);
    assert.ok(paid.nowPct<0&&legacy.nowPct>0);
    near(paid.sourceNowPct,legacy.nowPct,.002);
    near(paid.buy,100.167,.001);assert.equal(paid.sourceBuy,97);near(paid.debit,debit,.001);
    assert.deepEqual([paid.basisKind,legacy.basisKind,paid.held],['account','source',true]);
    // The same +10% needs a longer move from the dearer account debit.
    assert.ok(paid.needs[0][1]>legacy.needs[0][1],paid.needs[0][1]+' > '+legacy.needs[0][1]);
    const s=heldCase(rr),h=s.heroes.find(x=>x.id===s.pos.id);
    const target=((debit*1.1+R.fees(QTY,0,false,SLICE))/QTY)/(1-1.18*.0003563-.0015);
    assert.equal(paid.needs[0][1],R.required(h,target-99,5,0));
  });
  test(rr+' an unknown account fill stays unknown · the source figure is never put in its place',()=>{
    for(const broken of [{fill_entry:undefined},{buy_fee:undefined},{fill_entry:0},{buy_fee:-1},{fill_entry:NaN}]){
      const d=view(heldCase(rr,{...TRUE,...broken})),r=d.rows[0];
      assert.deepEqual([r.netRs,r.netPct,r.buy,r.debit,r.basisKind],[null,null,null,null,'unknown'],JSON.stringify(broken));
      assert.equal(r.why,'Account fill price or buy charge not published');
      assert.match(r.basis,/no estimate substituted/);
      near(r.sourceNetRs,1512.64);near(r.proceeds,SALE,.001);   // named, beside it
      assert.equal(d.peak,null);
      assert.ok(d.warnings.some(w=>/Current all-in exit value unavailable\. Account fill price or buy charge not published/.test(w)));
      assert.deepEqual([d.cost[0].nowPct,d.cost[0].buy,d.cost[0].basisKind,d.cost[0].needs],[null,null,'unknown',undefined]);
      assert.deepEqual([d.queue.result.netRs,d.queue.result.why],[null,'Account fill price or buy charge not published']);
    }
  });
  test(rr+' a buy booked at the source print is an account figure marked unpriced',()=>{
    const r=view(heldCase(rr,{...TRUE,fill_in:'ltp'})).rows[0];
    assert.deepEqual([r.basisKind,r.unpriced,r.fillIn],['account',true,'ltp']);
    assert.match(r.basis,/source print · unpriced/);near(r.netRs,-1576.25);
    assert.match(view(heldCase(rr,{...TRUE,fill_in:'touch'})).rows[0].basis,/account fill \(best ask\)/);
  });
  test(rr+' a best value kept on the source basis is not carried onto the account basis',()=>{
    const hist=R.create(),a=heldCase(rr,{entry:97});
    near(view(a,hist).peak.netRs,1512.64);
    const b=heldCase(rr);b.pos.t_in=a.pos.t_in;b.pos.trigger_t=a.pos.trigger_t;
    b.published_s+=.5;b.pos.t_in=a.pos.t_in;carry(b,ladder(T+10.4,[[99,650,5],[98.5,325,3]],[[99.5,500,4]],10));
    const d=view(b,hist);
    assert.equal(d.peak.basisKind,'account');near(d.peak.netRs,-1576.25);
    assert.ok(!d.warnings.some(w=>/below its best observed value/.test(w)));
  });
  test(rr+' the square-root what-if is never added to a ladder figure',()=>{
    const thin=heldCase(rr),busy=heldCase(rr);
    busy.heroes.find(x=>x.id===busy.pos.id).ttq=4000000;
    const a=view(thin),b=view(busy);
    assert.ok(a.queue.impact.total>b.queue.impact.total&&b.queue.impact.total>0);
    assert.deepEqual([a.queue.impact.whatIf,a.queue.impact.addedToLadder,a.queue.impact.assumed],[true,false,true]);
    assert.match(a.queue.impact.label,/not added to the ladder sale figures/);
    near(a.queue.impact.observedWalk,QTY*99-SALE,.001);          // the walk cost is already inside the sweep
    for(const f of [x=>x.rows[0].netRs,x=>x.queue.result.netRs,x=>x.queue.exit.sweep.net,x=>x.peak.netRs,x=>x.cost[0].nowPct])
      assert.equal(f(a),f(b));
    assert.match(a.queue.models[2].evidence,/Shown beside the ladder cost, never added to it/);
  });
}
test('heldBasis and heldResult are exported with the booked charge counted once',()=>{
  const hb=R.heldBasis({...TRUE},QTY,SLICE);
  assert.equal(hb.debit,PAID/QTY*QTY+BUY_FEE);assert.equal(hb.buyFee,BUY_FEE);
  near(hb.sourceDebit,97*QTY+R.fees(QTY,97*QTY,true,SLICE),1e-9);
  const out=R.heldResult(hb,QTY,SALE,R.fees(QTY,SALE,false,SLICE));
  near(out.netRs,-1576.25);assert.equal(out.sourceRs,SALE-97*QTY);
  assert.equal(R.heldBasis(null,QTY,SLICE).kind,'unknown');
  assert.equal(R.heldBasis({...TRUE},QTY,undefined).kind,'unknown');
  assert.equal(R.heldResult(R.heldBasis({entry:97},QTY,SLICE),QTY,null,null).netRs,null);
});
console.log('PASS '+cases+' volume-budget, shared-event and account-basis cases (ideas184_research)');
