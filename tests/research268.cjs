'use strict';
// Generated target searches only. A frozen source root is optional.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
function load(dir){
  const w={},work={projections:0};
  const src=fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8');
  const tag='function projected(delta,gamma,call,x,carry,vol){';
  assert.equal(src.split(tag).length,2);
  new Function('window','work',src.replace(tag,tag+'work.projections++;')
    .replace('window.ApexResearch={','window.targets=targets;window.ApexResearch={'))(w,work);
  return {targets:w.targets,research:w.ApexResearch,work};
}
const next=load(root),before=process.argv[2]&&load(process.argv[2]);
const independent=load(process.argv[2]||root),R=independent.research;
let cases=0,shared=0,split=0,missing=0;
function check(h,debit,qty,slice,bid){
  Object.freeze(h);
  const actual=next.targets(h,debit,qty,slice,bid);
  const expected=[10,20,30].map(p=>{
    const cost=((debit*(1+p/100)+R.fees(qty,0,false,slice))/qty)/(1-1.18*.0003563-.0015)-bid;
    return [p,R.required(h,cost,5,0),h.iv>1?R.required(h,cost,5,-1):null];
  });
  assert.deepStrictEqual(actual,expected,'independent bisections '+cases);
  if(before){
    const prior=before.targets(h,debit,qty,slice,bid);
    assert.deepStrictEqual(actual,prior);
    assert.equal(JSON.stringify(actual),JSON.stringify(prior));
  }
  for(const [,base,down] of actual){
    if(base==null||down==null)missing++;
    else if(base===down)shared++;
    else split++;
  }
  cases++;
}
// Exact 0, 100 and 200 boundaries, late splits on the last bisection,
// identical rounded answers and a change of a few ulps around each cut.
for(const rr of ['CE','PE'])for(const vega of [Number.MIN_VALUE,200/32768,.125,5,100,500]){
  const h={rr,delta:rr==='CE'?1:-1,gamma:0,theta:0,vega,iv:15};
  const debit=400*65,full=((debit*1.1+R.fees(65,0,false,1755))/65)/(1-1.18*.0003563-.0015);
  for(const cut of [0,200/32768,25,50,100,100-vega,150,200-vega,200])
    for(const offset of [-1e-12,0,1e-12])check(h,debit,65,1755,full-cut+offset);
}
let seed=268;
const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32);
for(let i=0;i<5000;i++){
  const qty=(1+i%40)*65,bid=.05+random()*380,dir=i%2?1:-1;
  const h={rr:dir===1?'CE':'PE',delta:dir*(.01+.99*random()),theta:-random()*12,
    gamma:i%11?random()*.02:0,vega:i%5?random()*6:1e-9,iv:i%13?15:1};
  check(h,(bid+.25)*qty+25,qty,i%7?1755:65,bid);
}
assert.ok(shared&&split&&missing);
const after=next.work.projections,frozen=before?.work.projections;
assert.ok(after<independent.work.projections);
if(before)assert.ok(after<frozen);
// Invalid Greeks must leave the public cost row without projections.
const day='2027-01-05',key='25000|PE',s={now:day+' 10:00:00',w0:day,greek_age_s:1,
  published_s:Date.parse(day+'T10:00:00+05:30')/1000,lot_size:65,slice_limit:1755};
const h={rr:'PE',strike:25000,delta:-.5,gamma:.001,theta:-2,vega:4,iv:15,bid:100,ask:100.25,age_s:.1};
let invalid=0;
for(const bad of [{delta:0},{gamma:-1},{theta:1},{iv:null},{vega:Infinity},{vega:NaN},{age_s:4},{ask:99}]){
  const byKey=new Map([[key,Object.freeze({...h,...bad})]]);
  const row=next.research.costContext(s,byKey,[key]);
  assert.equal(row[0].needs,undefined);
  assert.equal(row[0].why,'Need current Greeks');
  if(before)assert.deepStrictEqual(row,before.research.costContext(s,byKey,[key]));
  invalid++;
}
assert.equal(after,next.work.projections);
// The real selector admits a 50-slot cash packet even when one slot is
// null. An empty row was already ignored by the display and rejected by
// the scoring roster. Use that as the control for the malformed slot.
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
function observer(dir){
  const w={evidenceObserver:true};
  for(const name of ['levels','stocks','flows','model','research']){
    const file=path.join(dir,'apex/static/insight-'+name+'.js');
    new Function('window',fs.readFileSync(file,'utf8'))(w);
  }
  const calc=w.ApexEvidence.create(),history=w.ApexResearch.create();
  return function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];w.observerInputs={state:s,shareStockTables:true};
    const f=calc.next(s,'CE',null,2*i+2,'generated');
    assert.equal(w.ApexLevels.source(s).b,packet);
    return {analysis:history.sample(s,f,packet),candidates:[...f.candidates],journal:calc.journal()};
  };
}
const read=observer(root),control=observer(process.argv[2]||root);
let packets=0,retained=0;
for(const [i,slot] of [0,7,49,-1].entries()){
  const {s,packet}=input(i+1,{extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,8,i,1);
  const symbols=packet.stocks.filter((_,j)=>j!==slot).map(r=>r[0]);
  if(slot>=0)packet.stocks[slot]=null;
  const actual=read(JSON.stringify({s,packet}),i);
  if(slot>=0)packet.stocks[slot]=[];
  const expected=control(JSON.stringify({s,packet}),i);
  assert.deepStrictEqual(actual.analysis.market.stocks.map(r=>r.sym),symbols);
  assert.deepStrictEqual(actual,expected);
  assert.equal(JSON.stringify(actual),JSON.stringify(expected));
  retained+=symbols.length;packets++;
}
console.log(JSON.stringify({cases,shared,split,missing,invalid,independent:independent.work.projections,frozen,after,packets,retained}));
