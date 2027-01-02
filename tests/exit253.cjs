'use strict';
// Generated publications and private inputs only. The quote, fee, depth and
// observer code are real. No market, tape, application launch or account writes.
const assert=require('node:assert/strict');
const {input}=require('./premium232.cjs');
const {day,base}=require('./observer187.cjs');
global.window={evidenceObserver:true};
const money=x=>Math.round((x+Number.EPSILON)*100)/100;
// Optional read-only health count. Only timestamp and availability fields
// are extracted. No prices, simulated positions, indicator or decision code.
if(process.argv.includes('--clocks')){
  const fs=require('node:fs'),path=require('node:path'),readline=require('node:readline');
  (async()=>{
    const days=[];
    for(const date of ['2026-12-28','2026-12-29','2026-12-30','2026-12-31','2027-01-01']){
      const file=path.join(__dirname,'..','data','evidence',date+'.jsonl');
      if(!fs.existsSync(file)){days.push({date,missing:true});continue;}
      let oneSecondRegressions=0,wholeSecondPrints=0;
      const holds=new Map(),faults={missing:0,regressed:0,ahead:0,disagree:0,printOnly:0,receiptOnly:0,both:0};
      const stream=readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity});
      for await(const row of stream){
        const purchase=/"trade":\["[^"]+",([0-9.]+)/.exec(row);
        if(!purchase)continue;
        const start=+purchase[1],t=+/"at":([0-9.]+)/.exec(row)[1];
        const chunk=/"quoteClock":(\{[^}]+\})/.exec(row);
        const {print:p,printAge:a,receivedAge:b}=chunk?JSON.parse(chunk[1]):{};
        if(Number.isInteger(p))wholeSecondPrints++;
        const rec=holds.get(start)||{n:0,fresh:0,prior:0,firstFreshS:null,longestRun:0,run:0,withBid:0};
        rec.n++;
        if(p>0&&p>=rec.prior&&t>=p&&t-p<=3&&[a,b].every(x=>Number.isFinite(x)&&x>=0&&x<=3)&&
           Math.abs(t-p-a)<=.00051){
          rec.fresh++;rec.prior=p;
          rec.firstFreshS??=money(t-start);
          if(/"heldExit":\{[^}]*"netRs":-?\d/.test(row))rec.withBid++;
          rec.longestRun=Math.max(rec.longestRun,++rec.run);
        }else{
          rec.run=0;
          const why=![p,a,b].every(Number.isFinite)||p<=0?'missing':p<rec.prior?'regressed':
            p>t||a<0||b<0?'ahead':Math.abs(t-p-a)>.00051?'disagree':
            b<=3?'printOnly':a>3||t-p>3?'both':'receiptOnly';
          faults[why]++;
          if(why==='regressed'&&rec.prior-p===1)oneSecondRegressions++;
        }
        holds.set(start,rec);
      }
      const samples=[...holds.values()].map(({prior,run,...sample})=>sample);
      const sum=k=>samples.reduce((n,item)=>n+item[k],0);
      days.push({date,held:samples.length,rows:sum('n'),freshRows:sum('fresh'),
        freshAtOpen:samples.filter(r=>r.firstFreshS===0).length,
        freshThroughout:samples.filter(r=>r.fresh===r.n).length,
        freshAndPriced:sum('withBid'),faults,oneSecondRegressions,wholeSecondPrints,samples});
    }
    console.log(JSON.stringify(days));
  })().catch(e=>{console.error(e.message);process.exitCode=1;});
  return;
}
for(const name of ['insight-levels','insight-flows','insight-research','exit253'])
  require('../apex/static/'+name+'.js');
