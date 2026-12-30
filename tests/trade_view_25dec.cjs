'use strict';
// 25 Dec: ApexTrade.view() and what app.js draws from it. Real functions of app.js and book-names.js, constructed publications.
//   node tests/trade_view_25dec.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const ST=path.join(__dirname,'../apex/static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n'),app=read('app.js');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i+a.length);assert(i>=0&&j>i,'missing '+a);return app.slice(i,j);};
let n=0;const test=(name,fn)=>{n++;try{fn();}catch(e){console.error('FAIL',name,'\n',e.message);process.exitCode=1;}};
const near=(a,b,d=.01)=>assert(Math.abs(a-b)<=d,`${a} is not ${b}`);

function page(){
  const frames=[],els={},clock={ms:1e12},sent=[],w={dispatchEvent(){}},doc={hidden:false,getElementById:id=>els[id]??={},querySelector:()=>null,querySelectorAll:()=>[],addEventListener(){},
    dispatchEvent(e){sent.push(e);return true;},createElement:()=>({}),body:{}};
  w.document=doc;
  class D extends Date{static now(){return clock.ms;}}
  class CE{constructor(type,o){this.type=type;this.detail=o?.detail;}}
  const flags={stale:false};
  const code=['"use strict";const live={at:0};let ENTRY_WINDOW="09:25-15:15";const spotNow=s=>s.spot;',...['prEsc','clockSecs','hms','code','sinr'].map(k=>app.match(new RegExp('^const '+k+' = .*$','m'))?.[0]||''),cut('"use strict";','async function loadInstruments'),cut('const plainFlat = ','function bandTemplate').replace(/^const isStale = .*$/m,''),cut('const REF_BOOK =','function refWhy('),cut('function refWhy(','\n}')+'\n}',
    cut('function councilWhy(','\n}')+'\n}',cut('const PAIR_BOOKS','// Sound and the on-screen flash'),cut('const pairOn =','function renderWaits('),cut('const ideaText =','function renderIdeas(')].join('\n');
  new Function('window','document',read('book-names.js'))(w,doc);
  const names=['window','document','Date','CustomEvent','isStale','performance','localStorage','sessionStorage','setInterval','setTimeout','matchMedia','getComputedStyle','devicePixelRatio','requestAnimationFrame','navigator'];
  const stream=[cut('function onTick(', 'function paintPx('),cut('function setAtmIds(', 'function renderHeader('),
    cut('const idOf =','function isSpotMode('),cut('const MON =','const dur ='),
    'function hdrNum(){} function paintPx(){} function updateDayRange(){} function livePos(px){window.bandPrice=px;}'].join('\n');
  const api=new Function(...names,code+'\n'+stream+'\nreturn {register(id,key){INST[id]={key};instrumentIds.set(key,id);},onTick,strip(){setAtmIds(S);paintQuoteStrip();},set(s){S=s;live.sourceSeen=live.at=Date.now();},lot(v){LOT=v;},tradeLevels,nearHold,buysUntil,soldLine,waitsHtml,ideaText,view:()=>window.ApexTrade.view(),refresh:x=>window.ApexTrade.refresh(x)};')
    (w,doc,D,CE,()=>flags.stale,{now:()=>clock.ms},{getItem:()=>null,setItem(){}},{getItem:()=>null,setItem(){}},()=>1,()=>1,()=>({matches:false}),()=>({getPropertyValue:()=>'#123456'}),1,fn=>frames.push(fn),{});
  api.lot(65);
  return {...api,clock,sent,flags,w,frames,els,paint(){frames.splice(0).forEach(fn=>fn());}};
}
const conductor=x=>({policy:'pair',owner:null,refused:[],refused_n:0,parallel:[],...x});
const flat=(x={})=>({now:'2026-12-24 11:00:00',phase:'CTS',feed:'LIVE',champion:'conductor',spot:25000,pos:null,trades:[],book:{acct:{day_rs:0,wins:0,losses:0}},conductor:conductor(),voice:{},blackout:{on:false},...x});
const P={key:'NIFTY|OPT|2026-12-29|25000|CE',strike:25000,rr:'CE',dir:1,expiry:'2026-12-29',lots:2,qty:130,entry:100,last:100,best_prem:100,true_fill:true,fill_entry:101,fill_in:'sweep',buy_fee:40,
  t_in:1000,trigger_t:999.5,hold_s:10,time_in:'10:59:50',g:{delta:.5}};
