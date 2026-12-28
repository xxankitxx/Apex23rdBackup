'use strict';
// Dashboard-only source, generated publications, no gateways or wall clock needed.
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const src=name=>fs.readFileSync(path.join(__dirname,'../apex/static',name),'utf8');
const app=src('app.js'), w={}, target={dataset:{}};
new Function('window','document','prEsc',app.slice(app.indexOf('const REF_BOOK ='),app.indexOf('function refWhy(')))(
  w,{getElementById:()=>target},String);
new Function('window',src('insight-model.js'))(w);
const factor={value:85,quality:1,pending:false};
w.ApexLevels=()=>({structure:factor,anchor:factor});
w.ApexStocks=()=>factor;
w.ApexFlows=(_,rr,{strike})=>({position:factor,sellers:factor,
  flow:{...factor,strike,essential:true,bidQty:500,ready:true,flowProof:{v:1}}});
const expiry='2026-12-24',srcBook='ts_c20_9y', peers=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
function snapshot(rr='CE',champion='conductor'){
  const key='NIFTY|OPT|'+expiry+'|25000|'+rr;
  const pos={rr,key,expiry,strike:25000,qty:65,id:4,t_in:101,trigger_t:100.5,src:srcBook,source_instance:srcBook};
  const alignment={...pos,expected:peers,rows:peers.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null}))};
  const conductor={policy:'summit',members:[srcBook,...peers].map(book=>({book})),features:[],alignment,src:srcBook};
  return {pos,champion,conductor,mode:'live',feed:'LIVE',health:{lag_s:0},book:{capital:6500},lot_size:65,
    now:'2026-12-23 10:10:10',atm:25000,w0:expiry,published_s:102,
    heroes:[{rr,strike:25000,key,id:4,ask:100},{rr:rr==='CE'?'PE':'CE',strike:25000,id:5,ask:100}]};
}
let ran=0, failed=0;
function test(name,fn){
  ran++;
  try{fn();}catch(e){failed++;console.error(name,e.message);}
}
const current=s=>w.ApexEvidence.create().next(s,'CE').current;
// docs/194 rows 35, 105, 177 (25 Dec): with nothing to compare the strip no longer empties and vanishes. It keeps its place and says
// so in one line. Nothing of a comparison stands in it, and it can never pass as verified.
const quiet=()=>{assert.equal(target.hidden,false);assert.equal(target.dataset.state,'inactive');
  assert.match(target.innerHTML,/^<span>Live books · (no trade on|not compared now|waiting for data)<\/span>$/);};
