'use strict';
// 29 Dec: the three level books (apex/static/sr-level-books.js). Hand-built observations
// only, through the observer's own quote and fee code. No network, engine, broker or disk.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const f of ['insight-flows','insight-levels','insight-research','sr-history','sr-paper','sr-level-books'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/'+f+'.js'),'utf8'))(w);
const day='2026-12-29', later='2026-12-31', base=Date.parse(day+'T10:20:00+05:30')/1000;
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const clone=x=>JSON.parse(JSON.stringify(x)),cash=x=>Math.round((x+Number.EPSILON)*100)/100;
const fee=(qty,px,buy)=>1.18*(20*Math.ceil(qty/1755)+qty*px*.0003563)+qty*px*(buy ? .00003 : .0015);
const S=(level,strength)=>({level,strength});
function rig(modes,{expiry=later,rules=settings,start=base}={}){
  const books=[].concat(modes).map(mode=>w.ApexSRLevelBooks.create({...rules,mode}));
  for(const b of books)b.reset(day);
  // One publication. `ce` and `pe` are the option bids; the ask sits one rupee above.
  function see(i,fut,{sup=null,res=null,score=0,quality=.5,ce=100,pe=100,qty=4000,age=.1,gap=0,terminal=false,reading=true}={}){
    const t=start+i, depth={}, heroes=[];
    for(const [rr,bid,id] of [['CE',ce,2],['PE',pe,3]]){
      depth['25000|'+rr]={stamp:t-age,received:t-age,bids:[[bid,qty]],asks:[[bid+1,qty]]};
      heroes.push({strike:25000,rr,id,bid,ask:bid+1,bqty:qty,aqty:qty,age_s:age,depth_age_s:age,depth_bid:bid,depth_bqty:qty});
    }
    w.niftyBreadth=[{day,made:t-.05,anchors:{day,expiry,generation:gap,made:t-.05,context:{depth}}}];
    const s={mode:'live',feed:'LIVE',phase:'CTS',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
      w0:expiry,health:{lag_s:0},heroes,lot_size:65,slice_limit:1755,atm:25000,
      fut_ltp:fut,fut_age:.1,fut_trade_stamp_s:t-.1,fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},
      published_s:t,reconnects:gap,book:{capital_exact:1},pos:{key:'unrelated',qty:1}};
    const ranks=reading?{day,expiry,last:t,rows:[{at:t,value:score,quality,points:15*quality*score/100,spot:null,fut,
      support:sup,resistance:res}]}:{day,expiry,last:t-1,rows:[]};
    for(const b of books)b.observe(s,ranks,terminal);
    return books.length===1?books[0].snapshot():books.map(b=>b.snapshot());
  }
  return {see,books,book:books[0]};
}
// Futures falls to a support at 25000 (or rises to a resistance there), the signal stands, the next ask fills.
function enter(r,up,opt={}){
  const zone=up?{sup:S(25000,70)}:{res:S(25000,70)}, score=up?30:-30;
  r.see(0,up?25010:24990,{...zone,score,...opt});
  r.see(1,up?25002:24998,{...zone,score,...opt});
  return r.see(2,up?25002.5:24997.5,{...zone,score,...opt});
}
const one=x=>Array.isArray(x)?x[0]:x;

assert.throws(()=>w.ApexSRLevelBooks.create({...settings,mode:'typo'}),/level book/);
assert.throws(()=>w.ApexSRLevelBooks.create({...settings,mode:'level',flat:'14:00'}),/settings/);
assert.deepEqual(Object.values(w.ApexSRLevelBooks.MODES).map(k=>[k.field,k.prefix,k.min]),
  [['srLevel','sr-level-',60],['srAgree','sr-agree-',60],['srTrap','sr-trap-',40]]);

