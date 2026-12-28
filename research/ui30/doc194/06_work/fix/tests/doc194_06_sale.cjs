'use strict';
// docs/194 item 3.1: depth not read is never called short, and one sale line for the held trade.   node tests/doc194_06_sale.cjs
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
test('the held row\'s own five bids settle it (engine publication)',()=>sweepDay(()=>{
  Q.warm(10);const s=Q.hold(Q.make(10)),h=Q.hero(s);h.bqty=h.depth_bqty=260;
  h.bids=[[h.bid,260],[h.bid-.5,400],[h.bid-1,900]];
  const f=Q.read(s);assert.equal(f.exitVerdict,'sweep');assert.equal(f.depthUnknown,false);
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
test('an unread second keeps the last full sale with its age; amber after 3 s; withheld after 10 s',()=>{
  let v=E.saleLine(null,S(pos),pack(110,'sweep'),111);
  v=E.saleLine(v.keep,S(pos),pack(112,'unknown'),112);assert.equal(v.state,'live');assert.match(v.text,/−₹859 · 845\/845 units · 2s ago/);
  v=E.saleLine(v.keep,S(pos),null,116);assert.equal(v.tone,'need');assert.match(v.text,/6s ago/);
  v=E.saleLine(v.keep,S(pos),null,121);assert.equal(v.text,'Net if sold unknown');
});
test('truly short: units covered, no money invented',()=>{
  const p=pack(110,'short');p.analysis.queue.exit.sweep.units=715;
  const v=E.saleLine(null,S(pos),p,111);assert.equal(v.text,'Net if sold unknown · 715/845 units · 1s ago');assert.equal(v.tone,'need');assert.ok(words(v.text)<=8);
});
test('another fill, contract, quantity or a sale never inherits the money',()=>{
  const k=E.saleLine(null,S(pos),pack(110,'sweep'),111).keep;
  for(const o of [{t_in:120},{key:'L',strike:25450},{qty:780}])
    assert.equal(E.saleLine(k,S({...pos,...o}),pack(110,'sweep'),121).text,'Net if sold unknown');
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
console.log(n-bad+' of '+n);process.exitCode=bad?1:0;
