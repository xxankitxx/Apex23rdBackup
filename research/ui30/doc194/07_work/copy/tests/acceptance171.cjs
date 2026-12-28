'use strict';
// Offline generated fixtures only. Share pure constructors, never execute a
// sibling suite, create a real timer, open a connection or touch a tape.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,__dirname);
}
const {model,fakeDOM,data,pos,panel,packet,source,section,app}=helpers('dashboard_169',"test('AVWAP timing",
  'model,fakeDOM,data,pos,panel,packet,source,section,app');
const stream=helpers('screen171','async function run()', 'state,packet,browser');
const cases=[];
const test=(name,fn)=>cases.push({name,fn});
const trade=(extra={})=>{
  const s=data(102,{...pos,...extra});
  s.conductor.alignment={...s.pos,source_instance:pos.src,expected:['spot_orb45'],
    rows:[{book:'spot_orb45',instance:'spot_orb45',state:'for',rr:'CE',strike:25050}]};
  return s;
};
function ui(){
  const {get,document}=fakeDOM(),w=model();
  document.querySelectorAll=()=>[];
  document.body={classList:{contains:()=>false}};
  document.createElement=()=>({...get('detail'),open:false});
  get('liveJump').options=[];get('liveJump').add=()=>{};
  get('insFactors').appendChild=()=>{};get('insWatch').open=false;
  new Function('window','document','prEsc',section(app,'const REF_BOOK =','function refWhy('))(w,document,String);
  const pane=panel(w,document);
  let reply,frame;
  pane.load=(_s,_calc,fn)=>{reply=fn;};
  pane.paint=()=>{};
  w.DashboardHealth={report:(_s,f)=>{frame=f;}};
  new Function('window','document','Option',source('insights.js'))(w,document,function Option(){});
  return {get,w,read:()=>frame,update:w.ApexInsights.update,deliver:p=>{w.inject(p);reply(p);}};
}
function observer(s,config=()=>{}){
  const w=model(true);config(w);panel(w,fakeDOM().document);
  const m=w.ApexEvidence.create();
  m.next(data(100.75),'CE');
  const result=packet(w,m,s,m.next(s,'CE'));
  assert.equal(result.journal.entries.length,1);
  return result;
}
test('exact observer reply supplies the held pre-trigger record in the first paint',()=>{
  const d=ui(),s=trade(),p=observer(s);
  d.update(s);
  assert.equal(d.read().reviews[0].entry,undefined);
  d.deliver(p);
  assert.equal(d.read().sessionStamp,102);
  assert.equal(d.read().reviews[0].entry?.at,100.75);
  assert.match(d.get('insReadout').innerHTML,/Pre-trigger/);
  assert.match(d.get('insHistory').innerHTML,/Session observer/);
});
test('a richer current tab retains its grade and still gets a matching pre-trigger record',()=>{
  const d=ui(),s=trade(),p=observer(s,w=>{w.ApexStocks=()=>null;});
  d.update(s);
  const a=d.read().current;
  d.deliver(p);
  assert.equal(d.read().current,a);
  assert.equal(d.read().reviews[0].entry?.at,100.75);
});
test('wrong account and invalid lead cannot supply a held record',()=>{
  for(const corrupt of [p=>p.journal.scope+='trial_entry',p=>p.journal.entries[0][1].lead++]) {
    const d=ui(),s=trade(),p=observer(s);corrupt(p);d.update(s);d.deliver(p);
    assert.equal(d.read().reviews[0].entry,undefined);
  }
});
test('stale position or adjustment withdraws scores and peers until a fresh publication',()=>{
  for(const bad of [{stale:true},{adjustment:true}]) {
    const d=ui(),s=trade();d.update(s);
    assert.equal(d.get('peerBooks').dataset.state,'complete');
    assert.equal(d.read().current.score,85);
    d.update({...trade(bad),published_s:103});
    assert.equal(d.get('peerBooks').dataset.state,'inactive');assert.doesNotMatch(d.get('peerBooks').innerHTML,/In favour|Against|Source ·|verified/);      // docs/194 rows 35, 105, 177: one line, not an empty place
    assert.ok(d.get('insContent').hidden);
    assert.equal(d.read(),null);
    d.update({...s,published_s:104});
    assert.equal(d.read().current.score,85);
    assert.equal(d.get('peerBooks').dataset.state,'complete');
  }
});
test('stale mark with fresh peers keeps six readings, withdraws grade and reports the true render',()=>{
  const d=ui(),s=trade({mark_stale:true});d.update(s);
  assert.equal(d.get('peerBooks').dataset.state,'complete');
  const f=d.read(),w=d.w;
  assert.equal(f.current.score,null);
  const dom=fakeDOM(),get=dom.get;
  Object.assign(w,{addEventListener(){},PanelState:{set(){}},showHeldEvidence(){},syncTradePanels(){}});
  get('peerBooks').hidden=true;
  const names=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'];
  const titles=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Seller pressure · wing IV proxy'];
  const cells=f.current.rows.map((r,i)=>{
    get(names[i]).querySelector=k=>get(names[i]+k);
    get(names[i]+'summary span').textContent=titles[i];
    get(names[i]+'summary b').textContent=w.ApexEvidence.sig(r.value);
    const cell=get('cell'+i);
    cell.textContent=w.ApexEvidence.sig(r.points);
    cell.parentElement.querySelector=k=>get('cell'+i+k);
    get('cell'+i+'small').textContent=r.label;get('cell'+i+'span').textContent='—';
    return cell;
  });
  get('heldcard').querySelectorAll=()=>cells;
  const out=get('insReadout mark');
  out.querySelector=k=>get('combined '+k);
  for(const tag of ['small','b','strong'])
    out.querySelector(tag).textContent=d.get('insReadout').innerHTML.match(new RegExp('<'+tag+'[^>]*>([^<]+)'))[1];
  new Function('window','document','requestAnimationFrame','sessionStorage',source('dashboard-health.js'))(
    w,dom.document,fn=>fn(),{getItem:()=>null,setItem(){}});
  w.DashboardHealth.report(s,f);
  assert.match(get('proofBody').textContent,/text verified/);
  assert.match(get('proofBody').textContent,/six numeric 1\/1/);
  assert.match(get('proofBody').textContent,/qualified 0\/1/);
  assert.match(get('proofStatus').textContent,/six rows: no score, the held price is old/);
  out.querySelector('small').textContent='25000 CALL · Held · 975 units';   // wrong only in the missing stale mark
  dom.events.proofDetailstoggle();
  assert.match(get('proofBody').textContent,/text unavailable/);
});
test('a stale peer comparison cannot clear six local factors or earn agreement',()=>{
  const d=ui(),s=trade();s.conductor.alignment.stale=true;
  d.update(s);
  assert.equal(d.get('peerBooks').dataset.state,'unavailable');
  assert.equal(d.read().current.score,85);
  assert.equal(d.read().current.rows.filter(r=>r.quality>0).length,6);
  d.update({...trade(),published_s:103});
  assert.equal(d.get('peerBooks').dataset.state,'complete');
  assert.equal(d.read().current.score,85);
});
test('a delayed earlier trigger cannot supply the next trade or cross a blackout',()=>{
  const s=trade(),p=observer(s),d=ui();
  d.update(s);
  d.update({...trade({trigger_t:102.5,t_in:102.8}),published_s:103});
  d.deliver(p);
  assert.equal(d.read().reviews[0].entry,undefined);
  assert.equal(d.read().current.at,103);
  d.update({...s,published_s:104,blackout:{on:true}});
  d.deliver(p);
  assert.equal(d.read(),null);
  assert.equal(d.get('peerBooks').dataset.state,'inactive');assert.doesNotMatch(d.get('peerBooks').innerHTML,/In favour|Against|Source ·|verified/);      // docs/194 rows 35, 105, 177: one line, not an empty place
});
test('the four accounts cannot exchange entry journals',()=>{
  const s=trade(),p=observer(s);
  for(const champion of ['conductor','trial_summit','trial_entry','trial_plan_pressure']){
    const state={...s,champion},m=model().ApexEvidence.create();
    m.merge(state,p.journal);
    assert.equal(!!m.review(state)[0].entry,champion==='conductor');
  }
});
test('off-band CE and PE never inherit the ATM bid',()=>{
  for(const rr of ['CE','PE']){
    const s=trade({rr,key:pos.key.slice(0,-2)+rr});s.atm+=rr==='CE'?150:-150;
    s.heroes=s.heroes.filter(h=>h.strike!==s.pos.strike);
    const a=model().ApexEvidence.create().next(s,rr).current;
    assert.equal(a.strike,pos.strike);assert.equal(a.score,null);
    assert.match(a.rows[2].reason,/outside ATM/);
  }
});
test('a failed detail write leaves the atomic clock usable with explicitly unknown journal size',async()=>{
  const s=stream.state(),pack=stream.packet(s),b=stream.browser();
  Object.assign(pack.health,{bytes:null,detailLogged:false,detailFailures:1,failures:1});
  assert.equal((await b.send(s,pack))[2],'');
  const f=b.panel.choose(s,b.calc.next(s,'CE'),b.calc);
  assert.equal(f.sessionStamp,s.published_s);
  const w=model(),dom=fakeDOM();
  const js=source('session-panel.js').replace('window.SessionPanel={','window.health=Health;window.SessionPanel={');
  new Function('window','document',js)(w,dom.document);
  const html=w.health(pack.analysis,f,s);
  assert.match(html,/journal (size )?unknown/i);
  assert.doesNotMatch(html,/journal 0 /);
  const s2=stream.state(1),p2=stream.packet(s2);
  assert.equal((await b.send(s2,p2))[2],'');
  assert.equal(b.panel.choose(s2,b.calc.next(s2,'CE'),b.calc).sessionStamp,s2.published_s);
});
test('failed detail log cannot bypass startup clock, publication identity or session guards',async()=>{
  const s=stream.state(),b=stream.browser();
  for(const damage of [p=>p.tx+='wrong',p=>p.at++,p=>p.analysis.counts.last--,
      p=>p.day='2026-12-21',p=>p.build='0',p=>p.journal.scope+='another account']){
    const p=stream.packet(s);
    Object.assign(p.health,{starts:2,bytes:null,detailLogged:false,detailFailures:1,failures:1});
    damage(p);
    assert.ok((await b.send(s,p))[2]);
    assert.equal(b.ready.length,0);
  }
  const clean=stream.packet(s);
  Object.assign(clean.health,{starts:2,bytes:0,detailLogged:true,detailFailures:1,failures:1});
  assert.equal((await b.send(s,clean))[2],'');
  assert.equal(b.ready.length,1);
  assert.equal(b.panel.choose(s,b.calc.next(s,'CE'),b.calc).sessionStamp,s.published_s);
});
test('unknown bytes with ambiguous evidence rejected, exact same-clock recovery succeeds',async()=>{
  const s=stream.state(),b=stream.browser();
  for(const invalid of [{},{detailLogged:true,detailFailures:1},{detailLogged:false,detailFailures:0},
      {detailLogged:false,detailFailures:1.5},{detailLogged:false,detailFailures:true},
      {detailLogged:false,detailFailures:1,bytes:'0'}]){
    const p=stream.packet(s);Object.assign(p.health,{bytes:null,...invalid});
    assert.ok((await b.send(s,p))[2]);
    const clean=stream.packet(s);assert.equal((await b.send(s,clean))[2],'');
    assert.equal(b.panel.choose(s,b.calc.next(s,'CE'),b.calc).sessionStamp,s.published_s);
  }
});
(async()=>{
  let n=0;
  for(const {name,fn} of cases){
    try{await fn();console.log('PASS',name);n++;}
    catch(e){console.error('FAIL',name,e.message.slice(0,170),e.stack.split('\n').find(l=>l.includes('acceptance171.cjs')));}
  }
  console.log(n+'/'+cases.length+' acceptance cases');
  if(n!==cases.length)process.exitCode=1;
})();