const PB={...P,src:'apex_edge',source_instance:'apex_edge',premium_stop_pct:10,premium_target_pct:20};
const OR={...P,src:'spot_orb45',source_instance:'spot_orb45',hard_stop_pct:10,lock_pct:18,on_spot:true,exit_plan:'source',spot_in:25000,stop_spot:24900,target_spot:25200};
const held=(p,x={})=>flat({pos:{...p,...(x.pos||{})},conductor:conductor({owner:p.src}),...x.s});

test('Pullback: stop 10 % under and target 20 % over the RULE price; money on the price the account paid, buy charge taken off',()=>{
  const g=page();g.set(held(PB,{pos:{last:110}}));const v=g.view();
  assert.equal(v.status,'held');near(v.stop,90);assert.equal(v.stopKind,'option');near(v.target,120);assert.equal(v.near,null);
  near(v.netRs,110*130-101*130-40);near(v.netPct,(110*130-101*130-40)/(101*130)*100);      // K3-9: over the price paid, as the engine and the receipt count it
 assert.equal(v.paid,101);assert.equal(v.units,130);
  assert.equal(v.name,g.w.ApexBooks.name('apex_edge'));assert.equal(v.fill,1000);assert.equal(v.state,'live');
});
test('NEAR STOP on the option stop: on within 4 % of the entry price, when the voice says it (K3-12); off only after a second beyond 5.6 %',()=>{
  const g=page(),at=px=>{g.set(held(PB,{pos:{last:px}}));return g.refresh().near;};
  assert.equal(at(94.1),null);assert.equal(at(94),'stop');assert.equal(at(95),'stop');assert.equal(at(96),'stop');
  g.clock.ms+=1100;assert.equal(at(96),null);assert.equal(at(119),'target');
});
test('Opening range: the option stop, the Nifty stop and the locked floor; the one met first leads',()=>{
  const g=page();let v;
  g.set(held(OR));v=g.view();near(v.stop,90);assert.equal(v.stopKind,'option');near(v.niftyToStop,100);near(v.niftyToTarget,200);near(v.floorArms,118);assert.equal(v.target,null);
  g.set(held(OR,{pos:{last:100},s:{spot:24910}}));v=g.refresh();                                  // ten Nifty points left x 0.5 = 5 rupees
  assert.equal(v.stopKind,'nifty');assert.equal(v.stopEst,true);near(v.stop,95);assert.equal(v.near,'stop');
  g.set(held(OR,{pos:{last:128,best_prem:130,lock_armed:true,lock_floor:117}}));v=g.refresh();
  assert.equal(v.stopKind,'floor');near(v.stop,117);near(v.floor,117);assert.equal(v.floorArms,null);
});
test('a put mirrors the call on Nifty',()=>{
  const g=page();g.set(held({...OR,rr:'PE',dir:-1,key:OR.key.replace('CE','PE'),stop_spot:25100,target_spot:24800,g:{delta:-.5}},{s:{spot:25090}}));
  const v=g.view();near(v.niftyToStop,10);assert.equal(v.stopKind,'nifty');assert.equal(v.near,'stop');near(v.niftyToTarget,290);assert.equal(v.delta,-.5);
});
test('exit clock uses the earlier of session flatten and exact purchase plus hold limit, even on stale repaints',()=>{
  const g=page(),start=Date.parse('2026-12-24T10:59:50+05:30')/1000;
  g.set(held(PB,{pos:{t_in:start,max_hold_s:1800,time_exit:'15:00'}}));
  assert.equal(g.refresh().deadline,start+1800);
  g.clock.ms+=220000;g.flags.stale=true;assert.equal(g.refresh().deadline,start+1800);
  g.set(held(PB,{pos:{t_in:start,max_hold_s:1800,time_exit:'11:02'}}));
  assert.equal(g.refresh().deadline,start+130);
});
test('unknown buy charge: no invented result',()=>{const g=page();g.set(held(PB,{pos:{buy_fee:null,last:110}}));assert.equal(g.view().netRs,null);});
test('old price: the figures stay with their age, paused then old, and never NEAR; a new purchase inherits nothing',()=>{
  const g=page();g.set(held(PB,{pos:{last:92}}));assert.equal(g.refresh().near,'stop');
  g.set(held(PB,{pos:{last:92,mark_stale:true}}));g.clock.ms+=5000;let v=g.refresh();assert.equal(v.state,'paused');assert.equal(v.near,null);near(v.now,92);assert.equal(v.ageMs,5000);
  g.clock.ms+=61000;v=g.refresh();assert.equal(v.state,'old');near(v.now,92);g.clock.ms+=500;assert.equal(g.view().ageMs,66500);
  g.set(held({...PB,t_in:2000,trigger_t:1999},{pos:{last:null,mark_stale:true}}));v=g.refresh();assert.notEqual(v.now,92);assert.equal(v.ageMs,null);
});
test('range includes inter-paint prints, ignores stale and unrelated legs, resets at re-entry',()=>{
  const g=page(),s=held(PB,{pos:{peak_pts:9,worst_pts:-6}});
  g.set(s);let v=g.refresh();assert.equal(v.premiumHigh,109);assert.equal(v.premiumLow,94);
  g.w.ApexTrade.observe(s.pos,115.5);g.w.ApexTrade.observe(s.pos,88.15);
  g.w.ApexTrade.observe({...s.pos},10);g.w.ApexTrade.observe(s.pos,0);
  g.flags.stale=true;g.w.ApexTrade.observe(s.pos,200);v=g.refresh(210);
  near(v.premiumHigh,115.5);near(v.premiumLow,88.15);
  g.flags.stale=false;g.set(held(PB,{pos:{t_in:1080}}));v=g.refresh();
  near(v.premiumHigh,100);near(v.premiumLow,100);
});
test('the held card carries a real zero, nonzero odds and the checked entry probabilities',()=>{
  const g=page();
  for(const p_show of [0,63]){
    const chips_checked={chips:[['touch',75],['target',65],['stop',22]],n:57};
    g.set(held(PB,{pos:{win_chance:{p_show},conviction:{chips_checked}}}));
    const v=g.refresh();assert.equal(v.chance.p_show,p_show);
    assert.deepEqual(v.entryRace,{touch:75,target:65,stop:22,n:57,guide:false});
  }
});
const packet=(id,px,age=1)=>[id,px,px-.1,px+.1,65,65,10,20,age];
test('one trailing paint keeps every received high and low. No pre-purchase, old or cross-fill quote leaks',()=>{
  const g=page(),p={...PB,id:3};
  g.register(3,p.key);g.onTick(packet(3,199));g.set(held(p));assert.equal(g.refresh().now,100);
  g.clock.ms+=30;g.onTick(packet(3,124));g.onTick(packet(3,91));g.onTick(packet(3,107));
  assert.equal(g.frames.length,1);g.paint();const v=g.view();
  assert.equal(g.w.bandPrice,107);assert.equal(v.now,107);assert.equal(v.premiumHigh,124);assert.equal(v.premiumLow,91);
  near(v.bid,106.9);near(v.ask,107.1);assert.equal(v.ageMs,1);
  g.clock.ms+=20;g.onTick(packet(3,108));g.paint();assert.equal(g.view().now,108);
  g.clock.ms+=10;g.onTick([3,109,110,109,65,65,10,20,1]);g.paint();assert.equal(g.view().ask,null);
  g.clock.ms+=100;g.set(held({...p,last:111}));assert.equal(g.refresh().now,111);
  g.onTick(packet(3,15,6000));g.onTick(packet(3,170),g.clock.ms-5000);g.onTick(packet(3,0));
  g.register(3,p.key.replace('CE','PE'));g.onTick(packet(3,900));assert.equal(g.frames.length,0);
  g.register(3,p.key);g.clock.ms+=50;g.onTick(packet(3,116));g.set(flat());g.refresh();
  g.set(held({...p,t_in:2000,last:101}));g.refresh();g.paint();
  assert.equal(g.view().now,101);assert.equal(g.view().premiumHigh,101);assert.equal(g.view().premiumLow,100);
  assert.equal(g.view().bid,null);
});
test('direct held quotes respect the exact fill, crossed markets and feed recovery',()=>{
  const g=page(),log=[],id=3,p={...PB,id,t_in:g.clock.ms/1000-5};
  g.w.ApexLiveCard={quote:(...args)=>log.push(args)};
  g.register(id,p.key);
  const state=(x={},feed='LIVE')=>{
    g.set(held(p,{pos:x,s:{mode:'live',feed,published_s:g.clock.ms/1000,w0:p.expiry,heroes:[]}}));
    return g.refresh();
  };
  const start=state();
  g.clock.ms+=30;g.onTick([id,109,110,109,65,65,10,20,1]);
  assert.deepEqual(log,[[start.key,109,null,null,g.clock.ms-1]]);
  assert.equal(g.w.ApexTrade.quotePending(start.key,g.clock.ms-1),true);
  assert.equal(g.w.ApexTrade.quotePending(start.key,g.clock.ms-2),false);
  g.paint();assert.equal(g.view().ask,null);assert.equal(g.view().now,109);
  assert.equal(g.w.ApexTrade.quotePending(start.key,g.clock.ms-1),false);
  for(const [x,feed] of [[{},'RECONNECTING'],[{mark_stale:true},'LIVE'],[{unresolved:true},'LIVE']]){
    g.clock.ms+=100;assert.equal(state(x,feed).state,'paused');
    g.clock.ms+=10;g.onTick(packet(id,200));
    assert.equal(log.length,1);assert.equal(g.frames.length,0);
    g.clock.ms+=10;assert.equal(state().premiumHigh,109);
  }
  g.clock.ms+=20;g.onTick(packet(id,116));g.paint();
  assert.equal(g.view().now,116);assert.equal(log.length,2);
  g.clock.ms+=100;
  const fresh=state({t_in:g.clock.ms/1000,last:102});
  assert.notEqual(start.key,fresh.key);
  g.clock.ms+=20;g.onTick(packet(id,198,50));    // Older than this purchase but newer than the last quote.
  assert.equal(g.frames.length,0);assert.equal(log.length,2);assert.equal(g.refresh().premiumHigh,102);
  g.onTick(packet(id,103));assert.equal(log[2][0],fresh.key);assert.equal(log[2][1],103);
});
test('off-band unchanged marks do not renew or overwrite a fresh quote. A new mark or a time-stamped sample wins',()=>{
  const g=page(),p={...PB,id:3,t_in:g.clock.ms/1000-5};
  g.register(3,p.key);
  const state=(last,heroes=[])=>{
    g.set(held(p,{pos:{last},s:{mode:'live',published_s:g.clock.ms/1000,w0:p.expiry,heroes}}));
    return g.refresh();
  };
  state(100);
  g.clock.ms+=100;g.onTick(packet(3,132));g.paint();
  g.clock.ms+=50;const repeat=state(100);
  assert.equal(repeat.now,132);assert.equal(repeat.ageMs,51);
  near(repeat.bid,131.9);near(repeat.ask,132.1);
  g.clock.ms+=50;const newer=state(124);assert.equal(newer.now,124);
  assert.equal(newer.bid,null);assert.equal(newer.ask,null);
  g.clock.ms+=50;g.onTick(packet(3,128));g.paint();
  g.clock.ms+=50;assert.equal(state(124,[{...p,age_s:0}]).now,124);
  g.clock.ms+=50;assert.equal(state(124).now,124);
  g.clock.ms+=50;g.onTick(packet(3,111));g.paint();
  g.clock.ms+=4501;assert.equal(state(124).now,124);
});
test('a publication arriving mid-frame uses exact fill and mark authority before and after model refresh',()=>{
  for(const [age_s,change,expectPending,price] of [[.25,{},true,132],[0,{},false,124],[.25,{t_in:999999999},false,124]]){
    const g=page(),p={...PB,id:3,t_in:g.clock.ms/1000-5};
    const publish=(value,x={})=>g.set(held({...p,...x,last:value},{s:{
      mode:'live',published_s:g.clock.ms/1000,w0:p.expiry,heroes:[{...p,age_s}]}}));
    g.register(3,p.key);publish(100);const prior=g.refresh();
    g.clock.ms+=20;g.onTick(packet(3,132));const at=g.clock.ms-1;
    assert.equal(g.w.ApexTrade.publicationPending(),false);
    g.clock.ms+=5;publish(124,change);
    assert.equal(g.w.ApexTrade.publicationPending(),true);
    assert.equal(g.w.ApexTrade.quotePending(prior.key,at),expectPending);
    assert.equal(g.refresh().now,price);assert.equal(g.w.ApexTrade.publicationPending(),false);
    g.paint();assert.equal(g.view().now,price);
  }
});
test('one frame caches only publication fields and dates high/low to their actual packets',()=>{
  const g=page(),p={...PB,id:3,win_chance:{p_show:56}};
  g.register(3,p.key);g.set(held(p));const start=g.refresh();
  g.clock.ms+=20;g.onTick(packet(3,120));const highAt=(g.clock.ms-1)/1000;
  g.clock.ms+=5;g.onTick(packet(3,89));const lowAt=(g.clock.ms-1)/1000;
  g.clock.ms+=5;g.onTick(packet(3,108));g.onTick(packet(3,177,1.125)); // out of order by 125 microseconds
  assert.equal(g.frames.length,1);g.paint();
  const v=g.view();
  assert.deepEqual([v.now,v.premiumHigh,v.premiumLow,v.premiumHighAt,v.premiumLowAt],[108,120,89,highAt,lowAt]);
  for(const k of ['today','skipped','waits','chance'])assert.equal(v[k],start[k]);
  assert.deepEqual(v,g.refresh(),'price-only frame must equal a full model recomputation on its source state');
  g.clock.ms+=10;g.set(held({...p,win_chance:{p_show:45}}));assert.equal(g.refresh().chance.p_show,45);
});
test('quote strip displays futures LTP and ATM legs, rolls strike, shows quote age and excludes a stale basis',()=>{
  const g=page(),s=flat({atm:25000,spot_range:{age:0},w0:P.expiry,fut:24977,fut_ltp:25002});
  g.register(0,'NIFTY|SPOT');g.register(1,'NIFTY|FUT');g.register(2,P.key);g.register(3,P.key.replace('CE','PE'));
  g.set(s);g.strip();const label=id=>g.els[id].textContent;
  assert.equal(label('topFut'),'25,002.00');assert.equal(label('topFutInfo'),'Last known');
  [25000,25007,98,99].forEach((px,id)=>g.onTick(packet(id,px)));
  assert.equal(label('topFutInfo'),'+7.00 vs spot');assert.equal(label('topCE'),'98.00');assert.equal(label('topPE'),'99.00');
  assert.equal(label('topCEInfo'),'Bid 97.90 · Ask 98.10');assert.equal(label('topExpiry'),'Expires 29 Dec');
  g.clock.ms+=5100;g.set(s);g.strip();assert.match(label('topCEInfo'),/old/);assert.equal(label('topFutInfo'),'Last known');
  g.set({...s,spot:25050});g.strip();assert.equal(label('topCE'),'—');assert.equal(label('topPE'),'—');
});
test('sold: receipt of that trade, then flat with the same last trade; a new purchase removes it',()=>{
  const g=page();g.set(held(PB,{pos:{last:120}}));g.refresh();
  const t={...PB,exit:120,fill_exit:119.5,fill_out:'touch',net_rs:2300,fees_rs:120,pnl_rs:2600,pnl_pts:20,reason:'TARGET (premium +20 %)',time_out:'11:17:00',hold_s:1030,capital_after:102300};
  const s=flat({trades:[t],book:{trades:1,acct:{day_rs:2300,wins:1,losses:0}}});
  g.set(s);let v=g.refresh();assert.equal(v.status,'sold');assert.equal(v.receipt.text,'SOLD +₹2,300 · 25000 CALL · target reached · 17 min · best-price estimate');assert.equal(v.receipt.name,g.w.ApexBooks.name('apex_edge'));
  g.clock.ms+=61000;g.set({...s});v=g.refresh();assert.equal(v.status,'flat');assert(v.receipt);assert.deepEqual({...v.today},{rs:2300,won:1,lost:0});
  g.set({...held(OR),trades:[t]});assert.equal(g.refresh().receipt,null);
});
test('buys end at 14:45 for the pair, not at 15:30; a pause says so',()=>{
  const g=page();g.set(flat());assert.equal(g.view().buysUntil,'14:45');assert.equal(g.view().buysOpen,true);
  g.set(flat({now:'2026-12-24 09:16:00',entry_window:'09:25-14:45'}));assert.equal(g.refresh().buysFrom,'09:25');
  g.set(flat({now:'2026-12-24 09:25:00',entry_window:'09:25-14:45'}));assert.equal(g.refresh().buysFrom,null);
  g.set(flat({now:'2026-12-24 14:45:00'}));assert.equal(g.refresh().buysOpen,false);
  g.set(flat({blackout:{on:true,why:'data gap'}}));const v=g.refresh();assert.equal(v.buysOpen,false);assert.equal(v.state,'paused');assert.match(v.why,/data gap/);
});
test('what the two books wait for, and the skipped signals, in full names and without a code word',()=>{
  const g=page();g.set(flat({voice:{books:[{book:'apex_edge',state:'waiting',text:'needs 25 more points up.',points:25,side:'CE',used:null},{book:'spot_orb45',state:'waiting',text:'x',points:165,side:'CE',used:'PE'}],
    waits:[{src:'spot_orb45',side:'PE',points:12,used:true},{src:'spot_orb45',side:'CE',points:165,used:false}]},
    conductor:conductor({refused:[{time:'10:41:00',book:'apex_edge',side:'PE',strike:24900,why:'position open'}],refused_n:1})}));
  const v=g.refresh();assert.equal(v.skippedN,1);assert.equal(v.skipped[0].src,'apex_edge');
  const h=g.waitsHtml(v);for(const c of ['apex_edge','spot_orb45'])assert(h.includes(g.w.ApexBooks.name(c).replace(/'/g,'&#39;'))||h.includes(g.w.ApexBooks.name(c)),h);
  assert.match(h,/CALL · 25 points away/);assert.match(h,/CALL · 165 points away · PUT done today/);assert.match(h,/1 signal skipped/);assert.doesNotMatch(h,/apex_edge|spot_orb45/);
});
test('Ideas: the premium-continuation change of volatility is shown in points, without the tick judged on the wrong scale',()=>{
  const g=page();assert.equal(g.ideaText({name:'other',text:'IV -11.0'}),'IV -11.0');
  const t=g.ideaText({name:'continuation',text:'move ✓ IV ✗ IV -11.0'});assert.match(t,/volatility −0\.11 pts/);assert.doesNotMatch(t,/✗|-11/);
});
test('the event carries the view and is not sent twice for the same picture',()=>{
  const g=page();g.set(held(PB,{pos:{last:110}}));g.refresh();const k=g.sent.length;assert(k>0);assert.equal(g.sent.at(-1).type,'apex:trade');assert.equal(g.sent.at(-1).detail.status,'held');
  g.refresh();assert.equal(g.sent.length,k);
});
test('an old trade is cleared before the new publication is scored; the trade view is ready before the score',()=>{
  const b=cut('function installState(','function connectState('),i=k=>{const x=b.indexOf(k);assert(x>0,k);return x;};
  assert(i('syncTradePanels')<i('ApexTrade?.refresh')&&i('ApexTrade?.refresh')<i('ApexInsights.update'));
});
console.log(process.exitCode?'FAILED':'PASS',n,'cases');
