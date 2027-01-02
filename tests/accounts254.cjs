'use strict';
// Synthetic publications and in-memory accounts only. The clock, option
// inventory and depths are generated. Production observer handles every fill.
const assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs');
const {day,base}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const file of ['insight-levels','insight-flows','insight-research','accounts254'])
  require('../apex/static/'+file+'.js');
const open=base-2101;
const key='NIFTY|OPT|'+day+'|25000|CE';
const plan={version:1};
const cost=(qty,p,buy)=>money(1.18*(20*Math.ceil(qty/1755)+qty*p*.0003563)+qty*p*(buy?.00003:.0015));
const money=v=>Math.round((v+Number.EPSILON)*100)/100;
const position=i=>({key,strike:25000,rr:'CE',expiry:day,id:2,t_in:open+i,trigger_t:open+i-.25,
  src:'apex_edge',entry:100,entry_ask:100.25,entry_bid:100,qty:975,lots:15,true_fill:true,
  fill_in:'sweep',fill_entry:100.25,buy_fee:cost(975,100.25,true)});
const idea=(i,book='idle')=>({kind:'idea',family:'expansion',key,strike:25000,rr:'CE',expiry:day,
  signal:open+i,id:'i'+i,instrument:2,eligible:true,book,regime:'trend'});
