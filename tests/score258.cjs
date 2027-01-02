'use strict';
// Generated callbacks only. Optional first argument is the pre-change apex/static directory.
// Load the exact same dependencies on both sides to isolate the scoring implementation.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{base,day}=require('./observer187.cjs');
const folder=path.join(__dirname,'../apex/static');
function load(modelDir) {
  const w={evidenceObserver:true};
  for(const name of ['levels','stocks','flows','model','research']){
    const dir=name==='model'?modelDir:folder;
    new Function('window',fs.readFileSync(path.join(dir,'insight-'+name+'.js'),'utf8'))(w);
  }
  const engine=w.ApexEvidence.create();
  return ({s,packet},i)=>{
    w.niftyBreadth=[packet];w.observerInputs={state:s};
    const score=engine.next(s,i%2?'CE':'PE',null,(i+1)*2,'isolated',i%4!==0);
    w.observerInputs=null;
    return {current:score.current,other:score.other,reviews:score.reviews,
      candidates:[...score.candidates??[]],journal:engine.journal()};
  };
}
const after=load(folder),before=process.argv[2]&&load(path.resolve(process.argv[2]));
const counts={frames:0,held:0,candidates:0,full:0,slim:0,exact:0};
// Deterministic cost of one two-sided, 16-contract publication. Each
// strike owns its own anchor and queue. Four sources repeat per side.
function cacheShape(dir) {
  const w={};
  new Function('window',fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'))(w);
  const raw=()=>({value:25,quality:.9,facts:{valid:true}});
  const common=()=>({stocks:raw(),sellers:raw(),structure:raw(),position:raw()});
  const sides=[common(),common()],kept=new Map();
  for(let i=0;i<16;i++){
    const score=w.ApexEvidence.assess({...sides[i%2],anchor:raw(),flow:raw()},true,false,kept,i>=2);
    assert.equal(score.rows.length,6);
    assert.ok(score.rows.every(r=>i<2?r.facts?.valid:r.facts===undefined));
  }
  return {entries:kept.size,arrays:Array.from(kept.values()).filter(Array.isArray).length};
}
counts.cache=cacheShape(folder);
assert.deepEqual(counts.cache,{entries:8,arrays:0});
if(before)counts.originalCache=cacheShape(path.resolve(process.argv[2]));
const key='NIFTY|OPT|'+day+'|25000|CE';
function generate(i) {
  const width=[8,10,16,17,150,150,150,150][i%8];
  const {s,packet}=input(i/4,{price:100+Math.sin(i/10),f:i/10});
  const h=s.heroes[0];
  s.heroes=Array.from({length:width},(_,j)=>{
    const nr=j>>1,offset=nr%2?-(nr+1)/2:nr/2;
    return {...h,id:j+2,strike:s.atm+offset*50,rr:j%2?'PE':'CE',
      ttq:10000+i*65,imb_o:Math.sin(i/4),imb_q:Math.sin(i/4),sbo:30,sso:31,sb:20000,ss:20000,agg_b:20,agg_s:17};
  });
  const fill={id:2,src:'apex_edge',key,rr:'CE',expiry:day,strike:25000,
    trigger_t:base+10,t_in:base+10.25,qty:975,entry:100.25};
  s.champion='conductor';s.trades=[];s.pos=null;
  if(i>=41&&i<62)s.pos=fill;
  if(i>=62)s.trades=[{...fill,t_out:base+15.5,exit_trigger_t:base+15.25,exit:101.25,pnl_rs:975}];
  const tail=s.heroes.at(-1);
  switch(i%23){
    case 0:tail.id=2;break;
    case 1:s.heroes.push({...h});break;
    case 2:s.heroes.push({rr:'other',id:2});break;
    case 3:s.heroes[0].expiry='2000-01-01';break;
    case 4:s.heroes.reverse();break;
    case 5:s.heroes[0].age_s=10;break;
    case 6:s.heroes[0].id=1.5;break;
    case 7:s.heroes.splice(0,1);break;
    case 8:s.heroes[1]=null;break;
    case 9:s.atm+=50;break;
    case 10:s.heroes[0].key=key.replace('25000','25250');break;
    case 11:s.heroes[0].ask=100.001;break;
    case 12:s.book.capital_exact=100000.01;break;
  }
  if(i===97)s.blackout.on=true;
  if(i>=98)s.reconnects=1;
  return {s,packet};
}
for(let i=0;i<128;i++){
  const a=generate(i),b=before&&structuredClone(a);
  const score=after(a,i);
  if(b){
    const old=before(b,i);
    assert.deepStrictEqual(score,old,'Frame '+i);
    assert.equal(JSON.stringify(score),JSON.stringify(old),'Field order changed in frame '+i);
    counts.exact++;
  }
  if(a.s.pos)counts.held++;
  counts.frames++;
  for(const [,v] of score.candidates){
    counts.candidates++;
    if(v.context)counts.full++;
    else{
      counts.slim++;
      assert.ok(v.rows.every(r=>r.facts===undefined));
    }
  }
}
assert.ok(counts.full>0&&counts.held>0&&counts.slim>800);
console.log(JSON.stringify(counts));
