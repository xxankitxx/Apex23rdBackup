'use strict';
// docs/194 section 2, both P0 rows. (1) The one call on the position card in the original view. (2) The old fill's book
// list and desk card are cleared before the new fill is scored, shown or saved. Constructed publications, the real
// app.js installState, panels.js syncTradePanels, insights.js and insight-model.js.   node tests/doc194_call_order.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'dashboard_169.cjs'),'utf8');
const {model,fakeDOM,data,pos,panel,source,section,app}=new Function('require','__dirname',
  js.slice(0,js.indexOf("test('AVWAP timing"))+';return {model,fakeDOM,data,pos,panel,source,section,app}')(require,__dirname);
let bad=0,cases=0;
const test=(name,fn)=>{cases++;try{fn();console.log('OK  ',name);}catch(e){bad++;console.log('FAIL',name,'\n     ',String(e.message).split('\n').slice(0,6).join(' | '));}};

function page(seed={}){
  const {get,document,events}=fakeDOM(),w=model(),cache={},disk={...seed},scrolled=[];
  // A real hidden attribute also hides what is inside: the score host holds the full call.
  const host=get('liveEvidence');
  for(const id of ['insCall','marketEvidence'])get(id).closest=()=>host.hidden?host:null;
  get('marketEvidence').contains=()=>true;get('insDetails').contains=()=>false;get('insCall').getBoundingClientRect=()=>({top:0,height:0});get('insCall').focus=()=>{};get('insCall').querySelector=()=>null;
  document.querySelectorAll=()=>[];document.body={classList:{contains:()=>false}};
  document.documentElement={classList:{add(){},remove(){}}};document.querySelector=()=>null;w.scrollBy=()=>{};
  document.createElement=()=>{const small={textContent:'',className:''};
    return {id:'',open:true,innerHTML:'',addEventListener(){},lastElementChild:{innerHTML:'',children:[0,1,2,3,4].map(()=>({innerHTML:''}))},querySelector:()=>small};};
  get('liveJump').options=[];get('liveJump').add=()=>{};get('insFactors').appendChild=()=>{};
  for(const id of ['insWatch','insBasket','insLedger','insReview','insDetails'])get(id).open=false;
  get('insOptions').querySelectorAll=()=>[];
  const store={getItem:k=>k in disk?disk[k]:null,setItem:(k,v)=>{disk[k]=String(v);}};
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  panel(w,document).paint=()=>{};w.SessionPanel.load=()=>{};w.DashboardHealth={report(){},received(){}};
  // the page's own card and book-list gate, with the poll's effect
  w.apexPanelData={};
  const matches=new Function('window','P','$',section(source('panels.js'),'let reference=null;','function renderAgree(')+';return matchesFill;')(w,cache,get);
  const poll=(id,v)=>{const ok=matches(id,v);if(ok){w.apexPanelData[id==='tcard'?'card':'agree']=v;if(id==='tcard')cache.tcLast=v;}return ok;};
  new Function('window','document','Option','localStorage','requestAnimationFrame',source('insights.js'))(w,document,function Option(){},store,fn=>{scrolled.push(1);fn();});
  const install=new Function('window','live','render','document','$',
    'let S=null;function checkStale(){} '+section(app,'function installState(','function connectState(')+';return installState;')(w,{},()=>{},document,get);
  const view=()=>{get('liveJump').value='view';events.liveJumpchange();},click=()=>events.posCallclick();
  return {w,get,install,poll,view,click,scrolled,top:get('posCall')};
}
const B={...pos,t_in:109.4,trigger_t:109.2};                        // the same strike, bought again
const held=(t,p)=>{const s=data(t,{...p});s.voice={now:{side:p.rr,score:2}};
  s.conductor.alignment={key:p.key,t_in:p.t_in,trigger_t:p.trigger_t,rr:p.rr,src:p.src,source_instance:p.src,expected:[],rows:[]};return s;};
const list=(p,made,yes,no)=>({ok:true,day:'2026-12-23',made,agree:yes,disagree:no,trade:{...p,book:p.src,open:true}});
const desk=(p,made,verdict)=>({ok:true,held:true,ready:true,made,trade:{...p,name:p.key,book:p.src,side:p.rr},
  desks:[{readings:[{verdict},{verdict},{verdict}]}]});
