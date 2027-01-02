'use strict';
// Generated publications only. Inspect historical readings in test copies
// of the recorder, without exposing private arrays in the worker.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2]?path.resolve(process.argv[2]):root;
function load(dir){
  const src=fs.readFileSync(path.join(dir,'apex/session_evidence.cjs'),'utf8');
  const begin=src.indexOf('const VECTOR_SCHEMA='),end=src.indexOf('// GC events',begin);
  assert.ok(begin>0&&end>begin);
  const code=src.slice(begin,end).replace('return {note,row,written,reset,',
    'return {history:()=>held.seen.map(m=>m.a),note,row,written,reset,');
  return new Function('"use strict";'+code+'return recorder;')();
}
const before=load(ref),after=load(root);
function countObjects(value,seen=new Set()){
  if(value && typeof value==='object' && !seen.has(value)){
    seen.add(value);
    for(const child of Object.values(value))countObjects(child,seen);
  }
  return seen.size;
}
let comparisons=0,sales=0;
const objects=[0,0];
for(const mode of ['delayed','paused','return','latest']){
  const w={evidenceObserver:true};
  for(const name of ['levels','stocks','flows','model','research']){
    const src=fs.readFileSync(path.join(ref,'apex/static/insight-'+name+'.js'),'utf8');
    new Function('window',src)(w);
  }
  const calc=w.ApexEvidence.create(),control=Object.create(w);
  // Without a supplied checkout the control bypasses observer-only pruning.
  if(!process.argv[2])control.evidenceObserver=false;
  const pair=[before(control),after(w)];
  let p,outAt;
  for(let i=0;i<68;i++){
    const {s,packet}=input(i/5,{price:100+i/20,extra:{champion:'conductor',trades:[]}});
    enrich(s,packet,150,i,5);
    const t=s.published_s,h=s.heroes[mode==='return'?1:0];
    if(i===3)p={...h,t_in:t,trigger_t:t-.2,src:'apex_edge',qty:975,entry:h.ask};
    if(i>=3&&i<61&&!(mode==='return'&&i===48))s.pos=p;
    if(i===39&&mode==='paused')s.health.lag_s=10;
    if(i===(mode==='latest'?60:39))outAt=t+.05;
    if(i>=65)s.trades=[{...p,t_out:outAt,reason:'Generated sale'}];
    const x={lab:{t,path:[{h:120,mu:i/100,sd:1}]}};
    w.niftyBreadth=[packet];w.apexPanelData=x;w.observerInputs={state:s};
    const f=calc.next(s,'CE',null,i+1,'generated');
    for(const r of f.current.rows)Object.freeze(r);
    Object.freeze(f.current.rows);Object.freeze(f.current);
    const rows=pair.map(record=>{
      record.note(s,f,x,i+1,t,calc.recovery());
      const row=record.row(s,f,{paused:s.health.lag_s>5},packet,Math.floor(t));
      if(i!==65)record.written();
      return JSON.stringify(row);
    });
    assert.equal(rows[1],rows[0],mode+' '+i);comparisons++;
    if(i===60)pair.forEach((record,j)=>{
      const history=record.history();
      assert.equal(history.at(-1),f.current);
      assert.ok(history.length>=50);
      objects[j]+=countObjects(history);
    });
    if(i===65||i===66){
      const sale=JSON.parse(rows[1]).vectors.find(v=>v.stage==='sale');
      if(mode==='paused')assert.match(sale.why,/paused/);
      else{
        assert.equal(sale.sequence,mode==='latest'?61:40);
        assert.equal(sale.six.rows.length,6);
        assert.equal(sale.reason,'Generated sale');
      }
      if(i===65)sales++;
    }
    if(i===67)assert.ok(!JSON.parse(rows[1]).vectors);
  }
}
assert.ok(objects[1]<objects[0]);
console.log(JSON.stringify({comparisons,sales,heldReadingObjects:objects}));
