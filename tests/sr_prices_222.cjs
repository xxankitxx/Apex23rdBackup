'use strict';
// Standalone quote checks. One hand-built time slice per assertion.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const file of ['flows','levels','research'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-'+file+'.js'),'utf8'))(w);
const {shadowQuote:quote,fees}=w.ApexResearch;
const day='2026-12-28',expiry='2026-12-29',t=Date.parse(day+'T11:00:00+05:30')/1000;
const leg={rr:'CE',strike:25000,expiry,key:'NIFTY|OPT|'+expiry+'|25000|CE'};
const key='25000|CE',qty=975,cash=100000;
function input(){
  const hero={...leg,id:2,bid:99,ask:100,bqty:130,aqty:130,age_s:.2,
    depth_age_s:.3,depth_bid:99,depth_bqty:130};
  const d={stamp:t-.3,received:t-.2,bids:[[99,130],[98,2000]],asks:[[100,130],[101,2000]]};
  const src={day,expiry,generation:0,made:t-.1,context:{depth:{[key]:d},terms:{[expiry]:{[key]:[99,100,t-.2]}}}};
  w.niftyBreadth=[{day,made:t-.1,anchors:src}];
  const s={now:day+' 11:00:00',published_s:t,mode:'live',feed:'LIVE',phase:'CTS',w0:expiry,reconnects:0,atm:25000,
    heroes:[hero],lot_size:65,slice_limit:1755,book:{capital_exact:1},pos:{key:'another contract',qty:1}};
  return {s,d,hero,src};
}
let checks=0;
function check(title,fn){try{fn(input());checks++;}catch(e){console.error(title);throw e;}}
const buy=(s,after=t-1)=>quote(s,leg,after,cash);
const sell=(s,after=t-1)=>quote(s,{...leg,qty},after,1);
function fails(p,visible=true){
  assert.ok(p.why);assert.equal(p.price,undefined);assert.equal(p.qty,undefined);
  if(visible){assert.equal(p.bid,99);assert.equal(p.ask,100);assert.equal(p.quoteAt,t-.2);}
  else assert.equal(p.bid,undefined);
}
check('own all-in cash, full-price precision and buy fees',({s})=>{
  const result=buy(s);assert.equal(result.qty,qty);assert.equal(result.price,(130*100+845*101)/qty);
  assert.ok(qty*result.price+fees(qty,qty*result.price,true,1755)<cash);
  assert.equal(result.depthAt,t-.3);assert.equal(result.quoteAt,t-.2);
  assert.equal(quote(s,leg,null,50000).qty,455);fails(quote(s,leg,null,1));
});
check('exact sale independent of lead',({s})=>assert.equal(sell(s).price,(130*99+845*98)/qty));
check('later decision cannot use old ladder',({s})=>{
  for(const a of [t,t-.3,t-.25,t+.001,NaN]){fails(buy(s,a));fails(sell(s,a));}
});
check('post-decision depth alone is insufficient',({s,hero})=>{
  hero.age_s=.9;assert.equal(buy(s,t-.8).price,undefined);assert.equal(sell(s,t-.8).price,undefined);
});
check('explicit zero and non-lot quantities never buy',({s})=>{
  for(const q of [null,0,-1,12.5,64])fails(quote(s,{...leg,qty:q},null,cash));
});
check('inadequate depth does not shrink the position',({s,d})=>{
  d.asks[1][1]=650;d.bids[1][1]=650;fails(buy(s));fails(sell(s));
});
check('stale depth only permits a fresh quote',({s,d})=>{d.stamp=t-4;fails(buy(s));fails(sell(s));});
check('stale quote',({s,hero})=>{hero.age_s=3.01;fails(buy(s),false);fails(sell(s),false);});
check('duplicate',({s,hero})=>{s.heroes.push({...hero});fails(buy(s),false);fails(sell(s),false);});
check('no substitution of a different expiry',({s,src})=>{src.expiry='2027-01-05';fails(buy(s));});
check('mismatched contract',({s})=>fails(quote(s,{...leg,rr:'PE'},null,cash),false));
check('stale or invalid generation',({s})=>{s.reconnects=1;fails(buy(s));});
check('shrunken ask',({s,d})=>{d.received=t-.4;d.asks[0][1]=260;fails(buy(s));});
check('shrunken bid',({s,d})=>{d.received=t-.4;d.bids[0][1]=260;fails(sell(s));});
check('a standalone full top bid can sell only',({s,hero,src})=>{
  src.context=null;hero.bqty=hero.depth_bqty=qty;assert.equal(sell(s).price,99);fails(buy(s));
});
check('off-band full exit only',({s})=>{
  s.heroes=[];s.atm=25250;fails(buy(s),false);assert.ok(sell(s).price>98);
});
check('wrong bid or crossed ask',({s,d})=>{d.bids[0][0]=103;fails(sell(s));fails(buy(s));});
check('conflicting newer depth defeats an older full-size top bid',({s,d,hero})=>{
  hero.bqty=hero.depth_bqty=qty;d.bids[0][0]=98.5;fails(sell(s));
});
check('session clock and expiry',({s})=>{
  s.published_s+=86400;fails(buy(s),false);
  s.published_s=t;s.w0='2027-02-31';
  fails(quote(s,{...leg,expiry:s.w0,key:leg.key.replace(expiry,s.w0)},null,cash),false);
});
check('expiry-close exact boundary',({s})=>{
  s.now=expiry+' 15:30:00';s.published_s=Date.parse(expiry+'T15:30:00+05:30')/1000;
  fails(buy(s),false);fails(sell(s),false);
});
check('a shrunk top cannot use old expensive lower levels to justify smaller size',({s,d,hero})=>{
  d.received=t-.4;hero.aqty=130;d.asks=[[100,1040],[2000,2000]];
  fails(buy(s));
});
check('bad ladder order',({s,d})=>{d.asks[1][0]=100;fails(buy(s));});
check('no unpriced buy from missing cash',({s})=>fails(quote(s,leg,null,undefined)));
check('stale connection',({s})=>{s.feed='DEAD';fails(buy(s),false);});
check('blackout',({s})=>{s.blackout={on:true};fails(buy(s),false);fails(sell(s),false);});
console.log('PASS '+checks+' independent S/R quote cases');
