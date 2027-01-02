'use strict';
// Generated 150-option publications. Optional argument is a reference checkout.
// Compare the learning step with the same quote/flow dependencies on both sides.
// A step's V8 heap delta is a diagnostic, not a threshold or a retained size.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {getHeapStatistics}=require('node:v8');
const {settings,input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.join(__dirname,'..'),control=process.argv[2]||root;
const hz=2,entry=40*hz,sale=130*hz,total=232*hz;
const method='generated',prior={day:'2027-01-04',automation254:{plan:{
  method,asOf:'2027-01-04',until:day,cells:{apex_edge:{action:'prefer',lower:7}},variants:{}}}};
function load(folder){
  const w={evidenceObserver:true};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254']){
    const base=file.startsWith('insight-')?control:folder;
    new Function('window',fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8'))(w);
  }
  return w;
}
function frame(i){
  const price=i>=sale?94:i>=110*hz?109:i>=95*hz?125:i>=72*hz?106:100;
  const {s,packet}=input(-2120+i/hz,{price,f:i>=sale?-3:i>=110*hz?7:i>=95*hz?28:i>=72*hz?12:0,
    extra:{champion:'conductor'}});
  enrich(s,packet,150,i,hz);
  const t=s.published_s,p={key:s.heroes[0].key,strike:25000,rr:'CE',id:2,expiry:day,src:'apex_edge',
    t_in:t+(entry-i)/hz,qty:975};
  s.pos=i>=entry&&i<sale?p:null;
  s.trades=i>=sale?[{...p,t_out:t+(sale-i)/hz,exit_trigger_t:t+(sale-i)/hz-.01}]:[];
  const terminal=i===total-1;
  if(terminal){s.phase='CLOSED';s.feed='DONE';}
  const candidates=new Map();
  for(const h of s.heroes.slice(0,16)){
    const rows=['anchor','stocks','flow','oi','structure'].map(id=>({id,value:12,quality:.8}));
    candidates.set(h.key,{at:t,strike:h.strike,side:h.rr,quoteId:h.id,score:12,flowReady:true,pending:false,rows});
  }
  const f={current:candidates.get(p.key),other:s.pos?null:candidates.get(s.heroes[1].key),
    candidates:s.pos?null:candidates};
  return {s,packet,f,terminal};
}
const heap=()=>getHeapStatistics().used_heap_size;
const median=a=>a.sort((x,y)=>x-y)[a.length>>1];
const overhead=median(Array.from({length:101},()=>{const start=heap();return heap()-start;}));
const pair=[load(control),load(root)],samples={};
let compared=0,rows=0;
for(let pass=0;pass<6;pass++){
  const labs=pair.map(w=>w.ApexLearning254.create(settings,day,method,'test',prior));
  const log=[];
  for(let i=0;i<total;i++){
    const {s,packet,f,terminal}=frame(i);
    // Exercise an unscored lead in the warm-up pass. Its feature record
    // must omit all score keys even though its quote is still valid.
    if(!pass&&i===entry)f.current=null;
    const phase=i===entry?'entry':i===entry+1?'buy':i>=entry+4&&i<95*hz?'held':
      i>=sale+4&&!terminal?'post':null;
    const first=(pass+i)%2,output=[],bytes=[];
    for(const j of [first,1-first]){
      const w=pair[j];
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const opts={heroes:w.ApexFlows.heroRows(s),terminal};
      const before=heap();
      output[j]=labs[j].step(s,f,opts);
      bytes[j]=heap()-before-overhead;
    }
    assert.deepStrictEqual(output[0],output[1]);
    assert.equal(JSON.stringify(output[0]),JSON.stringify(output[1]));
    compared++;rows+=output[1].length;log.push(...output[1]);
    // Skip both members if either heap shrank during the step.
    if(pass&&phase&&bytes[0]>0&&bytes[1]>0){
      const key=phase+(phase==='held'||phase==='post'?i%2?'Split':'Sample':'');
      const group=samples[key]??=[[],[]];
      group[0].push(bytes[0]);group[1].push(bytes[1]);
    }
  }
  const idea=log.find(r=>r.kind==='idea'&&r.book==='lead');
  assert.equal(idea.forecast.lower,7);
  assert.equal('score' in idea.features,pass>0);
  assert.deepEqual(log.find(r=>r.kind==='path'&&r.id===idea.id).marks.map(m=>m.grid),Array.from({length:36},(_,i)=>i+1));
  const buys=log.filter(r=>r.kind==='account_buy');
  assert.equal(buys.length,6);assert.ok(buys.every(r=>r.qty===975));
  assert.equal(new Set(buys.map(r=>r.levels[0])).size,6);
  assert.equal(log.filter(r=>r.kind==='account_sell').length,6);
  assert.equal(log.at(-1).coverage.failures,0);
}
console.log({compared,rows,reference:!!process.argv[2],medianHeapDeltaBytes:Object.fromEntries(
  Object.entries(samples).map(([k,[a,b]])=>[k,{n:a.length,control:median(a),current:median(b)}]))});