for(const account of ['conductor','trial_summit','trial_plan_pressure','trial_entry']){
  for(const side of ['CE','PE']){
    const title=account+' '+side;
    test(title+' fresh',()=>assert.equal(current(snapshot(side,account)).score,85));
    for(const change of [{mark_stale:true},{id:5},{id:null},{id:true},{id:-1},{stale:true},{adjustment:true},
                          {t_in:103},{trigger_t:101.5},{source_instance:'trial_entry'}]){
      test(title+JSON.stringify(change),()=>{
        const s=snapshot(side,account);Object.assign(s.pos,change);
        const a=current(s);
        assert.equal(a.score,null);assert.equal(a.essential,false);assert.equal(a.flowProof,undefined);
        if(change.mark_stale){assert.equal(a.coverage,100);assert.match(a.text,/stale/i);}
      });
    }
    test(title+' duplicated row',()=>{
      const s=snapshot(side,account);s.heroes[1].id=4;
      assert.equal(current(s).score,null);
    });
    test(title+' old ID on pre-trigger frame',()=>{
      const s=snapshot(side,account),m=w.ApexEvidence.create();
      m.next({...s,pos:null,published_s:100,heroes:[{...s.heroes[0],id:8}]},side);
      assert.equal(m.next(s,side).reviews[0].entry,undefined);
    });
    test(title+' trigger frozen through stale and distinct fill',()=>{
      const s=snapshot(side,account),m=w.ApexEvidence.create();
      m.next({...s,pos:null,published_s:100},side);
      const held=m.next({...s,pos:{...s.pos,mark_stale:true}},side);
      assert.equal(held.current.score,null);assert.equal(held.reviews[0].entry.score,85);
      assert.equal(m.next({...s,published_s:103},side).current.score,85);
      const next={...s,published_s:105,pos:{...s.pos,t_in:104,trigger_t:103.7}};
      assert.equal(m.next(next,side).reviews[0].entry,undefined);
      if(account!=='conductor'){w.ApexPeers.show(s);quiet();}
    });
  }
}
for(const patch of [{feed:'CONNECTING'},{blackout:{on:true}},{phase:'CLOSED'},{health:{lag_s:null}},
                      {health:{lag_s:6}},{health:{lag_s:-5.1}}]){
  test('unavailable '+JSON.stringify(patch),()=>{
    const s=snapshot();w.ApexPeers.show(s);w.ApexPeers.show({...s,...patch});quiet();
  });
}
test('short-lived closed trade summary has no row id',()=>{
  const s=snapshot(),m=w.ApexEvidence.create(),{id,source_instance,...trade}=s.pos;
  m.next({...s,pos:null,published_s:100},'CE');
  const f=m.next({...s,pos:null,trades:[trade]},'CE');
  assert.equal(f.reviews[0].entry?.score,85);
});
test('missing strike cannot borrow the ATM',()=>{
  const s=snapshot();delete s.pos.strike;assert.equal(current(s).score,null);
});
test('account name cannot act as source',()=>{
  const s=snapshot();s.pos.src=s.pos.source_instance=s.conductor.src='trial_entry';
  assert.equal(current(s).score,null);
});
test('valid same-time observer cannot restore disqualified held grade',()=>{
  const session=src('session-panel.js').replace('window.SessionPanel={',
    'window.inject=x=>{saved=x;};window.tx=identity;window.SessionPanel={');
  new Function('window','document',session)(w,{getElementById:()=>({addEventListener(){}})});
  const s=snapshot(),m=w.ApexEvidence.create(),f=m.next(s,'CE');
  const p={version:1,day:s.now.slice(0,10),at:s.published_s,tx:w.tx(s),journal:m.journal(),
    analysis:{counts:{}},candidates:[],held:f.current};
  w.inject(p);
  assert.equal(w.SessionPanel.choose(s,f,m).sessionStamp,p.at);
  for(const patch of [{mark_stale:true},{id:5}]){
    const bad={...s,pos:{...s.pos,...patch}};
    assert.equal(w.SessionPanel.choose(bad,m.next(bad,'CE'),m).current.score,null);
  }
});
test('missing score module keeps a fresh strip only',()=>{
  const install=new Function('window','document','$','render','live',
    'let S=null;function checkStale(){}'+app.slice(app.indexOf('function installState('),app.indexOf('function connectState('))+
    ';return installState;')(w,{body:{classList:{contains:()=>false}}},()=>null,()=>{},{});
  const s=snapshot();install(s);assert(w.ApexPeers.matches(s));
  install({...s,health:{lag_s:null}});quiet();
  install({...s,blackout:{on:true}});quiet();
  install(s);assert(w.ApexPeers.matches(s));
});
test('stale position',()=>{const s=snapshot();s.pos.stale=true;w.ApexPeers.show(s);quiet();});
test('trigger identity',()=>{
  const s=snapshot();s.pos.trigger_t=100.3;w.ApexPeers.show(s);assert.equal(target.dataset.state,'unavailable');
});
test('stale mark leaves independently fresh comparison and DOM repair',()=>{
  const s=snapshot();s.pos.mark_stale=true;w.ApexPeers.show(s);
  assert(w.ApexPeers.matches(s));assert(!w.ApexPeers.matches(snapshot()));
  target.innerHTML='different book';assert(!w.ApexPeers.matches(s));
  w.ApexPeers.show(s);assert(w.ApexPeers.matches(s));assert.match(target.innerHTML,/4 of 4 other books read<\/small>/);
  s.pos.t_in++;assert(!w.ApexPeers.matches(s));
});
test('duplicate expected peer',()=>{
  const s=snapshot();s.conductor.alignment.expected=[...peers,peers[0]];w.ApexPeers.show(s);
  assert.equal(target.dataset.state,'unavailable');
});
test('alias across all four accounts',()=>{
  for(const instance of ['conductor','trial_summit','trial_plan_pressure','trial_entry']){
    const s=snapshot();s.conductor.alignment.rows[0].instance=instance;w.ApexPeers.show(s);
    assert.match(target.innerHTML,/3 of 4 other books read<\/small>.*Unavailable · 1/);
  }
});
console.log(ran+' checks, '+failed+' failures');process.exitCode=failed?1:0;
