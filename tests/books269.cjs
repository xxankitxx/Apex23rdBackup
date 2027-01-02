'use strict';
// Generated publications only. Compare the ordered journal and balances on
// every step, counting work only inside the private test copies.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs'),{day}=require('./observer187.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir){
  const w={evidenceObserver:true},work={keys:0,lists:0,emptySearches:0,details:0,quotes:0,fees:0};
  for(const name of ['insight-levels','insight-flows','insight-research','accounts254']){
    const base=name==='accounts254'?dir:reference;
    let src=fs.readFileSync(path.join(base,'apex/static',name+'.js'),'utf8');
    if(name==='accounts254'){
      src=src.replaceAll('a.strike+a.rr','(work.keys++,$&)')
        .replaceAll("a.strike+'|'+a.rr",'(work.keys++,$&)')
        .replace('const extras=[]','const extras=(work.lists++,[])')
        .replace('extras??=[]','extras??=(work.lists++,[])')
        .replace('extras.find(', '(work.emptySearches+=Number(!extras.length),extras).find(')
        .replace('...detail}', '...(work.details++,detail)}');
    }
    new Function('window','work',src)(w,work);
  }
  const api=w.ApexResearch;
  w.ApexResearch={...api,shadowQuote(...args){work.quotes++;return api.shadowQuote(...args);},
    fees(...args){work.fees++;return api.fees(...args);}};
  return {w,work};
}
const arms=[load(reference),load(root)],events={};
let steps=0,rows=0,delayed=0,interruptions=0;
function trial(hz,rr,start,mode){
  const opts={...settings,start};
  for(const arm of arms){
    const create=arm.w.ApexAccounts254.create;
    arm.suites=[create(opts,{}),create(opts,{}),create(opts,{},{variants:{
      focus:{entries:true,includePair:false,adaptive:true,accept:u=>u.id==='keep'}}})];
  }
  let p;
  for(let i=0;i<=21*hz;i++){
    const sec=i/hz,price=sec>=15?107:sec>=8?104:100;
    const {s,packet}=input(sec-2101,{rr,price,f:0,qty:5000,extra:{champion:'conductor'}});
    const t=s.published_s,h=s.heroes[0],d=packet.anchors.context.depth['25000|'+rr];
    if(sec===2)p={key:'NIFTY|OPT|'+day+'|25000|'+rr,rr,strike:25000,expiry:day,id:2,src:'apex_edge',t_in:t};
    s.pos=sec<13?p:null;
    s.trades=sec>=13?[{...p,t_out:p.t_in+11,exit_trigger_t:p.t_in+10.9}]:[];
    if(mode==='interrupt'&&sec>13&&sec<=16)d.bids[0][1]=1;
    if(mode==='token'&&sec===8)h.id++;
    if(sec===5)d.received=t-5;
    if(sec===18)s.trades.push({...p,t_in:t-1,t_out:t});
    const signals=sec===2?['decline','keep'].map(id=>({...p,id,instrument:2,signal:t,
      family:'sample',eligible:true})):undefined;
    const [a,b]=arms.map(({w,suites})=>{
      w.observerInputs={state:s};w.niftyBreadth=[packet];
      const heroes=w.ApexFlows.heroRows(s);
      return suites.map((suite,j)=>{
        d.asks[0][1]=j===1?4800:5000;
        return suite.step(s,null,{heroes,signals,sequenceBreak:mode==='interrupt'&&sec===6,terminal:sec===21});
      });
    });
    assert.deepStrictEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));steps++;
    if(i===2*hz+1){
      // Preserve the pre-existing disagreement between rounded and raw
      // affordability on the exact boundary, including the pending order.
      if(start===13061.97)assert.ok(b[0].x.books.A0.pending);
      else assert.equal(b[0].rows[0].qty,start===13061.96?65:start===13061.98?130:975);
    }
    const seen=new Set();
    for(const [index,result] of b.entries())for(const row of result.rows){
      rows++;events[row.kind]=(events[row.kind]||0)+1;
      if(row.levels){
        assert.ok(!seen.has(row.levels[0]));seen.add(row.levels[0]);
        if(row.kind==='account_buy')assert.equal(row.levels[0][1],index===1?4800:5000);
        else{
          assert.ok(row.quoteAt>row.trigger&&row.depthAt>row.trigger);
          delayed+=Number(row.delayed);interruptions+=row.interruptions;
        }
      }
    }
    if(sec===21)assert.equal(b[0].x.missingSource,1);
  }
}
for(const hz of [2,4,5])for(const rr of ['CE','PE']){
  for(const cash of [13061.96,13061.97,13061.98,100000])trial(hz,rr,cash,'normal');
  for(const mode of ['interrupt','token'])trial(hz,rr,100000,mode);
}
const [before,after]=arms.map(r=>r.work);
for(const k of ['quotes','fees'])assert.equal(after[k],before[k]);
assert.ok(after.keys&&after.lists&&delayed&&interruptions&&events.account_fault&&events.account_miss);
if(process.argv[2])for(const k of ['keys','lists','emptySearches','details'])assert.ok(after[k]<before[k],k);
console.log(JSON.stringify({steps,rows,events,delayed,interruptions,before,after}));
