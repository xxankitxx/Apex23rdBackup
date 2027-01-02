'use strict';
// Generated 5 Hz publications. Count work in the loaded test copy only.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{position}=require('./accounts254.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(folder){
  const w={evidenceObserver:true},stats={signals:0,keys:0};
  for(const name of ['insight-levels','insight-flows','insight-research','accounts254']){
    let src=fs.readFileSync(path.join(name==='accounts254'?folder:reference,'apex/static',name+'.js'),'utf8');
    if(name==='accounts254'){
      const signal="id:origin==='pair'?pair:",key='a.key===keyOf(a)';
      assert.ok(src.includes(signal)&&src.includes(key));
      src=src.replace(signal,"id:(stats.signals++,origin)==='pair'?pair:")
        .replace(key,'a.key===(stats.keys++,keyOf(a))');
    }
    new Function('window','stats',src)(w,stats);
  }
  return {w,stats};
}
let compared=0;
function compare(mode){
  const runs=[load(reference),load(root)];
  for(const r of runs)r.lab=r.w.ApexAccounts254.create(settings,{});
  const p=position(1),events=[];
  if(mode==='bad')p.strike='25000';
  for(let i=0;i<64;i++){
    const pos=i===0?null:i<61?p:{...p,pending:true};
    const {s,packet}=input(-2101+.8+i/5,{f:0,extra:{champion:'conductor',pos}});
    if(i===(mode==='order'?2:30)){
      if(mode==='lot'||mode==='order')s.lot_size=25;
      if(mode==='slice')s.slice_limit=1000;
      if(mode==='expiry')s.w0='2030-01-01';
      if(mode==='token')s.heroes[0].id=77;
    }
    const [a,b]=runs.map(({w,lab})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      return lab.step(s,null,{heroes:w.ApexFlows.heroRows(s),terminal:i===63});
    });
    assert.deepStrictEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));
    compared++;events.push(...b.rows);
  }
  const expected=mode==='sale'?'account_sell':['order','bad'].includes(mode)?'account_miss':'account_fault';
  assert.equal(events.filter(e=>e.kind===expected).length,4,mode);
  if(mode==='sale'){
    assert.deepEqual(runs[1].stats,{signals:1,keys:1});
    for(const kind of ['account_buy','account_sell']){
      const rows=events.filter(e=>e.kind===kind);
      assert.equal(new Set(rows.map(e=>e.levels[0])).size,4);
    }
  }
  return runs.map(r=>r.stats);
}
const counts=compare('sale');
for(const mode of ['bad','order','lot','slice','expiry','token'])compare(mode);
console.log(JSON.stringify({reference:!!process.argv[2],compared,normalTrade:counts}));