const api=window.ApexExit253;
// Independent of the observer's fee implementation.
const cost=(n,v,buy)=>1.18*(Math.ceil(n/1755)*20+n*v*.0003563)+n*v*(buy?.00003:.0015);
let scenarios=0;
function fixture({rr='CE',change={},cash=100000,qty=975,cold=0}={}){
  scenarios++;
  const p={t_in:base-cold,trigger_t:base-cold-.7,src:'apex_edge',id:2,
    strike:25000,expiry:day,rr,key:'NIFTY|OPT|'+day+'|25000|'+rr,
    entry:98,entry_bid:100,entry_ask:100.25,qty,lots:qty/65,
    true_fill:true,fill_entry:100.25,fill_in:'sweep',buy_fee:money(cost(qty,100.25,true)),...change};
  let lab=api.create();
  const rows=[],trades=[];
  function net(px){return money((px-p.fill_entry)*qty-p.buy_fee-cost(qty,px,false));}
  function send(i,bid=100,f=0,o={}){
    const {s,packet}=input(i,{price:bid,f,rr,qty:o.size??4000,age:o.age??.1,extra:o.extra});
    s.book.capital_exact=cash;s.champion='conductor';
    const t=s.published_s,depth=packet.anchors.context.depth['25000|'+rr];
    if(o.id!=null)s.heroes[0].id=o.id;
    if(o.depth!=null){s.heroes[0].depth_age_s=o.depth;depth.stamp=t-o.depth;}
    if(o.bids)depth.bids=o.bids;
    if(o.roll){
      s.atm=25200;s.heroes=[];
      packet.anchors.context.terms={[day]:{['25000|'+rr]:[bid,bid+.25,t-.1]}};
    }
    if(o.close){
      s.trades=[{...p,t_out:t,exit_trigger_t:t-.01,fill_exit:bid,fill_out:'sweep',unpriced:false,
        fees_rs:money(p.buy_fee+cost(qty,bid,false)),net_rs:net(bid),capital_after:money(cash+net(bid)),...o.trade}];
      if(o.duplicate)s.trades.push({...s.trades[0]});
      s.book.capital_exact=s.trades[0].capital_after;
      trades.push(...s.trades);
    }else if(!o.flat)s.pos={...p,...o.position};
    window.niftyBreadth=[packet];
    const current={at:t,strike:25000,side:rr,rows:[{id:'flow',value:-80,quality:1}],...o.current};
    const frame={current},before=JSON.stringify([s,packet,frame]);
    const out=lab.step(s,frame,o.terminal,o.broken,window.ApexFlows.heroRows(s));
    assert.equal(JSON.stringify([s,packet,frame]),before,'the account and market snapshots must remain immutable');
    assert.deepEqual(lab.step(s,frame).rows,[],'duplicate publication');
    for(const row of out.rows)rows.push({...row,at:t,day,v:1,seq:rows.length+1});
    return out;
  }
  const one=k=>rows.find(r=>r.kind==='protect_'+k);
  const all=k=>rows.filter(r=>r.kind==='protect_'+k);
  const prime=()=>{send(0);send(1,115,30);send(2,108,8);assert.ok(one('signal'));};
  const restart=()=>{const carry=JSON.parse(JSON.stringify(lab.checkpoint()));lab=api.create();
    rows.push(...lab.resume(carry));};
  return {send,one,all,prime,net,p,restart,rows,trades,checkpoint:()=>lab.checkpoint()};
}

// Isolate the interface contract with the closing Python reader. No logs
// other than this JSON document are written when called in fixture mode.
if(process.argv.includes('--json')){
  const {send,prime,rows,trades}=fixture();
  const segmented=process.argv.includes('--segmented'),d=segmented?3:0;
  if(segmented){
    send(0);send(1,135,50);send(2,126,3,{extra:{fut_age:4}});
    send(3,110,0);send(4,115,30);send(5,108,8);
  }else prime();
  send(d+3,105,4,{size:130,bids:[[105,130],[104,500],[103,600]]});
  send(d+4,117,12);send(d+5,94,12,{close:true});
  const {x}=send(d+6,94,12,{flat:true,terminal:true});
  console.log(JSON.stringify({day,rows,trades,summary:x}));
  return;
}

if(process.argv.includes('--timing')){
  // Time the detached decision callback alone, including the true sweep and
  // fee code. Input creation, quote mapping and timestamping are outside it.
  const records=[];
  for(const held of [false,true]){
    const lab=api.create(),{p}=fixture(),samples=[];
    let x;
    for(let i=0;i<=5500;i++){
      const {s,packet}=input(i/10,{price:100+i%5*.05,f:0});
      s.champion='conductor';
      if(held)s.pos=p;
      window.niftyBreadth=[packet];
      const map=window.ApexFlows.heroRows(s);
      const start=process.hrtime.bigint();
      x=lab.step(s,{},false,false,map).x;
      const dt=Number(process.hrtime.bigint()-start)/1000;
      if(i>500)samples.push(dt);
    }
    assert.equal(x.active,Number(held));
    assert.equal(x.futuresPauses,0);
    if(held){
      const {s}=input(551);
      s.champion='conductor';
      const closed=lab.step(s,{},true).rows[0];
      assert.ok(closed.checks>=5498,'measurement must consume actual eligible full bids');
    }
    samples.sort((a,b)=>a-b);
    records.push({held,samples:samples.length,units:'microseconds',
      median:samples[2499],p95:samples[4749],p99:samples[4949],max:samples.at(-1)});
  }
  console.log(JSON.stringify(records));return;
}

