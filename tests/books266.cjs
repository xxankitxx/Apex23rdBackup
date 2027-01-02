'use strict';
// In-memory, generated publications only. Freeze the quote and flow modules
// for both arms. Count work in private copies of the two observer modules.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs'),{day,enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(folder){
  const w={evidenceObserver:true},work={views:0,leadLookups:0,pairStrings:0,signalSpreads:0,quotes:0};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254']){
    const base=file.startsWith('insight-')?reference:folder;
    let text=fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8');
    if(file==='learning254'){
      text=text.replace('.set(code,view)', '.set(code,(work.views++,view))')
        .replace('!seen.has(', '!(work.leadLookups++,seen).has(');
    }else if(file==='accounts254'){
      text=text.replaceAll("'pair:'+", "(work.pairStrings++,'pair:')+")
        .replace('kind,book,...a,at:', 'kind,book,...(work.signalSpreads++,a),at:');
    }
    new Function('window','work',text)(w,work);
  }
  const api=w.ApexResearch;
  w.ApexResearch={...api,shadowQuote(...args){work.quotes++;return api.shadowQuote(...args);}};
  return {w,work};
}
const runs=[load(reference),load(root)];
let publications=0,buys=0,sales=0,rows=0;
for(const [width,hz] of [[8,1],[150,5]]){
  for(const r of runs)r.lab=r.w.ApexLearning254.create(settings,day,'method','build');
  const ledger=[];
  let held,sold;
  for(let i=0;i<=60*hz;i++){
    const sec=i/hz,price=sec<27?100:sec<34?126:97;
    const {s,packet}=input(-2101+sec,{price,f:0,extra:{champion:'conductor',spot:25000}});
    enrich(s,packet,width,i,hz);
    const t=s.published_s,h=s.heroes[0];
    if(sec===12)held={key:h.key,rr:h.rr,strike:h.strike,id:h.id,expiry:day,src:'apex_edge',t_in:t,qty:975};
    if(sec===34)sold={...held,t_out:t,exit_trigger_t:t-.1};
    s.pos=held&&!sold?{...held}:null;
    s.trades=sold?[{...sold}]:[];
    // A recycled key with a different clock is a new unseen sale. The
    // duplicate receipt and a still-future sale must not inflate coverage.
    if(sec===42)s.trades.push({...sold,t_in:t-1,t_out:t},{...sold,t_in:t-1,t_out:t},{...sold,t_in:t,t_out:t+1});
    const events=sec===12?['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
      'labExpansion','labContinuation','labProtection'].map(book=>({book,leg:h})):[];
    const external=sec===46?[{family:'cover',strike:h.strike,rr:h.rr,instrument:h.id,signal:t}]:[];
    const current={at:t,strike:h.strike,side:h.rr,quoteId:h.id,flowReady:true,
      rows:[{id:'flow',value:30,quality:1}]};
    const [a,b]=runs.map(({w,lab})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const heroes=w.ApexFlows.heroRows(s);
      // Also exercise the standalone public API without an observer frame.
      if(sec>=50)w.observerInputs=null;
      return lab.step(s,{current},{events,external,heroes,terminal:sec===60});
    });
    assert.deepStrictEqual(b,a);
    assert.equal(JSON.stringify(b),JSON.stringify(a));
    ledger.push(...b);publications++;rows+=b.length;
  }
  const end=ledger.at(-1);
  assert.equal(end.kind,'finish');assert.equal(end.publications,60*hz+1);
  assert.equal(end.accounts.missingSource,1);assert.equal(end.coverage.failures,0);
  for(const kind of ['account_buy','account_sell']){
    const records=ledger.filter(r=>r.kind===kind&&r.signal===held.t_in);
    assert.equal(records.length,22);
    assert.equal(new Set(records.map(r=>r.levels[0])).size,22);
    if(kind==='account_buy')buys+=records.length;else sales+=records.length;
  }
}
const [before,after]=runs.map(r=>r.work);
assert.ok(after.quotes>0);assert.equal(after.quotes,before.quotes);
for(const name of ['views','leadLookups','pairStrings','signalSpreads']){
  if(process.argv[2])assert.ok(after[name]<before[name],name);
}
console.log(JSON.stringify({publications,rows,buys,sales,before,after}));
