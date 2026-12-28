'use strict';
// Pure, constructed cases. No app, file writes, tape, broker or HTTP calls.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
const w={ApexLevels:{cross:()=>null}};
const get=name=>fs.readFileSync(path.join(__dirname,'../../apex/static/'+name+'.js'),'utf8');
for(const name of ['insight-flows','insight-research'])vm.runInNewContext(get(name),{window:w});
const r=w.ApexResearch,day='2026-12-22',next='2026-12-29',t=Date.parse(day+'T10:00:00+05:30')/1000;
const k=(strike,rr)=>strike+'|'+rr,code=(strike,rr)=>'NIFTY|OPT|'+day+'|'+k(strike,rr);
const hero=(strike,rr)=>({strike,rr,key:code(strike,rr),bid:100,ask:101,bqty:200,aqty:200,age_s:.2,
  depth_age_s:.2,depth_bid:100,depth_bqty:200,iv:15,delta:rr==='CE'?.5:-.5,gamma:.003,theta:-.05,vega:3,
  ttq:200,sbo:5,sso:5,imb_o:0,imb_q:0});
const state=(x,atm=25000)=>({now:new Date((t+x+19800)*1000).toISOString().slice(0,19).replace('T',' '),
  atm,mode:'live',feed:'LIVE',health:{lag_s:.3},blackout:{on:false,gaps_today:0},reconnects:0,
  published_s:t+x,champion:'test',book:{capital:14000,capital_exact:14000,funded_cash:13000},
  slice_limit:1755,lot_size:65,w0:day,w1:next,greek_age_s:.2,expiry_close:'15:30',fo_close:'15:45',
  heroes:[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>hero(atm+n,rr))),trades:[]});
