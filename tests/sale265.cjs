'use strict';
// Generated publications only. Hold the quote and evidence providers fixed.
// Count work in private instrumented copies, never in the observer itself.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {settings,input}=require('./premium232.cjs'),{enrich,day}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
const money=n=>Math.round((n+Number.EPSILON)*100)/100;
const counts=()=>({levels:0,indexes:0,fees:0,quotes:0});
function load(dir,stats){
  const w={evidenceObserver:true};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254','learning254','exit253']){
    const folder=file.startsWith('insight-')?reference:dir;
    let src=fs.readFileSync(path.join(folder,'apex/static',file+'.js'),'utf8');
    if(file==='accounts254'){
      const copy='function copyLevel(row){',index='sales??=new Map()';
      assert.ok(src.includes(copy)&&src.includes(index));
      src=src.replace(copy,copy+'stats.levels++;').replace(index,'sales??=(stats.indexes++,new Map())');
    }
    new Function('window','stats',src)(w,stats);
  }
  const api=w.ApexResearch;
  w.ApexResearch={...api,fees(...args){stats.fees++;return api.fees(...args);},
    shadowQuote(...args){stats.quotes++;return api.shadowQuote(...args);}};
  return {w,lab:w.ApexLearning254.create(settings,day,'fixed','fixed'),exit:w.ApexExit253.create()};
}
const before=counts(),after=counts();
let steps=0,buys=0,sales=0,protections=0,rows=0;
function trial(width,mode){
  const pair=[load(reference,before),load(root,after)],owners=new Map(),events=[];
  // Generate the control purchase and receipt without either counter.
  const cost=(qty,p,buy)=>1.18*(20*Math.ceil(qty/1755)+qty*p*.0003563)+qty*p*(buy?.00003:.0015);
  let pos,sale;
  const trades=[];
  for(let i=0;i<=180;i++){
    const pullback=mode==='protect',peak=i>=74&&i<87;
    const price=i<74?100:peak?112:pullback?105:i<127?111:115;
    const {s,packet}=input(-2101+i/5,{price,f:peak?40:pullback?5:40,
      extra:{champion:'conductor',spot:25000}});
    enrich(s,packet,width,i,5);
    const t=s.published_s,h=s.heroes[0];
    if(i===10)pos={key:h.key,id:h.id,strike:h.strike,rr:h.rr,expiry:day,src:'apex_edge',
      t_in:t,trigger_t:t-.2,qty:975,lots:15,true_fill:true,entry_bid:100,entry_ask:100.25,
      fill_entry:100.25,fill_in:'sweep',buy_fee:money(cost(975,100.25,true))};
    if(i===126){
      const fees=pos.buy_fee+cost(pos.qty,price,false),net=money(pos.qty*(price-pos.fill_entry)-fees);
      sale={...pos,t_out:t,exit_trigger_t:t-.01,fill_out:'sweep',fill_exit:price,fees_rs:money(fees),
        net_rs:net,capital_after:money(settings.start+net)};
      trades.push(sale);
      if(mode==='duplicate')trades.push({...sale,net_rs:null});
    }
    if(i===150)trades.push({...sale,t_in:t-1,t_out:t},{...sale,t_in:t-1,t_out:t});
    s.trades=trades;
    s.pos=sale?null:i===125&&mode==='pending'?{...pos,pending:{since:t}}:pos;
    const current={at:t,strike:h.strike,side:h.rr,quoteId:h.id,score:-80,flowReady:true,
      rows:['anchor','stocks','flow','oi','structure'].map(id=>({id,value:-80,quality:1}))};
    const frame={current},terminal=i===180;
    const offers=i===10?['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion',
      'labContinuation','labProtection'].map(book=>({book,leg:h})):[];
    if(mode==='duplicate'&&i===56)s.fut_age=9;
    if(mode==='protect'&&i===86)packet.anchors.context.depth['25000|CE'].bids[0][1]=1;
    const [a,b]=pair.map(({w,lab,exit})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const heroes=w.ApexFlows.heroRows(s);
      return {accounts:lab.step(s,frame,{events:offers,heroes,terminal}),
        lead:exit.step(s,frame,terminal,false,heroes),carry:exit.checkpoint()};
    });
    assert.deepStrictEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));
    steps++;rows+=b.accounts.length+b.lead.rows.length;
    for(const row of b.accounts){
      events.push(row);
      if(row.kind==='account_buy')buys++;
      if(row.kind==='account_sell')sales++;
      if(row.reason==='Protect profit'&&row.kind==='account_trigger')protections++;
      const proof=row.evidence;
      for(const mark of [row,row.peakMark,proof?.mark,proof?.peakMark,proof?.interval?.fromMark,
        proof?.interval?.toMark]){
        if(!mark?.levels)continue;
        for(const obj of [mark.levels,...mark.levels]){
          if(owners.has(obj))assert.equal(owners.get(obj),row.book,'account ladders must be private');
          owners.set(obj,row.book);
        }
      }
    }
    if(i===126){
      const end=b.lead.rows.find(r=>r.kind==='protect_end');
      assert.equal(end.state,mode==='duplicate'?'unknown':pullback?'filled':'unchanged',end.reason);
    }
  }
  assert.equal(events.at(-1).kind,'finish');
  assert.equal(events.at(-1).accounts.missingSource,1);
  assert.equal(events.filter(e=>e.kind==='account_fault'&&e.reason==='Source vanished without a sale receipt').length,
    mode==='duplicate'?4:0);
}
for(const width of [8,150])for(const mode of ['pending','protect','duplicate'])trial(width,mode);
assert.ok(buys&&sales&&protections);
assert.equal(after.quotes,before.quotes);
if(process.argv[2])for(const name of ['levels','indexes','fees'])assert.ok(after[name]<before[name],name);
console.log(JSON.stringify({steps,rows,buys,sales,protections,before,after}));