// 1. Entry at the level: support -> CALL, resistance -> PUT. Signal first, fill only on a LATER ask.
for(const mode of ['level','agree'])for(const up of [true,false]){
  const r=rig(mode), zone=up?{sup:S(25000,70)}:{res:S(25000,70)}, score=up?30:-30;
  let x=r.see(0,up?25010:24990,{...zone,score});
  assert.equal(x.signals,0);
  assert.deepEqual(x.watch,{level:25000,side:up?'support':'resistance',strength:70,state:'ready'});
  x=r.see(1,up?25002:24998,{...zone,score,quality:.6});
  assert.equal(x.pending.action,'buy');
  assert.equal(x.pending.rr,up?'CE':'PE');
  assert.equal(x.pos,null,'a signal is never a fill');
  assert.equal(x.signals,1);
  x=r.see(2,up?25002.5:24997.5,{...zone,score});
  const p=x.pos;
  assert.equal(p.rr,up?'CE':'PE');
  assert.equal(p.strike,25000);
  assert.deepEqual([p.level,p.strength,p.side,p.score,p.quality,p.fut],[25000,70,up?'support':'resistance',score,.6,up?25002:24998]);
  assert.equal(p.line,up?24994:25006);
  assert.equal(p.trigger,base+1);
  assert.equal(p.t_in,base+2);
  assert.ok(p.buyQuote>p.trigger&&p.buyDepth>p.trigger&&p.buyQuote<=p.t_in);
  // All-in, whole lots, the buy fee funded from the same cash.
  assert.equal(p.entry,101);
  assert.equal(p.qty,15*65);
  assert.equal(p.buyFee,cash(fee(975,101,true)));
  assert.ok(975*101+p.buyFee<=x.cash&&1040*101+fee(1040,101,true)>x.cash);
  assert.equal(x.cash,100000,'cash moves only when a trade is closed');
  assert.equal(x.watch,null);
  assert.deepEqual(r.book.events().map(e=>e.kind),['signal','bought']);
}

// 2. A level below the strength line never trades; once it is strong enough inside the band it does.
for(const mode of ['level','agree']){
  const r=rig(mode);
  r.see(0,25010,{sup:S(25000,59),score:30});
  let x=r.see(1,25002,{sup:S(25000,59),score:30});
  assert.equal(x.pending,null);assert.equal(x.signals,0);assert.equal(x.watch,null);
  x=r.see(2,25001,{sup:S(25000,60),score:30});
  assert.equal(x.pending.strength,60);
}
{
  const r=rig('trap');
  r.see(0,25005,{sup:S(25000,39)});
  r.see(1,24993);
  const x=r.see(2,25001);
  assert.equal(x.pending,null);assert.equal(x.signals,0);
}

// 3. One entry per touch. Staying in the band or dipping under does not re-fire; 7.5 points away re-arms.
{
  const r=rig('level'), z={sup:S(25000,70)};
  r.see(0,25010,z);
  // No ask big enough for a whole-account buy: the signal lapses after five seconds.
  for(let i=1;i<=6;i++)assert.equal(r.see(i,25002,{...z,qty:65}).pos,null,'a part-size ask is not a fill');
  let x=r.see(7,25002,{...z,qty:65});
  assert.equal(x.pending,null);assert.equal(x.skipped,1);
  assert.equal(x.why,'No fresh full-size ask within five seconds');
  for(const [i,f] of [[8,25001],[9,24999],[10,25002.5],[11,25007],[12,25001]])x=r.see(i,f,z);
  assert.equal(x.signals,1,'not re-armed below 7.5 points away');
  assert.equal(x.watch.state,'close');
  r.see(13,25007.5,z);
  x=r.see(14,25003,z);
  assert.equal(x.signals,2);assert.equal(x.pending.action,'buy');
  // Old quotes cannot fill either.
  for(let i=15;i<=19;i++)assert.equal(r.see(i,25003,{...z,age:3.2}).pos,null,'a stale ask is not a fill');
  // A level first seen with price already inside its band is not a touch.
  const n=rig('level');
  n.see(0,25002,z);
  assert.equal(n.see(1,25001,z).signals,0);
}
{
  // The level gives way while the buy waits: no trade.
  const r=rig('level'), z={sup:S(25000,70)};
  r.see(0,25010,z);r.see(1,25002,{...z,qty:65});
  const x=r.see(2,24994,{qty:65});
  assert.equal(x.pending,null);assert.equal(x.why,'Level gave way before a fill');
  assert.equal(r.see(3,25001,z).signals,1,'a broken level is forgotten until price is back above it and away');
}

