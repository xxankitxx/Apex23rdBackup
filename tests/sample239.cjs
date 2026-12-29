'use strict';
// Generated research-only publications. Optional argument is the older apex/static directory.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const current=path.resolve(__dirname,'../apex/static');
function build(root){
  const w={evidenceObserver:true};
  for(const name of ['flows','research']){
    new Function('window',fs.readFileSync(path.join(root,'insight-'+name+'.js'),'utf8'))(w);
  }
  w.ApexLevels={cross:()=>null,source:s=>({a:s.source,b:null,route:'independent'})};
  return w.ApexResearch;
}
const next=build(current),prior=process.argv[2]?build(path.resolve(process.argv[2])):null;
const t0=Date.parse('2026-12-30T10:00:00+05:30')/1000,expiry='2027-01-05';
function packet(i,held){
  const t=t0+i;
  const s={now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),mode:'live',feed:'LIVE',
    atm:25000,w0:expiry,lot_size:65,slice_limit:1755,blackout:{on:false,gaps_today:0},reconnects:0,
    published_s:t,health:{lag_s:.1},book:{capital_exact:100000},greek_age_s:.25,heroes:[],
    fut_trade_age_s:.1,fut_ltp:25000+(i%2?5:-5),fut_age:.1,fut_book:{ttq:10000+i*60+i%7},fut_bid:24999,fut_ask:25001};
  const ctx={depth:{}};
  const frame={candidates:new Map(),reviews:[]};
  for(let j=0;j<10;j++){
    const rr=j%2?'PE':'CE',strike=25000+50*([0,-1,1,-2,2][j>>1]);
    const key='NIFTY|OPT|'+expiry+'|'+strike+'|'+rr;
    const bid=100+.25*((i+j)%4),ask=bid+.25,q=i%7===0?65:2000;
    const leg={strike,rr,id:2+j,bid,ask,age_s:.1,bqty:q,aqty:q,depth_bid:bid,depth_bqty:q,depth_age_s:.1,
      ttq:10000+i*60+i%7,agg_b:i%3?200:50,agg_s:100,delta:(j%2?-.55:.55),gamma:.001,iv:16,vega:3,theta:-.1};
    s.heroes.push(leg);
    const book=(px,dir)=>Array.from({length:i%6===0?1:5},(_,a)=>[px+dir*.25*a,a?500:q,4+i%10]);
    ctx.depth[strike+'|'+rr]={stamp:t-.1,received:t-.1,volume:10000+100*i,bids:book(bid,-1),asks:book(ask,1)};
    const a={at:t,side:rr,strike,qty:975,essential:true,net:12,coverage:95,score:10,grade:'Mixed',
      rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10}))};
    frame.candidates.set(key,a);
    if(!j){
      frame.current=a;
      if(held)s.pos={rr,strike,id:2,key,qty:975,trigger_t:t0-3,t_in:t0-2,src:'apex_edge',entry:100};
    }
    if(j===1)frame.other=a;
  }
  s.source={made:t-.05,expiry,context:ctx};
  if(i===37)delete ctx.depth['25000|CE'];
  if(i===47)ctx.depth['25000|PE'].asks[0][2]=-1;
  if(i===67)s.heroes.at(-1).iv=null;
  if(i===77)s.heroes.at(-1).id=2;
  if(i===90)s.health.lag_s=30;
  return [s,frame];
}
for(const held of [false,true]){
  const a=next.create(),b=prior?.create(),times=[[],[]],workers=[b,a];
  let roll=0,classified=0,projection=0;
  const points=180;
  for(let i=0;i<points;i++){
    const [s,frame]=packet(i,held),out=[];
    for(const j of (i%2?[0,1]:[1,0])){
      if(!workers[j])continue;
      const start=process.hrtime.bigint();
      out[j]=workers[j].sample(s,frame);
      if(i>=40)times[j].push(Number(process.hrtime.bigint()-start)/1e6);
    }
    if(b)assert.ok(JSON.stringify(out[0])===JSON.stringify(out[1]),'different publication '+i);
    if(i===90){assert.ok(out[1].paused);continue;}
    assert.equal(out[1].queue.held,held);
    assert.equal(out[1].rows.length,held?1:8);
    if(out[1].micro.roll!=null&&out[1].micro.lambda!=null)roll++;
    if(out[1].stress.n>0)projection++;
    if(out[1].books.some(r=>r.pulses.length))classified++;
  }
  assert.ok(roll>80&&projection>150&&classified>150);
  if(b&&process.argv.includes('--times'))console.log(JSON.stringify({
    held,untimed:40,sampled:times[0].length,before:times[0],after:times[1]}));
  const describe=arr=>{
    arr.sort((x,y)=>x-y);
    return [.5,.95,.99,1].map(v=>+arr[Math.ceil(v*arr.length)-1].toFixed(4));
  };
  console.log('PASS',held?'held':'flat',points,'samples',b?'identical to reference':'',
    b?JSON.stringify({untimed:40,n:times[0].length,order:'p50 p95 p99 max ms',prior:describe(times[0]),next:describe(times[1])}):'');
}
// Missing trade pairs, irregular history, a clock interruption and a stale quote.
for(let j=0;j<=120;j++){
  const history=Array.from({length:j},(_,i)=>({t:t0+i,px:25000+7*Math.sin(i),
    bid:24999,ask:25001,quoteAt:i%13===0?t0+i-5:t0+i-.2,vol:i===61?0:100+20*i}));
  const frame={t:t0+j};
  const result=next.micro(frame,history);
  assert.ok(result.paired<=result.n&&result.rollPairs<=result.n);
  if(prior)assert.deepEqual(result,prior.micro(frame,history));
}
console.log('PASS 121 irregular microstructure windows');
// Matched prices can move by multiple levels or be entirely replaced.
// Verify the carry-over maps as well as every emitted field, in order.
{
  const runs=[prior,next].map(r=>r&&({r,prev:new Map(),events:new Map()}));
  let seed=239;
  const rand=n=>((seed=Math.imul(seed,1664525)+1013904223>>>0)>>>8)%n;
  const k='25000|CE',seen=new Set();
  let volume=1000,last;
  for(let i=0;i<750;i++){
    const t=t0+i,px=100+.25*rand(5);
    volume=i%183===0?0:volume+[0,50,500,1000,2000][rand(5)];
    const rows=side=>Array.from({length:1+rand(5)},(_,j)=>[
      px+(side ? .25 : 0)+(side ? .25 : -.25)*j,[100,500,1000,3000][rand(4)],rand(25)]);
    const d=i%22===1?last:{stamp:t,received:t,volume,bids:rows(0),asks:rows(1)};
    last=d;
    const ctx=i%38===0?{depth:{}}:{depth:{[k]:d}};
    const rates=i%3?new Map([[k,{buy:rand(5),sell:rand(5)}]]):null;
    const result=runs.map(v=>{
      if(!v)return null;
      const out=v.r.bookEvents(ctx,v.prev,v.events,t,t,rates);
      v.prev=out.now;
      for(const b of out.rows){
        for(const e of b.pulses)seen.add(e.cls);
        if(b.budget)assert.ok(b.budget.attributed+b.budget.shared<=b.budget.volume);
      }
      return JSON.stringify([out.rows,[...out.now],[...v.events]]);
    });
    if(prior)assert.ok(result[0]===result[1],'book event divergence at '+i);
  }
  for(const kind of ['withdrawal','repriced','shared','replenishment','absorption','aggression','build'])
    assert.ok(seen.has(kind),kind);
  console.log('PASS 750 changing, repeated and missing five-level ladder comparisons');
}
