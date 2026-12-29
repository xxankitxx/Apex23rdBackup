'use strict';
// Isolated generated states. Optional argv[2] is Doc 237's apex/static folder.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {message}=require('../research/audits/observer_compare234.cjs');
function build(dir){
  const w={};
  for(const name of ['flows','research']){
    let source=fs.readFileSync(path.join(dir,'insight-'+name+'.js'),'utf8');
    if(name==='flows')source=source.replace('window.ApexFlows = evaluate;', 'window.ApexFlows = evaluate; window.history=frames;');
    new Function('window',source)(w);
  }
  return w;
}
const latest=build(path.resolve(__dirname,'../apex/static'));
const reference=process.argv[2]&&build(path.resolve(process.argv[2]));
const cases=[0,1,2,3,4,5,9,10,11,12,13,14,15,19,20,21,22,23,24,25,29,30,35,40,45,50,55,60,65,70,75];
let compared=0;
function check(w,s){
  w.observerInputs={state:s};
  const read=w.ApexFlows.prepare(s),raw=w.ApexFlows.heroRows(s);
  const byKey=new Map();
  for(const r of raw.values())if(r)byKey.set(r.strike+'|'+r.rr,r);
  const scenarios=w.ApexResearch.scenarios(s,byKey,null,{t:s.published_s-60,px:s.fut_ltp-10});
  assert.equal(scenarios.result.length,12);
  for(let i=0;i<4;i++){
    const pnl=scenarios.result.map(r=>r.pnl[i]).filter(Number.isFinite);
    assert.equal(scenarios.observed[i],pnl.length);
    assert.equal(scenarios.losses[i],pnl.filter(x=>x<0).length);
  }
  const checks=[];
  for(const side of ['CE','PE'])for(const strike of [25000,24950,25100,25150,25500,27500]){
    const result=read(side,{qty:65,strike});
    checks.push(result);
  }
  return {raw:[...raw],checks,scenarios};
}
for(const sec of cases){
  const [,anchor,payload]=message(sec*4,150),s=JSON.parse(payload.split('\t')[1]);
  const a=JSON.parse(anchor.split('\t')[1]).anchors;
  for(const w of [latest,reference])if(w)w.ApexLevels={source:()=>({a})};
  const rows=s.heroes;
  if(sec===11)rows.at(-1).id=rows[0].id; // distant strike aliases ATM
  if(sec===12)rows.at(-1).key='NIFTY|OPT|'+s.w0+'|25000|CE';
  if(sec===13)rows.push({...rows[0]});
  if(sec===14)rows[0].expiry='2020-01-01';
  if(sec===15)rows[0].iv=0;
  if(sec===20)rows[0].age_s=10;
  if(sec===21)s.greek_age_s=8;
  if(sec===22)rows.splice(0,1);
  if(sec===23)s.pos={...rows[0],qty:65,key:'NIFTY|OPT|'+s.w0+'|25000|CE',mark_stale:true};
  if(sec===24)rows.splice(11);
  if(sec>=25&&sec<=40)s.atm+=150;
  if(sec===65)s.reconnects++;
  const got=check(latest,s);
  if(sec===10){
    assert.equal(got.raw.length,150);
    assert.equal(got.raw.filter(([,r])=>r===null).length,140);
    assert.equal(got.checks[3].flow.facts.record.own_class,'unknown');
    assert.equal(got.checks[5].flow.facts.record.own_class,null);
    assert.equal(got.scenarios.n,12);
  }
  if([11,12,13,14].includes(sec))assert.equal(got.checks[0].flow.facts.record.own_class,'unknown');
  if(sec===22)assert.equal(got.checks[0].flow.facts.record.own_class,null);
  for(const frame of latest.history.values())for(const item of [frame.first,frame.last])assert.ok(item.rows.size<=11);
  if(reference){
    const prior=check(reference,s);
    assert.deepEqual(got,prior);
    compared+=got.checks.length;
  }
}
console.log('PASS wide option rejection, ATM change, queue history, seller projections on '+cases.length+
  ' generated states'+(reference?' · '+compared+' readings and all scenarios identical to reference':''));
