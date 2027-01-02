'use strict';
// docs/194 item 3.1: depth not read is never called short, and one sale line for the held trade.   node tests/sale_line_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,__dirname);
}
const {model}=helpers('dashboard_169',"test('AVWAP timing",'model');
const Q=helpers('ideas182_queue','// ---- Full-quantity exit','flow,make,hold,warm,carry,hero,read,ladder,deep,badge,T,day');
const E=model().ApexEvidence;let bad=0,n=0;
function test(name,fn){n++;try{fn();console.log('ok   '+name);}catch(e){bad++;console.log('FAIL '+name+' · '+e.message.split('\n')[0]);}}
const plain=x=>JSON.parse(JSON.stringify(x));
function sweepDay(fn){const was=Q.flow.SWEEP_FROM;Q.flow.SWEEP_FROM=Q.day;try{fn();}finally{Q.flow.SWEEP_FROM=was;}}
test('lower bids not read: unknown, not short',()=>sweepDay(()=>{
  Q.warm(10);const s=Q.hold(Q.make(10));Q.hero(s).bqty=Q.hero(s).depth_bqty=260;   // no ladder carried
  const f=Q.read(s);
  assert.equal(f.exitVerdict,'unknown');assert.equal(f.essential,true);
  assert.equal(f.depthShort,false);assert.equal(f.depthUnknown,true);
  assert.equal(f.facts.record.depth_short,false);assert.equal(f.facts.record.depth_unknown,true);
}));
const pos={key:'K',t_in:100,qty:845,strike:25400,rr:'PE',fill_entry:154.0615,buy_fee:67.59,fill_in:'sweep'};
const debit=154.0615*845+67.59;
const pack=(at,verdict,o={})=>({analysis:{queue:{k:'25400|PE',held:true,qty:845,
  exit:{verdict,quoteAt:at,depthAt:at-.3,top:{units:260},sweep:verdict==='unknown'?null:{units:845}},
  result:{netRs:verdict==='unknown'||verdict==='short'?null:-859.4,debit,basisKind:'account',unpriced:false},...o}}});
const S=p=>({pos:p}),words=t=>t.split(/\s+/).filter(w=>w!=='·').length;
test('the whole position: money after charges, units, age, eight words at most',()=>{
  const v=E.saleLine(null,S(pos),pack(110,'sweep'),111);
  assert.equal(v.text,'Net if sold −₹859 · 845/845 units · 1s ago');assert.equal(v.tone,'minus');assert.ok(words(v.text)<=8);
});
test('an explicit unknown dates the last full sale immediately, even when only 2s old',()=>{
  let v=E.saleLine(null,S(pos),pack(110,'sweep'),111);
  v=E.saleLine(v.keep,S(pos),pack(112,'unknown'),112);assert.equal(v.state,'old');assert.match(v.text,/Last full bid −₹859 · 2s ago/);assert.equal(v.view.net,null);
  v=E.saleLine(v.keep,S(pos),null,116);assert.equal(v.tone,'need');assert.match(v.text,/6s ago/);
  v=E.saleLine(v.keep,S(pos),null,121);assert.match(v.text,/Last full bid −₹859 · 11s ago/);assert.equal(v.view.net,null);
});
test('truly short: units covered, no money invented',()=>{
  const p=pack(110,'short');p.analysis.queue.exit.sweep.units=715;
  const v=E.saleLine(null,S(pos),p,111);assert.equal(v.text,'Net if sold unknown · 715 of 845 visible');assert.equal(v.tone,'need');assert.ok(words(v.text)<=8);
});
test('another fill, contract, quantity or a sale never inherits the money',()=>{
  const k=E.saleLine(null,S(pos),pack(110,'sweep'),111).keep;
  for(const o of [{t_in:120},{key:'L',strike:25450},{qty:780}])
    assert.equal(E.saleLine(k,S({...pos,...o}),pack(110,'sweep'),121).view.full,null);
  assert.equal(E.saleLine(k,S(null),null,112).keep,null);
  assert.equal(E.saleLine(null,S({...pos,fill_entry:150}),pack(110,'sweep'),111).keep.net,null);   // debit is not this fill's
});
test('a purchase priced at the top quote is marked approximate',()=>
  assert.match(E.saleLine(null,S({...pos,fill_in:'touch'}),pack(110,'sweep'),111).text,/^Net if sold ~−₹859/));
