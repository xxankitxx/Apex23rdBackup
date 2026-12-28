'use strict';
// Audit 213 (score): time the observer takes for one publication, 26 Dec 00:34 copy against the installed one. Memory file system.
const fs=require('node:fs'),path=require('node:path');
const home='D:/ApexOptions/tests', prior=path.join(__dirname,'base');
const src=fs.readFileSync(path.join(home,'observer187.cjs'),'utf8'), helper=src.slice(0,src.indexOf('let passed=0'));
function run(old,n){
  const req=id=>{const b=path.basename(id);
    if(old && /^insight-.*\.js$/.test(b) && fs.existsSync(path.join(prior,b))){id=path.join(prior,b);delete require.cache[require.resolve(id)];}
    return require(id);};
  req.resolve=require.resolve;req.cache=require.cache;
  const {rig,base}=new Function('require','__dirname',helper+';return {rig,base}')(req,home);
  const r=rig(old?{script:path.join(prior,'session_evidence.cjs')}:{});
  const fixture={spot:24998,spot_range:{age:.1},fut_age:.1,fut_trade_age_s:0,book:{capital:120000},lot_size:65,
    heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map((strike,k)=>({rr,strike,bid:125,ask:126,id:k+(rr==='CE'?1:6),depth_age_s:0,age_s:0,depth_bqty:975,depth_bid:125,bqty:975,aqty:975,ttq:10400})))};
  const ms=[];
  try{
    for(let i=0;i<n;i++){
      const t=i/2;fixture.fut_ltp=[25010,25010,25002,25008,25010,25012][Math.floor(t)%6];fixture.fut_trade_stamp_s=base+t;
      const b=performance.now();r.send(2*(i+1),t,fixture);if(i>=100)ms.push(performance.now()-b);
    }
  }finally{r.stop();}
  return ms;
}
const all={before:[],now:[]};
for(let k=0;k<3;k++){all.before.push(...run(true,900));all.now.push(...run(false,900));}
for(const k of ['before','now']){const a=all[k].sort((x,y)=>x-y),p=q=>a[Math.floor(q*(a.length-1))].toFixed(2);
  console.log(k.padEnd(6),'publications',a.length,'· ms each: median',p(.5),'p95',p(.95),'p99',p(.99),'longest',p(1));}