// 4. Book 2 wants the score on the same side (15 or more) with 40 % coverage.
for(const [score,quality,why] of [[-20,.9,/Score does not agree/],[14.99,.9,/Score does not agree/],[0,.9,/Score/],[40,.39,/Coverage below 40%/]]){
  const r=rig(['agree','level']), z={sup:S(25000,80),score,quality};
  r.see(0,25010,z);
  const [a,l]=r.see(1,25002,z);
  assert.equal(a.pending,null);assert.equal(a.signals,1);assert.equal(a.skipped,1);assert.match(a.why,why);
  assert.deepEqual(r.books[0].events().at(-1).signal,{level:25000,strength:80,side:'support',score:Number(score.toFixed(2)),quality,fut:25002});
  assert.equal(l.pending.action,'buy','book 1 takes the same touch whatever the score says');
}
{
  const r=rig('agree'), z={res:S(25000,80),score:-15,quality:.4};
  r.see(0,24990,z);
  assert.equal(r.see(1,24998,z).pending.rr,'PE');
  const o=rig('agree'), y={res:S(25000,80),score:20,quality:.9};
  o.see(0,24990,y);
  assert.match(o.see(1,24998,y).why,/Score does not agree/);
}

// 5. Book 3: a break of 6 or more, then back on the safe side within five minutes.
for(const up of [true,false]){
  const r=rig('trap'), k=up?1:-1, zone=up?{sup:S(25000,45)}:{res:S(25000,45)}, f=d=>25000+k*d;
  let x=r.see(0,f(5),zone);
  assert.equal(x.watch.state,'ready');
  x=r.see(1,f(-5.9));
  assert.equal(x.watch.state,'ready','5.9 through is not a break');
  x=r.see(2,f(-6));
  assert.equal(x.watch.state,'broken');
  r.see(3,f(-10));r.see(4,f(-8));
  let i=5;
  for(;i<=301;i+=4)x=r.see(i,f(-2));                      // still the wrong side
  assert.equal(x.signals,0);
  x=r.see(302,f(.5),{score:up?-40:40});                   // exactly 300 s after the break; the score is ignored
  assert.equal(x.pending.rr,up?'CE':'PE');
  assert.deepEqual([x.pending.level,x.pending.strength,x.pending.extreme,x.pending.line,x.pending.breakAt],
    [25000,45,f(-10),f(-10),base+2]);
  assert.match(x.pending.reason,up?/Support reclaimed/:/Resistance lost again/);
  x=r.see(303,f(1));
  assert.equal(x.pos.rr,up?'CE':'PE');assert.equal(x.pos.qty,975);assert.equal(x.pos.trigger,base+302);
  // Thesis broken: futures beyond the extreme of the failed break.
  x=r.see(304,f(-10));
  assert.equal(x.pending,null,'at the extreme is not beyond it');
  x=r.see(305,f(-10.5));
  assert.equal(x.pending.reason,'Break low or high passed');
  assert.equal(x.closed,0);
  x=r.see(306,f(-11),up?{ce:95}:{pe:95});
  assert.equal(x.closed,1);assert.equal(x.trades[0].exit,95);assert.equal(x.trades[0].reason,'Break low or high passed');
}
{
  // One second late: the break stood. Nothing to buy, and the level is dropped.
  const r=rig('trap');
  r.see(0,25005,{sup:S(25000,45)});r.see(1,24994);
  let i=2;
  for(;i<301;i+=4)r.see(i,24996);
  r.see(301,24996);
  let x=r.see(302,25001);
  assert.equal(x.signals,0);assert.equal(x.pending,null);
  // A stream break forgets a break in progress: what happened unseen is not assumed.
  const g=rig('trap');
  g.see(0,25005,{sup:S(25000,45)});g.see(1,24994);
  x=g.see(2,25001,{gap:1});
  assert.equal(x.signals,0);
  // Books 1 and 2 do not trade a come-back; book 3 does not trade a touch.
  const t=rig(['level','trap']), z={sup:S(25000,70)};
  t.see(0,25010,z);
  const [l,p]=t.see(1,25002,z);
  assert.ok(l.pending&&!p.pending);
}

