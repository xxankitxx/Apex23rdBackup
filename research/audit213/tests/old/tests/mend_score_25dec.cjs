'use strict';
// 25 Dec, late evening: the faults of the group "score" that were proven and still open (research/ui30/break/EXTRA.md,
// K2.md and the rows of research/ui30/check/doc194_checks.csv). One case for each, made up, no browser.
// Each failed before its mend.   node tests/mend_score_25dec.cjs
const A=require('assert'),fs=require('fs'),path=require('path'),S=path.join(__dirname,'..','apex','static');
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,5).join(' '));}};
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";A.ok(js.indexOf(stop)>0);
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldOf}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldOf}')(require,__dirname);console.log=log;
const IDS=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'];
const call=(total,holding=true,k=5)=>({total,n:total==null?0:k,of:9,holding,rows:IDS.map((id,i)=>({id,label:id,weight:1,x:total!=null&&i<k?total/100:null})),...E.callState(total,total==null?0:k,holding)});
const flat=(store=memory(),session)=>{const q=page(store,false,session);q.by={};q.w.ApexEvidence.callTotal=(s,a)=>call(q.by[a.strike+a.side]??0,!!s.pos,q.kBy?.[a.strike+a.side]??q.k??5);return q;};
// ---- K2-4: a delay that stands at the limit ---------------------------------------------------------------------------
test('K2-4 a delay that wobbles round the limit of 5 s does not flip the total between live and paused',()=>{
  for(const sign of [-1,1]){                                    // −: the laptop clock is slow · +: the prices are late
    const q=flat();q.by={'25000CE':30};q.k=9;
    const at=(t,lag)=>{const s=heldOf(t);s.health={lag_s:sign*lag};q.w.ApexInsights.update(s);return q.view().state;};
    A.equal(at(102,4.8),'live',sign+' inside');A.equal(at(102.5,5.2),'paused',sign+' outside');
    A.deepEqual([[103,4.9],[103.5,5.1],[104,4.95],[104.5,4.6]].map(x=>at(...x)),['paused','paused','paused','paused'],sign+' back by a hair is not back');
    A.equal(at(105,4.4),'live',sign+' well inside again');A.equal(at(105.5,4.9),'live',sign+' and it stays');
  }
});
test('K2-4 the limit itself stands: exactly 5 s is still counted, and a first publication at 4.9 s is live at once',()=>{
  const q=flat();q.by={'25000CE':30};q.k=9;
  for(const [t,lag] of [[102,5],[102.5,-5],[103,4.9]]){const s=heldOf(t);s.health={lag_s:lag};q.w.ApexInsights.update(s);A.equal(q.view().state,'live',lag+'');}
});
// ---- row 78: the call's own record ---------------------------------------------------------------------------------------
const ins=fs.readFileSync(path.join(S,'insights.js'),'utf8'),cut=(src,a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);A.ok(i>=0&&j>i,a);return src.slice(i,j);};
const record=trades=>{const store={'apex.liveCall.v2':JSON.stringify({v:1,trades})},localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=v;}};
  return new Function('model','callCfg','localStorage','frame',cut(ins,"const recordKey=",'  // The six-row score in the fold')+';return recordLine;')
    ({callRecord:()=>({rows:[]}),CALL:{version:2}},{version:2},localStorage,{reviews:[]})({mode:'live',now:'2026-12-24 10:00:00'});};
