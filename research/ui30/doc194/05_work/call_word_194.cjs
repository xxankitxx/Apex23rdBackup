'use strict';
// Document 194, sections 3.2 and 3 (items 4 and 5): the word of the call is steady while the number stays the present
// one, a kept call shows its age and no newer price, a total under a line never prints as the line, and the call's
// record keeps late and missing calls apart and shows money. Constructed input only.   node tests/call_word_194.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: badge";
assert.ok(js.indexOf(stop)>0);
const quiet=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldState,closedRow,heldOf}=new Function('require','__dirname',
  js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldState,closedRow,heldOf}')(require,__dirname);
console.log=quiet;
const plain=x=>JSON.parse(JSON.stringify(x));
let failed=0,passed=0;
function test(name,fn){try{fn();passed++;}catch(e){failed++;console.error('FAIL',name,'·',String(e.message).split('\n')[0]);}}
const call=(total,holding=true,n=5)=>({total,n,of:9,holding,rows:[],...E.callState(total,n,holding)});
// a page whose total is whatever the test says
function shown(list,flat=false){
  const {w,get}=page(memory(),false);let total=0;
  w.ApexEvidence.callTotal=()=>total==null?call(null,!flat,0):call(total,!flat);
  return list.map(([t,x])=>{
    total=x;const s=flat?data(t):heldOf(t);
    if(flat)s.heroes=s.heroes.map(h=>({...h,bid:98.5,ask:100,age_s:.4}));
    w.ApexInsights.update(s);
    const h=get('posCall').innerHTML;
    return {word:/ins-call-badge [a-z]+">([^<]*)</.exec(h)?.[1],num:/<b class="[^"]*">([^<]*)</.exec(h)?.[1],h};
  });
}
test('the word: a wobble around +20 changes only the number',()=>{
  const r=shown([[102,24],[103,18],[104,21],[105,17],[106,22]]);
  assert.deepEqual(r.map(x=>x.num),['+24','+18','+21','+17','+22']);
  assert.deepEqual(r.map(x=>x.word),Array(5).fill('HOLD'));
  assert.match(r[1].h,/at the \+20 line/);assert.doesNotMatch(r[2].h,/line/);
});
test('the word: 5 points past the line changes it at once, 10 s past the line changes it anyway',()=>{
  assert.deepEqual(shown([[102,24],[103,15]]).map(x=>x.word),['HOLD','HOLD · WEAK']);
  const r=shown([[102,24],...Array.from({length:11},(_,i)=>[103+i,18])]).map(x=>x.word);
  assert.deepEqual(r,[...Array(11).fill('HOLD'),'HOLD · WEAK']);              // 103 … 112 waits, 113 is 10 s
  assert.deepEqual(shown([[102,24],[103,-22]]).map(x=>x.word),['HOLD','STAY AWAY · exit rules decide']);
});
test('the word: never carried over a new trade, a silence or an older clock; the number and rows pass untouched',()=>{
  const S=E.steadyWord,k={key:'a',at:100,bucket:'take',since:null},c=call(18);
  assert.equal(S(k,'a',101,c).call.bucket,'take');assert.equal(S(k,'a',101,c).call.total,18);assert.equal(S(k,'a',101,c).call.crossing,20);
  assert.equal(S(k,'b',101,c).call.bucket,'cheaper');assert.equal(S(k,'a',106,c).call.bucket,'cheaper');assert.equal(S(k,'a',99,c).call.bucket,'cheaper');
  assert.equal(S(null,'a',101,c).call,c);
});
test('a total that has not reached the line does not print as the line',()=>{
  const r=shown([[102,19.6],[103,20],[104,-19.6]]);
  assert.deepEqual(r.map(x=>x.num),['+19.6','+20','−19.6']);
  assert.equal(shown([[102,19.98]])[0].num,'+19.9');assert.equal(shown([[102,19.4]])[0].num,'+19');
});
test('a kept call shows its age from the first second and carries no newer bid',()=>{
  const r=shown([[101,5],[102.2,null]],true);
  assert.match(r[0].word,/^TAKE CHEAPER · near ₹98\.50/);
  assert.match(r[1].h,/1s ago/);assert.equal(r[1].word,'TAKE CHEAPER');
});
const mk=(i,stages,money=5)=>({held:false,trade:{key:'K'+i,t_in:i,pnl_rs:money},stages});
const mark=(b='take')=>({v:E.CALL.version,b,total:30,n:5,of:9});
test('the record: a first call seen late is not the call at the purchase; a missing one is listed',()=>{
  const r=E.callRecord([mk(1,{fill:{call:mark()}},100),mk(2,{first:{lag:340,call:mark('away')}},-50),mk(3,{first:{lag:9,call:null}}),mk(4,undefined)]);
  assert.deepEqual(plain(r.counts),{take:[1,1],cheaper:[0,0],away:[0,0],none:[0,0]});
  assert.deepEqual(r.rows.map(x=>[x.id,x.money]),[['K1@1',100]]);
  assert.deepEqual(plain(r.late),[{id:'K2@2',b:'away',won:false,money:-50,lag:340}]);
  assert.deepEqual(r.missing.map(x=>x.id),['K3@3','K4@4']);
});
test('the record on the page: money beside the wins, late and missing named, a purchase call replaces a late one',()=>{
  const store=memory(),{w,get}=page(store,false),key='apex.liveCall.v'+E.CALL.version;
  let reviews=[mk(1,{fill:{call:mark()}},100),mk(2,{fill:{call:mark()}},-900),mk(3,{first:{lag:60,call:mark('away')}},-50),mk(4,{})];
  const real=E.callRecord;w.ApexEvidence.callRecord=()=>real(reviews);
  w.ApexInsights.update(data(101));
  let h=get('insCall').innerHTML;
  assert.match(h,/TAKE 1 won of 2 · CHEAPER 0 won of 0 · AWAY 0 won of 0/);assert.match(h,/after charges · TAKE −₹800</);
  assert.match(h,/not counted: 1 first read late · 1 without a call/);
  reviews=[...reviews.slice(0,2),mk(3,{fill:{call:mark('away')},first:{lag:60,call:mark()}},-50),mk(4,{})];
  for(const t=performance.now();performance.now()-t<260;);                    // past the flat paint throttle
  w.ApexInsights.update(data(102));h=get('insCall').innerHTML;
  assert.match(h,/AWAY 0 won of 1/);assert.match(h,/AWAY −₹50/);assert.doesNotMatch(h,/first read late/);
  reviews=[mk(1,{first:{lag:5,call:mark('away')}},100)];w.ApexInsights.update(data(103));
  assert.equal(JSON.parse(store.m[key]).trades['K1@1'].b,'take');              // never the reverse
});
console.log(failed?`${failed} FAILED, ${passed} passed`:`PASS ${passed} call word and record cases`);
process.exitCode=failed?1:0;
