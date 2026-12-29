'use strict';
// 25 Dec night, the mender of page: what the testers K2 and K6 and the lists of docs/194 proved on app.js. Real functions of app.js,
// cut out by their own first lines, with constructed publications. Each case failed on the page of 20:15.
//   node tests/mend_page2_25dec.cjs
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const ST=path.join(__dirname,'../apex/static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n'),app=read('app.js');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i+a.length);A.ok(i>=0&&j>i,'missing '+a);return app.slice(i,j);};
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,7).join(' '));}};
const nil=x=>x===null||x===undefined,fmt=(x,d=2)=>nil(x)?'—':Number(x).toFixed(d);

// ---- the strip "Conductor books" (docs/194 rows 35, 105, 177, 62)
function strip(){
  const w={},target={dataset:{},hidden:true,innerHTML:''};
  new Function('window','document','prEsc','let S=null;'+cut('const REF_BOOK =','function refWhy(')+';window.setS=x=>{S=x;};')(w,{getElementById:()=>target},String);
  new Function('window',read('insight-model.js'))(w);
  return {w,target,P:w.ApexPeers};
}
const expiry='2026-12-24',srcBook='ts_c20_9y',peers=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
function snapshot(){
  const key='NIFTY|OPT|'+expiry+'|25000|CE';
  const pos={rr:'CE',key,expiry,strike:25000,qty:65,id:4,t_in:101,trigger_t:100.5,src:srcBook,source_instance:srcBook};
  const alignment={...pos,expected:peers,rows:peers.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null}))};
  return {pos,champion:'conductor',conductor:{policy:'summit',members:[srcBook,...peers].map(book=>({book})),features:[],alignment,src:srcBook},
    mode:'live',feed:'LIVE',health:{lag_s:0},now:'2026-12-23 10:10:10',atm:25000,w0:expiry,published_s:102};
}
test('rows 35 105 177 flat: the strip keeps its place and says "no trade on" in one line; nothing of the sold trade stays and nothing passes as verified',()=>{
  const {target,P}=strip(),s=snapshot();
  P.show(s);A.equal(target.dataset.state,'complete');A.equal(target.hidden,false);A.ok(P.matches(s));A.match(target.innerHTML,/In favour/);
  P.show({...s,pos:null,published_s:103});
  A.equal(target.hidden,false);A.equal(target.dataset.state,'inactive');A.equal(target.innerHTML,'<span>Live books · no trade on</span>');A.equal(P.matches(s),false);
});
test('rows 35 105 177 held but not comparable (data pause, closed, another account): one line "not compared now"; before any data "waiting for data"',()=>{
  const {w,target,P}=strip(),s=snapshot();
  for(const patch of [{blackout:{on:true}},{phase:'CLOSED'},{feed:'RECONNECTING'},{health:{lag_s:6}},{champion:'trial_entry'}]){
    P.show({...s,...patch});A.equal(target.hidden,false,JSON.stringify(patch));A.equal(target.innerHTML,'<span>Live books · not compared now</span>',JSON.stringify(patch));A.equal(target.dataset.state,'inactive');
  }
  P.hide();A.equal(target.innerHTML,'<span>Live books · waiting for data</span>');      // the page has no publication yet
  w.setS({...s,pos:null});P.hide();A.equal(target.innerHTML,'<span>Live books · no trade on</span>');
  w.setS(s);P.hide();A.equal(target.innerHTML,'<span>Live books · not compared now</span>');
});
test('rows 35 105 177 a pause never marks the one line as "PAUSED · as last read"; the kept comparison of the same purchase still is',()=>{
  const {target,P}=strip(),s=snapshot(),flat={...s,pos:null};
  P.show(flat);P.pause(flat);A.equal(target.dataset.state,'inactive');A.equal(target.innerHTML,'<span>Live books · no trade on</span>');
  P.show({...s,blackout:{on:true}});P.pause({...s,blackout:{on:true}});A.equal(target.dataset.state,'inactive');A.equal(target.innerHTML,'<span>Live books · not compared now</span>');
  P.show(s);P.pause(s);A.equal(target.dataset.state,'paused');A.match(target.innerHTML,/In favour/);A.equal(P.matches(s),false);
  P.pause({...s,pos:{...s.pos,t_in:140}});A.equal(target.dataset.state,'inactive');A.doesNotMatch(target.innerHTML,/In favour/);      // another purchase: nothing of the last one
});
test('row 62 a comparison that cannot be made says why, in the strip',()=>{
  const {w,target,P}=strip(),s=snapshot();
  P.show({...s,conductor:{...s.conductor,alignment:{...s.conductor.alignment,t_in:99}}});
  A.equal(target.dataset.state,'unavailable');A.equal(target.innerHTML,'<span>Live books · unavailable: the list is for another trade</span>');
  P.show({...s,conductor:{...s.conductor,alignment:null}});A.equal(target.innerHTML,'<span>Live books · unavailable: no list of books sent</span>');
  P.show({...s,conductor:{...s.conductor,members:[{book:srcBook}]}});A.equal(target.innerHTML,'<span>Live books · unavailable: the book list does not match</span>');
  delete w.ApexEvidence;P.show(s);A.equal(target.dataset.state,'unavailable');A.equal(target.innerHTML,'<span>Live books · Current positions unavailable</span>');
});

