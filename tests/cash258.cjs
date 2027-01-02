'use strict';
// Generated publications only. Independent account state, identical ladders.
const assert=require('node:assert/strict'),fs=require('node:fs');
const {settings,position}=require('./accounts254.cjs');
const {input}=require('./premium232.cjs');
const next=window.ApexAccounts254,real=window.ApexResearch;
const controlAt=process.argv.indexOf('--control');
let previous=next;
if(controlAt!==-1){
  new Function('window',fs.readFileSync(process.argv[controlAt+1],'utf8'))(window);
  previous=window.ApexAccounts254;
  window.ApexAccounts254=next;
}
function run(module,n,framed,mode){
  let calls=0;
  const hist=[],serial=[],events=[];
  window.ApexResearch={...real,shadowQuote(...args){calls++;return real.shadowQuote(...args);}};
  try{
    const p=position(1);
    const all=[module.create(settings,{}),...Array.from({length:10},(_,i)=>
      module.create(mode==='split'&&i>=5?{...settings,start:75000}:settings,{},
        {variants:{[i+'_base']:{includePair:false,entries:true},
          [i+'_test']:{includePair:false,entries:true,adaptive:true}}}))];
    for(let i=0;i<=17;i++){
      const price=i>=14?125:i<3?100:101+i/10;
      const {s,packet}=input(i-2101,{price,f:i/5,extra:{champion:'conductor',
        pos:i===0?null:i<14?p:{...p,pending:{since:p.t_in+13}}}});
      if(mode==='interrupt'){
        if(i===2)packet.anchors.context.depth['25000|CE'].asks=[[price+.25,65]];
        if(i===5)packet.anchors.context.depth['25000|CE'].bids=[[price,65]];
        if(i===7)s.heroes[0].id=77;
      }
      for(let j=1;j<n;j++)s.heroes.push({...s.heroes[0],id:100+j,strike:26000+j*50});
      window.niftyBreadth=[packet];
      window.observerInputs=framed?{state:s}:null;
      const frame={current:{at:s.published_s,side:'CE',strike:25000,quoteId:2,score:17,
        rows:['flow','stocks','anchor','structure'].map(id=>({id,value:17,quality:1}))}};
      const args={heroes:window.ApexFlows.heroRows(s),signals:i===1?[{kind:'idea',family:'expansion',
        key:p.key,strike:p.strike,rr:p.rr,expiry:p.expiry,signal:s.published_s,id:'i1',
        instrument:p.id,eligible:true,book:'idle',regime:'trend'}]:[]};
      const before=calls;
      for(const lab of all){
        const result=lab.step(s,frame,args);
        serial.push(JSON.stringify(result));
        events.push(...result.rows);
      }
      hist.push(calls-before);
    }
    const buys=events.filter(e=>e.kind==='account_buy'),sales=events.filter(e=>e.kind==='account_sell');
    assert.equal(buys.length,24);
    assert.equal(buys[0].qty,975);
    if(mode==='split')assert.equal(buys.at(-1).qty,715);
    if(mode==='interrupt'){
      assert.equal(events.filter(e=>e.kind==='account_fault').length,24);
      assert.equal(hist[2],11);
    }else assert.equal(sales.length,24);
    if(module===next&&framed){
      for(const records of [buys,sales]){
        assert.equal(new Set(records.map(e=>e.levels)).size,records.length);
        assert.equal(new Set(records.map(e=>e.levels[0])).size,records.length);
      }
      assert.equal(hist[mode==='interrupt'?3:2],mode==='split'?2:1);
    }
    return {serial,calls,hist};
  }finally{window.observerInputs=null;window.ApexResearch=real;}
}
for(const width of [8,150])for(const mode of ['same','split','interrupt']){
  const ref=run(previous,width,previous!==next,mode),opt=run(next,width,true,mode);
  assert.deepEqual(opt.serial,ref.serial);
  assert.deepEqual(run(next,width,false,mode).serial,ref.serial);
  assert.ok(opt.calls<ref.calls);
  console.log(JSON.stringify({width,mode,suiteSteps:opt.serial.length,control:previous!==next,
    venueRequests:[ref.calls,opt.calls]}));
}