const row=(b,w,m,x={})=>({d:'2026-12-23',b,w,v:2,...(m==null?{}:{m}),...x});
test('78 the record names the average and the worst loss of each word, beside its sum',()=>{
  const h=record({A:row('take',1,5000),B:row('take',0,-1000),C:row('take',0,-3401.4),D:row('away',0,-250),E:row('cheaper',1,900)});
  A.match(h,/after charges · TAKE \+₹599 · NO CLEAR LEAD \+₹900 · STAY AWAY −₹250/);
  A.match(h,/<span>losing trades · TAKE 2, average −₹2,201, worst −₹3,401 · STAY AWAY 1, −₹250<\/span>/);
});
test('78 no loss, no such line; a word with a trade whose money is not known says nothing about its losses',()=>{
  A.doesNotMatch(record({A:row('take',1,5000),E:row('cheaper',1,900)}),/losing trades/);
  const h=record({A:row('take',0,-800),B:row('take',0,null),D:row('away',0,-250),L:row('away',0,-9000,{k:'late'})});
  A.match(h,/<span>losing trades · STAY AWAY 1, −₹250<\/span>/);A.doesNotMatch(h,/TAKE \d, /);
});
// ---- rows 16, 45/160, 179: the health line ---------------------------------------------------------------------------
const dj=fs.readFileSync(path.join(__dirname,'dashboard_169.cjs'),'utf8'),D=new Function('require','__dirname',dj.slice(0,dj.indexOf("test('AVWAP timing"))+';return {model,fakeDOM,data,pos,source}')(require,__dirname);
const VIEW={key:'k',held:true,strike:25000,side:'CE',shown:'+31',word:'HOLD',answered:7,possible:9},NAMES={ts_c20_9y:'Trailing stop on the nine-minute book'};
const disk=()=>{const m=new Map();return {m,getItem:k=>m.get(k)??null,setItem:(k,v)=>{m.set(k,String(v));}};};
function health(view=VIEW,o={}){
  const dom=D.fakeDOM(),w=D.model(),get=dom.get,day=o.day||'2026-12-23';let T={...D.data(102,D.pos),now:day+' 10:03:22'},ms=Date.parse(day+'T10:03:22+05:30');
  Object.assign(w,{addEventListener(){},ApexPeers:{matches:()=>true},ApexInsights:{show(){},view:()=>view},PanelState:{set(){}},ApexBooks:{name:c=>NAMES[c]||String(c)},
    syncTradePanels(){},SessionPanel:{},showHeldEvidence(){},innerWidth:1000,innerHeight:800});
  class Clock extends Date{static now(){return ms;}}
  new Function('window','document','requestAnimationFrame','sessionStorage','localStorage','Date',D.source('dashboard-health.js'))(w,dom.document,f=>f(),o.tab||disk(),o.browser||disk(),Clock);
  const node=t=>({textContent:t,hidden:false,closest:()=>null,checkVisibility(){return !this.hidden;},getBoundingClientRect:()=>({width:90,height:20,top:100,bottom:120,left:10,right:100})});
  for(const id of ['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'])get(id).querySelector=()=>node('');
  get('insReadout').querySelector=()=>null;get('insDetails').open=false;get('peerBooks').dataset.state='partial';get('peerBooks').querySelectorAll=()=>[];
  get('heldcard').querySelectorAll=()=>[];get('heldcard').closest=()=>({});get('peerBooks').closest=()=>({});
  const calc=w.ApexEvidence.create(),card=get('liveCard'),parts={};let frame=calc.next(T,'CE');
  Object.assign(card,node(''));card.querySelector=q=>parts[q];
  return {w,dom,parts,draw(word,total,leg,name=NAMES.ts_c20_9y){Object.assign(parts,{'[data-live="word"]':node(word),'[data-live="total"]':node(total),'[data-live="leg"]':node(leg),'.lc-name':node(name)});},
    report(later=0){w.DashboardHealth.report(T,frame,'',false);if(later){ms+=later;w.DashboardHealth.report(T,frame,'',false);}return get('proofStatus').textContent+'\n'+get('proofBody').textContent;},
    // a new publication `later` ms on: the page stays fresh however long the case runs
    step(later){ms+=later;T={...T,published_s:T.published_s+later/1000};frame=calc.next(T,'CE');return this.report();},
    hide(){dom.document.hidden=true;dom.events.visibilitychange();},warning:()=>get('liveProof').dataset.warning};
}
test('179 the heading of the card must carry the complete name of the book that holds the trade',()=>{
  let h=health();h.draw('HOLD','+31','25000 CALL');A.match(h.report(),/total and call shown/);
  h=health();h.draw('HOLD','+31','25000 CALL','Pullback after a strong Nifty move');A.doesNotMatch(h.report(),/total and call shown|WRONG/);
  A.match(h.report(1600),/WRONG BOOK NAME ON SCREEN/);A.equal(h.warning(),'true');
  h=health();h.draw('HOLD','+31','25000 CALL','ts_c20_9y');A.match(h.report(1600),/WRONG BOOK NAME ON SCREEN/);   // the code of the book is not its name
});
test('45, 160 the shortest time a word stood on the card is counted, for each trade',()=>{
  const V={...VIEW},h=health(V),say=w=>{V.word=w;h.draw(w,'+31','25000 CALL');};
  say('HOLD');A.match(h.report(),/word changed 0 times/);h.step(4000);h.step(3000);say('SPLIT');A.match(h.step(1000),/word changed 1 time · shortest 8s/);
  h.step(1000);say('HOLD');A.match(h.step(1000),/word changed 2 times · shortest 2s/);h.step(3000);say('AGAINST');A.match(h.step(3000),/word changed 3 times · shortest 2s/);
});
test('45, 160 a word that was out of sight for a moment is not measured across the gap',()=>{
  const V={...VIEW},h=health(V),say=w=>{V.word=w;h.draw(w,'+31','25000 CALL');};
  say('HOLD');h.report();h.step(3000);h.parts['[data-live="word"]'].hidden=true;h.step(1000);say('SPLIT');A.match(h.step(1000),/word changed 0 times/);
});
test('16 what was in view is kept by day in the browser: the next day the fold still shows the day before',()=>{
  const browser=disk();let h=health(VIEW,{browser});h.draw('HOLD','+31','25000 CALL');h.report(1000);h.report(1000);h.hide();
  A.doesNotMatch(h.report(),/The day before/);
  h=health(VIEW,{browser,day:'2026-12-24'});h.draw('HOLD','+31','25000 CALL');const t=h.report(1000);       // a new tab on the next day
  A.match(t,/The day before · 2026-12-23\nHeld 25000 CALL[^\n]*\nOne call, checked word for word · right on screen 3s/);
  h.hide();h=health(VIEW,{browser,day:'2026-12-25'});h.draw('HOLD','+31','25000 CALL');const u=h.report();
  A.match(u,/The day before · 2026-12-24\n/);A.doesNotMatch(u,/2026-12-23/);                                  // one day back, not more
});
test('16 the same day in a new tab goes on counting from what the browser kept',()=>{
  const browser=disk();let h=health(VIEW,{browser});h.draw('HOLD','+31','25000 CALL');h.report(1000);h.hide();
  h=health(VIEW,{browser});h.draw('HOLD','+31','25000 CALL');A.match(h.report(),/right on screen 3s/);A.doesNotMatch(h.report(),/The day before/);
});
// ---- row 62: why the list of the other books cannot be shown ---------------------------------------------------------------
test('62 a list of books that cannot be shown carries its reason, and the saved records stay as they were',()=>{
  const why=f=>{const s=heldOf(102);f(s);const v=E.peerView(s);A.equal(JSON.stringify(v),'{"state":"unavailable"}');return v.why;};
  A.equal(why(s=>{s.conductor.alignment=null;}),'no list of books sent');
  A.equal(why(s=>{s.conductor.alignment.t_in=5;}),'the list is for another trade');
  A.equal(why(s=>{s.conductor.alignment.stale=true;}),'the list of books is old');
  A.equal(why(s=>{s.pos.trigger_t=s.conductor.alignment.trigger_t=999;}),'this trade cannot be checked');   // a signal after its own purchase
  A.equal(why(()=>{}),'the book list does not match');                                       // the made-up trade names no other book
  A.equal(why(s=>{s.conductor.alignment.expected=[s.pos.src];}),'the book list does not match');
});
// ---- K2-7: a kept picture of the score without its small lines -------------------------------------------------------------
test('K2-7 a kept picture of the score that lacks its small lines is not taken back: the total comes as on a fresh page',()=>{
  const tab=memory(),start=()=>{const q=flat(memory(),tab);q.by={'25000CE':30};q.k=9;return q;};
  let q=start();q.w.ApexInsights.update(heldOf(102));q.w.ApexInsights.update(heldOf(105));
  const key=Object.keys(tab.m).find(k=>k.startsWith('apex.view'));A.ok(key,'the tab keeps its picture of the score');
  const kept=JSON.parse(tab.m[key]);A.ok(kept.length&&kept[0].lines&&kept[0].call,'with its total and its small lines');
  q=start();q.w.ApexInsights.update(heldOf(106));A.equal(q.view().shown,'+30','a whole picture comes back');
  for(const lines of [undefined,null,'x',7]){                                 // an older page wrote it, or the store is damaged
    tab.m[key]=JSON.stringify(kept.map(m=>({...m,lines})));
    q=start();A.doesNotThrow(()=>q.w.ApexInsights.update(heldOf(106)),String(lines));
    const v=q.view();A.equal(v.shown,'+30',String(lines));A.equal(v.state,'live',String(lines));
  }
});
// ---- K2-8 and row 137: what the card takes from the view ------------------------------------------------------------------------
const NONE6={value:null,quality:0,detail:'d',pending:false};
// A page without a trade whose stocks row and whose observer packet are what the case says.
function waiting(){
  const q=flat(),o={q,stocks:NONE6,pack:null};q.by={'25000CE':30,'25000PE':-10};q.k=9;
  q.w.ApexLevels=()=>({structure:NONE6,anchor:{...NONE6,forStrike:()=>NONE6}});q.w.ApexStocks=()=>o.stocks;
  q.w.ApexFlows=()=>({position:NONE6,sellers:NONE6,flow:{...NONE6,strike:25000,ready:false,essential:false,bidQty:pos.qty}});
  q.w.SessionPanel.choose=(s,f)=>o.pack?{...f,pack:o.pack}:f;
  o.at=(t,more)=>{const s=heldOf(t);s.pos=null;s.conductor.alignment=null;Object.assign(s,more);q.w.ApexInsights.update(s);return q.view();};
  o.held=t=>{q.w.ApexInsights.update(heldOf(t));return q.view();};
  return o;
}
test('K2-8 words about the stocks that are no longer renewed say how old they are, while the total goes on',()=>{
  const o=waiting();o.stocks={value:50,quality:1,face:'Stocks with the call',detail:'d',pending:false};
  let v=o.at(102);A.equal(v.stocks.line,'Stocks with the call');A.ok(v.stocks.ageMs>=0&&v.stocks.ageMs<1500,'fresh: '+v.stocks.ageMs);
  v=o.at(104);o.stocks=NONE6;                                                 // the stocks stop answering, the total goes on
  for(let t=105;t<=125;t++)v=o.at(t);
  A.equal(v.state,'live');A.ok(v.ageMs<1500,'the total is fresh');
  A.equal(v.stocks.line,'Stocks with the call','the last words stand for a minute');
  A.ok(v.stocks.ageMs>=20500&&v.stocks.ageMs<=22500,'and carry their own age: '+v.stocks.ageMs);
  for(let t=126;t<=166;t++)v=o.at(t);
  A.deepEqual({...v.stocks},{line:'Waiting for the stocks',ageMs:null},'after a minute they go, and nothing has no age');
  A.deepEqual({...v.queue},{line:'Waiting for order changes',ageMs:null});
});
test('137 without a trade the view says what buying and selling the shown option now would cost, from a fresh observer packet only',()=>{
  const o=waiting(),rows=t=>({at:t,held:null,candidates:[],analysis:{rows:[{k:'25000|PE',q:975,netRs:-911},{k:'25000|CE',q:975,netRs:-648.237,validUntil:t+3}]}});
  let v=o.at(102);A.deepEqual([v.held,v.strike,v.side,v.state],[false,25000,'CE','live']);A.equal(v.cost,null,'no packet, no figure');
  o.pack=rows(102.5);v=o.at(103);A.deepEqual({...v.cost},{inOut:648.24,units:975});
  v=o.at(107);A.deepEqual({...v.cost},{inOut:648.24,units:975},'4.5 s: the limit the page has for every figure of the observer');
  v=o.at(108);A.equal(v.cost,null,'an older packet says nothing about now');
  for(const [why,row] of [['a gain is no cost',{netRs:12}],['no price',{netRs:null}],['no quantity',{q:0}],['another option',{k:'25050|CE'}]]){
    o.pack=rows(108.5);Object.assign(o.pack.analysis.rows[1],row);A.equal(o.at(109).cost,null,why);}
  o.pack=rows(109.5);A.ok(o.at(110).cost);A.equal(o.at(111,{blackout:{on:true,why:'feed gap'}}).cost,null,'not while the score is paused');
});
test('137 a trade held keeps its own cost: the figure of the waiting page never goes over to it',()=>{
  const o=waiting();o.at(102);o.pack={at:102.2,held:null,candidates:[],analysis:{rows:[{k:'25000|CE',q:975,netRs:-648.237}]}};
  A.ok(o.at(103).cost.inOut);const v=o.held(104);A.equal(v.held,true);A.equal(v.cost,null);
});
// ---- K6-13: the recorder's list of late sources -----------------------------------------------------------------------------------
const oj=fs.readFileSync(path.join(__dirname,'observer187.cjs'),'utf8'),O=new Function('require','__dirname',oj.slice(0,oj.indexOf('let passed=0'))+';return {rig,pos,base,day}')(require,__dirname);
test('K6-13 the day record does not call the Lab late while the recorder itself still takes its copy (renewed every 15 s, read every 5 s)',()=>{
  const {rig,pos:op,base,day}=O,LIVE=n=>path.join('generated',n+'_42006.json'),now=Date.now;
  const heroes=[{rr:'CE',strike:25000,key:op.key,bid:100,ask:100.5,age_s:.2,depth_age_s:.3},{rr:'PE',strike:25000,bid:90,ask:90.5,age_s:.2}];
  const state={heroes,forecast:{ok:true,t:base-1,rows:[{strike:25000,side:'CE',tag:'exe',up:.4,down:.3}]},voice:{t:base,now:{side:'CE',score:2},hold:null}};
  const input=age=>{const r=rig();r.stored.set(LIVE('side_watch'),JSON.stringify({ok:true,day,made:base-60,t:'09:59',calls:'clear',puts:'away'}));
    r.stored.set(LIVE('forecast_lab'),JSON.stringify({ok:true,day,t:base-age,path:[{h:60,mu:1,sd:5},{h:120,mu:2,sd:8}]}));
    try{r.send(2,0,state);return r.rows().find(v=>v.input).input;}finally{r.stop();Date.now=now;}};
  for(const age of [3,14,18,21]){const i=input(age);A.equal(i.ages.lab,age);A.ok(!i.late.includes('lab'),age+' s old, taken, and yet called late');}
  for(const age of [23,40]){const i=input(age);A.equal(i.ages.lab,null,'too old to be taken');A.ok(i.late.includes('lab'),age+' s: missing is said');}
  A.ok(input(3).late.includes('stocks'),'the other sources keep their limit');
});
// ---- K2-12: the first total of each option waits for its own three answers ----------------------------------------------------------
test('K2-12 new tab without a trade: an option with two answers does not flash its total because the other option has three',()=>{
  const o=waiting(),q=o.q;q.by={'25000CE':100,'25000PE':20};q.kBy={'25000CE':2,'25000PE':2};
  let v=o.at(102);A.equal(v.shown,'–','two answers each: both wait');
  q.kBy['25000PE']=3;                                             // the put has its three answers, the call still two
  const seen=[103,103.5,104,104.5].map(t=>{const x=o.at(t);return [x.side,x.shown,x.word].join(' ');});
  A.ok(!seen.some(x=>/TOO FEW|\+100/.test(x)),'shown in the first seconds: '+seen.join(' | '));
  q.kBy['25000CE']=3;v=o.at(105);A.deepEqual([v.side,v.shown],['CE','+100'],'with its three answers it is shown');
  for(let t=106;t<=119;t++)o.at(t);q.kBy['25000CE']=2;v=o.at(120);A.deepEqual([v.side,v.word],['CE','TOO FEW ANSWERS'],'later a thin total is shown and named, as before');
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases of the group score, 25 December');process.exit(bad?1:0);