test('end to end: the observer\'s own published sale of the worked example feeds the line',()=>{
  const H=helpers('ideas184_research',"test('the charges in the worked example",'heldCase,view,T');
  for(const rr of ['CE','PE']){
    const s=H.heldCase(rr),d=plain(H.view(s)),v=E.saleLine(null,s,{analysis:d},s.published_s+1);
    assert.match(v.text,/^Net if sold −₹1,576 · 975\/975 units · 1s ago$/);
  }
});
test('fresh state cannot revive a sweep invalidated by a more recent size loss',()=>{
  const full=pack(110,'sweep').analysis.queue;
  const short=pack(111,'unknown');short.at=111;short.analysis.queue.exit.top.units=65;
  const first=E.saleLine(null,{...S(pos),published_s:110},null,110.1,full);
  const loss=E.saleLine(first.keep,{...S(pos),published_s:111.2},short,111.3,full);
  assert.equal(loss.view.net,null);assert.equal(loss.view.full.net,-859.4);assert.equal(loss.state,'old');
  const b=E.saleLine(loss.keep,{...S(pos),published_s:111.4},null,111.5,full);
  assert.equal(b.view.net,null);
  const recovered=E.saleLine(b.keep,{...S(pos),published_s:112},null,112.1,pack(112,'sweep').analysis.queue);
  assert.equal(recovered.view.net,-859.4);
});
test('a changed top, stale mark or silence marks the last result historical until new depth',()=>{
  const q=pack(110,'sweep');q.analysis.queue.exit.top.price=155;
  const k=E.saleLine(null,S(pos),q,110.1).keep;
  for(const [state,tick] of [[S(pos),{time:110.2,bid:154,ask:155,bq:300}],
    [S(pos),{time:110.2,bid:155,ask:154,bq:300}],[S(pos),{time:110.2,bid:155,ask:156,bq:5}],
    [S({...pos,stale:true}),null],[S({...pos,mark_stale:true}),null],
    [{...S(pos),health:{lag_s:6}},null],[{...S(pos),blackout:{on:true}},null]]){
    const v=E.saleLine(k,state,q,110.2,null,tick);
    assert.equal(v.view.net,null);assert.equal(v.state,'old');assert.equal(v.view.full.net,-859.4);
  }
  assert.equal(E.saleLine(k,S(pos),null,115.7).view.net,-859.4);
  assert.equal(E.saleLine(k,S(pos),null,115.71).view.net,null);
  assert.equal(E.saleLine(k,S({...pos,buy_fee:68}),null,111).view.full,null);
  assert.equal(E.saleLine(k,{...S(pos),phase:'CLOSED'},null,111).view,null);
});
test('the browser-only estimator agrees with the five-level observer independently of score delivery',()=>{
  const H=helpers('ideas184_research',"test('the charges in the worked example",'window,heldCase,view,T');
  const browser={ApexLevels:H.window.ApexLevels,ApexFlows:H.window.ApexFlows};
  require('node:vm').runInNewContext(fs.readFileSync(path.resolve(__dirname,'../apex/static/insight-research.js'),'utf8'),
    {window:browser,document:{currentScript:{hasAttribute:k=>k==='data-sale-only'}}});
  assert.equal(browser.ApexResearch,undefined);
  for(const side of ['CE','PE']){
    const s=H.heldCase(side);s.pos.expiry=s.w0;s.lot_size=65;s.phase='CTS';s.feed='LIVE';s.mode='live';
    const l=browser.ApexHeldSale(s),now=s.published_s+.5;
    assert.equal(l.exit.verdict,'sweep');
    const v=E.saleLine(null,s,null,now,l);assert.equal(v.state,'live');
    assert.equal(v.view.net,H.view(s).queue.result.netRs);
    assert.ok(Math.abs(v.view.net+1576.25)<.01);
    for(const o of [{netRs:999999},{sellFees:-1},{debit:0},{proceeds:123}]){
      const fake={...l,result:{...l.result,...o}};
      assert.equal(E.saleLine(null,s,null,now,fake).view.net,null);
    }
    assert.equal(E.saleLine(null,s,null,now+6,l).view.net,null);
    assert.equal(browser.ApexHeldSale({...s,pos:{...s.pos,id:-1}})?.result,undefined);
    assert.equal(browser.ApexHeldSale({...s,pos:{...s.pos,expiry:'2026-12-22'}})?.result,undefined);
  }
});
test('273 · stale tick cannot create or renew a sale but a repeat does not cancel an unchanged full estimate',()=>{
  const H=helpers('ideas184_research',"test('the charges in the worked example",'window,heldCase');
  const browser={ApexEvidence:E};
  require('node:vm').runInNewContext(fs.readFileSync(path.resolve(__dirname,'../apex/static/insight-research.js'),'utf8'),
    {window:browser,document:{currentScript:{hasAttribute:k=>k==='data-sale-only'}}});
  for(const side of ['CE','PE']){
    const s=H.heldCase(side);s.phase='CTS';s.pos.expiry=s.w0;
    const at=s.published_s;
    const price=(age,prev=null,{bid=99,top=650,t=at,depth=at,low=98.5,revised=at,bids}={})=>{
      const tick={bid,ask:99.5,bq:top,time:t,revised,sample:at+age};
      const book={id:s.pos.id,quote_s:t,depth_s:depth,bids:bids??[[bid,top],[low,325]],asks:[[99.5,500]]};
      tick.preview=browser.ApexHeldSale(s,tick,book,tick.sample,tick.sample);
      if(age>3)assert.equal(tick.preview?.result,undefined);
      return E.saleLine(prev,s,null,tick.sample,null,tick);
    };
    const valid=price(3);
    assert.equal(valid.state,'live');
    assert.equal(price(3.01).view.full,null);
    for(const age of [3.01,4,6]){
      const retained=price(age,valid.keep);
      assert.equal(retained.state,'live');
      assert.equal(retained.view.at,at);
      assert.equal(retained.view.net,valid.view.net);
      assert.equal(retained.view.ageMs,Math.ceil((at+age-at)*1000));
    }
    assert.equal(price(4,valid.keep,{t:at+4}).view.at,at);
    assert.equal(price(6.01,valid.keep).state,'old');
    for(const edit of [{top:600},{bid:98.9},{low:98.4},{bids:[[99,650]]},{depth:at-.1},{revised:at+.1}]){
      const missing=price(4,valid.keep,edit);
      assert.equal(missing.state,'old');
      assert.equal(missing.view.net,null);
      assert.equal(price(4.1,missing.keep).state,'old');
    }
  }
});
console.log(n-bad+' of '+n);process.exitCode=bad?1:0;
