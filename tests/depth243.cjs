'use strict';
// Generated depth only. Optional argument points to Doc 242's apex/static.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function build(root){
  const w={evidenceObserver:true};
  for(const module of ['flows','research']){
    const file=path.join(root,'insight-'+module+'.js');
    new Function('window',fs.readFileSync(file,'utf8'))(w);
  }
  w.ApexLevels={cross:()=>null,source:s=>({a:s.packet})};
  return {w,R:w.ApexResearch,sample:w.ApexResearch.create().sample,prev:new Map(),events:new Map()};
}
const next=build(path.resolve(__dirname,'../apex/static'));
const prior=process.argv[2]&&build(path.resolve(process.argv[2]));
const start=Date.parse('2026-12-30T10:00:00+05:30')/1000,expiry='2027-01-05';
function create(i){
  const t=start+i*.25,rr=i<64?'CE':'PE',key='NIFTY|OPT|'+expiry+'|25000|'+rr;
  const id=rr==='CE'?2:3,held=i%64>=4;
  const s={mode:'live',feed:'LIVE',phase:'CTS',atm:25000,lot_size:65,slice_limit:1755,
    published_s:t,now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
    w0:expiry,health:{lag_s:.1},reconnects:0,book:{capital_exact:100000},greek_age_s:.1,heroes:[],
    fut_age:.1,fut_bid:24999,fut_ask:25001,fut_ltp:25000,fut_trade_age_s:.1};
  if(held)s.pos={id,key,rr,strike:25000,trigger_t:start-5,t_in:start-4,entry:100,src:'apex_edge',qty:975};
  const depth={};
  for(let j=0;j<8;j++){
    const right=j%2?'PE':'CE',strike=25000+[0,1,-1,2][j>>1]*50;
    const bid=100+(i%4)*.25,ask=bid+.25;
    const h={id:2+j,rr:right,strike,bid,ask,age_s:.1,bqty:2000,aqty:2000,depth_bid:bid,depth_bqty:2000,
      depth_age_s:.1,delta:right==='CE'?.55:-.55,gamma:.001,theta:-.1,vega:3,iv:16};
    s.heroes.push(h);
    const side=dir=>Array.from({length:5},(_,a)=>[(dir<0?bid:ask)+dir*a*.05,a?500:2000,12+j+a]);
    const d=depth[strike+'|'+right]={stamp:t-.1,received:t-.1,bids:side(-1),asks:side(1),volume:1000+i*400};
    if(i%16===1){d.bids=[[bid,4000]];d.asks=[[ask,4000]];}
    if(j!==id-2)continue;
    switch(i%16){
      case 2:d.bids[4][2]=-1;break;
      case 3:d.bids[4][2]=.5;break;
      case 5:d.asks[4][0]=d.asks[3][0];break;
      case 6:d.bids[0][1]=0;break;
      case 7:d.stamp=t+1;break;
      case 8:d.received=t-5;break;
      case 9:d.asks[0][0]=d.bids[0][0]-.25;break;
      case 10:h.bid-=.05;break;
      case 11:h.depth_bqty=65;break;
      case 12:d.bids[4][1]=null;break;
      case 13:d.asks=[];break;
      case 14:d.asks.push(d.asks.at(-1));break;
      case 15:d.bids[4]=null;break;
    }
  }
  s.packet={expiry,made:t-.05,context:{depth}};
  const reading={at:t,side:rr,strike:25000,qty:975,essential:true,net:12,coverage:95,score:10,
    grade:'Mixed',rows:[15,20,30,12,15,8].map(budget=>({budget,value:10,quality:1}))};
  return {s,frame:{current:reading,reviews:[]},h:s.heroes[id-2],d:depth['25000|'+rr]};
}
function run(worker,i){
  const {s,frame,h,d}=create(i),{w,R}=worker,t=s.published_s;
  w.observerInputs={state:s};
  const first=R.bookEvents(s.packet.context,worker.prev,worker.events,t,s.packet.made);
  worker.prev=first.now;
  // Two histories see the same object at different sampling rates.
  const sample=(i%4===0||[5,17,18,19].includes(i%64))?worker.sample(s,frame):null;
  const quote=R.exitView(s,h,975,d,s.packet.made);
  const future=R.exitView(s,h,975,d,t-2);
  if(i%16===1||i%16===2||i%16===3){
    assert.equal(quote.source,'Observer ladder','bad counts do not disqualify a valid price');
    assert.ok(!first.now.has('25000|'+h.rr),'bad counts never create an event');
  }
  if(i%16===0){
    assert.equal(quote.source,'Observer ladder');
    assert.equal(future.source,'Engine top bid','second consumer rechecks clocks');
    assert.notEqual(R.exitView(s,{...h,bid:h.bid-.25},975,d,s.packet.made).source,'Observer ladder');
    assert.notEqual(R.exitView(s,h,975,{...d,asks:[]},s.packet.made).source,'Observer ladder');
    // A subsequent publication must revalidate even an identical object.
    w.observerInputs={state:{...s}};
    d.bids[4][1]=0;
    assert.notEqual(R.exitView(s,h,975,d,s.packet.made).source,'Observer ladder');
    d.bids[4][1]=500;
  }
  return JSON.stringify([first.rows,[...first.now],[...worker.events],sample,quote,future]);
}
for(let i=0;i<128;i++){
  const out=run(next,i);
  if(prior)assert.ok(out===run(prior,i),'depth or journal mismatch at '+i);
}
function visits(worker){
  const {s}=create(0),{w,R}=worker,t=s.published_s;
  let reads=0;
  for(const d of Object.values(s.packet.context.depth))for(const side of [d.bids,d.asks]){
    for(const row of side){
      const size=row[1];
      Object.defineProperty(row,'1',{get(){reads++;return size;}});
    }
  }
  w.observerInputs={state:s};
  const take=()=>R.bookEvents(s.packet.context,new Map(),new Map(),t,s.packet.made);
  const a=take(),one=reads,b=take();
  assert.equal(a.rows.length,8);
  assert.deepEqual(a,b);
  assert.notEqual(a.rows[0].orders,b.rows[0].orders);
  return {first:one,second:reads-one};
}
const after=visits(next),before=prior&&visits(prior);
assert.equal(after.second,16);
if(prior)assert.ok(after.first+after.second<before.first+before.second);
console.log('PASS 128 depth frames, 40 samples. Size reads on two fresh consumers of 8 five-level books', {before,after});

