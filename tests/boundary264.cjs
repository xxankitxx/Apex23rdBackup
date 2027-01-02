'use strict';
// Synthetic recorder cutoffs and chart buffer limits. The optional argument
// selects a frozen project root for a separate, unpruned reference recorder.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const worker=require('../apex/session_evidence.cjs');
const old=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')):worker;
const w={evidenceObserver:true,ApexResearch:{}};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-model.js'),'utf8'))(w);
const control=Object.create(w);
control.evidenceObserver=false;
const records=[old.recorder(control),worker.recorder(w)];
let publications=0,snapshots=0;
const trade=i=>({key:'contract'+i,rr:i%2?'CE':'PE',strike:25000+i,t_in:100,trigger_t:99,src:'generated'});
function tick(t,pos=null,trades=[],ack=true) {
  const s={published_s:t,pos,trades,heroes:Array.from({length:17},()=>({rr:'CE',strike:0}))};
  const current={at:t,side:pos?.rr,strike:pos?.strike,net:t/10,coverage:99,
    heldQuote:{bid:t,ask:t+1},context:{peers:{rows:[{book:'B'+t,state:'for'}]}},
    rows:[{id:'q',budget:20,quality:0,reason:'missing '+t},{id:'p',budget:20,quality:1,points:t/10}]};
  const x={lab:{t,path:[{h:120,mu:t/1000,sd:1}]}};
  w.observerInputs={state:s};
  publications++;
  const rows=records.map(r=>{
    r.note(s,{current},x,publications,t);
    const row=r.row(s,{current},{},null,Math.floor(t));
    if(ack)r.written();
    return row;
  });
  assert.equal(JSON.stringify(rows[1]),JSON.stringify(rows[0]),'publication '+publications);
  return (rows[1].vectors||[]).filter(v=>v.stage==='sale');
}
for(const [delta,sale,why] of [[10,105,null],[10,105.001,/5 s before/],[10.001,105,/no held reading/]]){
  records.forEach(r=>r.reset());
  const p=trade(1);
  tick(100,p);
  tick(100+delta,p);
  tick(111);
  tick(1011); // The position left exactly 900 seconds earlier.
  const result=tick(1011,null,[{...p,t_out:sale}],false);
  assert.equal(result.length,1);
  if(why)assert.match(result[0].why,why);
  else{
    assert.equal(result[0].quote.bid,100);
    assert.equal(result[0].six.rows[0][4],'missing 100');
    assert.deepEqual(result[0].readings.books.from.rows,[['B100','for']]);
    assert.equal(result[0].age,5);
  }
  assert.deepEqual(tick(1012),result);
  assert.deepEqual(tick(1013),[]);
}
records.forEach(r=>r.reset());
const first=trade(1),second=trade(2);
tick(100,first);tick(101,second);tick(102,first);tick(103,second);tick(104);
const sales=tick(105,null,[{...second,t_out:101.5},{...first,t_out:100.5}]);
assert.deepEqual(sales.map(v=>[v.contract,v.quote.bid]),[[[25001,'CE'],100],[[25002,'PE'],101]]);
records.forEach(r=>r.reset());
tick(100,first);tick(101);
assert.match(tick(1001.001)[0].why,/15 minutes/);

const encoders=[worker.encoder()];
if(old!==worker)encoders.push(old.encoder());
function check(series){
  const pack={head:'🙂',analysis:{series},end:'₹'};
  const expected=Buffer.from(JSON.stringify(pack));
  for(const encode of encoders){
    const view=encode(pack);
    assert.ok(view.equals(expected),'snapshot '+snapshots);
    view.fill(0); // A caller may compact the returned bytes in place.
  }
  snapshots++;
}
for(const size of [262143,262144,262145]){
  const series=Array.from({length:8},(_,i)=>[i,'₹🙂',null]);
  const bytes=Buffer.byteLength(JSON.stringify(series.slice(0,-1)))-1;
  series[2][1]+='x'.repeat(size-bytes);
  check(series);
  series.at(-1)[2]=4;
  check(series);
  series.push([8,'last']);
  check(series);
  series.shift();check(series);
  series.shift();check(series);
  series.unshift([1,'restored']);check(series);
  series.splice(0,2,[0,'replaced'],[1,'other']);check(series);
}
console.log(JSON.stringify({publications,snapshots}));