// ---- the laptop's line and the header light (K2-2, K2-3, docs/194 panels 10 and 246)
function health(){
  const els={},clock={ms:1e12};class D extends Date{static now(){return clock.ms;}}
  const $=id=>els[id]||(els[id]={textContent:'',className:'',hidden:false,title:''});
  const f=new Function('$','nil','fmt','put','Date',cut('function laptopAlert(','// ── T03 header')+';return {laptopAlert,renderHealth};')($,nil,fmt,(el,t)=>{el.textContent=t;},D);
  return {...f,els,clock};
}
const SLOW='LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.';
test('K2-2 the red line LAPTOP CLOCK IS SLOW comes below -1 s and goes only above -0.5 s: the real delays of 24 Dec 15:24 no longer switch it',()=>{
  const {laptopAlert:f}=health();
  A.equal(f({lag_s:-.9}),'');A.equal(f({lag_s:-1.1}),SLOW);A.equal(f({lag_s:-1}),SLOW);A.equal(f({lag_s:-.6}),SLOW);A.equal(f({lag_s:-.5}),'');A.equal(f({lag_s:-.9}),'');
  let changes=0,was='';for(let i=0;i<400;i++){const t=f({lag_s:[-1,-1.1,-1,-1.2,-1,-1,-1.6,-1.8][i%8]});if(t!==was){changes++;was=t;}}
  A.equal(changes,1);A.equal(was,SLOW);
  A.equal(f({}),'');A.equal(f({lag_s:-.9}),'');A.equal(f({lag_s:-1.4}),SLOW);A.equal(f(null),'');A.equal(f({lag_s:-.9}),'');      // an unknown delay says nothing and keeps nothing
});
test('K2-3 a score that is paused for the delay is said in the strip, with the score\'s own two limits (5 s to pause, 4.5 s to count again)',()=>{
  const {laptopAlert:f}=health(),late=/^SCORE PAUSED: prices look 5 s late or more\. /;
  A.equal(f({lag_s:4.9}),'');A.match(f({lag_s:5.2}),late);A.match(f({lag_s:4.8}),late);A.equal(f({lag_s:4.4}),'');A.equal(f({lag_s:4.8}),'');
  A.equal(f({lag_s:-4.9}),SLOW);A.equal(f({lag_s:-5.2}),SLOW.replace('SLOW.','SLOW, THE SCORE IS PAUSED.'));A.equal(f({lag_s:-4.8}),SLOW.replace('SLOW.','SLOW, THE SCORE IS PAUSED.'));A.equal(f({lag_s:-4.4}),SLOW);
  A.equal(f({on_battery:43,lag_s:-1.8}),'LAPTOP ON BATTERY · 43% left. Plug the charger in now. '+SLOW);
});
test('panels 10 246 RECORDER STOPPED, FROZEN and FEED SLOW MODE reach the header light, each after standing 5 s; counts that never go back stay in the fold',()=>{
  const h=health(),ok={ce_live:.97,pe_live:.96,frozen:[],lag_s:.4,feed_sync:1,rec_state:0,rec_dropped:0,rec_backlog:0,packet_errors:0};
  const at=(x,ms=0)=>{h.clock.ms+=ms;h.renderHealth({...ok,...x});return h.renderHealth.bad;};
  A.equal(at({}),'');
  A.equal(at({rec_state:-1}),'');A.equal(at({rec_state:-1},4000),'');A.equal(at({rec_state:-1},1100),'Recorder stopped');A.equal(h.els.dhealth.className,'dhealth bad');
  A.match(h.renderHealth.line,/RECORDER STOPPED/);A.equal(at({}),'');
  A.equal(at({frozen:['25000 CE 6 min']}),'');A.equal(at({frozen:['25000 CE 6 min'],rec_state:-1},5100),'Frozen quotes');
  A.equal(at({}),'');A.equal(at({feed_sync:-1}),'');A.equal(at({feed_sync:-1},5100),'Feed slow mode');
  A.equal(at({}),'');A.equal(at({rec_dropped:3,packet_errors:2},9000),'');A.equal(h.els.dhealth.className,'dhealth bad');      // these stay red in the fold all day: not in the header
  h.renderHealth({...ok,rec_state:-1});h.clock.ms+=6000;h.renderHealth({...ok,rec_state:-1});h.renderHealth(null);A.equal(h.renderHealth.bad,'');
});
test('panels 10 246, K6-11 the 1 s timer turns the light red for these reasons and whenever the page says the data stands still',()=>{
  const dot={className:''},lat={textContent:''};let stale=false,S={feed:'LIVE'};const ages=[],rh={bad:''};let tick=null;
  let quotePaints=0,extraPaints=0;
  new Function('$','ages','S','renderHealth','isStale','fmt','setInterval','paintQuoteStrip','paintQuoteExtras',cut('setInterval(() => {\n  const el = $("lat"), dot = $("dot");','// D-103: data health'))
    (id=>id==='dot'?dot:lat,ages,S,rh,()=>stale,fmt,f=>{tick=f;},()=>{quotePaints++;},()=>{extraPaints++;});
  ages.push(40,60,50);tick();A.equal(dot.className,'live');
  ages.push(40,60,50);rh.bad='Recorder stopped';tick();A.equal(dot.className,'bad');
  tick();A.equal(dot.className,'bad');rh.bad='';tick();A.equal(dot.className,'warn');      // no prices this second
  ages.push(40);stale=true;tick();A.equal(dot.className,'bad');A.equal(ages.length,0);
  A.equal(quotePaints,5);A.equal(extraPaints,5);
});

