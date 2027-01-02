'use strict';
// Generated data only. A reference root changes the flow module alone.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2];
function load(folder){
  const w={evidenceObserver:true,ApexLevels:{source:()=>({a:w.anchors}),cross:()=>null}};
  const work={tables:0,estimates:0,checkArrays:0};
  for(const name of ['flows','research']){
    const dir=name==='flows'?folder:ref||root;
    let source=fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='flows')source=source
      .replace(/function queueFacts\([^)]*\) \{/,'$&work.tables++;')
      .replace('exit=R.exitView(', 'exit=(work.estimates++,R).exitView(')
      .replace('const own=[lifted','work.checkArrays++;$&')
      .replace('window.ApexFlows = evaluate;','window.tell=tell;$&');
    new Function('window','work',source)(w,work);
  }
  return {w,work};
}
const current=load(root),before=ref&&load(ref);
let views=0,full=0,orders=0,unknown=0,restored=0;
function compare(a,b){
  assert.deepStrictEqual(a,b);
  assert.equal(JSON.stringify(a),JSON.stringify(b));
}
// All 3^5 missing, unstressed and stressed combinations in each direction.
// Vary onset order and gaps in the 30-second checkpoint independently.
for(const rr of ['CE','PE'])for(let seed=0;seed<243;seed++)for(const mode of [0,1,2]){
  const sign=rr==='CE'?1:-1,stamp=t=>({t,rows:new Map(),atm:25000,forward:25000});
  const old=stamp(0),now=stamp(60),path=[stamp(15),stamp(30),stamp(45)];
  now.forward+=sign*5;
  const polls=[{stamp:55,pairs:new Map()},{stamp:40,pairs:new Map()}],ivs=new Map();
  const pattern=[],onsets=[];
  for(let j=0;j<5;j++){
    const state=Math.floor(seed/3**j)%3,price=25000+(j-2)*sign*50,key=price+rr;
    pattern.push(state);
    if(!state)continue;
    const onset=mode===1?Math.floor((4-j)/2):Math.floor(j/2);
    if(state===2)onsets.push(onset);
    for(const [idx,frame] of [old,...path,now].entries()){
      if(mode===2&&idx===2&&j===2)continue;
      const bid=state===2&&idx>onset?101:100;
      frame.rows.set(key,{id:j,age_s:0,bid,ask:bid+.2,ttq:300+idx,delta:sign*.5});
    }
    if((seed+j)%4)ivs.set(key,{sign:(j+mode)%3-1,residual:j-.5});
    if((seed+j)%5)polls[0].pairs.set(price,[9+j%3,9+j%3]);
    polls[1].pairs.set(price,[10,10]);
  }
  const args=[now,old,path,polls,ivs],out=current.w.tell(...args);
  if(before)compare(out,before.w.tell(...args));
  const record=out.facts.record;
  assert.equal(record.sell_stressed_legs,onsets.length);
  const seen=pattern.slice(0,pattern.lastIndexOf(2)+1);
  const expected=onsets.length<2||seen.includes(0)?null:seen.includes(1)?0:
    mode===2&&seen.length>=3?null:Number(onsets.every((v,i)=>!i||v>=onsets[i-1]));
  assert.equal(record.sell_order,expected);
  orders++;if(expected===null)unknown++;
}
function read(w,s,packet){
  w.observerInputs={state:s};w.anchors=packet.anchors;
  const view=w.ApexFlows.prepare(s);
  return s.heroes.slice(0,16).map(({strike,rr},i)=>view(rr,{strike,qty:975,slim:i>=2,omitQueueFacts:i>=5}).flow);
}
let prior;
for(let i=0;i<90;i++){
  const {s,packet}=input(i/5,{f:i/5,price:100+i%4});
  enrich(s,packet,150,i,5);
  if(i%3===1){s.heroes[0].depth_age_s=3.000001;s.heroes[1].age_s=4;}
  if(i%3===2){
    // Reuse a stale input object in a new publication after restoring its
    // identity and depth. A prior result must never supply the new exit.
    s.heroes[0]=Object.assign(prior,s.heroes[0],{depth_age_s:3});
    restored++;
  }
  if(i%7===0)s.heroes.at(-1).id=s.heroes[2].id;
  if(i%11===0)delete packet.anchors.context.depth['25000|PE'];
  if(i%13===0)s.fut_depth_age_s=null;
  prior=s.heroes[0];
  const actual=read(current.w,s,packet);
  if(before)compare(actual,read(before.w,s,packet));
  for(const [j,flow] of actual.entries()){
    assert.equal(!!flow.facts,j<5);views++;
    if(j<2)full++;
  }
}
assert.equal(current.work.estimates,views);
assert.equal(current.work.tables,full);
assert.equal(current.work.checkArrays,0);
if(before){
  assert.equal(before.work.estimates,views);assert.equal(before.work.tables,views);
  assert.ok(before.work.checkArrays>0);
}
console.log(JSON.stringify({views,full,restored,orders,unknown,before:before?.work,after:current.work}));
