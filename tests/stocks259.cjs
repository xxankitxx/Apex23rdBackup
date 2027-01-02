'use strict';
// Constructed 50-name publications only. An optional reference tree supplies
// its own unmodified stock module. Each reference side gets a separate batch.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=path.resolve(process.argv[2]||root);
function load(folder){
  const w={};
  new Function('window',fs.readFileSync(path.join(folder,'apex/static/insight-stocks.js'),'utf8'))(w);
  return w;
}
function frame(t){
  const row=input(t);
  enrich(row.s,row.packet,8,4*t,4);
  return row;
}
const before=load(reference),after=load(root);
const counts={exact:0,brief:0,held:0,full15m:0,primary:0,bridged:0,kept:0};
for(const mode of ['all','mixed','primary']){
  for(const w of [before,after])w.ApexStocks.reset();
  for(let i=0;i<180;i++){
    const {s,packet}=frame(15*i+(i%4)/4);
    // Keep the independent close, primary quote and previous close distinct.
    for(const [j,q] of s.eq.entries()){
      q.chg=(j%7-3)*.125;
      q.ltp+=(i%9)*.06;
      q.group='G'+j%5;q.wtag=j%3?'exact':'estimate';
      if(mode==='mixed'){
        if((i+j)%7===0)packet.stocks[j][4]=null;
        if((i+j)%11===0)q.age_s=11;
      }
    }
    if(mode==='mixed'){
      packet.stream='stream'+Math.floor(i/30);
      s.reconnects=Math.floor(i/45);
      s.blackout.on=i===73;
      if(i===132)for(const w of [before,after])w.ApexStocks.interrupt();
    }
    if(i%13===0)s.pos={rr:'PE'};
    for(const w of [before,after]){
      w.niftyBreadth=mode==='primary'?[]:[packet];
      w.evidenceObserver=!s.pos;
    }
    const batch={};
    for(const side of i%2?['CE','PE']:['PE','CE']){
      const brief=batch.brief=!s.pos && (i%5===1 || (i%5===2 && side==='PE'));
      const a=before.ApexStocks(s,side,{brief}),b=after.ApexStocks(s,side,batch);
      const note=[mode,i,side].join(' ');
      assert.deepStrictEqual(b,a,note);
      assert.equal(JSON.stringify(b),JSON.stringify(a),note+' field order');
      assert.deepStrictEqual(b.facts?.tradeVotes,a.facts?.tradeVotes,note+' page votes');
      counts.exact++;
      if(brief)counts.brief++;
      if(b.facts?.tradeVotes)counts.held++;
      const r=b.facts?.record;
      if(r?.full_15m===50)counts.full15m++;
      if(r?.src_primary)counts.primary++;
      if(r?.bridged)counts.bridged++;
      if(r?.prov.includes('kept=')&&!r.prov.includes('kept=0;'))counts.kept++;
    }
  }
}
for(const [key,n] of Object.entries(counts))assert.ok(n>0,key);
console.log(JSON.stringify(counts));

// Optional diagnostic: node --expose-gc --max-semi-space-size=32 tests/stocks259.cjs REF --heap
// Positive heap deltas approximate short-lived growth. GC and JIT vary by run.
if(process.argv.includes('--heap')){
  const a=load(reference),b=load(root);
  a.evidenceObserver=b.evidenceObserver=true;
  const median=v=>v.sort((x,y)=>x-y)[Math.floor(v.length/2)];
  function trial(from,to,brief,report){
    const values=new Map([[a,[]],[b,[]]]);
    if(report)global.gc?.();
    for(let t=from;t<to;t++){
      const {s,packet}=frame(t);
      for(const w of t%2?[a,b]:[b,a]){
        w.niftyBreadth=[packet];
        const pair={brief},start=process.memoryUsage().heapUsed,at=performance.now();
        w.ApexStocks(s,'CE',pair);
        w.ApexStocks(s,'PE',pair);
        const ms=performance.now()-at,bytes=process.memoryUsage().heapUsed-start;
        if(report&&bytes>0)values.get(w).push({bytes,ms});
      }
    }
    if(report)for(const [w,v] of values)console.log(JSON.stringify({
      reference:w===a,from,to,brief,samples:v.length,medianPairBytes:median(v.map(x=>x.bytes)),
      medianPairMs:median(v.map(x=>x.ms))}));
  }
  trial(0,110,false,false);
  trial(110,220,false,true);
  trial(220,330,true,true);
  trial(330,920,false,false);
  trial(920,1050,false,true);
  trial(1050,1180,true,true);
}