// ---- the word beside the light (K2-5, K6-12, K2-10, panels 10 and 246)
function word(s,{stale=false,sick='',line='',was='—'}={}){
  const feed={textContent:was,title:'',classList:{gap:null,toggle(k,v){this[k]=v;}}};
  new Function('s','$','put','nil','fmt','isStale','renderHealth',cut('  const bo = s.blackout || {};','  updateDayRange();'))
    (s,()=>feed,(el,t)=>{el.textContent=t;},nil,fmt,()=>stale,{bad:sick,line});
  return {text:feed.textContent,red:feed.classList.gap,title:feed.title};
}
test('K6-12 before 09:15 a data pause is no fault: "Live", not red, and nothing that comes and goes',()=>{
  A.deepEqual(word({feed:'LIVE',phase:'PRE',blackout:{on:true,resume_in:8}}),{text:'Live',red:false,title:'Live · buys paused: data gap'});
  const w=word({feed:'LIVE',phase:'CTS',blackout:{on:true,resume_in:12}});A.equal(w.text,'Live · paused 12 s');A.equal(w.red,true);
});
test('K2-5 while the data stands still one place writes the word: "No new data" is not written over twice a second',()=>{
  A.equal(word({feed:'LIVE',phase:'CTS',blackout:{on:true,resume_in:12}},{stale:true,was:'No new data'}).text,'No new data');
  A.equal(word({feed:'LIVE',phase:'CTS'},{was:'No new data'}).text,'Live');
});
test('K2-10 after the close a feed that still runs is "Session over", not "Live" beside "closed"',()=>{
  A.equal(word({feed:'LIVE',phase:'CLOSED'}).text,'Session over');A.equal(word({feed:'LIVE',phase:'CLOSED'}).red,false);A.equal(word({feed:'DONE',phase:'CLOSED'}).text,'Session over');
});
test('panels 10 246 a stopped recorder, frozen quotes or the slow feed mode stand in the place of "Live", in red, with the whole line as tooltip',()=>{
  const w=word({feed:'LIVE',phase:'CTS'},{sick:'Recorder stopped',line:'calls 97% · puts 96% trading · RECORDER STOPPED'});
  A.equal(w.text,'Recorder stopped');A.equal(w.red,true);A.equal(w.title,'Recorder stopped · calls 97% · puts 96% trading · RECORDER STOPPED');
  A.equal(word({feed:'RECONNECTING',phase:'CTS'},{sick:'Recorder stopped'}).text,'Reconnecting');      // only "Live" gives way
  A.equal(word({feed:'LIVE',phase:'CTS',blackout:{on:true}},{sick:'Frozen quotes'}).text,'Live · paused');
});

// ---- small ones
test('panel 222 a page that opens on a day without a spike writes "No spike yet today" under the table head',()=>{
  const els={},$=id=>els[id]||(els[id]={tb:{},querySelector(){return this.tb;}});
  const f=new Function('$','nil','fmt','sgn','tone','drawStraddle',cut('let swSig','function drawStraddle(')+';return renderStraddle;')($,nil,fmt,String,()=>'',()=>{});
  f({atm:25000,straddle_watch:{K:25000,since:'09:20',px:300,open_px:310,legs:{},state:'FLAT',drift_min:0,theta_min:0,chg5:0,excess:0,thr:5,spikes:[],shifts:[]}},0);
  A.match(els.swt.tb.hh||'',/No spike yet today/);
});
test('rows 60 96 a sold trade without a readable result: the line says how many are not counted (a book in sight, an account in the tooltip of its rule price)',()=>{
  const els={},$=id=>els[id]||(els[id]={dataset:{},tb:{},tHead:{},querySelector(){return this.tb;}});
  const f=new Function('$','nil','prEsc','tone','sinr','sinr2','inr2','sgn',cut('let tradesSig = "";','function renderBookRows(')+';return renderTrades;')($,nil,String,()=>'',x=>'Rs'+x,String,String,String);
  f({book:{trades:3,wins:1,pnl_rs:1200,pnl_pts:4,unreadable:1},trades:[]});A.match(els.tstats.innerHTML,/3 trades · <span class="down" title="[^"]+">1 not counted<\/span> · 1 won/);
  f({book:{trades:3,wins:1,pnl_rs:1200,pnl_pts:4},trades:[]});A.doesNotMatch(els.tstats.innerHTML,/not counted/);
  f({book:{trades:3,wins:1,pnl_rs:1200,pnl_pts:4,unreadable:2,acct:{wins:1,losses:1,day_rs:300,reconciled:true}},trades:[]});
  A.match(els.tstats.innerHTML,/title="[^"]*By the rules' prices, before charges: Rs1200, 2 trades not counted \(no readable result\)\."/);A.match(els.tstats.innerHTML,/>3 trades · 1 won · 1 lost/);
});
test('row 40 the forecaster\'s own orders are not printed; a lean is; the small row takes the first part of the reason',()=>{
  const {labWord,labFirst}=new Function(cut('const labWord =','function labPlain(p) {')+';return {labWord,labFirst};')();
  for(const x of ['HOLD','WATCH','PROTECT GAINS','UNDER PRESSURE','WAIT'])A.equal(labWord({word:x}),'');
  for(const x of ['CALLS FAVOURED','PUTS FAVOURED','TILT TO CALLS','HOLDING'])A.equal(labWord({word:x}),x);
  A.equal(labFirst({why:'In profit by 11.2. The 15-minute middle forecast is ₹240.6 (-1.1).'}),'In profit by 11.2');
  A.equal(labFirst({why:'No lean: up and down are about equally likely.'}),'No lean');A.equal(labFirst({}),'');A.equal(labWord(null),'');
});

