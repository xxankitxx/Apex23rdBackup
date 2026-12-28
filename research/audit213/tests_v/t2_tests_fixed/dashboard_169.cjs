'use strict';
// Pure dashboard unit checks. No application entry point, gateway or market data.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
const source=n=>fs.readFileSync(path.join(__dirname,'..','apex','static',n),'utf8');
const app=source('app.js'), panels=source('panels.js');
const section=(src,start,stop)=>{
  const a=src.indexOf(start),b=src.indexOf(stop,a);
  assert(a>=0&&b>a);return src.slice(a,b);
};
let total=0;
const test=(name,fn)=>{fn();total++;console.log('OK',name);};
function fakeDOM(){
  const map=new Map(),events={};
  const get=id=>{
    if(!map.has(id))map.set(id,{hidden:false,open:true,parentElement:{open:true,addEventListener(){}},
      innerHTML:'',textContent:'',dataset:{},classList:{remove(){}},lastElementChild:{},
      addEventListener(k,fn){events[id+k]=fn;},querySelector(){return get(id+' mark');},
      closest(){return this.hidden?this:null;},checkVisibility(){return !this.hidden;}});
    return map.get(id);
  };
  return {get,events,document:{hidden:false,getElementById:get,addEventListener(k,fn){events[k]=fn;},
    querySelector(){return {sheet:{}};}}};
}
const key=(side='CE',k=25000)=>'NIFTY|OPT|2026-12-24|'+k+'|'+side;
const side='CE';
const pos={key:key(),t_in:101.2,trigger_t:101,rr:side,strike:25000,src:'ts_c20_9y',qty:975};
const data=(time,held=null,size=1000)=>({now:'2026-12-23 10:03:22',mode:'live',champion:'conductor',
  published_s:time,w0:'2026-12-24',pos:held,atm:25000,health:{lag_s:.2},feed:'LIVE',blackout:{on:false},
  conductor:{policy:'summit',features:['entry','plan','pressure']},trades:[],book:{capital:100000},
  lot_size:65,heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map(strike=>({rr,strike,ask:100,depth:size})))});
function model(isObserver=false){
  const w={evidenceObserver:isObserver},factor={quality:1,value:85,detail:'known input',pending:false};
  new Function('window',source('insight-extremes.js'))(w);
  w.ApexStocks=()=>factor;
  w.ApexLevels=(_s,rr)=>({structure:factor,anchor:{...factor,
    forStrike:(k,display)=>({...factor,matrix:display?{selected:k+' '+rr,rows:[],swings:{}}:undefined})}});
  w.ApexFlows=(s,rr,{strike,qty})=>({position:factor,sellers:factor,
    flow:{...factor,ready:true,bidQty:s.heroes[0].depth,essential:s.heroes[0].depth>=qty,strike}});
  new Function('window',source('insight-model.js'))(w);return w;
}
function panel(w,document){
  const js=source('session-panel.js').replace('window.SessionPanel={','window.inject=p=>{saved=p;};window.tx=identity;window.SessionPanel={');
  new Function('window','document',js)(w,document);return w.SessionPanel;
}
const packet=(w,m,s,f)=>({day:s.now.slice(0,10),version:1,at:s.published_s,tx:w.tx(s),journal:m.journal(),
  analysis:{counts:{}},candidates:f.candidates?[...f.candidates]:[],held:s.pos?f.current:null});