for(const rr of ['CE','PE'])for(const sale of [94,126]){
  const {send,prime,net,p,one,all}=fixture({rr});
  prime();
  const signal=one('signal');
  assert.equal(signal.altTrigger,base+2);
  assert.equal(signal.peak,net(115));assert.equal(signal.net,net(108));
  assert.equal(signal.pressure,-80);assert.equal(signal.noise,0);
  assert.equal(signal.floor,money(net(115)*(.35+.35*(22/30)+.15*.8)));
  assert.equal(one('fill'),undefined);
  // First later bid is worse. A second, much better one must never replace it.
  send(2.2,116,6,{age:.2});assert.equal(one('fill'),undefined);
  send(2.4,119,5,{depth:.5});assert.equal(one('fill'),undefined);
  send(3,105,4,{size:130,bids:[[105,130],[104,500],[103,600]]});
  send(4,117,12);
  const {x}=send(5,sale,12,{close:true});
  const r=one('end'),px=(105*130+104*500+103*345)/975;
  assert.equal(all('fill').length,1);assert.equal(all('signal').length,1);
  assert.equal(r.state,'filled');assert.equal(r.altOut,base+3);
  assert.equal(r.altSellQuote,base+2.9);assert.equal(r.altSellDepth,base+2.9);
  assert.equal(r.altExit,px);assert.equal(r.altNet,net(px));
  assert.equal(r.altFees,money(p.buy_fee+cost(p.qty,px,false)));
  assert.equal(r.baseNet,net(sale));assert.equal(r.delta,money(net(px)-net(sale)));
  assert.equal(r.runnerLost,sale===126);assert.equal(r.altRunner,false);
  assert.equal(r.peak,net(117));assert.equal(r.peakAt,base+4);
  assert.equal(x.active,0);assert.equal(x.matched,1);assert.equal(x.unknown,0);
  assert.equal(r.estimated,false);assert.equal(r.qty,975);assert.equal(r.entry,100.25);
}

// A later full-size book can lose money. Both fees still apply, including a
// second order slice. A futures pause after the decision does not lose a bid.
{
  const {send,prime,one,net}=fixture({cash:200000,qty:1950,change:{fill_in:'touch'}});
  prime();
  send(3,115,4,{size:130});
  send(4,112,6,{position:{mark_stale:true}});
  send(5,97,4,{extra:{fut_trade_stamp_s:null}});
  send(6,108,12,{close:true,trade:{fill_out:'touch'}});
  const r=one('end');assert.equal(r.altOut,base+5);
  assert.equal(r.estimated,true);assert.equal(r.altNet,net(97));assert.ok(r.delta<0);
}
for(const stale of [{age:4},{size:65},{position:{mark_stale:true}},{depth:-.2}]){
  const {send,one,prime}=fixture();
  prime();send(3,130,25,stale);send(5,126,24,stale);send(5.01,128,40);
  send(6,90,1,{close:true});
  assert.equal(one('fill'),undefined);assert.equal(one('end').state,'unknown');
  assert.equal(one('end').delta,null);
}
for(const o of [{id:4},{extra:{blackout:{on:true,gaps_today:1}}},{extra:{reconnects:1}},
                {broken:true},{position:{qty:130}},{position:{src:'other'}},
                {position:{entry_bid:97}},{position:{entry_ask:117}},
                {position:{id:7}},{position:{pending:{since:base+3}}}]){
  const {send,one,prime}=fixture();
  prime();send(3,109,5,o);send(4,125,20);send(5,95,1,{close:true});
  assert.equal(one('fill'),undefined);assert.equal(one('end').state,'unknown');
}
for(const change of [{fill_in:'ltp'},{buy_fee:0},{entry_ask:null},{unresolved:true},
                     {adjustment:'other'},{true_fill:false},{entry_bid:0},{lots:7}]){
  const {send,one}=fixture({change});
  send(0);send(1,115,30);send(2,104,7);send(3,103,2);send(4,97,1,{close:true});
  assert.equal(one('end').state,'unknown');assert.equal(one('signal'),undefined);
}