// 6. Exits, each on its own. Every sale waits for a LATER full-size bid.
const exits=[];
function leave(mode,up,steps,expected,rules){
  const r=rig(mode,rules?{rules}:{}), side=up?'ce':'pe';
  let x=one(enter(r,up)), i=3;
  assert.ok(x.pos,'entered');
  for(const [fut,bid,opt] of steps)x=r.see(i++,fut??(up?25003:24997),{[side]:bid??100,...opt});
  if(expected===null)return x;
  assert.equal(x.closed,1,expected);
  const t=x.trades[0];
  assert.equal(t.reason,expected);
  assert.ok(t.sellTrigger>=t.t_in&&t.sellTrigger<t.t_out&&t.sellQuote>t.sellTrigger&&t.sellDepth>t.sellTrigger);
  const charge=t.buyFee+fee(t.qty,t.exit,false);
  assert.equal(t.fees,cash(charge));
  assert.equal(t.net,cash(t.qty*(t.exit-t.entry)-charge));
  assert.equal(x.cash,cash(100000+t.net));
  assert.equal(x.wins+x.losses,1);assert.equal(x.wins,Number(t.net>0));
  assert.equal(x.pos,null);assert.equal(x.pending,null);
  for(const k of ['level','strength','side','score','quality','fut','trigger','buyQuote','buyDepth','sellQuote','sellDepth'])
    assert.ok(t[k]!==undefined&&t[k]!==null,'trade row keeps '+k);
  exits.push(expected);
  return x;
}
for(const up of [true,false]){
  const through=up?24994:25006, near=up?24994.5:25005.5;
  // Thesis broken: futures six points through the level traded against, whatever the option shows.
  let x=leave('level',up,[[near,100],[through,100],[through,97]],'Level broken');
  assert.equal(x.trades[0].exit,97);
  assert.equal(leave('level',up,[[near,100],[near,100]],null).pending,null,'5.5 through holds');
  // Known from futures alone: asked for even with no usable bid, sold at the next full-size one.
  x=leave('agree',up,[[through,100,{qty:65}],[through,99,{qty:65}],[through,98]],'Level broken');
  assert.equal(x.trades[0].exit,98);
  // Target +20 % of the money put in, after both sides' charges.
  x=leave('level',up,[[null,121],[null,123],[null,124]],'Net target');
  assert.equal(x.trades[0].exit,124);assert.ok(x.trades[0].net>0);
  assert.equal(leave('level',up,[[null,121],[null,121]],null).pending,null,'+19.6 % holds');
  // Stop -10 %.
  x=leave('level',up,[[null,92],[null,90],[null,89]],'Net stop');
  assert.equal(x.trades[0].exit,89);assert.ok(x.trades[0].net<0);
  assert.equal(leave('level',up,[[null,92],[null,92]],null).pending,null,'-9.2 % holds');
  // Half of the best gain given back, once that best was 10 % or more.
  x=leave('level',up,[[null,113],[null,110],[null,106],[null,106]],'Half of net peak returned');
  assert.equal(x.trades[0].peak,cash(975*12-(x.trades[0].buyFee+fee(975,113,false))));
  assert.equal(leave('level',up,[[null,109],[null,103],[null,102]],null).pending,null,'a best under 10 % sets no give-back rule');
  // Holding limit.
  x=leave('level',up,[...Array.from({length:10},()=>[null,101]),[null,102]],
    'Holding limit',{...settings,hold:10});
  assert.equal(x.trades[0].sellTrigger,base+12);assert.equal(x.trades[0].exit,102);
}
{
  // Session flatten on an ordinary day, and the earlier one on the contract's own expiry day.
  const r=rig('level',{rules:{...settings,zeroEnd:'10:19',zeroFlat:'10:21',flat:'10:22'}});
  let x=enter(r,true);
  for(let i=6;i<118;i+=4)x=r.see(i,25003);
  assert.equal(x.pending,null);
  x=r.see(120,25003);assert.equal(x.pending.reason,'Session flatten');
  x=r.see(121,25003);assert.equal(x.closed,1);
  x=r.see(122,25010,{sup:S(25000,70)});x=r.see(123,25002,{sup:S(25000,70)});
  assert.equal(x.pending,null);assert.equal(x.why,'Entry window ended');
  const e=rig('level',{expiry:day,rules:{...settings,zeroEnd:'10:21',zeroFlat:'10:22',flat:'15:40'}});
  x=enter(e,true);
  for(let i=6;i<118;i+=4)x=e.see(i,25003);
  x=e.see(120,25003);assert.equal(x.pending.reason,'Session flatten');
  e.see(121,25003);
  const z=rig('level',{expiry:day,rules:{...settings,zeroEnd:'10:20',zeroFlat:'10:22',flat:'15:40'}});
  x=enter(z,true);
  assert.equal(x.pos,null);assert.equal(x.signals,0);assert.equal(x.why,'Expiry entry window ended');
  // No other clock: an ordinary-day touch at 15:20 is taken like any other.
  const late=rig('level',{start:Date.parse(day+'T15:20:00+05:30')/1000});
  assert.equal(enter(late,true).pos.rr,'CE');
}
assert.deepEqual([...new Set(exits)].sort(),['Half of net peak returned','Holding limit','Level broken','Net stop','Net target']);