// ---- a page that cannot keep up, a tab left open, a page opened while the engine is away (K6-7, K6-6, K2-1, K2-6)
test('K6-7 a persistent queue is never accepted as a clock adjustment, even after five seconds',()=>{
  const clock={ms:1e12};class D extends Date{static now(){return clock.ms;}}
  const live={},waited=new Function('live','Date','performance',cut('function localGateway() {','function connectState() {')+';return waited;')(live,D,{now:()=>clock.ms});
  const frame=late=>({gateway_time_s:clock.ms/1000-late});
  A.equal(waited(frame(.2)),false);A.equal(waited(frame(1.6)),false);A.equal(waited(frame(3.2)),true);A.equal(waited({hb:1}),false);A.equal(waited(frame(.3)),false);
  A.equal(waited(frame(3.2)),true);clock.ms+=4900;A.equal(waited(frame(3.2)),true);clock.ms+=200;A.equal(waited(frame(3.2)),true);A.equal(waited(frame(3.4)),true);
  clock.ms+=40000;A.equal(waited(frame(39.9)),true);A.equal(waited(frame(.4)),false);
});
test('K6-6 after a connection a tab left open from an older version loads the page again; the same version, the test server and an unstamped page do not',()=>{
  const then=v=>({then(f){const r=f(v);return r&&typeof r.then==='function'?r:then(r);},catch(){return this;}});
  const run=(own,served,ok=true)=>{let loads=0,asked=0;
    new Function('$','fetch','location',cut('function newerPage() {','// A slow page')+';newerPage();')
      (()=>({textContent:own}),()=>{asked++;return then({ok,json:()=>then({label:served})});},{reload(){loads++;}});return [asked,loads];};
  A.deepEqual(run('build 3fa9c2d1 · 24 Dec 21:00','77aa01bc · 25 Dec 22:10'),[1,1]);
  A.deepEqual(run('build 77aa01bc · 25 Dec 22:10','77aa01bc · 25 Dec 22:10'),[1,0]);
  A.deepEqual(run('build unknown','77aa01bc · 25 Dec 22:10'),[0,0]);A.deepEqual(run('test server · flat','test server'),[0,0]);
  A.deepEqual(run('build 3fa9c2d1 · 24 Dec 21:00','77aa01bc · 25 Dec 22:10',false),[1,0]);
  A.match(app,/live\.open = live\.everOpen = true; newerPage\(\); \};/);
});
test('K2-1 a page opened while the engine is away takes the last publication of the day, marked as standing still; every later old one is refused as before',()=>{
  const mk=()=>{const clock={ms:3e12},els={};let stale=false,drawn=0;class D extends Date{static now(){return clock.ms;}}
    const $=id=>els[id]||(els[id]={textContent:'',title:'',hidden:false,dataset:{}});
    const doc={body:{classList:{toggle:(k,v)=>{stale=v;},contains:()=>stale}}},w={ApexPeers:{hide(){},pause(){},show(){}},ApexInsights:{update(){},pause(){},checkAge(){}}};
    const c=new Function('window','document','Date','$','nil','fmt','render','performance','let S=null;'+cut('const live = { at:','setInterval(checkStale,')+'return {installState,seen:()=>S};')
      (w,doc,D,$,nil,fmt,()=>{drawn++;},{now:()=>clock.ms});
    return {c,els,drawn:()=>drawn,stale:()=>stale};};
  const pub=(t,g)=>({now:'2026-12-24 12:17:15',mode:'live',feed:'LIVE',phase:'CTS',published_s:t,gateway_time_s:g,pos:{key:'NIFTY|OPT|2026-12-29|25000|PE'}});
  let p=mk();p.c.installState(pub(1000,2800));A.equal(p.drawn(),1);A.equal(p.c.seen().published_s,1000);A.equal(p.stale(),true);A.match(p.els.stale.textContent,/SOURCE STALE/);
  p.c.installState(pub(1001,2801));A.equal(p.drawn(),1);A.equal(p.c.seen().published_s,1000);A.equal(p.stale(),true);      // not the first any more: refused
  p.c.installState(pub(2802,2802.3));A.equal(p.drawn(),2);A.equal(p.stale(),false);
  p=mk();p.c.installState(pub(1000,1000+13*3600));A.equal(p.drawn(),0);A.equal(p.c.seen(),null);                            // yesterday's: never
  p=mk();p.c.installState(pub(1000,999));A.equal(p.drawn(),0);                                                             // a clock that ran back: never
});
test('K2-6 after every connection of the price stream the list of options is read again',()=>{
  let ws,loads=0,retried='';
  const api=new Function('WebSocket','location','loadInstruments','retry',
    'let REGV=7,loading=false,tickDown=false;const tries={ticks:3},tickQ=[{v:7}];'+cut('function tickSampleAt(', 'function onTick(')+
    'return {connectTicks,info:()=>[REGV,tries.ticks,tickQ.length,tickDown]};')
    (class {constructor(){ws=this;}},{host:'local.invalid'},()=>{loads++;return {finally(){}};},name=>{retried=name;});
  api.connectTicks();ws.onopen();A.deepEqual(api.info(),[-2,0,0,false]);
  ws.onmessage({data:JSON.stringify({v:7,r:[[1,230]]})});A.equal(loads,1);A.deepEqual(api.info(),[-2,0,1,false]);
  ws.onclose();A.equal(retried,'ticks');A.deepEqual(api.info(),[-2,0,1,true]);
  api.connectTicks();ws.onopen();A.deepEqual(api.info(),[-2,0,0,true]);
});

