'use strict';
// Synthetic 5 Hz account suite. Hold the supporting implementation constant
// while comparing the exact event stream and all terminal balances.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {settings,input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.join(__dirname,'..'),control=process.argv[2]||root;
function load(dir){
  const w={evidenceObserver:true},count={fees:0,affordable:0,sweep:0,shadowQuote:0};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254']){
    const base=file.startsWith('insight-')?control:dir;
    new Function('window',fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8'))(w);
  }
  const orig=w.ApexResearch;
  w.ApexResearch={...orig};
  for(const k in count)w.ApexResearch[k]=(...args)=>{count[k]++;return orig[k](...args);};
  return {w,count,lab:w.ApexLearning254.create(settings,day,'fixed','fixed')};
}
function trial(width,branches){
  const pair=[load(control),load(root)],log=[];
  let pos,sale;
  for(let i=0;i<=150;i++){
    const price=i>=126?94:i>=115?125:i>=85?106:100;
    const {s,packet}=input(-2101+i/5,{price,f:0,extra:{champion:'conductor',spot:25000}});
    enrich(s,packet,width,i,5);
    const t=s.published_s,h=s.heroes[0];
    if(i===10)pos={key:h.key,id:h.id,strike:h.strike,rr:h.rr,expiry:day,src:'apex_edge',t_in:t,qty:975};
    if(i===126)sale={...pos,t_out:t,exit_trigger_t:t-.01};
    s.pos=sale?null:pos;s.trades=sale?[sale]:[];
    const ids=i%7?['anchor','stocks','flow','oi','structure']:['flow','flow','anchor','stocks'];
    const current={at:t,strike:h.strike,side:h.rr,quoteId:h.id,score:12,flowReady:true,
      rows:ids.map((id,j)=>({id,value:j*10,quality:j||i%7?1:0}))};
    const f=i%11?{current}:{candidates:new Map([[h.key,current]])};
    const events=i===10?['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion',
      'labContinuation','labProtection'].slice(0,branches).map(book=>({book,leg:h})):[];
    const out=pair.map(({w,lab})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      return lab.step(s,f,{heroes:w.ApexFlows.heroRows(s),events,terminal:i===150,sequenceBreak:i===56});
    });
    assert.deepStrictEqual(out[1],out[0]);
    assert.equal(JSON.stringify(out[1]),JSON.stringify(out[0]));
    log.push(...out[1]);
  }
  for(const kind of ['account_buy','account_sell']){
    const rows=log.filter(r=>r.kind===kind&&r.signal===pos.t_in);
    assert.equal(rows.length,6+2*branches,kind);
    assert.equal(new Set(rows.map(r=>r.levels)).size,rows.length);
    for(let i=0;i<5;i++)assert.equal(new Set(rows.map(r=>r.levels[i])).size,rows.length);
  }
  assert.equal(log.at(-1).kind,'finish');
  const [before,after]=pair.map(r=>r.count);
  assert.equal(after.shadowQuote,before.shadowQuote);
  if(process.argv[2])for(const key of ['fees','affordable','sweep'])assert.ok(after[key]<before[key],key);
  console.log(JSON.stringify({width,branches,steps:151,events:log.length,before,after}));
}
for(const width of [8,150])for(const branches of [0,8])trial(width,branches);