// Fill A held, its book list and desk card polled in and counted.
function heldA(q){
  q.install(held(102,pos));
  assert.ok(q.poll('agree',list(pos,102,['a','b','c'],[])));assert.ok(q.poll('tcard',desk(pos,102,'fewer')));
  q.install(held(103,pos));
}
const count=q=>/total of (\d) of (\d) readings/.exec(q.top.innerHTML)?.slice(1).map(Number);

// ------------------------------------------------ 1. the original view
test('original view: the call on the card follows the trade, it does not keep the last contract',()=>{
  const q=page();q.install(held(102,pos));
  assert.match(q.top.innerHTML,/25000 Call · held/);
  q.view();
  assert.equal(q.get('liveEvidence').hidden,true);
  q.install(data(104));                                             // sold
  assert.doesNotMatch(q.top.innerHTML,/· held/);
  const put={...pos,key:pos.key.replace('|CE','|PE'),rr:'PE',t_in:105.1,trigger_t:105};
  q.install(held(106,put));
  assert.match(q.top.innerHTML,/25000 Put · held/);assert.doesNotMatch(q.top.innerHTML,/Call/);
  q.view();                                                         // and back
  assert.match(q.top.innerHTML,/25000 Put · held/);
});
test('page opened in the original view: the call is there from the first publication',()=>{
  const q=page({'apex.marketEvidence.hidden':'1'});q.top.hidden=true;q.install(held(102,pos));
  assert.equal(q.top.hidden,false);assert.match(q.top.innerHTML,/25000 Call · held/);
});
test('original view: a click on the call opens the scores instead of doing nothing',()=>{
  const q=page();q.install(held(102,pos));q.view();q.click();
  assert.equal(q.get('liveEvidence').hidden,false);assert.ok(q.scrolled.length>0);
});
test('original view: a pause withdraws the call and its tooltip',()=>{
  const q=page();q.install(held(102,pos));q.view();q.install({...held(103,pos),blackout:{on:true}});
  assert.equal(q.top.hidden,true);assert.equal(q.top.innerHTML,'');assert.equal(q.top.title,'');
});

// ------------------------------------------------ 2. what enters the first total of a new fill
const seen=(q,s)=>{let got=null;   // read what the shared cache holds when the scores run
  const update=q.w.ApexInsights.update;q.w.ApexInsights.update=(...a)=>{got={...q.w.apexPanelData};return update(...a);};
  q.install(s);q.w.ApexInsights.update=update;return got;};
const pair=(name,next)=>test(name,()=>{
  const q=page();heldA(q);assert.deepEqual(count(q),[4,9]);         // six rows, side now, books, desks
  const got=seen(q,held(110,next));
  assert.equal(got.agree,null);assert.equal(got.card,null);
  assert.deepEqual(count(q),[2,9]);
});
pair('held A to held B with no flat frame, same strike reopened: A\'s books and desks are not counted',B);
pair('held A to held B, the other side',{...B,key:pos.key.replace('|CE','|PE'),rr:'PE'});
pair('held A to held B, another expiry of the same strike and second',{...pos,key:pos.key.replace('2026-12-24','2026-12-31')});
test('a flat frame in between clears both on either order',()=>{
  const q=page();heldA(q);q.install(data(105));const got=seen(q,held(110,B));
  assert.equal(got.agree,null);assert.equal(got.card,null);
});
test('a desk card: counted at 12.0 s, not at 12.1 s',()=>{
  const q=page();heldA(q);
  assert.ok(seen(q,held(114,pos)).card);assert.deepEqual(count(q),[4,9]);
  assert.equal(seen(q,held(114.1,pos)).card,null);assert.deepEqual(count(q),[3,9]);
});
test('the first call saved for fill B carries nothing of fill A',()=>{
  const q=page();const st={};q.w.sessionStorage={getItem:k=>st[k]??null,setItem:(k,v)=>{st[k]=v;}};
  heldA(q);q.install(held(110,B));
  const all=JSON.parse(st[Object.keys(st).find(k=>k.endsWith('#stages'))]);
  const row=all.find(([id])=>id.includes('109.4'));assert.ok(row,'fill B saved');
  const x=(row[1].fill||row[1].first).call.x;assert.equal(x.books,null);assert.equal(x.desks,null);
});
if(bad){console.log(bad+' of '+cases+' failed');process.exitCode=1;}else console.log('doc194_call_order: '+cases+' cases passed');
