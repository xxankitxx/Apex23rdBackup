'use strict';
// Generated 5 Hz observations only. Instrument the in-memory test copies.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const {input:turn}=require('./discovery234.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir){
  const w={evidenceObserver:true},count={factors:0,windows:0,branches:0};
  for(const name of ['insight-levels','insight-flows','insight-research','accounts254','learning254','discovery234']){
    const folder=['learning254','discovery234'].includes(name)?dir:reference;
    let src=fs.readFileSync(path.join(folder,'apex/static',name+'.js'),'utf8');
    if(name==='learning254'){
      src=src.replace('find(a=>a?.id===id)','find(a=>(metrics.factors++,a?.id===id))')
        .replace('for(const r of a.rows){','for(const r of a.rows){metrics.factors++;')
        .replace(/Object\.values\((?:suite\.)?x\.books\)/,'(metrics.branches++,$&)');
    }
    if(name==='discovery234')src=src.replace('const x=path[i];','metrics.windows++;const x=path[i];');
    new Function('window','metrics',src)(w,count);
  }
  return {w,count,lab:w.ApexLearning254.create(settings,day,'method','build')};
}
const runs=[load(reference),load(root)];
function compare(run){
  const [a,b]=runs.map(run);
  assert.deepStrictEqual(b,a);
  assert.equal(JSON.stringify(b),JSON.stringify(a));
  return b;
}
let held=0,ideas=0,buys=0,rotation=0,covering=0,observations=0;
const learning=501;
let pos;
for(let i=0;i<learning;i++){
  const {s,packet}=input(i/5,{f:0,extra:{champion:'conductor',spot:25000,trades:[]}});
  enrich(s,packet,150,i,5);
  const t=s.published_s,h=s.heroes[0];
  if(i===20)pos={...h,t_in:t,trigger_t:t-.2,src:'apex_edge',qty:975,entry:100,fill_entry:100.25};
  if(i>=20&&i<371){s.pos=i<367?pos:{...pos,pending:true};held++;}
  const frame=q=>({at:t,quoteId:q.id,strike:q.strike,side:q.rr,pending:false,flowReady:i%13!==0,score:10,
    rows:(i%15?['anchor','stocks','flow','oi','structure']:['structure','flow','flow','stocks'])
      .map((id,j)=>({id,quality:j===1&&i%30===0?0:1,value:j*5}))});
  const f={current:frame(h),other:frame(s.heroes[1])};
  if(!s.pos)f.candidates=new Map(s.heroes.slice(0,10).map(q=>[q.key,frame(q)]));
  const events=i%30===0?[{book:'srPaper',leg:h},{book:'srPaper',leg:h}]:[];
  const rows=compare(({w,lab})=>{
    w.niftyBreadth=[packet];w.observerInputs={state:s};
    return lab.step(s,f,{events,heroes:w.ApexFlows.heroRows(s),terminal:i===learning-1,sequenceBreak:i===422});
  });
  ideas+=rows.filter(r=>r.kind==='idea').length;
  buys+=rows.filter(r=>r.kind==='account_buy').length;
}
for(const rr of ['CE','PE'])for(const cover of [false,true]){
  for(const r of runs)r.detector=r.w.ApexDiscovery234.create();
  for(let i=0;i<=700;i++){
    const s=turn(i/5,rr,cover);
    if(!cover&&i===300)s.heroes.find(h=>h.rr===rr).agg_b=0;
    if(i===685)s.reconnects++;
    const view=h=>({side:h.rr,strike:h.strike,quoteId:h.id,at:s.published_s,flowReady:true,
      rows:[{id:'flow',quality:1,value:40}]});
    const f={current:view(s.heroes[0]),other:view(s.heroes[1])};
    const out=compare(r=>r.detector.step(s,f));
    observations++;
    for(const c of out.candidates){
      if(c.kind==='rotation'){rotation++;assert.equal(i,301);}
      if(c.kind==='covering'){covering++;assert.equal(i,651);}
    }
  }
}
const [before,after]=runs.map(r=>r.count);
assert.ok(ideas&&buys&&rotation===2&&covering===2);
for(const key of Object.keys(after)){
  assert.ok(after[key]>0,key);
  if(process.argv[2])assert.ok(after[key]<before[key],key);
}
console.log(JSON.stringify({learning,held,ideas,buys,observations,rotation,covering,before,after}));
