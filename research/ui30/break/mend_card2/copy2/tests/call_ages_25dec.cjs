'use strict';
// docs/194 section 3.2 rows 1-2, section 3 items 2-3: what may count in the LIVE call, and how old it may be.
// Constructed payloads only.   node tests/call_ages_25dec.cjs   (APEX_JS=<static folder> to test another copy)
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
global.window={evidenceObserver:true};
const dir=process.env.APEX_JS||path.join(__dirname,'..','apex','static');
for(const n of ['levels','stocks','flows','model'])require(path.join(dir,'insight-'+n+'.js'));
// A copy of a page file with some of the switches at the top of insight-model.js turned.
const turn=(src,to)=>{for(const [k,v] of Object.entries(to)){const n=src.replace(new RegExp('^(    '+k+': )(true|false)','m'),'$1'+v);assert.ok(n!==src||src.includes('    '+k+': '+v),k);src=n;}return src;};
const model=to=>{const w={evidenceObserver:true};new Function('window',turn(fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'),to))(w);return w.ApexEvidence;};
const m=model({SOLD_BOOKS_COUNT:true}),only=model({SOLD_BOOKS_COUNT:false}), T=1798089000, A={strike:25400,side:'PE',score:null,net:0,coverage:25,essential:false,pending:true,depthShort:true};
const S=(o={})=>({mode:'live',now:'2026-12-24 10:40:00',published_s:T,...o});
const x=(id,s,a,d,e=m)=>e.callTotal(s,a,d).rows.find(r=>r.id===id).x;
const held={pos:{key:'k',t_in:T-60,rr:'PE',strike:25400}};
let bad=0,n=0;
function test(name,fn){n++;try{fn();}catch(e){bad++;console.error('FAIL',name,'|',String(e.message).split('\n')[0]);}}
const watch=age=>({side:{ok:true,day:'2026-12-24',puts:'clear',calls:'away',made:T-age}});
test('side watch: one missed minute still counts, 151 s does not',()=>{
  assert.equal(x('sidewatch',S(),A,watch(76)),1);assert.equal(x('sidewatch',S(),A,watch(149)),1);
  assert.equal(x('sidewatch',S(),A,watch(180)),null);
});
test('which side now, conditions and the forecast stop counting when their own clock stops',()=>{
  const v=age=>({voice:{t:T-age,now:{side:'PE',score:-4},hold:{cond:{readings:[{dir:1}]}}}});
  assert.equal(x('sidenow',S(v(1)),A),1);assert.equal(x('sidenow',S(v(30)),A),null);
  assert.equal(x('conditions',S({...v(1),...held}),A),1);assert.equal(x('conditions',S({...v(30),...held}),A),null);
  const f=age=>({forecast:{t:T-age,rows:[{side:'PE',strike:25400,tag:'exe',up:.6,down:.1}]}});
  assert.equal(x('forecast',S(f(1)),A),1);assert.equal(x('forecast',S(f(30)),A),null);
});
test('premium held up: the page uses the same 3 minutes as the observer',()=>{
  const h=t=>({hold:{ok:true,day:'2026-12-24',t,events:[{side:'PE',active:true}]}});
  assert.equal(x('premium',S(),A,h('10:38')),.5);assert.equal(x('premium',S(),A,h('10:21')),null);
});
test('trade card: a fresh card carrying old desks does not count',()=>{
  const c=t=>({card:{ready:true,made:T-2,t,desks:[{readings:[{verdict:'fewer'}]}]}});
  assert.ok(x('desks',S(held),A,c('10:39'))>0);assert.equal(x('desks',S(held),A,c('10:20')),null);
});
const book=(book,h)=>({book,held:h});
test('books, SOLD_BOOKS_COUNT false: a book that has sold is not a vote; true: it counts as before',()=>{
  const g={agree:[book('a',true),book('b',false),book('c',false)],disagree:[book('d',true)]};
  assert.equal(x('books',S(held),A,{agree:g},only),0);assert.equal(x('books',S(held),A,{agree:g}),.5);
  const sold={agree:{agree:[book('b',false)],disagree:[]}};
  assert.equal(x('books',S(held),A,sold,only),null);assert.equal(x('books',S(held),A,sold),1);
});
test('books, SOLD_BOOKS_COUNT false: never swaps to the account\'s own two books when the wide list is missing',()=>{
  const a={...A,context:{peers:{rows:[{state:'against'}]}}};
  assert.equal(x('books',S(held),a,{},only),null);assert.equal(x('books',S(held),a,{}),-1);
});
test('forecaster lean comes from its numbers, not its sentence',()=>{
  const l=(mu,sd,text)=>({lab:{ok:true,t:T-1,path:[{h:60,mu:9,sd:1},{h:120,mu,sd}],plain:{rows:[{k:'way',text}]}}});
  assert.equal(x('lab',S(),A,l(-4,10,'reworded')),1);assert.equal(x('lab',S(),A,l(-2,10,'reworded')),.5);
  assert.equal(x('lab',S(),A,l(1,10,'reworded')),0);assert.equal(x('lab',S(),A,{lab:{ok:true,t:T-40,path:[{h:120,mu:-4,sd:10}]}}),null);
});
console.log(`${n-bad} of ${n} passed`);process.exitCode=bad?1:0;