// 7. Independent cash: each book sizes its next trade on its own balance.
{
  const r=rig(['level','agree','trap']), z={sup:S(25000,70),score:-30};       // book 2 refuses this one
  r.see(0,25010,z);r.see(1,25002,z);r.see(2,25002,z);
  r.see(3,25003,{ce:124});
  let [l,a,t]=r.see(4,25003,{ce:124});
  assert.equal(l.closed,1);assert.ok(l.cash>119000);
  assert.deepEqual([a.cash,a.closed,a.skipped,t.cash,t.closed,t.signals],[100000,0,1,100000,0,0]);
  const y={sup:S(25000,70),score:30};
  r.see(5,25008,y);r.see(6,25002,y);
  [l,a,t]=r.see(7,25002,y);
  assert.equal(a.pos.qty,975);
  assert.ok(l.pos.qty>a.pos.qty);
  for(const x of [l,a]){
    const {qty,entry,buyFee}=x.pos;
    assert.ok(qty*entry+buyFee<=x.cash&&(qty+65)*entry+fee(qty+65,entry,true)>x.cash);
  }
  assert.notEqual(l.pos,a.pos);
  // The same publications never reach the older pair's books.
  assert.equal(w.ApexSRPaper.create(settings).snapshot(),undefined);
}

// 8. Restart: a held position and the closed rows come back only if every figure reconciles.
{
  const r=rig('level');
  enter(r,true);r.see(3,25003,{ce:124});r.see(4,25003,{ce:124});
  const z={sup:S(25000,70)};
  r.see(5,25008,z);r.see(6,25002,z);
  const held=clone(r.see(7,25002,z));
  assert.ok(held.pos&&held.closed===1);
  const fresh=()=>w.ApexSRLevelBooks.create({...settings,mode:'level'});
  let b=fresh();b.reset(day,clone(held),held.at);
  let x=b.snapshot();
  assert.equal(x.pos.qty,held.pos.qty);assert.equal(x.cash,held.cash);assert.equal(x.closed,1);
  assert.match(x.warning,/restarted during holding/);
  assert.ok(!x.disabled&&b.active());
  for(const spoil of [o=>{o.cash+=1;},o=>{o.trades[0].net+=1;},o=>{o.pos.buyFee-=1;},o=>{o.pos.strength=59;},
      o=>{o.pos.side='resistance';},o=>{o.book='srAgree';},o=>{o.policy='[]';},o=>{o.wins=2;},o=>{o.pos.trigger=o.pos.t_in;},
      o=>{o.trades[0].sellQuote=o.trades[0].sellTrigger;},o=>{o.start=50000;},o=>{delete o.prior;},o=>{o.trades=null;},
      o=>{o.signals++;},o=>{o.pos.line+=3;},o=>{o.pos.trigger=o.pos.t_in-6;},
      o=>{o.pos.buyDepth=o.pos.trigger+.00001;},o=>{o.trades[0].sellQuote=o.trades[0].sellTrigger+.00001;}]){
    const bad=clone(held);spoil(bad);
    b=fresh();b.reset(day,bad,held.at);
    assert.ok(b.snapshot().disabled,'a spoiled account is withheld');
  }
  b=fresh();b.reset(day,clone(held),held.at-1);
  assert.ok(b.snapshot().disabled,'a snapshot from another moment is withheld');
  const other=w.ApexSRLevelBooks.create({...settings,mode:'agree'});
  other.reset(day,clone(held),held.at);
  assert.ok(other.snapshot().disabled,'one book never adopts another book\'s account');
  // A signal still waiting for its ask is cancelled, never filled across a restart.
  const p=rig('level');
  p.see(0,25010,z);
  const waiting=clone(p.see(1,25002,z));
  b=fresh();b.reset(day,waiting,waiting.at);
  x=b.snapshot();
  assert.equal(x.pending,null);assert.equal(x.skipped,1);assert.match(x.why,/cancelled at restart/);
  // A stopped book stays stopped and silent.
  b.fail('test');
  assert.ok(b.snapshot().disabled);
}

