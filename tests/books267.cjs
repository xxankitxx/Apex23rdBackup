'use strict';
// Generated in memory. Exercise all eight comparisons alongside the funded
// branches, keeping quote and flow providers identical for the two builds.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
const names=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
  'labExpansion','labContinuation','labProtection'];
const money=n=>Math.round((n+Number.EPSILON)*100)/100;
function load(dir){
  const w={evidenceObserver:true};
  const work={hours:0,fillSpreads:0,peerChecks:0,prints:0,costs:0,quotes:0};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254','execution234']){
    const base=file.startsWith('insight-')?reference:dir;
    let js=fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8');
    if(file==='accounts254')js=js.replace('const until=[','work.hours++;const until=[')
      .replaceAll('...keep(q)','...(work.fillSpreads++,keep(q))');
    if(file==='learning254')js=js.replace("bank=src?.context?.markets?.['BANKNIFTY|FUT']",
      "bank=(work.peerChecks++,src?.context?.markets?.['BANKNIFTY|FUT'])");
    if(file==='execution234')js=js.replace('function future(s){','$&work.prints++;')
      .replace('function costs(entry,qty,buyFee,exit,slice){','$&work.costs++;');
    new Function('window','work',js)(w,work);
  }
  const api=w.ApexResearch;
  w.ApexResearch={...api,shadowQuote(...args){work.quotes++;return api.shadowQuote(...args);}};
  return {w,work};
}
const arms=[load(reference),load(root)],{fees}=arms[0].w.ApexResearch;
let steps=0,rows=0,buys=0,sales=0,verified=0;
for(const hz of [2,4,5])for(const width of [8,150]){
  for(const r of arms){
    r.learn=r.w.ApexLearning254.create(settings,day,'fixed','fixed');
    r.execution=r.w.ApexExecution234.create(settings);
  }
  let p,receipt;
  const ledger=[],comparisons=[];
  for(let i=0;i<=24*hz;i++){
    const sec=i/hz,price=sec>=15?125:100;
    const {s,packet}=input(-2101+sec,{price,f:0,extra:{champion:'conductor',spot:25000}});
    enrich(s,packet,width,i,hz);
    const t=s.published_s,h=s.heroes[0],lot=s.lot_size,slice=s.slice_limit;
    if(sec===6)s.greek_age_s=10;
    if(sec===7)delete packet.anchors.context.markets;
    if(sec===8&&hz===4)s.fut_age=9;
    if(sec===2){
      const entry=h.ask,qty=975;
      p={key:h.key,strike:h.strike,rr:h.rr,expiry:day,id:h.id,src:'apex_edge',t_in:t,
        trigger:t-1/hz,entry,qty,buyFee:money(fees(qty,qty*entry,true,slice)),lot,slice,
        buyQuote:t-.1,buyDepth:t-.1};
    }
    if(sec===18){
      const charge=p.buyFee+fees(p.qty,price*p.qty,false,slice);
      receipt={...p,t_out:t,exit:price,exit_trigger_t:t-1/hz,sellTrigger:t-1/hz,
        sellQuote:t-.1,sellDepth:t-.1,fees:money(charge),net:money((price-p.entry)*p.qty-charge)};
    }
    s.pos=p&&!receipt?{...p,markAt:t-.1,net:0}:null;
    s.trades=receipt?[{...receipt}]:[];
    const data={day,at:t,pos:s.pos,trades:s.trades,cash:settings.start};
    const accounts=Object.fromEntries(names.map(k=>[k,data]));
    const events=sec===2?names.map(book=>({book,leg:h})):[];
    const frame={current:{at:t,strike:h.strike,side:h.rr,quoteId:h.id,flowReady:true,
      rows:[{id:'flow',value:40,quality:1}]}};
    const [a,b]=arms.map(({w,learn,execution})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const heroes=w.ApexFlows.heroRows(s),terminal=sec===24;
      return {rows:learn.step(s,frame,{heroes,events,terminal}),
        execution:execution.step(s,frame,accounts,terminal,true,heroes)};
    });
    assert.deepStrictEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));
    ledger.push(...b.rows);comparisons.push(...b.execution.events);steps++;
  }
  assert.equal(ledger.at(-1).kind,'finish');
  for(const kind of ['account_buy','account_sell']){
    const fills=ledger.filter(r=>r.kind===kind&&r.signal===p.t_in);
    assert.equal(fills.length,22);
    for(let i=0;i<5;i++)assert.equal(new Set(fills.map(r=>r.levels[i])).size,fills.length);
    if(kind==='account_buy')buys+=fills.length;else sales+=fills.length;
  }
  const exits=comparisons.filter(e=>e.kind==='exit_pair');
  assert.equal(exits.length,8);
  for(const e of exits){
    assert.equal(e.state,hz===4?'unknown':'matched');
    if(e.state==='matched'){assert.equal(e.delta,0);verified++;}
  }
  rows+=ledger.length+comparisons.length;
}
const [before,after]=arms.map(r=>r.work);
assert.equal(after.quotes,before.quotes);assert.ok(after.quotes>0);
for(const key of ['hours','fillSpreads','peerChecks','prints','costs']){
  if(process.argv[2])assert.ok(after[key]<before[key],key);
  if(key!=='fillSpreads')assert.ok(after[key]>0,key);
}
console.log(JSON.stringify({steps,rows,buys,sales,verified,before,after}));