test('AVWAP timing describes the current completed window and its variable history requirement',()=>{
  const w={};
  new Function('window',source('insight-levels.js').replace('window.ApexLevels = levels;', 'window.testWindow=timingWindow;'))(w);
  assert.match(w.testWindow('09:35','09:35'),/first full/);
  assert.match(w.testWindow('15:01','15:01'),/Unverified sequence.*21 uninterrupted.*14:40 to 14:55.*5m bounce ending 15:00.*1m follow-through ending 15:01/);
});
test('dated cash file, stale source, partial candles and metadata fallback remain distinct',()=>{
  const w={};
  new Function('window',source('insight-stocks.js').replace('window.ApexStocks = stocks;', 'window.inspectCash=cashStatus;'))(w);
  assert.match(w.inspectCash(null,'Streaming',0,14),/roster only.*14 primary/);
  assert.match(w.inspectCash(3.501,'Streaming',0,17),/stale.*>3\.5s old.*17 primary/);
  assert.match(w.inspectCash(3.5,'Streaming',11,4),/11\/50 fresh.*4 primary/);
  assert.equal(w.inspectCash(1,'Streaming',50,0),'Streaming');
  assert.equal(w.inspectCash(1,'Connecting',0,4),'Connecting');
});
test('AVWAP clock ordering remains consistent around each boundary',()=>{
  const w={};
  new Function('window',source('insight-levels.js').replace('window.ApexLevels = levels;', 'window.testWindow=timingWindow;'))(w);
  assert.match(w.testWindow('09:36','09:36'),/21 uninterrupted.*09:15 to 09:30.*09:35.*09:36/);
  assert.match(w.testWindow('09:50','09:50'),/21 uninterrupted.*09:29 to 09:44.*09:49.*09:50/);
  assert.match(w.testWindow('09:50','09:51'),/Waiting/);
  assert.match(w.testWindow('09:51','09:51'),/21 uninterrupted.*09:30 to 09:45.*09:50.*09:51/);
});
test('time-stamped chart data can survive a changed position, never a stale or mismatched source',()=>{
  const w=model(), m=w.ApexEvidence.create(), ui=panel(w,fakeDOM().document);
  const s={...data(102),reconnects:0,blackout:{gaps_today:1},feed:'LIVE'};
  const f=m.next(s,'CE',null);
  const a={day:s.now.slice(0,10),expiry:s.w0,generation:0,gaps:1,made:101,marks:{},options:{},future:{}};
  const p={...packet(w,m,s,f),build:'171.1',chartInput:a};
  w.inject(p);
  assert.equal(ui.backupCharts({...s,pos,published_s:103}).anchors,a);
  assert.equal(ui.backupCharts({...s,published_s:104.3}),null);
  assert.equal(ui.backupCharts({...s,published_s:101.9}),null);
  for(const change of [{w0:'different'},{feed:'DEAD'},{reconnects:1},{blackout:{gaps_today:2}},{blackout:{on:true,gaps_today:1}}])
    assert.equal(ui.backupCharts({...s,...change}),null);
  for(const change of [{made:102.01},{made:98},{made:null},{generation:null},{marks:null},{day:'different'}]){
    w.inject({...p,chartInput:{...a,...change}});
    assert.equal(ui.backupCharts(s),null);
  }
});
test('observer default CE transports selected PE matrix including ITM',()=>{
  const w=model(true),m=w.ApexEvidence.create(),ui=panel(w,fakeDOM().document);
  const s=data(100),f=m.next(s,'CE',null);
  assert.equal(f.candidates.size,10);
  assert.equal(f.other.rows[0].matrix.selected,'25000 PE');
  w.inject(packet(w,m,s,f));
  const local=model().ApexEvidence.create();
  for(const k of [25000,25100]){
    const own=local.next(s,'PE',k), current=ui.choose(s,own,local);
    // docs/183 H-03 (23 Dec). The observer follows ATM, so its reading of an
    // ITM strike is compact. With identical numbers the tab's complete
    // reading stays on screen instead of being replaced by the compact one.
    if(k===s.atm)assert.equal(current.sessionStamp,100);
    else{assert.equal(current.sessionStamp,undefined);assert.equal(current.current,own.current);assert.ok(current.pack);}
    assert.equal(current.current.rows[0].matrix.selected,k+' PE');
  }
  // Mutation checks only. A damaged exact-time packet must retain the tab.
  const tab=local.next(s,'PE',null);
  for(const change of [
    p=>p.candidates.push(p.candidates[0]),
    p=>p.candidates[0][0]+='|unknown',
    (p,x)=>x.at--, (p,x)=>x.rows[0].id=x.rows[1].id,
    (p,x)=>x.rows[0].points++, (p,x)=>x.rows[0].budget++,
    (p,x)=>x.rows[0].quality=2, (p,x)=>x.coverage--, (p,x)=>x.net--,
    (p,x)=>x.score=null, (p,x)=>x.grade='Poorly supported'
  ]){
    const p=JSON.parse(JSON.stringify(packet(w,m,s,f))), x=p.candidates.find(([k])=>k===key('PE'))[1];
    change(p,x);w.inject(p);
    assert.equal(ui.choose(s,tab,local),tab);
  }
  w.inject(JSON.parse(JSON.stringify(packet(w,m,s,f))));
  assert.equal(ui.choose(s,tab,local).sessionStamp,s.published_s);
});
test('an older qualified score cannot replace a newer failed bid, including a reused timestamp',()=>{
  const w=model(true),m=w.ApexEvidence.create(),ui=panel(w,fakeDOM().document);
  const s=data(102,pos),f=m.next(s,'CE',null);
  assert.equal(f.current.grade,'Well supported');w.inject(packet(w,m,s,f));
  for(const time of [102,102.5,104.3]){
    const newer=data(time,pos,1),local=m.next(newer,'CE');
    const view=ui.choose(newer,local,m);
    assert.equal(view.current.score,null);assert.equal(view.current.bidQty,1);
    assert.equal(view.sessionStamp,undefined);
  }
});
test('finite lag and timestamp integrity',()=>{
  const w=model(),m=w.ApexEvidence.create();
  for(const lag_s of [undefined,null,-5.1,5.1,Infinity]){
    const s=data(100);s.health={lag_s};assert.equal(m.next(s,'CE').current.score,null);
  }
  for(const lag_s of [-5,-1.8,-1,0,5]){
    const s=data(101);s.health={lag_s};assert.equal(m.next(s,'CE').current.grade,'Well supported');
  }
  const states=[];
  const install=new Function('window','live','render','document',
    'let S=null;function checkStale(){} '+section(app,'function installState(','function connectState(')+';return installState;')(
      {ApexInsights:{update(){}}},{},x=>states.push(x.published_s),{body:{classList:{contains(){return false;}}}});
  install({...data(110),gateway_time_s:110.1});install({...data(109),gateway_time_s:110.3});
  install({...data(111),gateway_time_s:121});install({...data(122),gateway_time_s:122.1});
  assert.deepEqual(states,[110,122]);
});
test('closer tab entry survives delayed observer and malformed split',()=>{
  const tab=model().ApexEvidence.create(),srv=model(true).ApexEvidence.create(),h=data(102,pos);
  tab.next(data(100.9),'CE');srv.next(data(100.1),'CE');srv.next(h,'CE');
  tab.merge(h,srv.journal());tab.next(h,'CE');
  const read=()=>tab.review(h)[0].entry;
  assert.equal(read().at,100.9);tab.merge(h,srv.journal());
  assert.equal(read().at,100.9);assert.equal(read().revisedFrom.at,100.1);
  const newer=model(true).ApexEvidence.create();newer.next(data(100.95),'CE');newer.next(h,'CE');
  const invalid=structuredClone(newer.journal());invalid.entries[0][1].split[2][0]=NaN;
  tab.merge(h,invalid);assert.equal(read().at,100.9);
  tab.merge(h,newer.journal());assert.equal(read().at,100.95);assert.equal(read().revisedFrom.at,100.9);
});
test('one strike-level adapter failure leaves the other formulas available',()=>{
  const w=model();const levels=w.ApexLevels;
  w.ApexLevels=(...a)=>{const r=levels(...a);r.anchor.forStrike=()=>{throw Error('simulated input fault');};return r;};
  const r=w.ApexEvidence.create().next(data(100),'CE').current;
  assert.equal(r.rows[0].value,null);assert.equal(r.rows[1].value,85);assert.match(r.rows[0].reason,/failed/);
});
test('peer totals, direction, omitted book, stale re-entry, flat and account switching',()=>{
  const {get,document}=fakeDOM(),w=model();
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  const peer=get('peerBooks'),s=data(103,pos);
  const expected=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
  const row=(i,rr,state)=>({book:expected[i],instance:expected[i],strike:rr?25050:null,rr,state});
  const a=s.conductor.alignment={...pos,expected,source_instance:pos.src,rows:[
    row(0,'CE','for'),row(1,'PE','against'),row(2,null,'neutral'),{...row(3,null,'neutral'),pending:true},
    {book:'trial_summit',instance:'trial_summit',state:'for',rr:'CE',strike:25000}]};
  w.ApexPeers.show(s);assert.equal(peer.dataset.state,'complete');
  for(const label of ['1','In favour · 1','Against · 1','Neutral · 2','pending','4 of 4 other books read</small>'])assert(peer.innerHTML.includes(label));
  assert(!peer.innerHTML.includes('trial_summit'));
  const members=[pos.src,...expected].map(book=>({book}));
  const cd={...s.conductor,members};
  const show=(patch,extra={})=>w.ApexPeers.show({...s,conductor:{...cd,...extra,alignment:{...a,...patch}}});
  const standby={...s,pos:null,conductor:{...cd,alignment:null}};
  assert.match(w.ApexPeers.flatStatus(standby).status,/Flat · 5 books listed/);
  assert.match(w.ApexPeers.flatStatus({...standby,pos_pending:{book:pos.src}}).status,/Entry pending/);
  assert.equal(w.ApexPeers.flatStatus(s),null);
  show({expected:undefined});
  assert.equal(peer.dataset.state,'complete');assert.match(peer.innerHTML,/4 of 4 other books read · list not confirmed/);
  assert(!peer.innerHTML.includes('trial_summit'));
  show({expected:undefined,rows:a.rows.slice(1)});
  assert.match(peer.innerHTML,/3 of 4 other books read · list not confirmed.*Unavailable · 1.*Opening range/);
  show({expected:undefined},{members:undefined});
  assert.equal(peer.dataset.state,'unavailable');
  show({expected:expected.slice(1)});
  assert.match(peer.innerHTML,/3 of 4 other books read<\/small>.*Unavailable · 1.*Opening range/);
  for(const change of [{instance:'trial_entry'},{pending:true},{strike:25050.5}]){
    show({rows:[{...a.rows[0],...change},...a.rows.slice(1)]});
    assert.match(peer.innerHTML,/In favour · 0.*Unavailable · 1.*Opening range/);
  }
  show({rows:[a.rows[0],{...a.rows[1],instance:'edge_clock'},...a.rows.slice(2)]},{features:['clock']});
  assert.equal(peer.dataset.state,'complete');assert.match(peer.innerHTML,/Against · 1/);
  show({rows:[...a.rows,a.rows[0]]});
  assert.match(peer.innerHTML,/In favour · 0.*Unavailable · 1.*Opening range/);
  show({source_instance:'trial_entry'});assert.equal(peer.dataset.state,'unavailable');
  show({},{members:[...members,members[1]]});assert.equal(peer.dataset.state,'unavailable');
  w.ApexPeers.show({...s,published_s:100});assert.equal(peer.dataset.state,'unavailable');
  w.ApexPeers.show({...s,pos:{...pos,strike:25050}});assert.equal(peer.dataset.state,'unavailable');
  a.rows.splice(2,1);w.ApexPeers.show(s);assert.equal(peer.dataset.state,'partial');
  assert.match(peer.innerHTML,/Unavailable · 1.*Breakout/);
  w.ApexPeers.show({...s,pos:{...pos,t_in:103}});assert.equal(peer.dataset.state,'unavailable');
  w.ApexPeers.show({...s,pos:null});assert.equal(peer.dataset.state,'inactive');assert.equal(peer.innerHTML,'<span>Live books · no trade on</span>');   // docs/194 rows 35, 105, 177: one line, not an empty place
  w.ApexPeers.show({...s,champion:'trial_entry'});assert.equal(peer.dataset.state,'inactive');assert.equal(peer.innerHTML,'<span>Live books · not compared now</span>');
});
test('a prior wider book view or desk card cannot survive a close, resize or re-entry',()=>{
  const w={},cache={},dom=fakeDOM();
  const matches=new Function('window','P','$',section(panels,'let reference=null;','function renderAgree(')+';return matchesFill;')(w,cache,dom.get);
  const s=data(102,pos);w.syncTradePanels(s,false);
  const card={ok:true,held:true,made:102,trade:{...pos,name:pos.key,book:pos.src,side:pos.rr}};
  const ag={ok:true,day:'2026-12-23',made:102,trade:{...pos,book:pos.src,open:true}};
  assert(matches('tcard',card));assert(matches('agree',ag));cache.tcLast=card;
  w.syncTradePanels(data(117,pos),false);assert.equal(cache.tcLast,null);
  assert(!matches('tcard',card));assert(matches('agree',ag));
  w.syncTradePanels(data(118,null),false);      // 25 Dec (owner: nothing vanishes): the panels keep their place, but an old trade is never matched
  assert(!matches('tcard',card));assert(!matches('agree',ag));assert.equal(w.apexPanelData?.card??null,null);
  w.syncTradePanels(data(119,{...pos,t_in:118.6}),false);assert(!matches('agree',ag));assert(!matches('tcard',card));
});
test('status survives missing module, open and hidden panels, terminal outage, sticky recovery',()=>{
  const dom=fakeDOM(),w=model(),disk=new Map(),storage={setItem:(k,v)=>disk.set(k,v),getItem:k=>disk.get(k)};
  // This case is the page without the live card (docs/194): the scores panel itself is what must be on screen.
  // The page with the card is checked in health_card_25dec.cjs.
  dom.document.getElementById=id=>id==='liveCard'?null:dom.get(id);
  w.addEventListener=(k,f)=>dom.events[k]=f;
  Object.assign(w,{ApexPeers:{matches:()=>true},ApexInsights:{},PanelState:{set(){}},syncTradePanels(){},SessionPanel:{}});
  // Keep the synchronous repaints in one second. Then advance across
  // a real bucket boundary and verify the second visible sample.
  let ms=Date.parse('2026-12-23T10:03:22.000+05:30');
  class CheckClock extends Date {static now(){return ms;}}
  new Function('window','document','requestAnimationFrame','sessionStorage','Date',source('dashboard-health.js'))(w,dom.document,fn=>fn(),storage,CheckClock);
  const panel=dom.get('proofDetails'),status=dom.get('proofStatus');
  assert(panel.open);dom.events.DOMContentLoaded();assert.match(status.textContent,/held.js/);
  w.showHeldEvidence=()=>{};dom.get('peerBooks').dataset.state='complete';
  const peerParts=Array.from({length:9},(_,i)=>dom.get('peer '+i));
  dom.get('peerBooks').querySelectorAll=()=>peerParts;
  const ids=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'];
  for(const [i,id] of ids.entries()){
    dom.get(id+' mark').textContent='+85';
    dom.get(id+' label').textContent=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Seller pressure · wing IV proxy'][i];
    dom.get(id).querySelector=q=>dom.get(id+(q==='summary span'?' label':' mark'));
  }
  const s=data(102,pos),f=w.ApexEvidence.create().next(s,'CE');
  const readout=dom.get('insReadout mark');
  readout.querySelector=id=>dom.get('combined '+id);
  readout.querySelector('strong').textContent=f.current.grade;
  readout.querySelector('small').textContent='25000 CALL · Held · 975 units';
  readout.querySelector('b').textContent=w.ApexEvidence.sig(f.current.score);
  const cells=f.current.rows.map((r,i)=>{
    const n=dom.get('held '+i);
    n.textContent=w.ApexEvidence.sig(r.points);
    n.parentElement.querySelector=id=>dom.get('held '+i+' '+id);
    n.parentElement.querySelector('small').textContent=r.label;
    n.parentElement.querySelector('span').textContent='—';
    return n;
  });
  dom.get('heldcard').querySelectorAll=()=>cells;
  w.DashboardHealth.report(s,f);
  assert.match(status.textContent,/other books compared/);
  assert.match(dom.get('proofBody').textContent,/six numeric 1\/1/);
  w.DashboardHealth.receive('171.1',{day:'2026-12-23',at:99,analysis:{counts:{expected:3,n:2,paused:1}}},'', 'running');
  dom.events.proofDetailstoggle();
  assert.match(dom.get('proofBody').textContent,/4 missing/);
  assert.match(dom.get('proofBody').textContent,/held cells 1\/1/);
  ms+=1000;dom.events.proofDetailstoggle();
  assert.match(dom.get('proofBody').textContent,/held cells 2\/2/);
  assert.match(dom.get('proofBody').textContent,/six together 1s/);
  for(const node of [dom.get('insFlow label'),readout.querySelector('strong'),readout.querySelector('b'),readout.querySelector('small')]){
    node.hidden=true;dom.events.proofDetailstoggle();
    assert.match(status.textContent,/waiting for score display/);
    node.hidden=false;
  }
  peerParts[5].hidden=true;dom.events.proofDetailstoggle();
  assert.doesNotMatch(status.textContent,/other books compared/);assert.match(status.textContent,/other books not compared/);
  peerParts[5].hidden=false;w.ApexPeers.matches=()=>false;dom.events.proofDetailstoggle();
  assert.doesNotMatch(status.textContent,/other books compared/);assert.match(status.textContent,/other books not compared/);
  w.ApexPeers.matches=()=>true;dom.events.proofDetailstoggle();
  assert.match(status.textContent,/other books compared/);
  dom.get('held 2 span').hidden=true;dom.events.proofDetailstoggle();
  assert.match(status.textContent,/held changes unavailable/);
  dom.get('held 2 span').hidden=false;
  Object.assign(w,{innerWidth:1000,innerHeight:800});
  const inside=()=>({width:100,height:25,top:100,bottom:125,left:30,right:130});
  const clipped=()=>({...inside(),bottom:801,top:776});
  for(const n of [...peerParts,dom.get('peerBooks'),readout,...['strong','small','b'].map(readout.querySelector),
      ...ids.flatMap(id=>[dom.get(id+' label'),dom.get(id+' mark')])])n.getBoundingClientRect=inside;
  peerParts[3].getBoundingClientRect=clipped;dom.events.proofDetailstoggle();
  assert.match(dom.get('proofBody').textContent,/scores in viewport true · peers in viewport false/);
  peerParts[3].getBoundingClientRect=inside;readout.querySelector('b').getBoundingClientRect=clipped;
  dom.events.proofDetailstoggle();
  assert.match(dom.get('proofBody').textContent,/scores in viewport false · peers in viewport true/);
  readout.querySelector('b').getBoundingClientRect=inside;dom.events.proofDetailstoggle();
  assert.match(dom.get('proofBody').textContent,/scores in viewport true · peers in viewport true/);
  w.DashboardHealth.receive('171.1',{day:'2026-12-23',at:1e90,analysis:{counts:{expected:1,n:true,paused:3}}},'', 'running');
  assert.match(status.textContent,/Observer response invalid/);
  assert.doesNotMatch(dom.get('proofBody').textContent,/NaN|Infinity/);
  w.DashboardHealth.receive('171.1',{day:'2026-12-23',at:102,analysis:{counts:{expected:3,n:3,paused:0}}},'', 'running');
  assert.doesNotMatch(status.textContent,/invalid|failed/);
  w.DashboardHealth.receive('',null,'Observer unavailable','');
  dom.events.proofDetailstoggle();
  assert.doesNotMatch(status.textContent,/Build mismatch/);
  assert.match(status.textContent,/Observer unavailable/);
  assert.match(dom.get('proofBody').textContent,/gateway unverified/);
  w.DashboardHealth.receive('168.0',null,'Observer unavailable','');
  assert.match(status.textContent,/Build mismatch · gateway 168\.0/);
  w.DashboardHealth.receive('171.1',{day:'2026-12-23',at:102,analysis:{counts:{expected:3,n:3,paused:0}}},'', 'running');
  dom.events.proofDetailstoggle();
  assert.doesNotMatch(status.textContent,/Build mismatch|Observer unavailable/);
  cells[3].textContent='+999';dom.events.proofDetailstoggle();
  assert.match(status.textContent,/held changes unavailable/);
  dom.get('insAnchor mark').textContent='-85';dom.events.proofDetailstoggle();
  assert.match(status.textContent,/waiting for score display/);
  dom.get('marketEvidence').open=false;dom.events.proofDetailstoggle();
  assert.equal(dom.get('recoverScores').hidden,false);assert.match(status.textContent,/scores collapsed/);
  dom.document.hidden=true;dom.events.visibilitychange();assert.match(status.textContent,/tab hidden/);
  const saved=JSON.parse(disk.get('apex.visible.v1'));assert.equal(saved[1].length,1);
  assert.equal(saved[1][0][1].firstPeers,s.published_s);
});
test('actual dashboard update keeps peers on scorer exception; on a blackout they stay as paused, for the same purchase only',()=>{
  const {get,document}=fakeDOM(),w=model(),s=data(102,pos);
  document.querySelectorAll=()=>[];
  document.body={classList:{contains:()=>false}};
  document.createElement=()=>({...get('detail')});
  get('liveJump').options=[];get('liveJump').add=()=>{};
  get('insFactors').appendChild=()=>{};
  get('insReview').open=false;
  s.conductor.alignment={...pos,source_instance:pos.src,expected:['spot_orb45'],
    rows:[{book:'spot_orb45',instance:'spot_orb45',state:'for',rr:'CE',strike:25050}]};
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  w.ApexEvidence.create=()=>({next(){throw Error('scoring failed');},reset(){}});
  new Function('window','document','Option',source('insights.js'))(w,document,function Option(){});
  w.ApexInsights.update(s);
  assert.equal(get('peerBooks').dataset.state,'complete');
  assert.match(get('insHeadline').innerHTML,/calculation unavailable/);
  w.ApexInsights.update({...s,published_s:103,blackout:{on:true}});
  // 25 Dec (docs/194): the books of this purchase stay, marked paused in words, and never pass as verified.
  assert(!get('peerBooks').hidden);assert.equal(get('peerBooks').dataset.state,'paused');assert(!w.ApexPeers.matches(s));
  assert.match(source('insights.css'),/#peerBooks\[data-state="paused"\]::before \{[^}]*content:"PAUSED/);
  // docs/194: a pause no longer empties the panel; it says it is paused and why. Nothing was ever scored here, so no number stands.
  assert(!get('insContent').hidden);assert.match(get('insHeadline').innerHTML,/Scores paused · data guard/);
  assert.equal(w.ApexInsights.view().total,null);
  w.ApexInsights.update({...s,published_s:104,blackout:{on:true},pos:{...pos,t_in:102.9}});
  assert.equal(get('peerBooks').dataset.state,'inactive');assert.doesNotMatch(get('peerBooks').innerHTML,/In favour|Against|Source ·|verified/);      // another purchase: nothing of the last one, one line in its place
  w.ApexInsights.update({...s,published_s:105});assert.equal(get('peerBooks').dataset.state,'complete');
  w.ApexInsights.update({...s,published_s:106,pos:{...pos,unresolved:true}});assert.equal(get('peerBooks').dataset.state,'inactive');assert.doesNotMatch(get('peerBooks').innerHTML,/In favour|Against|Source ·|verified/);   // not verified: gone at once
});
test('failed trial retains three useful cards and exposes its error',()=>{
  const host={};
  const render=new Function('prEsc','tone',section(app,'const accountINR =','function renderRefused(')+';return renderSummitLive;')(String,()=>'');
  const cd={features:['entry','plan','pressure'],parallel:['conductor','trial_summit','trial_entry','trial_plan_pressure'].map(book=>({book,active:true,holding:false,pending:false,trades:0,gross:100}))};
  cd.parallel[2].unavailable='Account data invalid';
  render(host,cd);
  assert.match(host.hh,/3\/4 loaded/);assert.match(host.hh,/Account data invalid/);
  assert.equal((host.hh.match(/data-state="Flat"/g)||[]).length,3);
  assert.equal((host.hh.match(/data-state="Unavailable"/g)||[]).length,1);
  const before=cd.parallel[1];
  for(const change of [{active:"yes"},{trades:null},{trades:-1},{gross:null},{holding:null},{pending:undefined},
                        {holding:true,pending:true}]){
    cd.parallel[1]={...before,...change};
    render(host,cd);
    assert.match(host.hh,/2\/4 loaded/);
    assert.match(host.hh,/Incomplete account update/);
    assert.equal((host.hh.match(/data-state="Unavailable"/g)||[]).length,2);
    assert(!host.hh.includes("NaN closed"));
  }
  cd.parallel[1]=before;
  render(host,cd);
  assert.match(host.hh,/3\/4 loaded/);
});
test('gateway age and browser time share a single freshness limit despite duplicate states and heartbeats',()=>{
  const dom=fakeDOM(),clock={now:()=>ms};
  let ms=10_000,stale=false,shown=0;
  const document={body:{classList:{toggle:(k,v)=>{stale=v;},contains:()=>stale}}};
  const w={ApexPeers:{hide(){},pause(){},show(){shown++;}},ApexInsights:{update(){},pause(){},checkAge(){}}};
  const fn=new Function('window','document','Date','$','nil','fmt','render',
    'let S=null;'+section(app,'const live = { at:','setInterval(checkStale,')+
    'return {installState,checkStale,noteAges}');
  const client=fn(w,document,clock,dom.get,x=>x==null,String,()=>{});
  const first={...data(102,pos),gateway_time_s:106};
  client.installState(first);assert.equal(stale,false);
  ms+=450;client.installState(first);assert.equal(stale,false);
  ms+=55;client.noteAges({engine_age_ms:5,feed_age_ms:5});client.checkStale();
  assert.equal(stale,true);assert.match(dom.get('stale').textContent,/SOURCE STALE/);
  client.installState({...data(107,pos),gateway_time_s:107.2});assert.equal(stale,false);
  delete w.ApexInsights;
  client.installState({...data(108,pos),health:{lag_s:7}});assert.equal(shown,0);
  client.installState(data(109,pos));assert.equal(shown,1);
});
test('a refused broker login is named, not shown as a stopped engine, and clears by itself',()=>{
  const dom=fakeDOM();let stale=false;
  const document={body:{classList:{toggle:(k,v)=>{stale=v;},contains:()=>stale}}};
  const w={ApexPeers:{hide(){},pause(){},show(){}},ApexInsights:{update(){},pause(){},checkAge(){}}};
  const client=new Function('window','document','Date','$','nil','fmt','render',
    'let S=null;'+section(app,'const live = { at:','setInterval(checkStale,')+
    'return {checkStale,noteAges}')(w,document,{now:()=>10_000},dom.get,x=>x==null,String,()=>{});
  client.noteAges({engine_age_ms:null,feed_age_ms:null,login_refused:true});client.checkStale();
  assert.match(dom.get('stale').textContent,/BROKER LOGIN REFUSED.*save a fresh one/);assert.equal(stale,true);
  client.noteAges({engine_age_ms:60000,feed_age_ms:null,login_refused:true});client.checkStale();
  assert.match(dom.get('stale').textContent,/^ENGINE STALE 60 s and BROKER LOGIN REFUSED/);
  client.noteAges({engine_age_ms:null,feed_age_ms:null});client.checkStale();
  assert.match(dom.get('stale').textContent,/^ENGINE STALE — no engine heartbeat yet/);
  client.noteAges({engine_age_ms:5,feed_age_ms:5});client.checkStale();assert.equal(stale,false);
});
console.log(total+' dashboard checks passed');
