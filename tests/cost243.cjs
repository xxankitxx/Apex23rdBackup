'use strict';
// Generated raw depth, prices and charges only. No accounts are connected.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function load(root){
  let source=fs.readFileSync(path.join(root,'apex/static/insight-research.js'),'utf8');
  const w={calls:0};
  source=source.replace(/const fees=\(n,value,buy,slice\)=>([^;]+);/,
    'const fees=(n,value,buy,slice)=>{window.calls++;return $1;};');
  new Function('window',source)(w);
  return w;
}
const next=load(path.resolve(__dirname,'..')),old=process.argv[2]&&load(path.resolve(process.argv[2]));
let trade=0,project=0,unknown=0;
for(let i=0;i<2400;i++){
  const rr=i%2?'CE':'PE',t=1798605000,lot=[65,50,75][i%3],qty=(1+i%50)*lot,bid=10+i*.035,
    ask=bid+.05,top=i%5?qty:lot,expiry='2027-01-05',k='25000|'+rr;
  const h={id:2,rr,strike:25000,expiry,bid,ask,bqty:top,aqty:top,age_s:.2,depth_age_s:.2,depth_bid:bid,depth_bqty:top,
    delta:rr==='CE'?.48:-.55,gamma:.003,theta:-5,vega:6,iv:i%23?13:.8};
  const depth={bids:[[bid,top,8],[bid-.1,qty,5]],asks:[[ask,top,1],[ask+.25,qty,2]],received:t-.2,stamp:t-.2};
  const pos={key:'NIFTY|OPT|'+expiry+'|'+k,rr,strike:25000,id:2,entry:bid+.35,qty,t_in:t-3,
    true_fill:i%4!==0,buy_fee:i%17?47.55:null,fill_entry:bid+.6,fill_in:'sweep'};
  const s={w0:expiry,now:'2026-12-30 10:00:00',published_s:t,lot_size:lot,slice_limit:i%11?1755:lot,
    greek_age_s:i%13?.4:3,book:{capital_exact:1e6},pos:i%7?pos:null};
  if(i%31===0)depth.stamp=t-5;
  const a={qty,at:t,side:rr,strike:25000,rows:[{},{},{},{},{reactions:{[k]:{resistance:{level:bid+4}}}},{}]};
  const wall={resistance:{distance:17},support:{distance:17}};
  function sample(w){
    const R=w.ApexResearch;
    return [R.priceCandidate(s,h,a,depth,wall,{}),R.costContext(s,new Map([[k,h]]),[k])];
  }
  const after=sample(next);
  if(old)assert.deepEqual(after,sample(old));
  if(after[0].netRs!=null)trade++;
  if(after[0].adverse!=null)project++;
  if(after[0].basisKind==='unknown')unknown++;
}
assert(trade>1000 && project>1000 && unknown>50 && next.calls>0);
if(old)assert(next.calls<old.calls);
console.log('PASS 2400 generated source/account, lot and depth scenarios', {trade,project,unknown,previous:old?.calls,current:next.calls});
