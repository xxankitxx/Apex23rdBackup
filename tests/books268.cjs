'use strict';
// Synthetic publications. Keep the quote implementation identical in both
// arms. Count all price/size pair allocations, including deferred copies.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {settings,input}=require('./premium232.cjs'),{day}=require('./observer187.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir){
  const w={evidenceObserver:true},work={pairs:0,quotes:0,sweeps:0,affordable:0,fees:0};
  for(const file of ['insight-levels','insight-flows','insight-research','accounts254']){
    const base=file==='accounts254'?dir:reference;
    let code=fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8');
    if(file==='accounts254'){
      assert.ok(code.includes('function copyLevel(row){'));
      code=code.replace('function copyLevel(row){','$&work.pairs++;')
        .replace('levels=new Array(values.length/2);','$&work.pairs+=levels.length;');
    }
    new Function('window','work',code)(w,work);
  }
  const api=w.ApexResearch;
  w.ApexResearch={...api};
  for(const [name,metric] of Object.entries({shadowQuote:'quotes',sweep:'sweeps',affordable:'affordable',fees:'fees'}))
    w.ApexResearch[name]=(...args)=>{work[metric]++;return api[name](...args);};
  return {w,work};
}
const arms=[load(reference),load(root)],owners=new Map();
let steps=0,rows=0,buys=0,sales=0,delayed=0,protectedSales=0,retries=0;
function trial(hz,rr,interrupt){
  const count=5;
  for(const arm of arms)arm.suites=Array.from({length:count},()=>arm.w.ApexAccounts254.create(settings,{}));
  let p;
  for(let i=0;i<=19*hz;i++){
    const sec=i/hz,peak=sec>=7&&sec<10,price=peak?110:sec>=10?101:100;
    const {s,packet}=input(sec-2101,{rr,price,f:peak?25:0,extra:{champion:'conductor',slice_limit:325}});
    const t=s.published_s,h=s.heroes[0],d=packet.anchors.context.depth['25000|'+rr];
    h.aqty=h.bqty=h.depth_bqty=325;
    d.asks=Array.from({length:5},(_,j)=>[h.ask+j*.05,390]);
    d.bids=Array.from({length:5},(_,j)=>[h.bid-j*.05,390]);
    if(sec===1)p={key:'NIFTY|OPT|'+day+'|25000|'+rr,rr,expiry:day,strike:h.strike,id:h.id,
      src:'apex_edge',t_in:t,qty:975};
    s.pos=sec<13?p:null;
    s.trades=sec>=13?[{...p,exit_trigger_t:p.t_in+11.9,t_out:p.t_in+12}]:[];
    if(interrupt&&sec>13&&sec<=16)d.bids.length=1;
    if(sec===5)d.stamp=t-6;
    const current={at:t,strike:h.strike,side:rr,quoteId:h.id,score:-75,
      rows:['flow','anchor','structure','stocks'].map(id=>({id,value:-75,quality:1}))};
    const retry=interrupt&&i===hz+1;
    const [a,b]=arms.map(({w,suites})=>{
      w.niftyBreadth=[packet];w.observerInputs={state:s};
      const heroes=w.ApexFlows.heroRows(s);
      return suites.map((suite,index)=>{
        // Same frame, changed last level. A later suite must revalidate
        // even a level outside the quantity consumed by the original fill.
        d.asks[4][1]=index>=2?455:390;
        // Changing a consumed level invalidates that quote until the
        // next publication. Also inject a hole after the consumed bids.
        d.asks[1][1]=retry&&index===1?195:390;
        if(d.bids.length===5){
          d.bids[4]=[h.bid-.2,index>=3?520:390];
          if(sec===4&&index===1)delete d.bids[4];
        }
        return suite.step(s,{current},{heroes,terminal:sec===19,sequenceBreak:interrupt&&sec===6});
      });
    });
    assert.deepStrictEqual(b,a);assert.equal(JSON.stringify(b),JSON.stringify(a));steps++;
    if(retry){
      assert.equal(b[1].rows.length,0);assert.ok(b[1].x.books.A0.pending);retries++;
    }
    for(const [index,result] of b.entries())for(const row of result.rows){
      rows++;
      const e=row.evidence;
      for(const mark of [row,row.peakMark,e?.mark,e?.peakMark,e?.interval?.fromMark,e?.interval?.toMark]){
        if(!mark?.levels)continue;
        assert.ok(!('inputs' in mark));
        assert.equal(mark.levels[0][1],325);
        for(const obj of [mark.levels,...mark.levels]){
          assert.ok(!d.asks.includes(obj)&&!d.bids.includes(obj));
          const owner=index+'/'+row.book;
          if(owners.has(obj))assert.equal(owners.get(obj),owner);
          owners.set(obj,owner);
        }
      }
      if(row.kind==='account_buy'){
        assert.equal(row.qty,975);assert.equal(row.levels[4][1],index>=2?455:390);buys++;
      }else if(row.kind==='account_sell'){
        assert.equal(row.qty,975);assert.equal(row.levels[4][1],index>=3?520:390);
        assert.ok(row.depthAt>row.trigger&&row.quoteAt>row.trigger);
        delayed+=Number(row.delayed);protectedSales+=Number(row.reason==='Protect profit');sales++;
      }
    }
  }
}
for(const hz of [2,4,5])for(const rr of ['CE','PE'])for(const interrupt of [false,true])trial(hz,rr,interrupt);
assert.equal(buys,240);assert.equal(sales,buys);assert.ok(delayed&&protectedSales);assert.equal(retries,6);
const [before,after]=arms.map(r=>r.work);
for(const key of ['quotes','sweeps','affordable','fees'])assert.equal(after[key],before[key]);
assert.ok(after.pairs>=5*(buys+sales));
if(process.argv[2])assert.ok(after.pairs<before.pairs);
console.log(JSON.stringify({steps,rows,buys,sales,delayed,protectedSales,retries,before,after}));
