'use strict';
// Generated observer-only fixtures, memory filesystem. No engine, network, files of prices or orders.
// Optional argument: directory containing the pre-change model, levels and observer for paired measurement.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const home=path.resolve(__dirname,'../../../tests'), prior=process.argv[2], times={installed:[],baseline:[]};
const src=fs.readFileSync(path.join(home,'observer187.cjs'),'utf8');
const helper=src.slice(0,src.indexOf('let passed=0'));
function bench(old,n,round){
 const req=(id)=>{if(old&&['insight-levels.js','insight-model.js'].includes(path.basename(id))){
   id=path.join(prior,path.basename(id));delete require.cache[require.resolve(id)];
 }return require(id)};
 req.resolve=require.resolve;req.cache=require.cache;
 const {rig,base}=new Function('require','__dirname',helper+';return {rig,base}')(req,home);
 const r=rig(old?{script:path.join(prior,'session_evidence.cjs')}:{});
 const fixture={spot:24998,spot_range:{age:.1},fut_age:.1,fut_trade_age_s:0,book:{capital:120000},lot_size:65,
 heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map((strike,k)=>({rr,strike,bid:125,ask:126,id:k+(rr==='CE'?1:6),depth_age_s:0,age_s:0,depth_bqty:975,depth_bid:125,bqty:975,aqty:975,ttq:10400})))};
 const name=old?'baseline':'installed', samples=[],T=performance.now();
 try{
 for(let i=0;i<n;i++){
   const t=i/2;fixture.fut_ltp=[25010,25010,25002,25008,25010,25012][Math.floor(t)%6];
   fixture.fut_trade_stamp_s=base+t;
   const b=performance.now();r.send(2*(i+1),t,fixture);
   if(i>=80)samples.push(performance.now()-b);
 }
 const elapsed=performance.now()-T, snap=r.read(),h=snap.health,rows=r.rows();
 assert.equal(rows.length,n/2);assert.equal(h.failures,0);assert.equal(h.skipped,0);
 assert.equal(h.inputRejected,0);assert.equal(h.reordered,0);
 if(!old){assert.ok(snap.extremes?.n>10);assert.ok(rows.every(r=>r.proof?.v===1));}
 if(round>=0)times[name].push({samples,elapsed,rows:rows.length,bytes:Buffer.byteLength(r.logs),snapshot:Buffer.byteLength(r.stored.get(r.snap))});
 }finally{r.stop()}
}
let done=0;
const order=prior?[true,false]:[false];
for(let i=-1;i<4;i++)for(const prev of i%2?order.slice().reverse():order){
 bench(prev,i<0?120:600,i);
 if(process.env.CODEX_ACTIVITY_FILE){
 const f=process.env.CODEX_ACTIVITY_FILE;fs.writeFileSync(f+'.tmp',JSON.stringify({stage:'Observer fixture batches',completed:++done,total:order.length*5}));fs.renameSync(f+'.tmp',f);}
}
function dist(groups){
 const a=groups.flatMap(r=>r.samples).sort((a,b)=>a-b),pct=p=>+a[Math.floor(p*(a.length-1))].toFixed(4);
 return {rounds:groups.length,publications:groups.length*600,rows:groups.reduce((n,r)=>n+r.rows,0),meanMeasuredMs:+(a.reduce((s,n)=>s+n,0)/a.length).toFixed(4),medianMs:pct(.5),p95Ms:pct(.95),p99Ms:pct(.99),maxMs:pct(1),bytesPerRow:groups[0].bytes/groups[0].rows,lastSnapshot:groups[0].snapshot};
}
const out={installed:dist(times.installed),baseline:prior?dist(times.baseline):null};
console.log(JSON.stringify(out));if(prior)fs.writeFileSync(path.join(__dirname,'bench.json'),JSON.stringify(out,null,2));
