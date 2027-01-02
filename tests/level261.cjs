'use strict';
// Generated publications only. Pass a pre-edit root to compare both complete
// level views and their serialized key order. Timings exclude the assertions.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
function load(root){
  const w={evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};
  new Function('window',fs.readFileSync(path.join(root,'apex/static/insight-levels.js'),'utf8'))(w);
  return w;
}
const current=load(path.join(__dirname,'..')),prior=process.argv[2]&&load(process.argv[2]);
const groups={},saved=[];
function read(w,s,packet,i,kind,build){
  w.niftyBreadth=[packet];
  w.observerInputs={state:s};
  if(i===913)w.ApexLevels.interrupt();
  const aux={levelFrame:{},brief:!!(i%2)},sides=i%3?['CE','PE']:['PE','CE'];
  const start=performance.now();
  const views=sides.map(side=>w.ApexLevels(s,side,aux).structure);
  const elapsed=performance.now()-start;
  if(i>=160)(groups[kind]??={current:[],prior:[]})[build].push(elapsed);
  return views;
}
let totals=0,paired=0,missing=0,rotated=0;
for(let i=0;i<1440;i++){
  const rich=i<800,move=[0,0,-1,0,1][i%5],t=rich?i/2:400+(i-800)*3+(i>=910?9:0)-(i>=1250?60:0);
  const {s,packet}=input(t,{f:rich?0:10+8*move});
  enrich(s,packet,150,t,1);
  if(!rich){
    const a=packet.anchors;
    s.fut_hi=25020;s.fut_lo=25000;
    if(i%3)s.domino={sigma15:6};
    if(i>=900)a.generation=s.reconnects=1;
    if(i===921)s.fut_trade_stamp_s-=4;
    if(i===934)s.fut_age=6;
    if(i===939)s.blackout.on=true;
    // Move all eight fresh marks with ATM. More than 40 distinct desks
    // exercise removal while the active reaction rows are being collected.
    if(i>=1300){
      s.atm+=50*(i%31);
      for(const rr of ['CE','PE'])for(const n of [0,1,2,-1]){
        const k=s.atm+n*(rr==='CE'?-50:50);
        a.marks[k+'|'+rr]=[105,s.published_s-.1];
      }
    }
    for(const [key,mark] of Object.entries(a.marks))if(key!=='FUT')mark[0]=105+4.85*move;
  }
  const kind=rich?'rich':'variable';
  let ref;
  if(prior && i%2)ref=read(prior,s,packet,i,kind,'prior');
  const views=read(current,s,packet,i,kind,'current');
  if(prior){
    ref??=read(prior,s,packet,i,kind,'prior');
    assert.deepStrictEqual(views,ref,'complete views '+i);
    assert.equal(JSON.stringify(views),JSON.stringify(ref),'field order '+i);
  }
  if(i%83===0)saved.push([views,JSON.stringify(views)]);
  for(const view of views){
    const row=view.facts?.record;
    if(row?.sup_held && row?.res_held)paired++;
    if(row && !Object.hasOwn(row,'fut'))missing++;
    if(i>=1300 && Object.keys(view.reactions).length===9)rotated++;
    totals++;
  }
}
for(const [views,data] of saved)assert.equal(JSON.stringify(views),data);
assert.ok(paired>0 && missing>0 && rotated===280);
for(const group of Object.values(groups))for(const [name,times] of Object.entries(group)){
  times.sort((a,b)=>a-b);
  const ms=q=>+times[Math.ceil(times.length*q)-1].toFixed(5);
  group[name]=times.length?{n:times.length,p50:ms(.5),p95:ms(.95)}:null;
}
console.log(JSON.stringify({totals,paired,missing,rotated,msForBothViews:groups}));
