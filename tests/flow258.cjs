'use strict';
// Constructed publications only. An optional path to the pre-change
// insight-flows.js adds a strict comparison of the complete returned views.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../apex/static'),day='2026-12-30',K=25000;
const key=(k,side)=>'NIFTY|OPT|'+day+'|'+k+'|'+side;
function load(file){
  const w={ApexLevels:{cross:()=>null},peerBuilds:0};
  for(const f of [file,path.join(root,'insight-research.js')]){
    const code=fs.readFileSync(f,'utf8').replace('function peerBand(now){','function peerBand(now){window.peerBuilds++;');
    new Function('window',code)(w);
  }
  return w;
}
function frame(width,t,mode){
  const heroes=Array.from({length:width},(_,i)=>{
    const strike=K+(Math.floor(i/2)-2)*50,rr=i%2?'PE':'CE',d=rr==='CE'?1:-1;
    const move=mode==='active'?d*t/10:0,bid=100+move;
    return {id:i+1,key:key(strike,rr),rr,strike,expiry:day,age_s:.1,depth_age_s:.1,
      bid,ask:bid+.25,depth_bid:bid,bqty:500,aqty:500,depth_bqty:500,
      ...(mode==='empty'||mode==='future'?{}:{ttq:500+Math.abs(move)*10,sbo:4,sso:3,
        imb_q:move/4,imb_o:move/4,agg_b:d>0?5:0,agg_s:d<0?5:0})};
  });
  const s={mode:'live',now:day+' 10:00:00',published_s:1800000000+t,w0:day,atm:K,feed:'LIVE',
    heroes,reconnects:0,health:{lag_s:.1},lot_size:65,slice_limit:1755};
  if(mode==='future')Object.assign(s,{fut_bid:K,fut_ask:K+1,fut_age:.1,fut_depth_age_s:.1,
    fut_book:{imb_q:0,imb_o:0,ttq:500,sbo:2,sso:4}});
  return s;
}
const current=load(path.join(root,'insight-flows.js')),control=process.argv[2]&&load(process.argv[2]);
let cases=0,views=0;
function check(width,mode,mutate=()=>{}){
  function run(w){
    w.ApexFlows.reset();
    const prep=s=>{
      w.observerInputs={state:s};
      return w.ApexFlows.prepare(s);
    };
    for(const t of [0,5])prep(frame(width,t,mode));
    const s=frame(width,10,mode);mutate(s);
    const evaluate=prep(s),rows=w.ApexFlows.heroRows(s);
    const read=(side,n,slim)=>evaluate(side,{strike:K+n*50,qty:130,slim});
    // Exercise both exclusions, both full directional lists, and a later
    // publication prepared before the previous reader finishes.
    const first=read('CE',5,true);
    const old=structuredClone(first.flow);
    first.flow.items.push('pollution');first.flow.facts.record.injected=true;
    prep(frame(width,11,'quiet'));
    assert.deepEqual(read('CE',5,true).flow,old);
    const results=[];
    for(const slim of [true,false])for(const n of [0,-1,1,-2,2,3,4,5])
      for(const side of ['CE','PE'])results.push(read(side,n,slim));
    return {rows,results};
  }
  const a=run(current);
  if(control)assert.deepEqual(a,run(control));
  cases++;views+=a.results.length;
  return a;
}
for(const width of [8,150]){
  const builds=current.peerBuilds;
  const empty=check(width,'empty');
  assert.ok(empty.results.every(x=>x.flow.reason==='Depth unavailable'&&x.flow.quality===0));
  assert.equal(current.peerBuilds,builds);
  const quiet=check(width,'quiet').results[0].flow;
  assert.ok(quiet.ready&&quiet.quality>0&&quiet.value===0);
  assert.equal(current.peerBuilds,builds+1);
  const future=check(width,'future').results[0].flow;
  assert.equal(future.quality,.25);assert.equal(future.value,0);
  const active=check(width,'active').results;
  assert.ok(active[0].flow.value>0&&active[1].flow.value<0);
  assert.notEqual(active[10].flow.items.at(-2),active[11].flow.items.at(-2));
  const stale=check(width,'active',s=>s.heroes[4].depth_age_s=4);
  assert.equal(stale.results[0].flow.ready,false);
  for(const bad of [s=>s.heroes.at(-1).id=s.heroes[4].id,s=>s.heroes.at(-1).key=s.heroes[4].key,
    s=>s.heroes.push({...s.heroes[4]}),s=>s.heroes[4].expiry='2026-12-31']){
    const a=check(width,'active',bad);
    assert.equal(a.rows.get(K+'CE'),null);assert.equal(a.results[0].flow.essential,false);
  }
  check(width,'active',s=>s.atm+=50);
  check(width,'active',s=>s.reconnects++);
}
console.log({cases,views,fullComparison:!!control,peerBuilds:current.peerBuilds,controlBuilds:control?.peerBuilds});
