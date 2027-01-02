'use strict';
// Generated stock and option publications only. Optional argument is the
// frozen repository root. Count source lookups in the stock tables alone.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(folder){
  const w={evidenceObserver:true},work={lookups:0};
  for(const name of ['levels','stocks','flows','model','research']){
    const file=path.join(name==='stocks'?folder:reference,'apex/static/insight-'+name+'.js');
    let src=fs.readFileSync(file,'utf8');
    if(name==='stocks'){
      const marker='frame.quotes.get(n.sym)';
      assert.ok(src.includes(marker));
      src=src.replaceAll(marker,'(work.lookups++,frame.quotes.get(n.sym))');
    }
    new Function('window','work',src)(w,work);
  }
  const calc=w.ApexEvidence.create();
  function read(raw,i){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];w.observerInputs={state:s};
    const start=work.lookups;
    const result=calc.next(s,i%2?'PE':'CE',null,2*i+2,'generated',i>100&&i%3===0);
    return {lookups:work.lookups-start,score:{...result,candidates:[...result.candidates??[]],journal:calc.journal()}};
  }
  return {read,work};
}
const a=load(reference),b=load(root);
let index32,full=0,brief=0,matched=0;
for(let i=0;i<150;i++){
  const {s,packet}=input(-2120+i,{price:100,f:0,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,150,i,1);
  if(i>75){
    if(i%5===0)packet.stocks.reverse();
    packet.stocks[i%50][4]=null;
    s.eq[i%50].age_s=i%3?11:.2;
    s.reconnects=Number(i>=110);
    packet.anchors.generation=s.reconnects;
    packet.stream=i>=120?'next':'generated';
  }
  const data=JSON.stringify({s,packet}),before=a.read(data,i),after=b.read(data,i);
  assert.deepStrictEqual(after.score,before.score,'publication '+i);
  assert.equal(JSON.stringify(after.score),JSON.stringify(before.score),'ordered JSON '+i);
  const side=after.score.current.rows[1].facts,other=after.score.other.rows[1].facts;
  if(!side){brief++;assert.equal(after.lookups,0);continue;}
  full++;
  assert.equal(after.lookups,50);
  if(side.record.matched_1m)matched++;
  if(i===32){
    assert.equal(side.record.matched_1m,0);
    index32=[before.lookups,after.lookups];
  }
  for(const title of ['Missing weight by sector','Price source by name']){
    const rows=f=>f.tables.find(t=>t.title===title).rows;
    assert.deepStrictEqual(rows(side),rows(other));
    assert.notEqual(rows(side),rows(other));
    for(const [j,row] of rows(side).entries())assert.notEqual(row,rows(other)[j]);
  }
}
assert.ok(brief&&matched&&matched<full);
console.log(JSON.stringify({exact:full+brief,full,brief,matched,index32,lookups:[a.work.lookups,b.work.lookups]}));
