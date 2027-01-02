'use strict';
// Differential checks against an independent worker checkout. Only generated
// prices, order counts and clocks. Never opens the application data directory.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
function load(root){
  const w={evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};
  for(const part of ['levels','research'])new Function('window',
    fs.readFileSync(path.join(root,'apex/static/insight-'+part+'.js'),'utf8'))(w);
  return {w,prev:new Map(),events:new Map()};
}
const controls=[load(process.argv[2]),load(path.join(__dirname,'..'))];
let resting=0,absorbed=0,crosses=0,pulses=0,checks=0,levels=0;
for(let i=0;i<400;i++){
  const {s,packet}=input(i),b=packet.anchors;
  enrich(s,packet,10,i,1);
  const t=s.published_s;
  if(i>=153)s.reconnects++;
  if(i>=250)s.blackout.gaps_today++;
  if(i===311)for(const {w} of controls)w.ApexLevels.interrupt();
  const rates=new Map();
  for(const [key,d] of Object.entries(b.context.depth)){
    const changed=i%17;
    d.bids[0][1]=changed<5?250:3000;
    d.asks[0][1]=changed<3?2000:175;
    if(i%29===1)d.asks.length=2;
    if(i%31===2)d.bids[0][0]=NaN;
    if(i%61===3)d.received-=7;
    if(i%13===2)d.bids[1][0]=d.bids[0][0];
    if(i%47===1)d.bids[0][2]=null;
    d.volume=10000+3000*i;
    rates.set(key,{buy:i%3?12:70,sell:45});
  }
  const [a,c]=controls.map(v=>{
    const {w}=v;
    w.observerInputs={state:s};
    const q=w.ApexResearch.bookEvents(b.context,v.prev,v.events,t,b.made,rates);
    v.prev=q.now;
    const cash=[];
    for(let j=0;j<50;j++){
      const p=200+j+(j<10 ? [0,.45,0,.45,.35,0,.55][i%7] : Math.round(Math.sin((j+i)/4)*15)*.1);
      cash.push(w.ApexLevels.cross(s,'stock'+j,t-(i%63===5?2:0),p));
    }
    w.observerInputs=null;
    return {rows:q.rows,prev:v.prev,events:v.events,cash};
  });
  assert.deepStrictEqual(c,a,'Generated ladder or level mismatch at '+i);
  crosses+=a.cash.length;
  levels+=a.cash.filter(z=>z?.support||z?.resistance).length;
  checks+=a.rows.length;
  for(const row of a.rows)for(const x of row.pulses){
    pulses++;if(x.state==='resting')resting++;if(x.cls==='absorption')absorbed++;
  }
}
console.log(JSON.stringify({steps:400,checks,crosses,levels,pulses,resting,absorbed}));
assert.ok(pulses>0&&resting>0&&absorbed>0&&levels>0);
