'use strict';
// Generated publications in the shape of observer_pipe235. An optional
// frozen repository root compares both changed modules with the same inputs.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),day='2026-12-30',expiry='2027-01-05';
const start=Date.parse(day+'T10:00:00+05:30')/1000;
function load(dir){
  const w={evidenceObserver:true},work={lookups:0,analysis:0};
  for(const name of ['levels','stocks','flows','model','research']){
    const file=path.join(['flows','model'].includes(name)?dir:root,'apex/static/insight-'+name+'.js');
    let source=fs.readFileSync(file,'utf8');
    if(name==='flows')source=source.replace('function before(now, seconds) {','$&work.lookups++;')
      .replace(/function (acceptChain|polledInterest|matchedChange|wingPressure)\([^)]*\) \{/g,'$&work.analysis++;');
    if(name==='model')source=source.replace('const newest=frames.at(-1);','$&work.history=frames.map(f=>f.at);');
    new Function('window','work',source)(w,work);
  }
  const calc=w.ApexEvidence.create();
  function read(data,i,brief){
    const {s,packet}=JSON.parse(data);
    w.niftyBreadth=[packet];
    w.observerInputs={state:s,deferHeldText:!!s.pos&&brief};
    const f=calc.next(s,'CE',null,2*i+2,'flow260',brief&&!s.pos);
    return {...f,candidates:[...f.candidates??[]],journal:calc.journal(),history:work.history};
  }
  return {read,work};
}
const current=load(root),prior=process.argv[2]&&load(process.argv[2]);
const trade={id:2,src:'apex_edge',key:'NIFTY|OPT|'+expiry+'|25000|CE',rr:'CE',expiry,strike:25000,
  trigger_t:start+3,t_in:start+3.2,qty:975,entry:100.25};
let i=0,packet,matched=0,held=0;
function check(seconds,brief,refresh){
  const t=start+seconds,bid=100+(i%10)*.25,ttq=10000+i*65,heroes=[],depth={};
  for(let j=0;j<150;j++){
    const k=j>>1,rr=j%2?'PE':'CE',strike=25000+50*(k%2?-(k+1)/2:k/2);
    heroes.push({strike,rr,id:j+2,bid,ask:bid+.25,bqty:4000,aqty:4000,age_s:.05,depth_age_s:.05,
      depth_bid:bid,depth_bqty:4000,iv:15,ttq,delta:j%2?-.55:.55,vega:4,gamma:.001,theta:-.2});
    if(j<8)depth[strike+'|'+rr]={stamp:t-.05,received:t-.05,volume:ttq,
      bids:Array.from({length:5},(_,l)=>[bid-l*.25,4000,20]),asks:Array.from({length:5},(_,l)=>[bid+.25+l*.25,4000,20])};
  }
  if(refresh)packet={day,made:t-.02,anchors:{day,expiry,generation:0,made:t-.02,context:{depth}}};
  const s={mode:'live',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
    published_s:t,atm:25000,w0:expiry,reconnects:0,health:{lag_s:.1},feed:'LIVE',phase:'CTS',
    blackout:{on:false,gaps_today:0},conductor:{policy:'pair',features:[]},champion:'conductor',
    pos:seconds>=3.2&&seconds<8.2?trade:null,trades:seconds<8.2?[]:[{...trade,t_out:start+8.2,
      exit_trigger_t:start+8,exit:100.25,pnl_rs:0,why:'synthetic exit'}],
    heroes,lot_size:65,slice_limit:1755,spot:24980,spot_range:{age:.1},fut_ltp:25000+i*.4,
    fut_age:.1,fut_trade_stamp_s:t-.1,fut_trade_age_s:.1,greek_age_s:.1,book:{capital_exact:100000}};
  const data=JSON.stringify({s,packet}),a=current.read(data,i,brief);
  if(prior){
    const b=prior.read(data,i,brief);
    assert.deepStrictEqual(a,b,'publication '+i);
    assert.equal(JSON.stringify(a),JSON.stringify(b),'ordered JSON '+i);
    matched++;
  }
  assert.equal(a.current.rows[3].reason,'Chain unavailable');
  if(s.pos){held++;assert.ok(a.reviews[0].entry);}
  else assert.equal(a.candidates.length,16);
  i++;
  return a.history;
}
for(let j=0;j<=65*4;j++)check(j/4,j%4!==0,j%4===0);
assert.equal(current.work.lookups,240*2+21*5);
if(prior)assert.equal(prior.work.lookups-current.work.lookups,720);
// Exact time limit, high-frequency cap, large expiry prefix, repeated
// timestamp and backwards-clock reset. Inspect kept times independently.
assert.equal(current.work.history[0],start+60);
for(let j=1;j<=200;j++)check(65+j/100,true,j%100===0);
assert.equal(current.work.history.length,192);
assert.equal(current.work.history[0],start+65.09);
const last=check(71,true,true);
assert.equal(last[0],start+66);
assert.deepEqual(check(71,true,false),last);
assert.deepEqual(check(69,true,true),[start+69]);
assert.equal(current.work.analysis,0);
console.log({frames:i,matched,held,lookups:current.work.lookups,reference:prior?.work.lookups});
