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
const flat=(store=memory())=>{const q=page(store,false);q.by={};q.w.ApexEvidence.callTotal=(s,a)=>call(q.by[a.strike+a.side]??0,!!s.pos,q.k??5);return q;};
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
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases of the group score, 25 December');process.exit(bad?1:0);