// A favourable sale cannot be credited against an altered receipt, an
// already decided exit, or a purchase with no reliably observed start.
for(const trade of [{fill_out:'ltp'},{fees_rs:0},{net_rs:123},{true_fill:false},{src:'other'},
                    {entry_bid:110},{entry_ask:201},{exit_trigger_t:base+2.5},{t_out:base+6},
                    {capital_after:1},{buy_fee:1}]){
  const {send,prime,one}=fixture();prime();send(3,108,5);send(4,99,1,{close:true,trade});
  const r=one('end');assert.equal(r.state,'unknown');assert.equal(r.delta,null);
  assert.equal(r.altNet,null);
}
for(const o of [{flat:true},{close:true,duplicate:true},{terminal:true},{close:true,broken:true}]){
  const {send,prime,one}=fixture();prime();send(3,99,1,o);
  assert.equal(one('end').state,'unknown');assert.equal(one('end').delta,null);
}
{
  const {send,one}=fixture({cold:12});send(0);send(1,115,22);send(2,102,1);
  send(3,90,0,{close:true});
  assert.equal(one('signal'),undefined);assert.match(one('end').reason,/in progress/);
}
{
  const {send,one}=fixture();send(0);send(1,115,22);
  send(2,104,4,{position:{pending:{since:base+2}}});
  send(3,103,2);send(4,92,1,{close:true,trade:{exit_trigger_t:base+2}});
  assert.equal(one('signal'),undefined);assert.equal(one('end').state,'unchanged');
}
for(const extra of [{fut_age:3.1},{fut_trade_age_s:.9},{fut_trade_stamp_s:base+2.2}]){
  const {send,one}=fixture();send(0);send(1,122,32);send(2,102,2,{extra});
  send(3,126,1);send(4,90,0,{close:true});
  assert.equal(one('signal'),undefined);assert.equal(one('end').state,'unknown');
  assert.equal(one('end').peakAt,base+3);assert.equal(one('end').checks,3);
  assert.equal(one('end').futuresPauses,1);assert.equal(one('end').firstPause,base+2);
  assert.equal(one('end').segmented,true);
}
// A sparse futures path can support a NEW observed episode, never an
// extrapolation or a new sale against a high set before the gap.
for(const rr of ['CE','PE'])for(const openingGap of [false,true]){
  const {send,one,net}=fixture({rr});
  const pause={extra:{fut_trade_age_s:4,fut_trade_stamp_s:base-4}};
  send(0,100,0,openingGap?pause:{});
  send(1,135,50,openingGap?pause:{});
  send(2,130,18,{extra:{fut_trade_stamp_s:base-2,fut_trade_age_s:4}});
  // The futures timestamp looks fresh, but still precedes the last gap.
  send(2.5,99,-5,{extra:{fut_trade_stamp_s:base+1.8,fut_trade_age_s:.7}});
  send(3,107,3); // A new futures baseline. No invented sale across the gap.
  send(4,114,33);
  send(5,112,10); // A stale ₹135 peak could already have fired. It must not.
  assert.equal(one('signal'),undefined);
  send(6,106,8);
  const signal=one('signal');
  assert.equal(signal.segmented,true);assert.equal(signal.segmentStart,base+3);
  assert.equal(signal.segmentAt,base+4);assert.equal(signal.segmentPeak,net(114));
  assert.equal(signal.allPeak,net(135));assert.equal(signal.bestMove,30);
  assert.equal(signal.noise,.2*Math.abs(net(114)-net(112)));
  send(7,102,9,{extra:{fut_trade_stamp_s:null}});
  assert.equal(one('fill').segmented,true);
  const {x}=send(8,91,8,{close:true});
  const end=one('end');
  assert.equal(end.peak,net(135));assert.equal(end.segmentPeak,net(114));
  assert.equal(end.segmented,true);assert.equal(end.state,'filled');
  assert.equal(end.altNet,net(102));assert.equal(x.segmentedFills,1);
  assert.equal(x.segmented,1);assert.equal(x.unknown,0);
}
{
  const {send,prime,one}=fixture();
  prime();send(3,108,6,{extra:{fut_age:5}});send(4,94,1,{close:true});
  assert.equal(one('end').segmented,false);assert.equal(one('end').state,'filled');
}
{
  const {send,one,restart}=fixture();
  send(0,100,0,{extra:{fut_age:5}});restart();send(1,110,4);
  assert.equal(one('end').segmented,true);assert.equal(one('end').state,'unknown');
}
{
  const {send,prime,one}=fixture();prime();
  send(3,107,1,{extra:{blackout:{on:true,gaps_today:1}}});
  send(4,111,1);send(5,91,0,{close:true});
  assert.equal(one('end').state,'unknown');assert.equal(one('fill'),undefined);
}
{
  const {send,one}=fixture();send(0);send(1,115,22);send(7,103,2);send(8,94,1,{close:true});
  assert.match(one('end').reason,/Continuity/);
}
// Future direction still favourable or the net peak too small to exceed friction.
for(const [peak,move] of [[126,44],[100.5,4]]){
  const {send,one}=fixture();send(0);send(1,peak,30);send(2,98,move);send(3,96,2,{close:true});
  assert.equal(one('signal'),undefined);assert.equal(one('end').state,'unchanged');
  assert.equal(one('end').peakRunner,peak===126);assert.equal(one('end').delta,0);
}
// A quote cannot be reused to trigger a sale solely because futures moved.
{
  const {send,one}=fixture();send(0);send(1,120,25);send(2,108,26);
  send(3,108,2,{age:1.1});assert.equal(one('signal'),undefined);
  send(4,106,1,{current:{side:'PE'}});assert.equal(one('signal').pressure,null);
  send(5,104,1,{roll:true});assert.equal(one('fill').altExit,104);
}
for(const stage of [0,2,3]){
  const {send,prime,restart,one,all}=fixture();
  if(stage===0)send(0);else prime();
  if(stage===3)send(3,108,6);
  restart();send(4,125,4);send(5,110,3);const {x}=send(6,93,1,{close:true});
  assert.equal(all('open').length,1);assert.equal(all('end').length,1);
  assert.equal(one('end').state,'unknown');assert.equal(x.unknown,1);assert.equal(x.opened,1);
  assert.equal(x.matched,0);assert.equal(x.active,0);
}
{
  const {prime,checkpoint}=fixture();prime();const valid=checkpoint();
  for(const change of [{protocol:'other'},{counts:[1,1,1]},{through:0},{open:null}]){
    assert.throws(()=>api.create().resume({...valid,...change}),/Invalid/);
  }
}
// Runner convention used by evolution_accounts.py uses the paid premium.
// Here the booked return sits between 20% of deployed capital and 20% of cash.
{
  const {send,prime,one,p}=fixture();prime();send(3,103,5);
  send(4,120.75,12,{close:true});
  const r=one('end');assert.ok(r.baseNet>=.2*p.fill_entry*p.qty&&r.baseNet<.2*r.cash);
  assert.equal(r.baseRunner,true);assert.equal(r.runnerLost,true);
}
// A new purchase of the same contract cannot inherit the earlier exit. The
// earlier sale keeps its own cost basis and never consumes the opening quote.
{
  const {send,prime,p,all}=fixture();prime();send(3,108,5);send(4,96,1,{close:true});
  p.t_in=base+6;p.trigger_t=base+5;
  send(6,101);send(7,112,8);send(8,115,9,{close:true});
  const [first,second]=all('end');
  assert.notEqual(first.id,second.id);assert.equal(first.state,'filled');
  assert.equal(second.state,'unchanged');assert.equal(second.altTrigger,null);assert.equal(second.checks,1);
}
// A stale receipt cannot rewind the option bid or become a favourable fill.
{
  const {send,one}=fixture();send(0);send(1,115,20);send(2,99,2,{age:1.5});
  assert.equal(one('signal'),undefined);
  send(3,105,1);send(4,101,2);send(5,115,4,{age:1.5});send(6,94,1,{close:true});
  assert.equal(one('end').state,'filled');assert.equal(one('end').altExit,101);
}
for(const extra of [{conductor:{policy:'other'}},{conductor:{policy:'pair',fault:'stopped'}},
                     {health:{lag_s:6}},{phase:'PRE'}]){
  const {send,prime,one}=fixture();prime();send(3,108,4,{extra});send(4,96,3,{close:true});
  assert.equal(one('end').state,'unknown');assert.equal(one('fill'),undefined);
}
// The gateway emits an explicit null for an absent close trigger or entry
// trigger. Verify that optional nulls do not discard an otherwise exact match.
{
  const {send,one,prime}=fixture({change:{trigger_t:undefined}});
  prime();send(3,102,5);send(4,91,0,{close:true,trade:{trigger_t:null,exit_trigger_t:null}});
  assert.equal(one('end').state,'filled');assert.equal(one('end').sellTrigger,base+4);
}
console.log('Lead full-size profit protection: '+scenarios+' generated cases passed');
