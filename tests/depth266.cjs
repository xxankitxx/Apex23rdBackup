'use strict';
// Generated books only. With no reference tree, compare the observer
// against the public reader that retains the original full ladders.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),reference=process.argv[2];
const expiry='2027-01-05',start=Date.parse('2027-01-04T10:00:00+05:30')/1000;
const keys=Array.from({length:10},(_,j)=>(25000+j*50)+'|CE');
function rig(dir,observer){
  const w={evidenceObserver:observer,ApexLevels:{source:s=>({a:s.packet})}};
  const src=fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8');
  new Function('window',src.replace('return {sample};','return {sample,history:()=>hist};'))(w);
  const R=w.ApexResearch,h=R.create(),events=new Map();
  let prev=new Map();
  function read(s){
    w.observerInputs=observer?{state:s}:null;
    const t=s.published_s,packet=s.packet;
    // The public reader and private sample must keep independent cursors.
    const books=R.bookEvents(packet.context,prev,events,t,packet.made);
    prev=books.now;
    const current={at:t,strike:s.atm,side:'CE',qty:125,
      rows:Array.from({length:6},()=>({quality:1,value:10,budget:10}))};
    return {books,events,sample:h.sample(s,{current})};
  }
  function objects(){
    const seen=new Set();
    function count(v){
      if(!v||typeof v!=='object'||seen.has(v))return;
      seen.add(v);
      for(const k of Reflect.ownKeys(v))count(v[k]);
    }
    for(const p of h.history())count(p.depth);
    return seen.size;
  }
  return {read,objects};
}
function frame(i){
  const t=start+i/4,depth={},oi={},terms={};
  for(const [j,k] of keys.entries()){
    const p=100+j+i*.05,n=1+(j+i)%5;
    const bids=Array.from({length:n},(_,r)=>[p-.05*r,25,4+r]);
    const d=depth[k]={stamp:t-.1,received:t-.1,volume:2000+i*50,bids,asks:[[p+.25,50,3]]};
    oi[k]=[90000-i,t-.1];
    terms[k]=[p,p+.25,t-.1];
    if(!i){
      if(j===5)d.volume=null;
      if(j===6)d.asks[0][0]=p-1;
      if(j===7)d.bids[0][2]=-1;
      if(j===8)d.received=t-.2;
      if(j===9)d.volume='2000';
    }
    if(i===2&&j===9)depth[k]=0; // Must not resolve to the first packed book.
    if(i>4&&i%13===0)d.bids[0][1]=1000;
    if(i>4&&i%37===0)delete depth[keys[3]];
  }
  const parallel=i===400?keys.map((k,j)=>({active:true,book:k,accounting:{pending:{
    key:'NIFTY|OPT|'+expiry+'|'+k,qty:j<5?(j+1)*25:j===5?50:25,depth_buy:99,
    t_in:start-1,exit_trigger_t:start+(j===9?.35:-.15),t_out:t
  }}})):[];
  return {now:'2027-01-04 10:00:00',published_s:t,atm:25000,w0:expiry,
    feed:'LIVE',health:{lag_s:0},lot_size:25,slice_limit:50,conductor:{parallel},
    packet:{expiry,made:t-.05,context:{depth,oiClock:'field',oi:{[expiry]:oi},terms:{[expiry]:terms}}}};
}
const before=rig(reference||root,!!reference),after=rig(root,true);
let pulses=0,writers=0,receipts=0;
for(let i=0;i<=400;i++){
  const expected=before.read(frame(i)),actual=after.read(frame(i));
  assert.deepStrictEqual(actual,expected,'publication '+i);
  assert.equal(JSON.stringify(actual),JSON.stringify(expected),'ordered JSON '+i);
  const {sample}=actual;
  assert(!sample.paused);
  for(const row of sample.books)pulses+=row.pulses.length;
  writers+=sample.writersSeen;
  if(i===240){
    const rows=new Map(sample.writers.map(row=>[row.k,row.volume]));
    assert.equal(rows.get(keys[0]),12000);
    assert.equal(rows.get(keys[5]),null);
    assert.equal(rows.get(keys[9]),null);
  }
  if(i===400){
    const ledger=sample.ledger;
    receipts=ledger.length;
    assert.equal(receipts,10);
    for(let j=0;j<5;j++)assert.equal(ledger[j].price,100+j-j*.025);
    assert.equal(ledger[5].reason,'First observed book too thin');
    assert.equal(ledger[6].reason,'First observed book invalid');
    assert.equal(ledger[7].price,107);
    assert.equal(ledger[8].observedAt,start+.25);
    assert.equal(ledger[9].observedAt,start+.75);
  }
}
const retained={before:before.objects(),after:after.objects()};
assert.ok(pulses&&writers&&retained.after<retained.before/3);
console.log(JSON.stringify({frames:401,pulses,writers,receipts,retained}));
