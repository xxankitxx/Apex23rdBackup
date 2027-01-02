'use strict';
// Synthetic publications only. Exercise the same marks as noise samples,
// peaks and sale evidence, including the exact three-second fill boundary.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{day,base}=require('./observer187.cjs');
const root=path.join(__dirname,'..'),control=process.argv[2]||root;
const money=n=>Math.round((n+Number.EPSILON)*100)/100;
const fee=(qty,px,buy,slice)=>1.18*(20*Math.ceil(qty/slice)+qty*px*.0003563)+qty*px*(buy?.00003:.0015);
function load(dir){
  const w={evidenceObserver:true};
  for(const f of ['insight-levels','insight-flows','insight-research','accounts254','exit253']){
    const folder=f.startsWith('insight-')?control:dir;
    new Function('window',fs.readFileSync(path.join(folder,'apex/static',f+'.js'),'utf8'))(w);
  }
  return w;
}
const pair=[load(control),load(root)];
let steps=0,delayed=0;
function trial(rr,slice,late,duplicate){
  const start=base-2101,qty=975;
  const p={key:['NIFTY','OPT',day,25000,rr].join('|'),strike:25000,rr,expiry:day,id:2,
    t_in:start+1,trigger_t:start+.75,src:'apex_edge',qty,lots:15,entry_bid:100,entry_ask:100.25,
    true_fill:true,fill_entry:100.25,fill_in:'sweep',buy_fee:money(fee(qty,100.25,true,slice))};
  const observers=pair.map(w=>({w,accounts:w.ApexAccounts254.create(settings,{}),lead:w.ApexExit253.create()}));
  const owners=new Map(),proofs=new Map();
  function send(i,price,f,size=4000){
    const {s,packet}=input(i-2101,{rr,price,f,qty:size,extra:{champion:'conductor',slice_limit:slice}});
    const t=s.published_s,d=packet.anchors.context.depth['25000|'+rr];
    if(i>=1&&i<8)s.pos=p;
    if(size>=qty)d.bids=[[price,325],[price-.25,size-325]];
    if(i===8){
      const fees=p.buy_fee+fee(qty,price,false,slice),net=money((price-p.fill_entry)*qty-fees);
      const sale={...p,t_out:t,exit_trigger_t:t-.01,fill_exit:price,fill_out:'sweep',
        net_rs:net,fees_rs:money(fees),capital_after:money(settings.start+net)};
      s.trades=[null,,{...sale,t_in:t-1},sale];
      if(duplicate)s.trades.push({...sale,fees_rs:null});
    }
    const frame={current:{at:t,side:rr,strike:25000,quoteId:2,score:0,
      rows:[{id:'flow',value:-100,quality:0},{id:'flow',value:-100,quality:1}]}};
    const [a,b]=observers.map(({w,accounts,lead})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const heroes=w.ApexFlows.heroRows(s);
      return {result:accounts.step(s,frame,{heroes}),lead:lead.step(s,frame,false,false,heroes),
        carry:lead.checkpoint()};
    });
    assert.deepEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));steps++;
    for(const r of b.result.rows){
      const e=r.evidence;
      for(const q of [r,r.peakMark,e?.mark,e?.peakMark,e?.interval?.fromMark,e?.interval?.toMark]){
        if(!q?.levels)continue;
        for(const obj of [q.levels,...q.levels]){
          assert.ok(!d.bids.includes(obj)&&!d.asks.includes(obj));
          if(owners.has(obj))assert.equal(owners.get(obj),r.book);
          owners.set(obj,r.book);
        }
      }
    }
    return b;
  }
  send(0,100,0);send(1,100,0);
  const buys=send(2,100,0).result.rows;
  assert.equal(buys.length,4);
  for(const r of buys){
    assert.equal(r.qty,qty);assert.equal(r.fee,p.buy_fee);
    assert.equal(r.friction,money(p.buy_fee+fee(qty,100.25,false,slice)+qty*.25));
  }
  send(3,108,20);send(3.25,109,21);send(4,140,40);send(4.25,138,40);
  const triggers=send(4.5,104,1).result.rows;
  assert.deepEqual(triggers.map(r=>r.book),['B','D']);
  for(const {book,evidence:e} of triggers){
    assert.equal(e.pressure,0);assert.equal(e.interval.from,start+3);
    assert.equal(e.interval.to,start+4);assert.equal(e.interval.toMark,e.peakMark);
    assert.notEqual(e.mark,e.peakMark);proofs.set(book,e);
  }
  for(const i of [5,6,7])assert.deepEqual(send(i,106,3,65).result.rows,[]);
  const fills=send(late?7.501:7.5,late?145:105,3).result.rows;
  assert.deepEqual(fills.map(r=>r.book),['B','D']);
  for(const r of fills){
    assert.equal(r.delayed,late);delayed+=Number(r.delayed);
    if(late)assert.equal(r.levels,r.peakMark.levels);
    else assert.equal(r.peakMark,proofs.get(r.book).peakMark);
  }
  const end=send(8,99,0);
  assert.equal(end.result.x.missingSource,1);
  assert.equal(end.lead.rows[0].state,duplicate||late?'unknown':'filled');
  assert.deepEqual(end.result.rows.map(r=>r.kind),Array(2).fill(duplicate?'account_fault':'account_trigger'));
  const sales=send(9,99,0).result.rows;
  assert.equal(sales.length,duplicate?0:2);
  for(const r of sales)assert.equal(r.reason,'Source exit');
}
for(const rr of ['CE','PE'])for(const slice of [325,1755])
  for(const late of [false,true])for(const duplicate of [false,true])trial(rr,slice,late,duplicate);
console.log(JSON.stringify({steps,delayed,reference:!!process.argv[2]}));