let suites=0,steps=0;
function fixture(options={}){
  const {variants,config=settings,rr='CE'}=options;
  suites++;
  const lab=window.ApexAccounts254.create(config,plan,{variants}),rows=[];
  const ideas=[],closed=[];
  function send(i,o={}){
    const {s,packet}=input(i-2101,{rr,price:o.price??100,qty:o.qty??4000,age:o.age??.1,f:o.move??0,
      extra:{champion:'conductor',...o.extra}});
    const t=s.published_s,d=packet.anchors.context.depth['25000|'+rr];
    packet.anchors.generation=s.reconnects;
    if(o.pos)s.pos=o.pos;
    if(o.sale)closed.push(o.sale);
    s.trades=closed;
    if(o.asks)d.asks=o.asks;
    if(o.bids)d.bids=o.bids;
    if(o.id!=null)s.heroes[0].id=o.id;
    if(o.stamp)d.stamp=t-o.stamp;
    if(o.roll){
      s.heroes=[];s.atm=25200;
      packet.anchors.context.terms={[day]:{['25000|'+rr]:[o.price,o.price+.25,t-.1]}};
    }
    const v=o.vote??-80;
    const frame={current:{at:t,strike:25000,side:rr,quoteId:2,score:v,
      rows:['flow','structure','stocks','anchor'].map(id=>({id,value:v,quality:1})),...o.frame}};
    if(o.badScore)frame.candidates={get(){throw new Error('Generated score packet fault');}};
    const signals=o.signals||[];
    ideas.push(...signals);
    const args={signals,terminal:o.end,sequenceBreak:o.gap,heroes:window.ApexFlows.heroRows(s),decision:o.decision};
    window.niftyBreadth=[packet];
    const before=JSON.stringify([s,packet,frame,args]);
    const r=lab.step(s,frame,args);
    assert.equal(JSON.stringify([s,packet,frame,args]),before,'observer mutated a shared input');
    rows.push(...r.rows);steps++;
    return r.rows;
  }
  send(0);
  return {send,rows,x:lab.x,ideas,closed};
}
function main({gap=false,delayed=false}={}){
  const {send,rows,x,ideas,closed}=fixture();
  const p=position(1);
  send(1,{pos:p});
  send(2,{pos:p,asks:[[100.25,500],[100.5,3500]]});
  send(3,{pos:p,price:131,move:40,vote:80});
  send(4,{pos:p,price:108,move:7,gap});
  send(5,{pos:p,price:107,move:6,bids:delayed?[[107,300]]:[[107,300],[106.75,3000]]});
  send(6,{pos:{...p,pending:true},price:90,qty:delayed?400:4000,move:-10});
  const net=money(975*(88-p.fill_entry)-p.buy_fee-cost(975,88,false));
  send(7,{sale:{...p,t_out:open+7,exit_trigger_t:open+6,fill_out:'sweep',fill_exit:88,net_rs:net,
    fees_rs:money(p.buy_fee+cost(975,88,false)),capital_after:money(100000+net)},price:88,qty:delayed?400:4000});
  if(delayed)send(8,{price:88});
  const next=delayed?9:8;
  send(next,{signals:[idea(next)]});
  send(next+1,{price:99});
  send(next+2,{price:131,move:22});
  send(next+3,{price:130,move:21});
  send(next+4,{end:true});
  assert.equal(x.partial,false);assert.equal(x.ended,true);assert.equal(x.gaps,Number(gap));assert.equal(x.missingSource,0);
  for(const [name,b] of Object.entries(x.books)){
    const events=rows.filter(r=>r.book===name),extra=['C','D'].includes(name);
    const buy=events.find(r=>r.kind==='account_buy'),sale=events.find(r=>r.kind==='account_sell');
    assert.equal(b.invalid,false);assert.equal(b.trades,extra?2:1);assert.equal(b.pending,false);assert.equal(b.holding,false);
    assert.equal(buy.qty,975);assert.equal(buy.at,open+2);
    assert.equal(buy.price,(500*100.25+475*100.5)/975);
    assert.equal(buy.fee,cost(buy.qty,buy.price,true));
    assert.equal(sale.fee,cost(buy.qty,sale.price,false));
    assert.equal(sale.net,money(buy.qty*(sale.price-buy.price)-buy.fee-sale.fee));
    assert.equal(sale.runner,true);assert.equal(sale.at,delayed?open+8:sale.trigger+1);
    assert.equal(sale.interruptions,Number(gap));
    assert.equal(sale.interruptedAt,gap?open+4:null);
    assert.equal(sale.delayed,delayed&&['B','D'].includes(name));
    if(['B','D'].includes(name)){
      assert.equal(sale.reason,'Protect profit');assert.equal(sale.net>0,!delayed);
      assert.equal(events[2].evidence.pressure,.8);assert.equal(sale.price,delayed?88:(300*107+675*106.75)/975);
    }else{
      assert.equal(sale.reason,'Source exit');assert.ok(sale.net<0);assert.equal(b.drawdown,-sale.net);
    }
    assert.equal(b.net,money(events.reduce((n,r)=>n+(r.net||0),0)));
    assert.equal(b.fees,money(events.reduce((n,r)=>n+(r.fee||0),0)));
  }
  assert.equal(x.books.D.cash>x.books.C.cash,!delayed);
  const sizes=rows.filter(r=>r.kind==='account_buy'&&r.origin==='extra').map(r=>r.qty);
  assert.equal(sizes[1]>sizes[0],!delayed,'independent compounded capital');
  return {day,settings,plan,rows,x,ideas,lead:closed};
}
function checks(){
  const pos=position(1);
  // No decision can earn the current quote. A delayed first fill must
  // have both strictly later clocks and the entire affordable ladder.
  {
    const {send,x}=fixture();send(1,{pos});
    assert.deepEqual(send(1,{pos}),[]);
    for(const [i,o] of [[1.5,{age:.5}],[2,{stamp:1}],[3,{qty:974}],[4,{id:4}],[5,{qty:65}]]){
      assert.deepEqual(send(i,{pos,...o}),[]);
    }
    const buy=send(6,{pos});assert.equal(buy.length,4);
    assert.ok(buy.every(r=>r.kind==='account_buy'&&r.qty===975&&r.at-r.signal===5));
    assert.equal(x.books.D.cash,100000);
    send(7,{pos,end:true});assert.equal(x.books.D.invalid,true);
    assert.equal(x.books.D.trades,0);assert.equal(x.books.D.holding,true);
  }
  {
    const {send,x}=fixture();send(1,{pos});send(2,{pos,qty:974});
    const misses=send(6,{pos,qty:974});
    assert.equal(misses.length,4);assert.ok(misses.every(r=>r.kind==='account_miss'));
    assert.deepEqual(send(7,{pos}),[]);assert.equal(x.books.A0.missed,1);
    assert.equal(x.books.A0.fees,0);assert.equal(x.books.A0.holding,false);
  }
  // Exactly the same source trade is considered by all four. Entry refusal
  // only applies at first sight and only to explicit entry challengers.
  {
    const {send,x}=fixture();const offer=send(1,{pos,decision:{allow:false,reason:'Weak after fees'}});
    assert.deepEqual(offer.map(r=>r.kind),['account_signal','account_signal','account_displaced','account_displaced']);
    assert.equal(send(2,{pos}).length,2);assert.equal(x.books.C.displaced,1);
    assert.equal(x.books.A0.holding,true);assert.equal(x.books.C.holding,false);
  }
  {
    const {send,x}=fixture();send(1,{signals:[idea(1)]});
    const priority=send(2,{pos:position(2)});assert.equal(priority.filter(r=>r.kind==='account_miss').length,2);
    assert.equal(priority.filter(r=>r.kind==='account_signal').length,4);
    assert.equal(x.books.C.missed,1);assert.equal(x.books.C.holding,false);
  }
  {
    const {send,x}=fixture();
    assert.deepEqual(send(1,{extra:{pos_pending:{key}},signals:[idea(1)]}),[]);
    assert.deepEqual(send(2,{signals:[{...idea(2),eligible:false}]}),[]);
    send(3,{signals:[idea(3)]});send(4);
    const pair=position(5);
    const displaced=send(5,{pos:pair});assert.equal(displaced.filter(r=>r.kind==='account_displaced').length,2);
    assert.equal(x.books.D.displaced,1);
    send(6,{pos:pair,price:82});const sale=send(7,{pos:pair,price:83});
    assert.ok(sale.every(r=>r.kind==='account_sell'&&r.reason==='Stop'&&r.net<0));
    assert.equal(x.books.D.lost,1);assert.equal(x.books.A0.holding,true);
  }
  // A lead receipt supplies timing only. Its price and capital are unusable
  // for these accounts. No receipt or no subsequent full bid invalidates.
  {
    const {send,x}=fixture();send(1,{pos});send(2,{pos});
    const sale={...pos,t_out:open+3,exit_trigger_t:open+2.1,fill_exit:900};
    assert.ok(send(3,{sale,price:110}).every(r=>r.kind==='account_trigger'&&r.trigger===open+3));
    assert.deepEqual(send(4,{age:1,price:110}),[]);
    assert.deepEqual(send(5,{price:110,qty:974}),[]);
    const exit=send(6,{price:112,roll:true});
    assert.equal(exit.length,4);assert.ok(exit.every(r=>r.kind==='account_sell'&&r.price===112));
    assert.equal(x.books.A0.won,1);
  }
  {
    const {send,x}=fixture();send(1,{pos});send(2,{pos});send(3,{pos:{...pos,pending:true}});
    send(4,{qty:100});send(6,{qty:974});
    assert.equal(x.books.A0.invalid,false);assert.equal(x.books.A0.trades,0);
    assert.equal(x.books.A0.holding,true);
    const sold=send(7,{signals:[idea(7)]});
    assert.equal(sold.filter(r=>r.kind==='account_displaced').length,2);
    assert.equal(sold.filter(r=>r.delayed===true).length,4);
    assert.equal(x.books.A0.trades,1);
  }
  for(const o of [{},{pos,id:5},{pos,extra:{lot_size:25}}]){
    const {send,x}=fixture();send(1,{pos});send(2,{pos});
    const faults=send(3,o);assert.equal(faults.length,4);
    assert.ok(faults.every(r=>r.kind==='account_fault'));
    assert.equal(x.books.A0.invalid,true);assert.equal(x.books.A0.net,0);
  }
  {
    const {send,x}=fixture();
    send(1,{sale:{...position(.25),t_out:open+.75}});
    send(2);assert.equal(x.missingSource,1);assert.equal(x.books.A0.trades,0);
    assert.deepEqual(x.unseenSales,[{key,sourceAt:open+.25,sale:open+.75,previous:open,at:open+1}]);
  }
  // Missing futures pause only the futures leg. Wrong-contract scores
  // cannot tighten exits. The original high survives the interruption.
  {
    const {send,x}=fixture();send(1,{pos});send(2,{pos});
    send(3,{pos,price:130,move:40});
    send(4,{pos,price:121,move:35,extra:{fut_age:5}});
    const triggers=send(5,{pos,price:101,move:2,frame:{quoteId:999}});
    assert.equal(x.books.B.futuresPauses,1);
    assert.equal(triggers.length,2);assert.ok(triggers.every(r=>r.evidence.pressure===0&&r.evidence.peakAt===open+3));
    assert.equal(x.books.B.missingScores,1);
  }
  for(const o of [{gap:true},{extra:{reconnects:9}}]){
    const {send,x}=fixture();send(1,{pos});send(2,{pos});
    send(3,{pos,price:120,move:10});
    const triggers=send(4,{pos,price:102,move:2,...o});
    assert.equal(triggers.length,2);assert.ok(triggers.every(r=>r.evidence.peakAt===open+3));
    assert.equal(x.gaps,1);assert.equal(x.books.D.invalid,false);
    const receipt=send(5,{pos,price:99,extra:o.extra});
    assert.equal(receipt.length,2);assert.ok(receipt.every(r=>r.interruptions===1&&r.net<0));
  }
  // Standalone book variants follow their own eligible signal even while
  // the pair is occupied. Idle gaps between proposals are not market reads.
  {
    const accept=s=>s.book==='X';
    const variants={X:{includePair:false,entries:true,accept},
      X2:{includePair:false,entries:true,adaptive:true,accept},
      Y:{includePair:false,entries:true,accept:s=>s.book==='Y'}};
    const {send,x}=fixture({variants,config:{...settings,hold:5}});
    const offer=send(123,{pos,signals:[idea(123,'X')]});
    assert.deepEqual(offer.map(r=>r.book),['X','X2']);
    send(124,{pos});send(127,{pos});send(129,{pos});send(130,{pos,price:108});
    assert.equal(x.books.X.trades,1);assert.equal(x.books.X2.trades,1);assert.equal(x.books.Y.trades,0);
    assert.equal(x.books.X.status,'Sold · Time limit');assert.equal(x.gaps,0);
    send(180,{signals:[idea(180,'Y')]});assert.equal(x.books.Y.pending,true);
    assert.equal(x.gaps,0);
  }
}
// Deliberately concentrate every funded book on one contract. Timings
// exclude fixture generation, include observer quote lookup, accounting
// and score evaluation. This is not an engine or market-load benchmark.
function benchmark(branches){
  const sizes=[];
  for(let round=0;round<3;round++){
    const primary=window.ApexAccounts254.create(settings,plan);
    const labs=Array.from({length:branches},(_,i)=>window.ApexAccounts254.create(settings,plan,
      {variants:{[i+'_base']:{includePair:false,entries:true},
        [i+'_test']:{includePair:false,entries:true,adaptive:true}}}));
    const times=[],p=position(1),all=[primary,...labs];
    let buys=0,triggers=0,maxOpen=0;
    for(let i=0;i<=1200;i++){
      const elapsed=i===0?0:1+(i-1)*.2;
      const {s,packet}=input(elapsed-2101,{price:101+(i%7)/20,f:Math.floor(i/10)/2,
        extra:{champion:'conductor',pos:i===0?null:p}});
      window.niftyBreadth=[packet];
      const frame={current:{at:s.published_s,side:'CE',strike:25000,quoteId:2,score:17,
        rows:['flow','stocks','anchor','structure'].map(id=>({id,value:17,quality:1}))}};
      const args={signals:i===1?[idea(1)]:[]};
      const begin=performance.now();
      args.heroes=window.ApexFlows.heroRows(s);
      for(const lab of all){
        const r=lab.step(s,frame,args);
        for(const event of r.rows){
          if(event.kind==='account_buy')buys++;
          if(event.kind==='account_trigger')triggers++;
        }
      }
      times.push(performance.now()-begin);
      maxOpen=Math.max(maxOpen,all.reduce((a,lab)=>a+Object.values(lab.x.books).filter(b=>b.holding).length,0));
    }
    assert.equal(buys,4+2*branches);assert.equal(maxOpen,4+2*branches);assert.equal(triggers,0);
    assert.ok(all.every(lab=>Object.values(lab.x.books).every(b=>b.holding&&!b.invalid&&!b.missingBids)));
    const cold=times.slice(0,3);times.sort((a,b)=>a-b);
    const ms=q=>Number(times[Math.floor(q*(times.length-1))].toFixed(4));
    sizes.push({round:round+1,publications:times.length,buys,maxOpen,firstThree:cold.map(t=>Number(t.toFixed(4))),
      p50:ms(.5),p95:ms(.95),p99:ms(.99),max:ms(1)});
  }
  return sizes;
}
if(require.main!==module)module.exports={fixture,position,settings,cost,money,open,day};
else if(process.argv.includes('--json'))console.log(JSON.stringify(main({
  gap:process.argv.includes('--gap'),delayed:process.argv.includes('--delayed')})));
else if(process.argv.includes('--bench')){
  const report={
    command:'node tests/accounts254.cjs --bench',utc:new Date().toISOString(),node:process.version,
    units:'ms per observer publication',source:'Generated prices on one synthetic option at 5 publications per second simulated time. No tape or market connection.',
    scope:'ApexFlows.heroRows and concurrent ApexAccounts254.step only. Excludes generation, detector, IPC, engine and disk. Each round asserts a verified buy in every account, no invalid or missing full bids and no exits during measurement. This is not a tick-loss check.',
    twenty:benchmark(8),twentyFour:benchmark(10)
  };
  console.log(JSON.stringify(report,null,2));
}
else{
  const output=main();
  checks();
  console.log(JSON.stringify({suites,steps,events:output.rows.length}));
}
