'use strict';
// Private, generated at the clock of observer187. No external or market data.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const latest=require('./observer187.cjs'),{base}=latest;
const old=process.argv[2]&&require(path.resolve(process.argv[2],'tests/observer187.cjs'));
const expiry='2027-01-05',key='NIFTY|OPT|'+expiry+'|25000|CE';
const fill={id:2,src:'apex_edge',key,rr:'CE',expiry,strike:25000,trigger_t:base+3,t_in:base+3.2,qty:975,entry:100.25};
const sale={...fill,t_out:base+6.2,exit_trigger_t:base+6,exit:101.25,pnl_rs:975,why:'isolated test'};
function run(api,where,held,fault){
  const r=api.rig(),snapshots=[];
  try{
    for(const [index,t] of [0,1,2,3,3.25,4,5,6,6.25,7].entries()){
      const rows=Array.from({length:150},(_,j)=>({id:j+3,strike:25200+50*(j>>1),rr:j%2?'PE':'CE',
        bid:95,ask:96,age_s:.1,depth_age_s:.2,depth_bid:95,bqty:4000,aqty:4000,depth_bqty:4000,iv:15}));
      const hold=t>3&&t<=6,at=hold?held:where;
      const target={...rows[0],id:2,strike:25000,key,expiry,bid:100+t,ask:100.25+t,depth_bid:100+t};
      if(at>=0)rows[at]=target;
      if(fault==='duplicate')rows[149]={...target,bid:17,ask:19};
      if(fault==='alias')rows[149]={...rows[149],id:2,rr:'bad'};
      if(fault==='wrong expiry'&&at>=0)rows[at]={...target,expiry:'2026-01-01'};
      if(fault==='token only')rows[149]={id:2};
      if(fault==='null')rows[149]=null;
      if(fault==='off-band')rows[149]={...target,id:500,key:undefined,strike:rows[3].strike,rr:rows[3].rr};
      r.send(2*(index+1),t,{heroes:rows,w0:expiry,book:{capital_exact:100000},lot_size:65,
        slice_limit:1755,conductor:{policy:'pair',features:[]},phase:'CTS',pos:hold?fill:null,
        trades:t>=6.25?[sale]:[],greek_age_s:.1,fut_ltp:25000,fut_age:.1,
        fut_trade_age_s:.1,fut_trade_stamp_s:base+t-.1});
      snapshots.push(r.stored.get(r.snap));
      const snap=r.read();
      assert.equal(snap.health.failures,0);
      if(t===2&&where===0){
        const a=new Map(snap.candidates).get(key);
        assert.equal(a.qty,['duplicate','alias','wrong expiry','token only'].includes(fault)?null:975);
      }
    }
    const vs=r.rows().flatMap(row=>row.vectors??[]);
    assert.ok(vs.some(v=>v.stage==='sale'));
    if(held===148&&fault==='ok'){
      const end=vs.find(v=>v.stage==='sale');
      assert.equal(end.quote.bid,106);
      assert.equal(vs.find(v=>v.stage==='fill').quote.bid,103.25);
    }
    if(where===15&&fault==='ok')assert.equal(vs.find(v=>v.stage==='signal').quote.bid,103);
    if(where===16&&fault==='ok')assert.equal(vs.find(v=>v.stage==='signal').missing,true);
    return {snapshots,log:r.logs.replace(/"scoreBuild":"[0-9a-f]{24}"/g,'"scoreBuild":"checked separately"')};
  }finally{r.stop();}
}
let n=0;
for(const where of [-1,0,15,16,148])for(const held of [0,148]){
  for(const fault of (where===0?['ok','alias','duplicate','wrong expiry','token only','null','off-band']:['ok','duplicate'])){
    const a=run(latest,where,held,fault);
    if(old)assert.ok(JSON.stringify(a)===JSON.stringify(run(old,where,held,fault)),[where,held,fault].join('/'));
    n++;
  }
}
console.log('PASS',n,'wide quote scenarios with entry, sale and alias guards'+(old?' · identical snapshots and normalized rows':''));

// A missing, off-band held option can use its independently dated ladder.
// A present but rejected row must block that same fallback even in a wide map.
function rejected(api){
  const r=api.rig();
  try{
    const w=global.window;
    const {input}=require('./premium232.cjs');
    const {s,packet}=input(10),c=packet.anchors.context;
    const leg={key:'NIFTY|OPT|'+s.w0+'|25350|CE',rr:'CE',strike:25350,qty:65,expiry:s.w0};
    c.depth['25350|CE']={...c.depth['25000|CE']};
    c.terms={[s.w0]:{'25350|CE':[100,100.25,c.depth['25350|CE'].received]}};
    w.niftyBreadth=[packet];
    const rows=Array.from({length:28},(_,j)=>({...s.heroes[0],id:j+2,strike:24500+j*50}));
    const result=[];
    for(const present of [true,false,true]){
      const state={...s,heroes:present?rows:rows.filter(h=>h.strike!==leg.strike)};
      w.observerInputs={state};
      const quote=w.ApexResearch.shadowQuote(state,leg,base,0);
      if(present)assert.match(quote.why,/unique/);
      else assert.equal(quote.price,100,JSON.stringify(quote));
      result.push(quote);
    }
    return result;
  }finally{r.stop();}
}
const offBand=rejected(latest);
if(old)assert.deepEqual(offBand,rejected(old));
console.log('PASS off-band explicit rejection, missing-row fallback and fresh invalidation');
