'use strict';
// Generated worker envelopes only. No application, feed, clock or files.
const assert = require('node:assert/strict');
const {encoder, boundedSnapshot} = require('../apex/session_evidence.cjs');
const limit = 1500000;
const books = [
  {field:'srPaper'}, {field:'srPaperWeighted'},
  {field:'srLevel',level:true}, {field:'srAgree',level:true}, {field:'srTrap',level:true},
  {field:'labExpansion',lab:true}, {field:'labContinuation',lab:true}, {field:'labProtection',lab:true}
];
const plain = pack => Buffer.from(JSON.stringify(pack));

// Independent oracle copied from the Doc 257 worker's repeated-encoding policy.
// Keep its exact truthiness checks, grouping and omission order.
function reference(pack, roster, lab, max, lengths) {
  const measure = () => {
    const bytes = plain(pack);
    lengths?.add(bytes.length);
    return bytes;
  };
  let bytes = measure();
  if(pack.studies && bytes.length>max){delete pack.studies;bytes=measure();}
  if(pack.opportunity && bytes.length>max){delete pack.opportunity;bytes=measure();}
  if(lab && bytes.length>max){
    for(const b of roster)if(b.lab)delete pack[b.field];
    delete pack.premium;bytes=measure();
  }
  for(const b of roster)if(b.level && bytes.length>max && pack[b.field]){
    delete pack[b.field];bytes=measure();
  }
  if(bytes.length>max && pack.srPaperWeighted){
    delete pack.srPaperWeighted;delete pack.srObserver;bytes=measure();
  }
  if(pack.chartInput && bytes.length>max){delete pack.chartInput;bytes=measure();}
  if(bytes.length>max && pack.srPaper){delete pack.srPaper;bytes=measure();}
  if(bytes.length>max && pack.srHistory){delete pack.srHistory;bytes=measure();}
  return bytes.length>max ? null : bytes;
}

function generated() {
  const text='₹ 🚀 \\u007d "\\",},[,{ \"studies\":{},\"worker\":0} \ud800\n\t';
  const facts=Object.freeze({text,rate:-0,qty:975,nested:[null,undefined,NaN,'},],[,\\']});
  const row=Object.freeze({id:'structure',facts,levels:facts});
  const reading={rows:[row,{id:'flow',text}],estimate:0.00000013};
  const account=Object.freeze({day:'2027-01-04',warning:text,trades:[{key:'K',fees:3.21}]});
  const pack={version:1,build:'171.1',day:'2027-01-04',at:1800000000,tx:'t',
    journal:{entries:[],stages:[]},analysis:{oiFacts:facts,sellerFacts:facts,series:[]},
    extremes:null,srHistory:{support:[{level:3.21,text}],resistance:[]},held:reading,
    candidates:[['x',reading],['y',reading]],health:{seq:2,studies:{text}},optional:undefined,
    chartInput:{text,inner:{studies:account,srPaper:account,opportunity:account}}};
  for(const b of books)pack[b.field]=account;
  return Object.assign(pack,{premium:account,srObserver:{ok:true},opportunity:account,
    studies:account,worker:'258'});
}

const quick=encoder();
let checks=0, fast=0, omitted=0, rejected=0;
function check(source, max, roster=books, lab=true) {
  const expectedPack={...source}, expected=reference(expectedPack,roster,lab,max??limit);
  for(const encode of [plain,quick]){
    const pack={...source};
    let calls=0;
    const counted=(input,sec)=>{
      calls++;
      assert.equal(input,pack);
      assert.equal(sec,1800000000,'keep the reference-encoder validation clock');
      return encode(input);
    };
    const run=()=>boundedSnapshot(pack,counted,roster,lab,max,1800000000);
    if(expected){
      const bytes=run();
      assert.ok(Buffer.isBuffer(bytes));
      assert.ok(expected.equals(bytes),'wire bytes changed at cap '+(max??limit));
      assert.ok(bytes.length<=(max??limit));
      assert.ok(bytes.subarray(-15).toString().endsWith('"worker":"258"}'));
      if(Object.keys(expectedPack).length===Object.keys(source).length)fast++;
      else omitted++;
    }else{
      assert.throws(run,/snapshot limit/);
      rejected++;
    }
    assert.equal(calls,1,'expected exactly one full encoding per snapshot');
    assert.deepEqual(Object.keys(pack),Object.keys(expectedPack),'unexpected deletion or key reordering');
    for(const [k,v] of Object.entries(expectedPack))assert.strictEqual(pack[k],v,'changed '+k);
    checks++;
  }
}

// Exact byte limit and one byte on either side of every deletion,
// including transitions that remove several fields at once.
function boundaries(source, roster=books, lab=true) {
  const lengths=new Set();
  reference({...source},roster,lab,0,lengths);
  for(const n of lengths)for(const diff of [-1,0,1])check(source,n+diff,roster,lab);
}
const full=generated();
boundaries(full);
const sparse=generated();
for(const k of ['studies','opportunity','srPaperWeighted','labProtection','srLevel','chartInput'])delete sparse[k];
boundaries(sparse);
boundaries({...full,studies:null,opportunity:false,srHistory:null,srAgree:undefined},books,false);
boundaries(full,[...books].reverse());
const weirdKey='a:b\\":,{}[]₹\udcff';
const escaped={version:1,studies:{opportunity:[{k:'},'}]},[weirdKey]:{text:'},]'},
  ['__proto__']:{x:'value'},chartInput:full.chartInput,health:full.health,worker:'258'};
boundaries(escaped,[],false);
boundaries(escaped,[{field:weirdKey,level:true}],false);
const empty=generated();
for(const k of [...books.map(b=>b.field),'premium','srObserver','studies','opportunity'])delete empty[k];
boundaries(empty,[],false);
// Character counts are not byte lengths. Fill to the real gateway limit,
// relying on default parameters and retaining Unicode in the rest of the envelope.
for(const diff of [-1,0,1]){
  const pack=generated();
  pack.chartInput={padding:''};
  pack.chartInput.padding='x'.repeat(limit+diff-plain(pack).length);
  assert.equal(plain(pack).length,limit+diff);
  check(pack);
}
const huge=generated();
huge.chartInput={data:'₹{},'.repeat(275000)};
check(huge);
const impossible=generated();
impossible.health.diagnostic='x'.repeat(limit);
check(impossible);
// The previous oversize frame must leave no stale slices in this normal frame.
check(full);
const original=plain(full);
assert.equal(boundedSnapshot(full,()=>original,books,true),original,'fast path copied the buffer');
assert.throws(()=>boundedSnapshot(full,()=>{throw Error('encoder fault');},books,true),/encoder fault/);
assert.ok(fast && omitted && rejected);
console.log('PASS · generated snapshot limits',JSON.stringify({checks,fast,omitted,rejected}));