// ---- the trade's own figures (K6-15, K2-9), with the functions of tests/trade_view_25dec.cjs
const src=fs.readFileSync(path.join(__dirname,'trade_view_25dec.cjs'),'utf8'),cutAt="test('Pullback: stop 10 %";A.ok(src.indexOf(cutAt)>0);
const {page,flat,held,PB,near}=new Function('require','__dirname',src.slice(0,src.indexOf(cutAt)).replace("'use strict';","")+';return {page,flat,held,PB,near}')(require,__dirname);
const sale=x=>({...PB,fill_out:'touch',reason:'TIME (15 min)',time_out:'11:17:00',hold_s:1030,...x});
test('K6-15 a trade that never paid its charges has no "best" after the sale either; one that did keeps it',()=>{
  let g=page();g.set(held(PB,{pos:{last:101.2,best_prem:101.2}}));A.equal(g.refresh().bestRs,null);
  g.set(flat({trades:[sale({exit:100.4,fill_exit:100.3,net_rs:-211,fees_rs:120,pnl_rs:52,pnl_pts:.4,peak_pts:1.2,capital_after:99789})],book:{trades:1,acct:{day_rs:-211,wins:0,losses:1}}}));
  let v=g.refresh();A.equal(v.status,'sold');A.equal(v.receipt.bestRs,null);A.equal(v.receipt.backRs,null);
  g=page();g.set(held(PB,{pos:{last:120,best_prem:120}}));g.refresh();
  g.set(flat({trades:[sale({exit:118,fill_exit:117.5,net_rs:2025,fees_rs:120,pnl_rs:2340,pnl_pts:18,peak_pts:20,capital_after:102025})],book:{trades:1,acct:{day_rs:2025,wins:1,losses:0}}}));
  v=g.refresh();near(v.receipt.bestRs,(120-101)*130-120);near(v.receipt.backRs,(120-101)*130-120-2025);
});
test('K2-9 a page opened inside a data pause knows how old the price is: not "OLD" without a time',()=>{
  const g=page();g.set(held(PB,{pos:{last:110,mark_stale:true},s:{blackout:{on:true}}}));const v=g.refresh();
  A.equal(v.state,'paused');near(v.now,110);A.ok(Number.isFinite(v.at),'no time for the price');A.ok(Number.isFinite(v.ageMs));
});
test('K2-22 the card says a pause in words, not in the engine\'s own ("feed stale: futures quote 346 s old" stood there at 09:15 on 10 of 13 days)',()=>{
  const why=(w,trade)=>{const g=page();g.set(trade?held(PB,{pos:{last:110,mark_stale:true},s:{blackout:{on:true,why:w}}}):flat({blackout:{on:true,why:w}}));return g.refresh().why;};
  for(const t of [false,true]){
    A.equal(why('feed stale: futures quote 346 s old',t),'waiting for fresh futures prices');
    A.equal(why('feed silent: no quote on any instrument for 12 s',t),'prices are stopped or just back');A.equal(why('feed not live',t),'prices are stopped or just back');
    A.equal(why('engine paused 14 s',t),'the engine stood still for a moment');A.equal(why('implausible futures jump to 28195.0',t),'a price that cannot be right');
    A.equal(why(undefined,t),'data gap');A.equal(why('data gap',t),'data gap');
  }
});
// ---- second batch (22:50): the header's two new figures, the row "if Nifty moves", the short laptop note, the font link
const html=read('index.html'),css=read('style.css').replace(/\/\*[\s\S]*?\*\//g,''),folds=read('folds.js');
test('panel 235 the futures\' high and low of the day stand in the header: the same two figures as in the fold, named as the futures\'',()=>{
  const run=S=>{const els={},$=id=>els[id]||(els[id]={textContent:'',innerHTML:'',dataset:{}});
    new Function('$','nil','fmt','put','setHTML','idOf','last','S',cut('let futHi = null, futLo = null;','\n}\n')+'\n}\nupdateDayRange();')($,nil,fmt,(el,t)=>{el.textContent=t;},(el,h)=>{el.innerHTML=h;},()=>-1,{},S);return els;};
  let e=run({day:'2026-12-24',fut_hi:25479.3,fut_lo:25347.1});
  A.equal(e.topFutRange.textContent,'H 25479.30 · L 25347.10');A.match(e.dayrange.textContent,/^H 25479\.30\s+·\s+L 25347\.10$/);
  e=run({day:'2026-12-24'});A.equal(e.topFutRange.textContent,'H — · L —');           // before the first futures price of the day: nothing, no made-up figure
  // a page left open overnight: the new day starts empty, yesterday's high and low do not stay in the header
  const els={},$=id=>els[id]||(els[id]={textContent:'',innerHTML:'',dataset:{}}),st={S:{day:'2026-12-24',fut_hi:25479.3,fut_lo:25347.1}};
  const two=new Function('$','nil','fmt','put','setHTML','idOf','last','st',cut('let futHi = null, futLo = null;','\n}\n').replace(/\bS\b/g,'st.S')+'\n}\nreturn updateDayRange;')($,nil,fmt,(el,t)=>{el.textContent=t;},(el,h)=>{el.innerHTML=h;},()=>-1,{},st);
  two();A.match(els.topFutRange.textContent,/H 25479\.30 · L 25347\.10/);st.S={day:'2026-12-25'};two();A.equal(els.topFutRange.textContent,'H — · L —');
});
test('29 Dec the line under the Nifty figure is the index\'s own high and low, from the feed; empty until the feed has them',()=>{
  const els={},$=id=>els[id]||(els[id]={textContent:'',innerHTML:'',dataset:{}}),st={S:{mode:'live',phase:'CTS',day:'2026-12-24',fut_hi:25479.3,fut_lo:25347.1}},quotes={};
  const mk=tail=>new Function('$','nil','fmt','put','setHTML','idOf','last','st','quotes','recentQuote','REGV',cut('let futHi = null, futLo = null;','\n}\n').replace(/\bS\b/g,'st.S')+'\n}\n'+tail+'return updateDayRange;')($,nil,fmt,(el,t)=>{el.textContent=t;},(el,h)=>{el.innerHTML=h;},k=>k==='NIFTY|SPOT'?3:-1,{},st,quotes,()=>true,10);
  mk('')();A.equal(els.hdrange.innerHTML,'');                                  // no figure from the feed yet: nothing, and never the futures'
  const two=mk('spotHi=25428.95;spotLo=25141.8;spotDay="2026-12-24";spotId=3;spotVersion=10;');two();A.equal(els.hdrange.innerHTML,'H 25428.95<span>L 25141.80</span>');
  quotes[3]={px:28000,spotDay:''};two();A.equal(els.hdrange.innerHTML,'H 25428.95<span>L 25141.80</span>'); // before the open
  quotes[3]={px:25440.1,spotDay:st.S.day};two();A.equal(els.hdrange.innerHTML,'H 25440.10<span>L 25141.80</span>');   // a newer spot price widens it at once
  st.S.day='2026-12-25';two();A.equal(els.hdrange.innerHTML,'');             // a new day: yesterday's do not stay
});
test('K2-18 a page opened before 09:15 takes the engine\'s high and low as they are: a price from before the open is not the day\'s high, and the header waits for the engine',()=>{
  const els={},$=id=>els[id]||(els[id]={textContent:'',innerHTML:'',dataset:{}}),st={S:{day:'2026-12-24'}},last={};
  const two=new Function('$','nil','fmt','put','setHTML','idOf','last','st',cut('let futHi = null, futLo = null;','\n}\n').replace(/\bS\b/g,'st.S')+'\n}\nreturn updateDayRange;')($,nil,fmt,(el,t)=>{el.textContent=t;},(el,h)=>{el.innerHTML=h;},()=>7,last,st);
  two();last[7]=28195;two();last[7]=25555;two();                              // 09:00: a stray price, then the pre-open's; the engine has no high and low of today yet
  A.equal(els.topFutRange.textContent,'H — · L —');A.equal((els.dayrange||{}).textContent||'','');      // nothing in the header, nothing in the fold
  st.S={day:'2026-12-24',fut_hi:25480.5,fut_lo:25461};last[7]=25470;two();    // 09:15: the engine's first, not 25,555
  A.equal(els.topFutRange.textContent,'H 25480.50 · L 25461.00');A.match(els.dayrange.textContent,/^H 25480\.50\s+·\s+L 25461\.00$/);
  last[7]=25490.2;two();A.match(els.topFutRange.textContent,/H 25490\.20 · L 25461\.00/);      // a new high between two publications shows at once
  st.S={day:'2026-12-24',fut_hi:25490.2,fut_lo:25461};last[7]=25475;two();A.match(els.topFutRange.textContent,/H 25490\.20 · L 25461\.00/);
});
test('K2-17 panels 235 3 the two small lines hang under their tiles and take no room in the header\'s line: no link has to give way to them, at any width',()=>{
  const head=html.slice(html.indexOf('<div class="bar-top">'),html.indexOf('id="strip"'));
  A.ok(!/hgive/.test(html)&&!/hgive|--hg\b/.test(css));                       // the two boxes that stood in the line (22:46) are gone
  A.match(head,/<div class="ht ht-spot[^>]*id="t-spot"[^>]*>\s*<span class="lbl">Nifty<\/span>\s*<b class="val" id="spot">[^<]*<\/b>\s*<span class="sub" id="spotsub"><\/span>\s*<span class="hunder" id="hdrange" title="Nifty futures[^"]*"><\/span>\s*<\/div>/);
  A.match(head,/<div class="ht ht-vix[^>]*id="t-vix" title="India VIX\.">\s*<span class="lbl">VIX<\/span>\s*<b class="val" id="vix">[^<]*<\/b>\s*<span class="sub" id="vixsub"><\/span>\s*<span class="hunder" id="vixchg"><\/span>\s*<\/div>\s*<nav class="jumps"/);
  A.match(css,/\.bar \.ht > \.hunder \{ position: absolute; left: 0; top: 50%; margin-top: 9px; white-space: nowrap;[^}]*font: 500 12px\/12px var\(--num\);/);
  A.match(css,/\.bar \.ht > \.hunder:empty \{ display: none; \}/);A.match(css,/\.bar-top > \* \{ flex: none; \}/);
  A.deepEqual([...css.matchAll(/\.bar-top > (\.[\w-]+)[^{,]*\{[^}]*\bflex:/g)].map(m=>m[1]),['.jumps']);      // only the links take the room that is left
  A.ok(![...css.matchAll(/@media[^{]*\{((?:[^{}]|\{[^{}]*\})*)\}/g)].some(m=>/hunder|hdrange|vixchg/.test(m[1])));      // there at every width
  A.match(css,/\.bar \.ht-vix \.sub[^{]*\{ display: none; \}/);A.equal((html.match(/id="dayrange"/g)||[]).length,1);
});
test('panel 3 K2-19 under the VIX figure: the word FEAR at the fear level; the change only against yesterday\'s close, never counted from this page\'s first reading',()=>{
  const f=new Function('nil','delta','sgn','H',cut('function vixBeside(','function renderHeader(')+';return vixBeside;')(nil,(v,r)=>nil(r)?'':`<b>${(v-r).toFixed(2)}</b>`,x=>(x>0?'+':'')+x.toFixed(2),{VIX_HOT:24});
  A.deepEqual(f(12.71,null,false),['','']);                                   // the engine sends no close yet: nothing, not "+0.01" since this page opened
  A.deepEqual(f(12.71,undefined,false),['','']);
  A.deepEqual(f(12.71,13.07,false),['<b>-0.36</b>','India VIX: -0.36 since yesterday\'s close.']);
  A.deepEqual(f(25.3,null,true),['<i>FEAR</i>','India VIX. FEAR: at or above 24.']);
  A.deepEqual(f(25.3,23.45,true),['<b>1.85</b><i>FEAR</i>','India VIX: +1.85 since yesterday\'s close. FEAR: at or above 24.']);
  A.deepEqual(f(null,13,true),['','']);
  A.match(app,/const \[vh, vt\] = vixBeside\(vix, s\.vix_prev, lv === 4\); setHTML\(vc, vh\);/);
});
test('K2-14 on an expiry day the expiring options end at 15:30: no red "Frozen quotes" for that; it still comes before that time, on other days, and so does a stopped recorder',()=>{
  const h=health(),ok={ce_live:.97,pe_live:.96,frozen:[],lag_s:.4,feed_sync:1,rec_state:0,rec_dropped:0,rec_backlog:0,packet_errors:0},fr={frozen:['25300 PE 2 min','25350 CE 2 min']};
  const two=(x,s)=>{h.renderHealth({...ok},s);h.renderHealth({...ok,...x},s);h.clock.ms+=6000;h.renderHealth({...ok,...x},s);return h.renderHealth.bad;};
  A.equal(two(fr,{now:'2026-12-29 15:32:35',expiry_close:'15:30'}),'');A.match(h.renderHealth.line,/FROZEN: 25300 PE 2 min, 25350 CE 2 min/);      // the fold still lists them
  A.equal(two(fr,{now:'2026-12-29 15:30:00',expiry_close:'15:30'}),'');
  A.equal(two(fr,{now:'2026-12-29 11:00:00',expiry_close:'15:30'}),'Frozen quotes');
  A.equal(two(fr,{now:'2026-12-28 15:32:35',expiry_close:null}),'Frozen quotes');A.equal(two(fr,undefined),'Frozen quotes');
  A.equal(two({...fr,rec_state:-1},{now:'2026-12-29 15:32:35',expiry_close:'15:30'}),'Recorder stopped');
  A.match(app,/\n  renderHealth\(s\.health, s\);\n/);
});
test('K2-11 in the closing auction the header calls the index an auction figure, and only then',()=>{
  const m=app.match(/\n  hdrNum\("spot", spot\);\n(?:  \/\/[^\n]*\n)*  put\(\$\("t-spot"\)\.querySelector\("\.lbl"\), ([^\n]*)\);\n/);A.ok(m,'the line after the index figure');
  const word=phase=>new Function('s','return '+m[1])({phase});
  A.equal(word('CAS-ENTRY'),'Nifty, auction');A.equal(word('CAS-MATCH'),'Nifty, auction');
  for(const p of ['PRE','CTS','POST','CLOSED',undefined,null])A.equal(word(p),'Nifty');
});
test('panel 175 the row "if Nifty moves": what the held option gains or loses against its bid now in 5 minutes, for each move; one line when no trade is on',()=>{
  const el={h:'',attrs:{},getAttribute(k){return this.attrs[k]??null;},setAttribute(k,v){this.attrs[k]=v;}};
  const mk=(LAB,holding=false)=>new Function('$','LAB','labHeld','labHolding','labPut','labAttr','labSgn','labRs','sinr','fmt',cut('function labIf(p) {','function labStrip(p) {')+';return labIf;')
    (()=>el,LAB,p=>p.held||null,()=>holding,(e,h)=>{e.h=h;},(e,k,v)=>e.setAttribute(k,v),(x,d=1)=>(x>=0?'+':'−')+Math.abs(x).toFixed(d),x=>'₹'+x,x=>(x>0?'+':x<0?'−':'')+'₹'+Math.round(Math.abs(x)),fmt);
  const row=[[231.1,-4.6],[236.22,-2.5],[241.4,-.4],[246.66,1.8],[251.98,4]],held={strike:25150,side:'CE',tag:'held',bid:241.65,whatif:{moves:[-20,-10,0,10,20],cells:[{h:60,row:[]},{h:300,row}]}};
  mk({})({options:[held],held:{qty:100}});
  A.equal(el.h,'<small>If Nifty moves · in 5 min</small><span>−20<b class="down">−₹1055</b></span><span>−10<b class="down">−₹543</b></span><span>flat<b class="down">−₹25</b></span><span>+10<b class="up">+₹501</b></span><span>+20<b class="up">+₹1033</b></span>');
  A.match(el.attrs.title,/25150 CALL \(100 units\).*bid now \(₹241\.65\).*charges are not/);
  mk({})({options:[{...held,tag:'buy'}]});A.equal(el.h,'<small>If Nifty moves</small><span>shown while a trade is on</span>');A.equal(el.attrs.title,'');
  mk({stale:'stopped'})({options:[held],held:{qty:100}});A.equal(el.h,'<small>If Nifty moves</small><span>no forecast now</span>');
  mk({},true)({options:[]});A.equal(el.h,'<small>If Nifty moves</small><span>no what-if for the held option right now</span>');
  A.match(app,/labTry\("labif", labIf, LAB\.p \|\| p \|\| \{\}\);/);A.match(html,/<div id="labif" class="lab-if"><\/div>/);
});
test('K2-3 the short form of the laptop\'s note (when the strip is full) keeps the line SCORE PAUSED',()=>{
  const line=folds.split('\n').find(x=>x.includes('laptop.dataset.short ='));A.ok(line);
  const run=t=>{const laptop={textContent:t,dataset:{}};new Function('laptop',line)(laptop);return laptop.dataset.short;};
  A.equal(run('SCORE PAUSED: prices look 5 s late or more. If that stays, the laptop clock is fast: in Windows Date & time settings, press Sync now.'),'SCORE PAUSED: prices look 5 s late or more.');
  A.equal(run('LAPTOP ON BATTERY · 43% left. Plug the charger in now. LAPTOP CLOCK IS SLOW, THE SCORE IS PAUSED. In Windows Date & time settings, press Sync now.'),'LAPTOP ON BATTERY · 43% left. LAPTOP CLOCK IS SLOW, THE SCORE IS PAUSED.');
});
test('K6-14 the outside font server cannot hold the page back: its style sheet no longer blocks the first drawing',()=>{
  A.match(html,/<link href="https:\/\/fonts\.googleapis\.com\/css2\?[^"]*" rel="stylesheet" media="print" onload="this\.media='all'">/);
  A.equal((html.match(/fonts\.googleapis\.com\/css2/g)||[]).length,1);
});
// ---- third batch (23:05): the faults of K4 and K5 for the page's own files
const cut2=(src,a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i+a.length);A.ok(i>=0&&j>i,'missing '+a);return src.slice(i,j);};
const cmt=read('commentary.js'),sideWord=rr=>rr==='CE'?'CALL':rr==='PE'?'PUT':rr||'';
function flash(e,kind,S){const el={hidden:true,innerHTML:'',className:''};
  new Function('$','S','window','sideWord','flashText','prEsc','sound','actx','setTimeout','clearTimeout',cut('function tradeFlash(e, kind) {','// ---- Sound:')+';tradeFlash(e0,k0);'.replace('e0','arguments[10]').replace('k0','arguments[11]'))
    (()=>el,S,{},sideWord,()=>({head:'X',main:'x',more:''}),String,true,{state:'running'},()=>0,()=>{},e,kind);return el.innerHTML;}
test('K5-11 the strip says an option holds up in words, and whether it is the held one; the engine\'s code words are gone',()=>{
  const e={t:'10:26:01',x:'25300 PE costs 98.1 at index 25334; it cost 90.3 here at 10:16. +6.1 more than decay allows'};
  A.equal(flash(e,'premium',{pos:{strike:25450,rr:'PE'}}),'<b>OPTION HOLDING UP</b><span>25300 PUT costs 98.1 now, 90.3 at 10:16, with Nifty at the same 25334</span><small>not your option · 10:26:01</small>');
  A.match(flash(e,'premium',{pos:{strike:25300,rr:'PE'}}),/<small>your option · 10:26:01<\/small>/);
  A.match(flash(e,'premium',{}),/<small>10:26:01<\/small>/);                                           // no trade on: no word about whose it is
  A.match(flash({t:'10:40:00',x:'25400 CE costs 120.0 at index 25390; it cost 111.5 here at 10:05 and the index has sat here since. +4.0 more than decay allows'},'premium',{}),
    /25400 CALL costs 120\.0 now, 111\.5 at 10:05, with Nifty at the same 25390 since then</);
  A.match(flash({t:'10:41:00',x:'a line in another form'},'premium',{}),/^<b>OPTION HOLDING UP<\/b><span>a line in another form<\/span>/);     // unknown form: the engine's own text, nothing invented
  A.ok(!app.includes('PREMIUM GROWING, INDEX AT THE SAME LEVEL'));
});
test('K5-17 K5-15 the events list: the tag "Holding up" fits its column, and CE and PE are written CALL and PUT',()=>{
  const ev={hh:''};
  new Function('$','window','prEsc','wholeRs','sideWord',cut('function renderTape(s) {','// 16 Dec (owner:')+';renderTape(arguments[5]);')
    (()=>ev,{},String,x=>x,sideWord,{events:[{k:'PREMIUM',t:'10:26:01',x:'25300 PE costs 98.1'},{k:'ENTRY',t:'10:00:02',x:'BUY 12 lots NIFTY 25450 PE @ 149.90'},{k:'DATA',t:'09:15:00'}]});
  A.match(ev.hh,/<span class="k">Holding up<\/span><span title="25300 PUT costs 98\.1">25300 PUT costs 98\.1<\/span>/);
  A.match(ev.hh,/<span class="k">Bought<\/span><span title="BUY 12 lots NIFTY 25450 PUT @ 149\.90">/);A.ok(!/\b(PE|CE)\b/.test(ev.hh));
});
test('K5-15 the trade band and the trigger text say CALL and PUT',()=>{
  A.match(app,/<span class="k">\$\{p\.strike\} \$\{sideWord\(p\.rr\)\}<\/span>/);
  A.match(app,/prEsc\(String\(ex\.thesis \|\| "No trigger description recorded\."\)\.replace\(\/\\b\(CE\|PE\)\\b\/g, sideWord\)\)/);
  A.equal('Entered Long 25450.0 PE'.replace(/\b(CE|PE)\b/g,sideWord),'Entered Long 25450.0 PUT');
});
test('K5-17 K4-1 the box LAST TRADE of the fold Remarks takes a second line instead of cutting "after charges" in the middle of a word',()=>{
  const r=/\.cmt-review \.cmt-review-rs \{([^}]*)\}/.exec(css);A.ok(r);A.ok(!/nowrap/.test(r[1]));A.match(r[1],/white-space: normal; text-wrap: balance;/);
});
test('K5-7 the remark row: the page\'s own words FOR and AGAINST, no alarm word; a remark stands its minute before a warning takes its place',()=>{
  const W=new Function(cut2(cmt,'const ONE_WORD','const bookSays')+';return ONE_WORD;')();
  A.deepEqual(W,{warning:'AGAINST',caution:'CAREFUL',lesson:'LESSON',praise:'FOR',confidence:'FOR',information:'NOTE'});
  const body=cut2(cmt,'function pickOne(','const fresh =');A.ok(body.indexOf('if (here && now - curAt < CMT.ONE_S) return here;')<body.indexOf('const warn ='));
});
test('K4-11 the time line of the fold Remarks gives its best with a unit, and the tooltip says from which price',()=>{
  A.match(cmt,/`best <b class="\$\{best > 0\.5 \? "up" : ""\}" title="Option points over the rule's entry price \$\{fmt\(p\.entry\)\}">\$\{sgn\(Math\.max\(best, p\.peak_pts \|\| 0\), 2\)\} pts<\/b> · now/);
});
test('K4-10 the chips under the fourteen heavyweights have a label; with no such stocks the box stays empty',()=>{
  const line=app.split('\n').filter(x=>/hw2/.test(x)&&!/^\s*\/\//.test(x)).join('\n'),box={hh:'x'};
  const run=eq=>{new Function('$','s','tone','sgn',line)(()=>box,{eq},x=>x>0?'up':x<0?'down':'',x=>(x>0?'+':'')+x);return box.hh;};
  A.equal(run([{sym:'HDFCBANK',wn:13.1,chg:.4},{sym:'FEDERALBNK',wb:6.56,chg:-.31},{sym:'BSE',wf:4.16,chg:1.2}]),
    '<small>Other bank and finance stocks · since the close</small><span>FEDERALBNK <b class="down">-0.31%</b></span><span>BSE <b class="up">+1.2%</b></span>');
  A.equal(run([{sym:'HDFCBANK',wn:13.1,chg:.4}]),'');A.match(css,/\.hw2 small \{ align-self: center; font: inherit; \}/);
});
test('K4-12 K4-9 the Nifty tooltip no longer names a champion book; the small red PUT of Day direction is lighter (contrast 4.6)',()=>{
  A.match(html,/id="t-spot" title="Nifty index \(spot\)\.">/);A.ok(!/champion book trades/.test(html));
  A.match(css,/\.sidenow\.sn-pe \{ --sn: #ff7266; background: var\(--down-tint\); \}/);
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases, the page after the testers');process.exit(bad?1:0);
