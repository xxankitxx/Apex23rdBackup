'use strict';
// Generated 5 Hz publications only. Pass a reference tree to check both
// implementations against the same flow, depth and quote dependencies.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{base}=require('./observer187.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
const day='2026-12-30',expiry='2027-01-05',start=Date.parse(day+'T10:00:00+05:30')/1000;
const p={key:'NIFTY|OPT|'+expiry+'|25000|CE',strike:25000,rr:'CE',id:2,expiry,
  src:'apex_edge',trigger_t:start+3,t_in:start+3.2,qty:975,entry:100.25};
function frame(i){
  const t=start+i/5,bid=100+i%10*.25;
  const {s,packet}=input(t-base,{price:bid,peer:null,age:.05,f:i<899?0:i===899?47:i<902?46:50,
    extra:{champion:'conductor',w0:expiry,spot:24980,pos:i>=16&&i<41?p:null,
      trades:i>=41?[{...p,t_out:start+8.2,exit_trigger_t:start+8}]:[]}});
  const a=packet.anchors;
  a.day=packet.day=day;a.expiry=expiry;a.made=packet.made=t-.02;
  const depth=a.context.depth;
  const levels=dir=>Array.from({length:5},(_,j)=>[bid+(dir>0?.25:0)+dir*j*.25,4000,20]);
  s.heroes=Array.from({length:150},(_,j)=>{
    const k=j>>1,rr=j%2?'PE':'CE',strike=25000+(k%2?-(k+1)/2:k/2)*50;
    if(j<8)depth[strike+'|'+rr]={stamp:t-.05,received:t-.05,volume:10000+i*65,
      bids:levels(-1),asks:levels(1)};
    return {...s.heroes[0],id:2+j,strike,rr,delta:j%2?-.55:.55,ttq:10000+i*65};
  });
  // A late alias revokes a central row. A stale Greek sample followed by
  // a complete peer observation must retain the later timestamp.
  if(i===500)s.heroes.at(-1).id=2;
  if(i===751)s.greek_age_s=10;
  if([751,752,902].includes(i))a.context.markets={'BANKNIFTY|FUT':[55000+i,t-.1]};
  return {s,packet};
}
function lab(folder){
  const w={evidenceObserver:true},stats={ivVisits:0,accountVisits:0};
  for(const file of ['insight-levels','insight-flows','insight-research','premium-lab','accounts254','learning254']){
    const dir=file.startsWith('insight-')?reference:folder;
    let src=fs.readFileSync(path.join(dir,'apex/static',file+'.js'),'utf8');
    if(file==='accounts254'){
      const hook='function observe(c){';
      assert.ok(src.includes(hook));
      src=src.replace(hook,hook+'stats.accountVisits++;');
    }
    new Function('window','stats',src)(w,stats);
  }
  const premium=w.ApexPremiumLab.create(settings),learn=w.ApexLearning254.create(settings,day,'test','test');
  premium.reset(day);
  function step({s,packet},terminal){
    w.niftyBreadth=[packet];
    const ctx=w.observerInputs={state:s},heroes=w.ApexFlows.heroRows(s);
    if(s.published_s===start+100)assert.equal(heroes.get('25000CE'),null);
    for(const map of [heroes,ctx.heroActive])if(map)map.values=function*(){
      for(const h of Map.prototype.values.call(this)){stats.ivVisits++;yield h;}
    };
    premium.advance(s,null,terminal);
    const published=premium.publishedRows(s);
    if(published)assert.equal(published,heroes);
    const out={premium:premium.snapshot(),events:premium.events(),published:!!published,
      rows:learn.step(s,null,{heroes:published,terminal})};
    premium.logged();
    return out;
  }
  return {step,stats};
}
const before=lab(reference),after=lab(root),rows=[];
let first;
for(let i=0;i<=910;i++){
  const data=frame(i),a=before.step(data,i===910),b=after.step(data,i===910);
  assert.deepStrictEqual(a,b);
  assert.equal(JSON.stringify(a),JSON.stringify(b));
  if(!i){
    first=[{...before.stats},{...after.stats}];
    assert.deepEqual(first[1],{ivVisits:10,accountVisits:0});
  }
  if(i===4)assert.equal(after.stats.ivVisits,10);
  if(i===901)assert.equal(b.premium.breaks,0);
  if(i===902)assert.equal(b.premium.latest.confirm.peer,150);
  rows.push(...b.rows);
}
assert.equal(rows.filter(x=>x.kind==='account_buy').length,6);
assert.equal(rows.filter(x=>x.kind==='account_sell').length,4);
assert.deepEqual(rows.filter(x=>x.kind==='account_fault').map(x=>x.reason),
  ['Contract identity changed','Contract identity changed']);
assert.equal(rows.at(-1).kind,'finish');
assert.equal(rows.at(-1).coverage.failures,0);
console.log({reference:!!process.argv[2],compared:911,rows:rows.length,first,total:[before.stats,after.stats]});
