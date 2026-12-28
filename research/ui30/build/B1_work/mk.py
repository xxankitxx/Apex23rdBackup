D='research/ui30/doc194/'
def go(dst,src,ps):
    t=open(D+src,encoding='utf8',newline='').read().replace('\r\n','\n')
    for a,b in ps:
        assert a in t,(dst,a[:90]); t=t.replace(a,b)
    open('tests/'+dst,'w',encoding='utf8',newline='').write(t)
SW="""// A copy of a page file with some of the switches at the top of insight-model.js turned.
const turn=(src,to)=>{for(const [k,v] of Object.entries(to)){const n=src.replace(new RegExp('^(    '+k+': )(true|false)','m'),'$1'+v);assert.ok(n!==src||src.includes('    '+k+': '+v),k);src=n;}return src;};
"""
go('exact_contract_25dec.cjs','03_work/doc194_exact_contract.cjs',[
 ("// Copy to tests/ as doc194_exact_contract.cjs. Usage: node tests/doc194_exact_contract.cjs [root]","// Usage: node tests/exact_contract_25dec.cjs [root]"),
 ("NOT ENOUGH READINGS","TOO FEW ANSWERS")])
t=open('tests/exact_contract_25dec.cjs',encoding='utf8').read()
i=t.index("test('the pair label names"); j=t.index("console.log((n-bad)",i)
open('tests/exact_contract_25dec.cjs','w',encoding='utf8',newline='').write(t[:i]+t[j:])      # app.js: B3's own test
go('call_ages_25dec.cjs','04_work/doc194_ages.cjs',[
 ("node tests/doc194_ages.cjs   (APEX_JS=<static folder> to test another copy)","node tests/call_ages_25dec.cjs   (APEX_JS=<static folder> to test another copy)"),
 ("const assert=require('node:assert/strict'),path=require('node:path');","const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');"),
 ("const m=window.ApexEvidence,",SW+"const model=to=>{const w={evidenceObserver:true};new Function('window',turn(fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'),to))(w);return w.ApexEvidence;};\nconst m=model({SOLD_BOOKS_COUNT:true}),only=model({SOLD_BOOKS_COUNT:false}),"),
 ("const x=(id,s,a,d)=>m.callTotal(s,a,d)","const x=(id,s,a,d,e=m)=>e.callTotal(s,a,d)"),
 ("test('books: a book that has sold is not a vote',()=>{","test('books, SOLD_BOOKS_COUNT false: a book that has sold is not a vote; true: it counts as before',()=>{"),
 ("  assert.equal(x('books',S(held),A,{agree:g}),0);\n  assert.equal(x('books',S(held),A,{agree:{agree:[book('b',false)],disagree:[]}}),null);","  assert.equal(x('books',S(held),A,{agree:g},only),0);assert.equal(x('books',S(held),A,{agree:g}),.5);\n  const sold={agree:{agree:[book('b',false)],disagree:[]}};\n  assert.equal(x('books',S(held),A,sold,only),null);assert.equal(x('books',S(held),A,sold),1);"),
 ("test('books: never swaps","test('books, SOLD_BOOKS_COUNT false: never swaps"),
 ("  assert.equal(x('books',S(held),a,{}),null);","  assert.equal(x('books',S(held),a,{},only),null);assert.equal(x('books',S(held),a,{}),-1);"),
])
go('avwap_lights_25dec.cjs','07_work/avwap_lights194.cjs',[(" Copy to tests/.","")])
go('stocks_queue_25dec.cjs','08_work/ideas194_stocks_queue.cjs',[
 ("STATIC=dir node ideas194_stocks_queue.cjs","STATIC=dir node tests/stocks_queue_25dec.cjs"),
 ("function flow(change,side='PE'){w.ApexFlows.reset();","function flow(change,side='PE',rule=true){w.ApexSwitches={CANCELLED_QUEUE_RULE:rule};w.ApexFlows.reset();"),
 ("test('a third of the bids vanish","test('CANCELLED_QUEUE_RULE false: the same vanishing queue counts as before and is not called cancelled',()=>{\n  const f=flow({...vanish,ttq:100065},'PE',false);assert.notEqual(f.facts.record.own_class,'withdrawal');assert.ok(f.facts.record.own_response<0);assert.notEqual(f.face,'Orders cancelled, not traded');});\ntest('a third of the bids vanish")])
go('levels_oi_25dec.cjs','09_work/doc194_09.cjs',[
 ("Copy to tests/ (SRC = another static folder).","node tests/levels_oi_25dec.cjs   (SRC = another static folder)"),
 ("const load=(...names)=>{const w={niftyBreadth:[]};","const load=(...names)=>{const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true,REPEATED_OI_POLL_REPAIR:true}};"),
 ("const L=load('insight-levels.js').ApexLevels;","const lw=load('insight-levels.js'),L=lw.ApexLevels;"),
 ("const F=load('insight-flows.js').ApexFlows;","""check('S/R · LEVEL_HISTORY_REPAIR false: an ordinary late print erases the level, as before',()=>{
  lw.ApexSwitches={LEVEL_HISTORY_REPAIR:false};
  try{L.reset();PATH.forEach((p,i)=>fut(T+i,p));fut(T+8,25020);assert.equal(fut(T+9,25020,T+7).reactions.FUT.support,null);}
  finally{lw.ApexSwitches={LEVEL_HISTORY_REPAIR:true};}
});
const fw=load('insight-flows.js'),F=fw.ApexFlows;"""),
 ("// idea 6 · the words","""check('OI · REPEATED_OI_POLL_REPAIR false: counted as before, but the row states the true age, never "fresh"',()=>{
  fw.ApexSwitches={REPEATED_OI_POLL_REPAIR:false};
  try{
    F.reset();poll(0);poll(1,[500,900]);for(let n=2;n<6;n++)poll(n,[500,900]);
    const r=poll(6,[500,900]);assert.ok(r.quality>0);assert.equal(r.value,0);
    assert.ok(r.facts.badges.some(b=>/^Broker repeated the same figures · they are \\d+ (s|min) old$/.test(b.text)),JSON.stringify(r.facts.badges));assert.match(r.face,/^Same figures for \\d+ min$/);
    assert.ok(r.facts.oi.sameS>=500&&r.facts.oi.ageS>=500);assert.doesNotMatch(JSON.stringify([r.face,r.facts.badges,r.facts.oi]),/fresh/i);
  }finally{fw.ApexSwitches={REPEATED_OI_POLL_REPAIR:true};}
});

// idea 6 · the words"""),
])
go('sale_line_25dec.cjs','06_work/fix/tests/doc194_06_sale.cjs',[("node tests/doc194_06_sale.cjs","node tests/sale_line_25dec.cjs")])
t=open('tests/sale_line_25dec.cjs',encoding='utf8').read()
i=t.index("test('the held row\\'s own five bids"); j=t.index("const pos={key",i)
open('tests/sale_line_25dec.cjs','w',encoding='utf8',newline='').write(t[:i]+t[j:])          # engine bids not built
go('thin_call_25dec.cjs','10_work/doc194_thin_call.cjs',[("node tests/doc194_thin_call.cjs","node tests/thin_call_25dec.cjs")])
t=open('tests/thin_call_25dec.cjs',encoding='utf8').read()
i=t.index("test('the first screen shows"); j=t.index("process.exitCode",i)
open('tests/thin_call_25dec.cjs','w',encoding='utf8',newline='').write(t[:i]+t[j:])          # the live card draws view().thin
