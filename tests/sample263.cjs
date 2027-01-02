'use strict';
// Only generated values. Optional argument is a frozen Doc 262 source tree.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const base=path.resolve(__dirname,'..'),ref=process.argv[2];
const source=(dir,name)=>fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
function make(dir){
  const w={evidenceObserver:true,ApexLevels:{cross:()=>null}};
  new Function('window',source(ref||base,'flows'))(w);
  const src=source(dir,'research');
  new Function('window',src.replace('window.ApexResearch={',
    'window.lookup=typeof minuteAgo==="function"?minuteAgo:null;window.ApexResearch={'))(w);
  let h=w.ApexResearch.create(),previous;
  return {lookup:w.lookup,sample(s,f,b,restore){
    w.observerInputs={state:s};
    const ctx=restore?JSON.parse(JSON.stringify(previous)):null;
    if(ctx)h=w.ApexResearch.create();
    return previous=h.sample(s,f,b,ctx);
  }};
}
const a=make(base),b=ref&&make(ref);
const count={queries:0,oldReads:0,newReads:0,frames:0,held:0,markers:0,swings:0};
// Out-of-order timestamps within a second, duplicated observations, gaps and exact limits.
for(const hz of [1,5,10]){
  const ring=[];
  for(let i=0;i<120*hz;i++){
    const t=1800000000+Math.floor(i/hz)+[.9,.1,.1,0,.001,.75,.3,.99,.5,.8][i%hz];
    if(i%43>=4)ring.push({t,i});
  }
  for(const u of [60,60.1,60.9,63,63.0001,120,155.9999,190]){
    const t=1800000000+u;
    assert.equal(a.lookup(ring,t),ring.findLast(r=>r.t<=t-60&&t-r.t<=63));
    count.queries++;
  }
  for(let i=0;i<200;i++){
    let reads=0;
    const h=ring.map(r=>({get t(){reads++;return r.t;}}));
    const t=1800000119+i/200;
    const expected=h.findLast(r=>r.t<=t-60&&t-r.t<=63);
    count.oldReads+=reads;reads=0;
    assert.equal(a.lookup(h,t),expected);
    count.newReads+=reads;count.queries++;
  }
}
assert.ok(count.newReads<count.oldReads/5);
for(let i=0;i<680;i++){
  const {s,packet}=input(i/5);
  enrich(s,packet,i%2?150:8,i,5);
  const t=s.published_s,h=s.heroes[0];
  if(i>=50&&i<480){
    s.pos={strike:h.strike,rr:h.rr,key:h.key,id:h.id,qty:975,t_in:t-(i-50)/5,entry:98,
      fill_entry:100,true_fill:true,fill_in:'sweep',buy_fee:37};
    count.held++;
  }
  if(i===3||i===526)s.trades=Array.from({length:507},(_,j)=>({t_in:t-j}));
  if(i>480)s.trades=[t-12,t-12,null,t+1,t-1801,t-1800].map(t_in=>({t_in}));
  if(i===510)s.health.lag_s=9;
  const key=h.strike+'|'+h.rr;
  packet.anchors.marks??={};
  packet.anchors.marks[key]=[101,t-.1];
  const p={line:101,known:'00:00',rank:1,t:t-5};
  const rows=[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10,points:1}));
  rows[0].matrix={swings:{rows:{[key]:{high:{...p,kind:'high'},low:i%2?null:{...p,kind:'low',line:99}}}}};
  rows[4].reactions={FUT:{resistance:{distance:100},support:{distance:100}}};
  const current={at:t,strike:h.strike,side:h.rr,qty:975,net:21,coverage:95,essential:true,pending:false,
    score:15,grade:'Well supported',rows};
  const f={current,candidates:new Map([[h.key,current]])};
  const next=a.sample(s,f,packet,i===413);
  if(b){
    const old=b.sample(s,f,packet,i===413);
    assert.deepStrictEqual(next,old);
    assert.equal(JSON.stringify(next),JSON.stringify(old));
  }
  count.frames++;
  count.markers=Math.max(count.markers,next.markers.length);
  count.swings+=next.pivots?.length||0;
}
assert.equal(count.markers,400);
assert.ok(count.swings>0);
console.log(JSON.stringify(count));