// 9. Session end and stream breaks.
{
  const r=rig('level'), z={sup:S(25000,70)};
  r.see(0,25010,z);r.see(1,25002,z);
  let x=r.see(2,25002,{...z,terminal:true});
  assert.ok(x.ended&&!x.pending&&!x.pos);assert.equal(x.skipped,1);
  assert.equal(r.book.events().at(-1).kind,'end');
  const g=rig('level');
  g.see(0,25010,z);
  x=g.see(1,25002,{...z,gap:1});
  assert.equal(x.signals,0,'levels are forgotten across a stream break');
  // No S/R reading this second: nothing new is watched, and a held trade still leaves on futures alone.
  const h=rig('level');
  enter(h,true);
  x=h.see(3,24993,{reading:false});
  assert.equal(x.pending.reason,'Level broken');
}

// Keep independent holdings and cash while sharing identical quote lookups.
{
  const original=w.ApexResearch.shadowQuote;
  let calls=0;
  w.ApexResearch.shadowQuote=(...args)=>{calls++;return original(...args);};
  const r=rig(['level','agree']);
  const [l,a]=enter(r,true);
  assert.equal(calls,1,'one funded ask for the same order terms');
  assert.notEqual(l.pos,a.pos);
  r.see(3,25003);assert.equal(calls,2,'one full-size bid on a new publication');
  r.see(4,25003,{ce:105});assert.equal(calls,3);
  assert.equal(l.pos.bid,105);assert.equal(a.pos.bid,105);
  w.ApexResearch.shadowQuote=original;
}

// 10. Cost while flat with no level near: two short loops, nothing journalled.
{
  const r=rig(['level','agree','trap']), z={sup:S(24900,70),res:S(25100,70)};
  r.see(0,25000,z);
  const s={mode:'live',feed:'LIVE',phase:'CTS',now:day+' 10:20:01',w0:later,health:{lag_s:0},heroes:[],lot_size:65,slice_limit:1755,
    atm:25000,fut_ltp:25000,fut_age:.1,fut_trade_age_s:.1,published_s:base+1,reconnects:0};
  const ranks={day,expiry:later,last:0,rows:[{value:10,quality:.5,fut:25000,support:z.sup,resistance:z.res}]};
  const n=20000, t0=process.hrtime.bigint();
  for(let i=1;i<=n;i++){
    s.published_s=ranks.last=ranks.rows[0].at=base+i*.001;
    s.fut_trade_stamp_s=s.published_s-.1;
    s.fut_ltp=ranks.rows[0].fut=25000+(i%7);
    for(const b of r.books)b.observe(s,ranks,false);
  }
  const us=Number(process.hrtime.bigint()-t0)/1000/n;
  for(const b of r.books){
    assert.equal(b.events().length,0);assert.equal(b.snapshot().revision,0);
    assert.equal(b.snapshot().market.gaps,0);
    assert.equal(b.snapshot().market.status,'Futures and S/R current');
    assert.equal(b.snapshot().watch.strength,70);
  }
  console.log('flat, no level near · '+us.toFixed(2)+' microseconds a publication for all three books');
  assert.ok(us<200);
}
console.log('PASS S/R level books · touch to CALL/PUT, strength line, score agreement, failed break and its five minutes, later full-size ask, '+
  'thesis/target/stop/half-peak/limit/flatten exits, all-in whole lots with charges, independent cash, restart');
