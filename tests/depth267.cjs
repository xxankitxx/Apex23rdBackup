'use strict';
// Generated publications only. Optionally supply a frozen Doc 266 tree,
// otherwise compare against the public reader with original quote maps.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2],far='2027-01-12';
const key='25000|CE';
function rig(dir,observer){
  const w={evidenceObserver:observer,ApexLevels:{cross:()=>null},
    ApexFlows:{heroRows:s=>new Map(s.heroes.map(h=>[h.strike+h.rr,h]))}};
  const src=fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8');
  new Function('window',src.replace('return {sample};','return {sample,history:()=>hist};'))(w);
  const h=w.ApexResearch.create();
  function read(s,b,current){
    if(observer)w.observerInputs={state:s};
    return h.sample(s,{current},b);
  }
  function retained(){
    const seen=new Set();
    function visit(o){
      if(!o||typeof o!=='object'||seen.has(o))return;
      seen.add(o);
      for(const k of Reflect.ownKeys(o))visit(o[k]);
    }
    for(const p of h.history()){visit(p.terms);visit(p.depth);visit(p.signal);}
    return seen.size;
  }
  return {read,retained,bookEvents:w.ApexResearch.bookEvents};
}
// An unchanged five-level grid at the exact absorption threshold. Order
// counts changed in the quiet interval must carry into the next delta.
function events(r){
  const active=new Map(),signed=new Map([[key,{buy:1,sell:2}]]);
  let now=new Map();
  const series=[];
  for(const [t,volume] of [[1,0],[2,99],[3,199],[4,300]]){
    const side=dir=>Array.from({length:5},(_,i)=>[101+dir*(1+i),100,10+t]);
    const d={stamp:t,received:t,volume,bids:side(-1),asks:side(1)};
    const result=r.bookEvents({depth:{[key]:d}},now,active,t,t,signed);
    now=result.now;series.push(result.rows[0]);
  }
  assert.equal(series[1].pulses.length,0);
  assert.equal(series[2].pulse.cls,'absorption');
  assert.equal(series[2].pulse.sideOrderDelta,5);
  assert.equal(series[3].pulse.defences,2);
  return series;
}
const stats=[];
for(const hz of [2,4,5]){
  const old=rig(ref||root,!!ref),next=rig(root,true);
  assert.deepStrictEqual(events(next),events(old));
  let held=0,comparisons=0,calendars=0,writers=0;
  for(let i=0;i<70*hz;i++){
    const {s,packet}=input(i/hz,{price:100+.05*i});
    enrich(s,packet,10,i,hz);
    const t=s.published_s,h=s.heroes[0],c=packet.anchors.context;
    c.oiClock='field';c.oi={[day]:{[key]:[90000-i,t-.1]}};
    // Exercise exact matches, independent quote clocks, prices, missing
    // data, multiple expiries, extra contracts and invalid books.
    const near=c.terms[day],q=near[key];
    switch(i%10){
      case 1:q[2]-=.1;break;
      case 2:q[0]-=4;break;
      case 3:q[1]+=2;break;
      case 4:delete near[key];break;
      case 5:near['26000|CE']=q;break;
      case 6:s.w1=far;c.terms[far]={[key]:[150,151,t-.1]};break;
      case 7:c.depth[key].asks[0][2]=-1;break;
      case 8:q[1]=null;break;
    }
    if(i>=hz){
      s.pos={strike:h.strike,rr:h.rr,key:h.key,id:h.id,qty:975,t_in:t-i/hz,entry:98,
        fill_entry:100,true_fill:true,fill_in:'sweep',buy_fee:37};
      held++;
    }
    const current={at:t,strike:h.strike,side:h.rr,qty:975,net:i%60,coverage:90,
      rows:Array.from({length:6},(_,j)=>({value:(i+j)%91-45,quality:((i+j)%7)/6,budget:(i+j)%19}))};
    const a=old.read(s,packet,current),b=next.read(s,packet,current);
    assert.deepStrictEqual(b,a,'frame '+i+' at '+hz+' Hz');
    assert.equal(JSON.stringify(b),JSON.stringify(a));
    assert(!b.paused);
    comparisons+=Number(b.comparison?.covered>0);
    calendars+=b.matched.calendars.length;
    writers+=b.writersSeen;
  }
  assert.ok(comparisons&&calendars&&writers);
  const before=old.retained(),after=next.retained();
  assert.ok(after<before);
  stats.push({hz,frames:70*hz,held,comparisons,calendars,writers,before,after});
}
console.log(JSON.stringify(stats));