const book=(at,qty=65)=>({stamp:at,received:at,bids:[[100,qty,5],[99,65,1]],asks:[[101,300,5]],volume:10});
function hold(s,rr='CE',strike=24900,when=t){
  s.pos={key:code(strike,rr),strike,rr,t_in:when,trigger_t:when-.2,qty:130,src:'test',entry:95,expiry:day};
  return s;
}
function aux(s,d,extra={}){
  const b={made:s.published_s,day,stocks:[]},ref=s.pos||{strike:s.atm,rr:'CE'},key=k(ref.strike,ref.rr);
  b.anchors={day,made:s.published_s,generation:s.reconnects,expiry:day,context:{
    depth:{[key]:d},terms:{[day]:{[key]:[100,101,d.received]}},oiClock:'field',...extra}};
  return b;
}
function frame(s){
  const base={at:s.published_s,qty:130,rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10,points:budget/10})),
    coverage:100,net:10,essential:true,score:10,grade:'Well supported',pending:false};
  base.rows[4].reactions={FUT:{support:{id:'s',strength:40,known:33600,level:24990},
    resistance:{id:'r',strength:30,distance:40,known:33625,level:25040}}};
  return {current:{...base,side:s.pos?.rr||'CE',strike:s.pos?.strike||s.atm},
    other:{...base,side:'PE',strike:s.atm,score:null},reviews:[]};
}
function step(obs,s,d,b=aux(s,d),f=frame(s)){return obs.sample(s,f,b);}
for(const rr of ['CE','PE']){
  const dir=rr==='CE'?1:-1,strike=25000-dir*100,hist=r.create();
  for(const shift of [0,50,-50,0]){
    const i=shift===0?1:shift===50?2:3,s=hold(state(i,25000+dir*shift),rr,strike);
    const f=frame(s),before=JSON.stringify(f),a=step(hist,s,book(t+i),undefined,f);
    assert.equal(a.desiredKeys.length,8);
    assert.equal(new Set(a.desiredKeys).size,8);
    assert.equal(a.rows[0].k,k(strike,rr));
    assert.equal(a.rows[0].bid,99.5);
    assert.equal(a.rows[0].topQty,65);
    assert.equal(a.rows[0].offBand,shift===50);
    assert.equal(a.rows[0].rank,null);
    assert.equal(a.peak.price,99.5);
    assert.equal(JSON.stringify(f),before);
  }
}
const off=()=>hold(state(1,25050));
for(const invalidate of [
  (s,d,b)=>{d.received=t-.1;},(s,d)=>{d.stamp=t-.2;},(s,d)=>{d.bids=[[100,65,1]];},
  (s,d)=>{delete d.received;},(s,d)=>{d.stamp=t+1.1;},(s,d)=>{d.asks=[[99,200,3]];},
  (s,d,b)=>{b.anchors.expiry=next;},(s,d,b)=>{b.anchors.generation=1;},
  (s,d,b)=>{b.anchors.context.terms[day]['24900|CE'][2]=t;},
  s=>{s.pos.expiry=next;},s=>{s.pos.key=code(24950,'CE');},s=>{s.pos.trigger_t=t+1;},
  s=>{s.heroes.push({...hero(24900,'CE'),age_s:7});},
  s=>{s.heroes.push(hero(24900,'CE'),hero(24900,'CE'));},
  s=>{s.heroes.push({...hero(24900,'CE'),key:code(24900,'PE')});},
  s=>{s.heroes[0].key=s.pos.key;},
]){
  const s=off(),d=book(t+1),b=aux(s,d);
  invalidate(s,d,b);
  const a=step(r.create(),s,d,b);
  assert.equal(a.rows[0].bid,undefined,invalidate.toString());
  assert.equal(a.peak,null,invalidate.toString());
}
for(const field of ['received','stamp']){
  const s=hold(state(1)),d=book(t+1);
  d[field]=t-.1;
  const a=step(r.create(),s,d);
  assert.equal(a.peak,null);
  assert.match(a.rows[0].why,/post-fill/);
}
{
  const s=hold(state(.1)),a=step(r.create(),s,book(t+.1));
  assert.equal(a.peak,null); // hero receipt predates fill
}
{
  const hist=r.create(),s=hold(state(1)),a=step(hist,s,book(t+1));
  assert.ok(a.peak.netRs>0);
  const after=hold(state(2)),d=book(t+2),f=frame(after);
  after.heroes[0].bid=after.heroes[0].depth_bid=d.bids[0][0]=90;
  d.bids[1][0]=89;f.current.rows[2].value=-10;
  const b=step(hist,after,d,undefined,f);
  assert.ok(b.rows[0].netRs<0);
  assert.ok(b.warnings.some(x=>x.includes('opposes')));
  assert.ok(b.warnings.some(x=>x.includes('below its best')));
  const re=hold(state(3),'CE',24900,t+2.1);
  assert.equal(step(hist,re,book(t+2)).peak,null);
}
{
  const hist=r.create(),s=state(4.5),a=step(hist,s,book(t+4.5));
  assert.equal(a.counts.expected,2705);assert.equal(a.counts.missing,2704);
  assert.equal(a.counts.byReference.CE.full,1);assert.equal(a.counts.byReference.PE.full,0);
  assert.equal(a.series[0][0],t+4.5);assert.equal(a.series[0][4],'s');
  const h=hold(state(5)),f=frame(h);f.current.rows[4].reactions.FUT.support.id='new';
  const b=step(hist,h,book(t+5),undefined,f);
  assert.equal(b.counts.byReference.held.n,1);assert.equal(b.counts.fill.n,1);
  assert.equal(b.series[1][4],'new');assert.equal(b.markers[0],t);
  const late=state(8);late.health.lag_s=7;
  const c=step(hist,late,book(t+8));
  assert.equal(c.paused,true);assert.match(c.reason,/delay/);assert.equal(c.counts.paused,1);
  assert.equal(c.counts.byReference.CE.n+c.counts.byReference.held.n,c.counts.n);
  assert.equal(c.counts.byReference.PE.n,c.counts.byReference.CE.n);
}
{
  const h=r.create();
  const put=hold(state(2),'PE',25100,t+2),second=state(1,25050);
  step(h,state(0),book(t));
  const bad=frame(second);bad.current.score=null;
  step(h,second,book(t+1),undefined,bad);
  const filled=frame(put);filled.current.score=null;
  const {counts:c}=step(h,put,book(t+2),undefined,filled);
  assert.deepEqual(Array.from(c.flatStrikes,v=>[v.strike,v.CE.full,v.CE.n]),[[25000,1,1],[25050,0,1]]);
  assert.equal(c.n,3);assert.equal(c.fill.n,1);assert.equal(c.fill.full,0);
  const h2=r.create();
  step(h2,state(.1),book(t+.1));
  const s=hold(state(.6),'PE',25100,t+.6),f=frame(s);f.current.score=null;
  const u=step(h2,s,book(t+.6),undefined,f).counts;
  assert.equal(u.n,1);assert.equal(u.byReference.CE.full,1);assert.equal(u.byReference.held.n,1);
  assert.equal(u.fill.start,t+.6);assert.equal(u.fill.full,0);assert.equal(u.fill.n,1);
  const h3=r.create(),opening=-2700;
  step(h3,state(opening),book(t+opening));
  const stale=state(opening+1);stale.health.lag_s=8;
  step(h3,stale,book(t+opening+1));
  const gap=step(h3,state(opening+3),book(t+opening+3)).counts;
  assert.equal(gap.expected,4);assert.equal(gap.n,3);assert.equal(gap.paused,1);assert.equal(gap.full,2);assert.equal(gap.missing,1);
}
assert.equal(r.affordable(100000,65,1755,[[102.55,1200]]),910);
assert.equal(r.affordable(100000,65,1755,[[102.55,780]]),null);
assert.equal(r.affordable(100000,65,1755,[[100,65],[105,1000]]),910);
assert.equal(r.affordable(100000,65,1755,[[100,65],[105,845]]),null);
{
  const s=state(0),a=frame(s).current,h=hero(25000,'CE'),d=book(t);
  const p=r.priceCandidate(s,h,a,d,a.rows[4].reactions.FUT,{});
  assert.equal(p.carriedQty,65);assert.equal(p.fundedQty,130);
  assert.match(p.why,/top bid/);assert.equal(p.bid,99.5);assert.ok(p.netRs<0);
  const late=state(5*3600+26*60),lateHist=hold(late,'CE',25000);
  const z=step(r.create(),lateHist,book(late.published_s));
  assert.equal(z.rows[0].needs,undefined);
  assert.match(z.rows[0].why,/session or expiry/);assert.equal(z.stress.n,0);
}
{
  const events=new Map(),first=book(t,200);
  first.bids=[[100,200,6]];first.asks=[[101,200,6]];
  const q=(d,prev)=>r.bookEvents({depth:{k:d}},prev,events,d.stamp);
  const a=q(first,new Map()),second={...book(t+1),bids:[[100,50,3],[99,30,9]],asks:[[101,80,2]],volume:20};
  const b=q(second,a.now);
  assert.equal(b.rows[0].pulses.length,2);
  // Events are identified by contract, side and price (docs/183 E-02).
  const at=(rows,side,mark)=>rows[0].pulses.find(p=>p.k==='k'&&p.side===side&&p.mark===mark);
  const bid=at(b.rows,0,100);
  assert.equal(bid.delta,-3);assert.equal(bid.depthDelta,6);
  // The bid shrank by 150 while 10 traded: volume explains at most 10/150. That fits a withdrawal.
  assert.equal(bid.size,-150);assert.equal(bid.volume,10);assert.equal(bid.explained,.067);
  assert.equal(bid.cls,'withdrawal');assert.equal(bid.confidence,'medium');assert.equal(bid.attributed,0);
  assert.equal(at(b.rows,1,101).cls,'withdrawal');assert.equal(at(b.rows,1,101).size,-120);
  assert.equal(b.rows[0].budget.volume,10);assert.equal(b.rows[0].budget.attributed,0);
  const after=q({...first,stamp:t+2,received:t+2,volume:21},b.now);
  // The refill is judged on its own interval (1 traded) and follows a withdrawal: no defence is counted.
  const refill=at(after.rows,0,100);
  assert.equal(refill.cls,'replenishment');assert.equal(refill.after,'withdrawal');
  assert.equal(refill.size,150);assert.equal(refill.volume,1);assert.equal(refill.defences,0);
  assert.equal(after.rows[0].pulse,refill);   // the single legacy pulse is the event at the best bid
  assert.equal(q({...first,received:t-10},after.now).rows.length,0);
}
{
  // A refill after aggression does count one defence: same prices, but the
  // shrink is matched by traded volume and seller-initiated prints lead.
  const events=new Map(),first=book(t,200),sell=new Map([['k',{buy:5,sell:300}]]);
  first.bids=[[100,200,6]];first.asks=[[101,200,6]];
  const q=(d,prev)=>r.bookEvents({depth:{k:d}},prev,events,d.stamp,d.stamp,sell);
  const at=(rows,side,mark)=>rows[0].pulses.find(p=>p.k==='k'&&p.side===side&&p.mark===mark);
  const a=q(first,new Map());
  const b=q({...book(t+1),bids:[[100,50,3]],asks:[[101,200,6]],volume:160},a.now),hit=at(b.rows,0,100);
  assert.equal(hit.cls,'aggression');assert.equal(hit.size,-150);assert.equal(hit.volume,150);
  assert.equal(hit.explained,1);assert.equal(hit.attributed,150);assert.equal(hit.delta,-3);
  assert.equal(hit.confidence,'medium');      // averaged rates only, the bid still rests
  const c=q({...first,stamp:t+2,received:t+2,volume:161},b.now),refill=at(c.rows,0,100);
  assert.equal(refill.cls,'replenishment');assert.equal(refill.after,'aggression');
  assert.equal(refill.volume,1);assert.equal(refill.defences,1);
}
{
  const hist=Array.from({length:50},(_,i)=>({t:t+i,vol:i%2===0?i:i-1,px:100+(i%2),quoteAt:t+i,bid:99,ask:101}));
  const m=r.micro(hist.at(-1),hist);
  assert.ok(m.n>=20);assert.equal(m.rollPairs,0);assert.equal(m.roll,undefined);
  hist.forEach((x,i)=>{x.vol=i;x.quoteAt=t-20;});
  const linked=r.micro(hist.at(-1),hist);
  assert.equal(linked.rollPairs,48);assert.ok(linked.roll>0);assert.equal(linked.paired,0);
}
{
  const hist=r.create(),k='25000|CE',base=state(0);
  let result;
  for(let sec=0;sec<=60;sec++){
    const s=state(sec),d=book(t+sec),a=aux(s,d),ctx=a.anchors.context;
    ctx.oi={[day]:{[k]:[sec?900:1000,t+sec],'25000|PE':[1000,t+sec]}};
    if(sec)Object.assign(ctx.oi[day],{'25050|CE':[150,t+sec],'25050|PE':[150,t+sec]});
    if(sec===60)ctx.terms[day][k]=[104,105,t+sec];
    result=step(hist,s,d,a);
  }
  assert.equal(result.terms[0].pairs,2);assert.equal(result.terms[0].matched,1);
  assert.equal(result.terms[0].dc,-100);assert.equal(result.distress[0].k,k);
  assert.equal(result.comparison.exactOverlap,false);
  const bad=aux(base,book(t),{oiClock:undefined,oi:{[day]:{[k]:[100,t],'25000|PE':[100,t]}}});
  assert.equal(step(r.create(),base,book(t),bad).terms.length,0);
}
console.log('PASS isolated held continuity, identity, causal peaks, fees, hours, coverage, pulses, gaps, OI and chronology');
