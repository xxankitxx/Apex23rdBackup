'use strict';
// docs/183 findings C-01 (controller part), C-03, H-01, H-02 and H-03, checked
// through the shared calculator (insight-model.js), the page chooser
// (session-panel.js) and the comparison strip (app.js). Constructed
// publications only. No gateway, engine, network or market data.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function helpers(file,stop,names){
  const js=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(js.indexOf(stop)>0);
  return new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {'+names+'}')(require,__dirname);
}
const {model,fakeDOM,data,pos,panel,source,packet}=helpers('dashboard_169',"test('AVWAP timing",
  'model,fakeDOM,data,pos,panel,source,packet');
let cases=0;
function test(name,fn){
  try{fn();cases++;}catch(e){console.error('FAIL',name);throw e;}
}
const others=['spot_orb45','apex_edge','noise_brk','spot_pb45'];
const peer=(book,state,rr=null,strike=null,extra={})=>({book,instance:book,state,rr,strike,pending:false,...extra});
function held(t,extra={},rows=others.map(b=>peer(b,'neutral'))){
  const s=data(t,{...pos,...extra});
  s.now='2026-12-23 10:03:'+String(Math.floor(t)%60).padStart(2,'0');
  s.conductor.alignment={key:s.pos.key,t_in:s.pos.t_in,trigger_t:s.pos.trigger_t,rr:s.pos.rr,src:s.pos.src,
    source_instance:s.pos.src,expected:others,rows};
  return s;
}
const closedRow=(extra)=>({...pos,reason:'TEST exit',pnl_rs:-500,...extra});
const flatWith=(t,rows)=>{const s=data(t);s.trades=rows;return s;};

// ---------------------------------------------------------------- C-01
function counted(){
  const w=model(),n={};
  for(const k of ['ApexLevels','ApexStocks','ApexFlows']){
    n[k]={reset:0,interrupt:0};
    w[k].reset=()=>{n[k].reset++;};
    w[k].interrupt=()=>{n[k].interrupt++;};
  }
  return {w,n,m:w.ApexEvidence.create()};
}
const live=(t,extra={})=>({...data(t),reconnects:0,blackout:{on:false,gaps_today:0},...extra});
const totals=n=>[n.ApexLevels,n.ApexStocks,n.ApexFlows].map(x=>x.reset+'/'+x.interrupt).join(' ');

test('C-01 a reconnect, a counted gap, a silence and a blackout interrupt the calculators; none of them wipes a history',()=>{
  const {n,m}=counted();
  m.next(live(100),'CE');m.next(live(101),'CE');
  assert.equal(totals(n),'1/0 1/0 1/0');                    // the session start is the only wipe
  assert.deepEqual(m.recovery(),{hard:1,soft:0,why:'session'});
  m.next(live(102,{reconnects:1}),'CE');                    // the reconnect count changed
  assert.equal(totals(n),'1/1 1/1 1/1');assert.equal(m.recovery().why,'stream');
  m.next(live(103,{reconnects:1,blackout:{on:false,gaps_today:1}}),'CE');   // the gap count changed
  assert.equal(totals(n),'1/2 1/2 1/2');
  m.next(live(107.6,{reconnects:1,blackout:{on:false,gaps_today:1}}),'CE'); // 4.6 s of silence
  assert.equal(totals(n),'1/3 1/3 1/3');assert.equal(m.recovery().why,'gap');
  const dark={reconnects:1,blackout:{on:true,gaps_today:1}};
  assert.match(m.next(live(108.6,dark),'CE').current.text,/Market data unavailable/);
  m.next(live(109.6,dark),'CE');m.next(live(110.6,dark),'CE');             // once per blackout, not once per publication
  assert.equal(totals(n),'1/4 1/4 1/4');assert.equal(m.recovery().why,'paused');
  m.next(live(111.6,{reconnects:1,blackout:{on:false,gaps_today:1}}),'CE'); // resumes with no further recovery
  assert.equal(totals(n),'1/4 1/4 1/4');
  let at=111.6; // Keep independent pause cases in increasing publication order.
  for(const [extra,why] of [[{feed:'RECONNECTING'},'paused'],[{conductor:{...data(1).conductor,inputs:{paused:true}}},'paused'],
      [{health:{lag_s:9}},'paused']]){
    const before=m.recovery().soft;
    m.next(live(++at,{reconnects:1,blackout:{on:false,gaps_today:1},...extra}),'CE');
    assert.equal(m.recovery().soft,before+1,JSON.stringify(extra));assert.equal(m.recovery().why,why);
    m.next(live(++at,{reconnects:1,blackout:{on:false,gaps_today:1}}),'CE');
  }
  assert.equal(m.recovery().hard,1);                        // still only the session start
});

test('C-01 a reversed clock, a new expiry, a new day and a mode switch wipe everything',()=>{
  const {n,m}=counted();
  m.next(live(100),'CE');m.next(live(101),'CE');
  m.next(live(100.5),'CE');                                 // the clock ran backwards
  assert.deepEqual([m.recovery().hard,m.recovery().why],[2,'clock']);
  m.next(live(101.5),'CE');
  m.next(live(102.5,{w0:'2026-12-31'}),'CE');               // expiry roll: nothing expiry-specific survives
  assert.deepEqual([m.recovery().hard,m.recovery().why],[3,'expiry']);
  m.next(live(103.5,{w0:'2026-12-31',now:'2026-12-24 09:15:01'}),'CE');     // new trading day
  assert.deepEqual([m.recovery().hard,m.recovery().why],[4,'session']);
  m.next(live(104.5,{w0:'2026-12-31',now:'2026-12-24 09:15:02',mode:'replay'}),'CE');
  assert.deepEqual([m.recovery().hard,m.recovery().why],[5,'session']);
  assert.equal(m.recovery().soft,0);
  assert.equal(totals(n),'5/0 5/0 5/0');
});

test('C-01 a calculator without the softer recovery is wiped as before, and an entry is never graded across a break',()=>{
  const w=model(),n={r:0};
  w.ApexStocks.reset=()=>{n.r++;};                          // no interrupt()
  const m=w.ApexEvidence.create();
  m.next(live(100),'CE');m.next(live(100.75,{reconnects:1}),'CE');
  assert.equal(n.r,2);
  // the pre-trigger reading at 100.75 is from the same stream as the fill: it grades the entry
  const ok=m.next({...held(102),reconnects:1,blackout:{on:false,gaps_today:0}},'CE');
  assert.equal(ok.reviews[0].entry.at,100.75);
  // the same sequence with a reconnect between the reading and the fill: no grade is borrowed
  const m2=model().ApexEvidence.create();
  m2.next(live(100),'CE');m2.next(live(100.75),'CE');
  const cut=m2.next({...held(102),reconnects:1,blackout:{on:false,gaps_today:0}},'CE');
  assert.equal(cut.reviews[0].entry,undefined);
});

test('C-01 the page pauses with the softer recovery and wipes only on a new scope',()=>{
  const js=source('insights.js');
  assert.match(js,/calc && \(calc\.interrupt \?\? calc\.reset\)\('page pause'\)/);
  assert.match(js,/if\(!paused\)\(calc\.interrupt \?\? calc\.reset\)\('lag'\)/);
  assert.equal(js.match(/calc\??\.reset\(\)/g).length,1);   // the scope change (day, mode, expiry, account)
  assert.match(js,/lastScope=scope; calc\?\.reset\(\)/);
  // the observer has no pause handler of its own: it calls the same next()
  const obs=fs.readFileSync(path.join(__dirname,'../apex/session_evidence.cjs'),'utf8');
  assert.match(obs,/calc\.next\(s,'CE',null,seq,worker[,)]/);assert.doesNotMatch(obs,/calc\.reset\(/);
});

// ---------------------------------------------------------------- C-03
const run=(steps)=>{const m=model().ApexEvidence.create();let out;for(const s of steps)out=m.next(s,'CE');return {m,out};};
const stagesOf=(m,s)=>m.review(s).find(r=>r.trade.t_in===pos.t_in && !r.held || r.held)?.stages;

test('C-03 docs/183 acceptance: pending at 103.7, a 104 reading, closed at 104.6 → the decision is the 103.5 reading',()=>{
  const flat=flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7})]);
  const {m}=run([data(100.75),held(102),held(103),held(103.5),held(104,{pending:{since:103.7,reason:'TEST stop'}}),flat]);
  const st=m.review(flat)[0].stages;
  assert.deepEqual([st.decision.at,st.decision.decision_t,st.decision.source,st.decision.reason],[103.5,103.7,'pending exit','TEST stop']);
  assert.ok(st.decision.at<=st.decision.decision_t);
  assert.deepEqual([st.close.at,st.close.t_out,st.close.reason],[104,104.6,'TEST exit']);
  assert.ok(Math.abs(st.close.age-.6)<1e-9);
});

test('C-03 an ordinary sale: the trigger first appears in the closed row and the decision is recovered from it',()=>{
  // The engine sets exit_trigger_t and closes in the same step (paper.py), so
  // no open publication ever carries it. The earlier recorder found nothing.
  const flat=flatWith(104.2,[closedRow({t_out:103.9,exit_trigger_t:103.7})]);
  const {m}=run([data(100.75),held(102),held(103),held(103.5),flat]);
  const st=m.review(flat)[0].stages;
  assert.deepEqual([st.decision.at,st.decision.decision_t,st.decision.source,st.decision.exact],[103.5,103.7,'closed trade',true]);
  assert.equal(st.close.at,103.5);
  // a Pressure sale: the engine stamps signal+1 and closes at once. Same path.
  const flat2=flatWith(105.4,[closedRow({t_out:105.1,exit_trigger_t:104.5,reason:'pressure'})]);
  const r2=run([data(100.75),held(102),held(103),held(104),held(105),flat2]).m.review(flat2)[0].stages;
  assert.deepEqual([r2.decision.at,r2.decision.decision_t,r2.close.at],[104,104.5,105]);
});

test('C-03 a later reading never explains an earlier decision; with no earlier reading the decision is a gap',()=>{
  // only 102 and 104 were seen: 102 is 1.7 s before the 103.7 decision and is used, with its age
  const a=run([data(100.75),held(102),held(104,{pending:{since:103.7,reason:'x'}})]).out.reviews[0].stages;
  assert.equal(a.decision.at,102);assert.ok(Math.abs(a.decision.age-1.7)<1e-9);
  // the tab opened at 104, after the decision: nothing qualifies
  const b=run([held(104,{pending:{since:103.7,reason:'x'}})]).out.reviews[0].stages;
  assert.equal(b.decision.gap,true);assert.equal(b.decision.decision_t,103.7);assert.equal(b.decision.at,undefined);
  assert.match(b.decision.note,/no earlier reading/);
  // the only earlier reading is too old to stand for the decision
  const flat=flatWith(121,[closedRow({t_out:120,exit_trigger_t:119})]);
  const c=run([data(100.75),held(102),flat]).m.review(flat)[0].stages;
  assert.equal(c.decision.gap,true);assert.match(c.decision.note,/nearest earlier reading 17 s old/);
  assert.equal(c.close.gap,true);assert.match(c.close.note,/18 s before the sale/);
  // a decision time outside the trade is not believed
  const odd=flatWith(104,[closedRow({t_out:103.5,exit_trigger_t:99})]);
  const d=run([data(100.75),held(102),held(103),odd]).m.review(odd)[0].stages;
  assert.equal(d.decision.gap,true);assert.match(d.decision.note,/outside the trade/);
});

test('C-03 a first look that came late is not called a fill reading',()=>{
  const late=run([held(110)]).out.reviews[0].stages;
  assert.equal(late.fill,undefined);assert.equal(late.first.at,110);assert.ok(Math.abs(late.first.lag-8.8)<1e-9);
  const prompt=run([held(102)]).out.reviews[0].stages;
  assert.equal(prompt.first,undefined);assert.equal(prompt.fill.lag,.8);
  const edge=run([held(103.2)]).out.reviews[0].stages;       // exactly two seconds after the 101.2 fill
  assert.equal(edge.fill.lag,2);
});

test('C-03 a position that vanishes without a closed trade is never given a close',()=>{
  const {m}=run([data(100.75),held(102),held(103)]);
  for(const t of [104,105,106])m.next(data(t),'CE');        // flat, and no closed row at all
  assert.equal(m.journal().stages[0][1].close,undefined);
  assert.equal(m.journal().stages[0][1].decision,undefined);
  // a row for another fill of the same strike does not close it either
  m.next(flatWith(107,[closedRow({t_in:99,trigger_t:98.5,t_out:100})]),'CE');
  assert.equal(m.journal().stages[0][1].close,undefined);
  // when the matching closed trade does arrive, it is finalised from the readings that were held
  const flat=flatWith(108,[closedRow({t_out:103.4,exit_trigger_t:103.2})]);
  m.next(flat,'CE');
  const st=m.review(flat)[0].stages;
  assert.deepEqual([st.decision.at,st.close.at,st.close.t_out],[103,103,103.4]);
});

test('C-03 an unverified spell does not end the trade, and the same trade resumes its own history',()=>{
  const m=model().ApexEvidence.create();
  m.next(data(100.75),'CE');m.next(held(102),'CE');
  m.next(held(103,{stale:true}),'CE');                      // the position is unverified for one publication
  m.next(held(104),'CE');
  const flat=flatWith(105.5,[closedRow({t_out:105,exit_trigger_t:104.4})]);
  m.next(flat,'CE');
  const st=m.review(flat)[0].stages;
  assert.equal(st.fill.at,102);assert.equal(st.decision.at,104);assert.equal(st.close.at,104);
});

test('C-03 restored and merged stages are checked field by field, and an amendment sits beside the original',()=>{
  const flat=flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7})]);
  const {m}=run([data(100.75),held(102),held(103.5),flat]);
  const mine=JSON.parse(JSON.stringify(m.journal()));
  const fresh=()=>{const x=model().ApexEvidence.create();x.next(flat,'CE');return x;};
  const tryMerge=(change)=>{
    const j=JSON.parse(JSON.stringify(mine));change(j.stages[0][1]);
    const x=fresh();x.merge(flat,j);return x.review(flat)[0].stages||{};
  };
  assert.equal(tryMerge(()=>{}).fill.at,102);                               // a clean journal restores
  assert.equal(tryMerge(st=>{st.fill.at=101;}).fill,undefined);            // a "held" reading from before the fill
  assert.equal(tryMerge(st=>{st.fill.lag=9;}).fill,undefined);             // a late look cannot be restored as a fill
  assert.equal(tryMerge(st=>{st.fill.factors[2]=31;}).fill,undefined);     // more than the queue's 30-point budget
  assert.equal(tryMerge(st=>{st.fill.factors[0]='x';}).fill,undefined);
  assert.equal(tryMerge(st=>{st.fill.net=999;}).fill,undefined);           // a balance larger than its coverage
  assert.equal(tryMerge(st=>{st.decision.at=104;}).decision,undefined);    // a reading after its own decision
  assert.equal(tryMerge(st=>{st.close.at=104.7;}).close,undefined);        // a reading after its own sale
  assert.equal(tryMerge(st=>{st.fill.capturedBy='elsewhere';}).fill,undefined);
  // same time and balance, different coverage and bid size: still recorded as a different version
  const other=JSON.parse(JSON.stringify(mine));
  Object.assign(other.stages[0][1].fill,{coverage:other.stages[0][1].fill.coverage-1,bidQty:5,capturedBy:'observer'});
  // A real one-point coverage reduction needs a matching covered budget.
  other.stages[0][1].fill.split[1][2]-=1;
  other.stages[0][1].fill.quality[1]=.95;
  m.merge(flat,other);
  const st=m.review(flat)[0].stages;
  assert.equal(st.fill.capturedBy,'tab');assert.equal(st.fill.bidQty,mine.stages[0][1].fill.bidQty);
  assert.deepEqual([st.fill.also.length,st.fill.also[0].capturedBy,st.fill.also[0].bidQty],[1,'observer',5]);
  m.merge(flat,other);                                                      // once per source
  assert.equal(m.review(flat)[0].stages.fill.also.length,1);
  // a gap is the absence of a reading: the other source may fill it, and says so
  const gap=run([held(104,{pending:{since:103.7,reason:'x'}})]);
  const s=held(104.5,{pending:{since:103.7,reason:'x'}});
  const donor=JSON.parse(JSON.stringify(gap.m.journal()));
  donor.stages[0][1].decision={...donor.stages[0][1].first,at:103.5,lag:undefined,decision_t:103.7,age:.2,source:'pending exit',exact:true,capturedBy:'observer'};
  gap.m.merge(s,donor);
  const filled=gap.m.review(s)[0].stages.decision;
  assert.deepEqual([filled.at,filled.gap,filled.wasGap,filled.capturedBy],[103.5,undefined,'tab','observer']);
});

// ---------------------------------------------------------------- H-01
const E=()=>model().ApexEvidence;
const para=(s)=>{const A=E();return A.brief({...A.assess({},false,true),side:s.pos?.rr||'CE',strike:s.pos?.strike||25000,qty:s.pos?.qty??975,bidQty:null,context:A.context(s)});};

test('H-01 the paragraph names the controller that actually owns the exit',()=>{
  // a Filler entry handed to the premium plan: Filler's own rules are NOT in control
  const filler=para(held(102,{src:'spot_pb45',exit_plan:'premium',premium_stop_pct:10,premium_target_pct:20,time_exit:'15:10'}));
  assert.ok(filler.includes('The exit is managed under the premium exit plan (Pullback’s rules) · premium stop −10% · premium target +20% · flatten by 15:10.'),filler);
  assert.doesNotMatch(filler,/Filler’s own exit rules/);
  assert.ok(para(held(102,{src:'spot_pb45',exit_plan:'structure'})).includes('under the expiry structure exit plan (Filler’s rules)'));
  // a source-followed Leader
  assert.ok(para(held(102,{exit_plan:'source'})).includes('The exit is managed under Leader’s own exit rules.'));
  // nothing published about the plan stays unknown
  assert.ok(para(held(102)).includes('The exit controller is not published for this trade.'));
  assert.doesNotMatch(para(held(102)),/own exit rules/);
});

test('H-01 a pending exit, an armed Pressure exit, a stale mark and the price basis are each said as they are published',()=>{
  const pend=para(held(104,{exit_plan:'source',pending:{since:103.7,reason:'TEST stop'}}));
  assert.ok(pend.includes('· an exit is pending since 10:03:43 (TEST stop), closing price unknown'),pend);
  const press=para(held(104,{exit_plan:'premium',pressure_at:102}));
  assert.ok(press.includes('· a Pressure exit is armed at 10:03:42 and needs a full-size bid one to five seconds after its signal'),press);
  assert.ok(para(held(104,{mark_stale:true})).includes('· the held mark is stale.'));
  const paid=para(held(104,{entry:97,true_fill:true,fill_entry:100.166667}));
  assert.ok(paid.includes('Leader holds 975 of the 25000 call · paid ₹100.17 (account fill · signal price ₹97).'),paid);
  assert.ok(para(held(104,{entry:97})).includes('· signal price ₹97 (account fill not published).'));
});

test('H-01 a waiting order is not described as flat',()=>{
  const s=data(102);
  assert.match(para(s),/^Flat\. Reading the 25000 call/);
  s.pos_pending={key:'NIFTY|OPT|2026-12-24|25050|PE',time:'10:03:20',why:'x',book:'ts_c20_9y'};
  const text=para(s);
  assert.match(text,/^No position\. An order is waiting for a fill · 25050 put from Leader since 10:03:20\. Reading/);
  assert.doesNotMatch(text,/Flat/);
});

// ---------------------------------------------------------------- H-02
test('H-02 the paragraph and the comparison strip classify every book identically, malformed rows included',()=>{
  const app=source('app.js'),w=model(),target={dataset:{}};
  new Function('window','document','prEsc',app.slice(app.indexOf('const REF_BOOK ='),app.indexOf('function refWhy(')))(
    w,{getElementById:()=>target},String);
  const A=E(),srcBook='ts_c20_9y',expiry='2026-12-24';
  function snapshot(){
    const key='NIFTY|OPT|'+expiry+'|25000|CE';
    const p={rr:'CE',key,expiry,strike:25000,qty:65,id:4,t_in:101,trigger_t:100.5,src:srcBook,source_instance:srcBook};
    const alignment={...p,expected:[...others],rows:others.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null}))};
    return {pos:p,champion:'conductor',mode:'live',feed:'LIVE',health:{lag_s:0},now:'2026-12-23 10:10:10',atm:25000,w0:expiry,published_s:102,
      conductor:{policy:'summit',members:[srcBook,...others].map(book=>({book})),features:[],alignment,src:srcBook}};
  }
  const row=(s,i)=>s.conductor.alignment.rows[i];
  const muts=[
    s=>{},
    s=>Object.assign(row(s,0),{state:'against',rr:'PE',strike:25100}),
    s=>Object.assign(row(s,1),{state:'for',rr:'CE',strike:25050}),
    s=>Object.assign(row(s,2),{state:'for',rr:'PE',strike:25050}),            // state contradicts its own side
    s=>Object.assign(row(s,2),{state:'against',rr:'PE',strike:25050.5}),
    s=>Object.assign(row(s,2),{state:'against',rr:'PE',strike:25050,pending:true}),
    s=>Object.assign(row(s,3),{pending:true}),
    s=>Object.assign(row(s,3),{stale:true}),
    s=>Object.assign(row(s,3),{unresolved:true}),
    s=>Object.assign(row(s,0),{rr:'XX',state:'against',strike:25000}),
    s=>Object.assign(row(s,0),{instance:'someone_else'}),
    s=>Object.assign(row(s,1),{instance:'edge_clock'}),
    s=>{s.conductor.features=['clock'];},
    s=>{s.conductor.features=['clock'];Object.assign(row(s,1),{instance:'edge_clock'});},
    s=>s.conductor.alignment.rows.push({...row(s,0)}),                         // a duplicate row
    s=>s.conductor.alignment.rows.splice(1,1),                                 // a missing member
    s=>s.conductor.alignment.rows.push({book:'mystery',instance:'mystery',state:'against',rr:'PE',strike:25000}),
    s=>s.conductor.alignment.rows.push({book:srcBook,instance:srcBook,state:'for',rr:'CE',strike:25000}),
    s=>{s.conductor.alignment.rows[0]=null;},
    s=>s.conductor.alignment.expected.push('spot_orb45'),
    s=>s.conductor.alignment.expected.push(srcBook),
    s=>s.conductor.alignment.expected.pop(),
    s=>{delete s.conductor.alignment.expected;},
    s=>{delete s.conductor.alignment.expected;s.conductor.members=null;},
    s=>{s.conductor.members.pop();},
    s=>{s.conductor.members=null;},
    s=>{s.conductor.members[1]={book:'mystery'};},
    s=>{s.conductor.alignment.key='NIFTY|OPT|'+expiry+'|25050|CE';},
    s=>{s.conductor.alignment.t_in=99;},
    s=>{s.conductor.alignment.stale=true;},
    s=>{s.conductor.alignment.trigger_t=1;},
    s=>{s.conductor.alignment.source_instance='edge_clock';},
    s=>{s.conductor.alignment.rr='PE';},
    s=>{s.conductor.alignment.rows='none';},
    s=>{s.conductor.src='apex_edge';},
    s=>{delete s.conductor.alignment;},
    s=>{s.pos.stale=true;},
    s=>{s.pos.unresolved=true;},
    s=>{s.pos.adjustment=true;},
    s=>{s.pos.key='NIFTY|OPT|'+expiry+'|25000';},
    s=>{s.pos.expiry='2026-12-31';},
    s=>{s.pos.strike=0;},
    s=>{s.pos.src='mystery';},
    s=>{s.pos.t_in=500;},
    s=>{s.pos.trigger_t=200;},
    s=>{s.blackout={on:true};},
    s=>{s.conductor.inputs={paused:true};},
    s=>{s.feed='DEAD';},
    s=>{s.health={lag_s:6};},
    s=>{s.health={};},
    s=>{s.phase='CLOSED';},
    s=>{s.champion='trial_summit';},
    s=>{s.pos=null;},
    s=>{s.mode='replay';s.feed='DONE';},
  ];
  const strip=s=>{
    w.ApexPeers.show(s);
    const st=target.dataset.state,h=target.innerHTML||'';
    const n=label=>Number((new RegExp(label+' · (\\d+)').exec(h)||[0,0])[1]);
    return st==='inactive'||st==='unavailable' ? st :
      [st,n('In favour'),n('Against'),n('Neutral'),n('Unavailable')].join('/');
  };
  const para=s=>{
    const v=A.peerView(s);
    if(v.state==='inactive'||v.state==='unavailable')return v.state;
    const n=k=>v.rows.filter(r=>r.state===k).length;
    return [v.state,n('for'),n('against'),n('neutral'),n('unavailable')].join('/');
  };
  let compared=0;const seen=new Set();
  const check=(fns,label)=>{
    const a=snapshot(),b=snapshot();
    for(const f of fns){try{f(a);f(b);}catch{return;}}
    const x=strip(a),y=para(b);
    assert.equal(y,x,label);compared++;seen.add(x);
  };
  muts.forEach((f,i)=>check([f],'single '+i));
  for(let i=0;i<muts.length;i++)for(let j=0;j<muts.length;j++)if(i!==j)check([muts[i],muts[j]],'pair '+i+'+'+j);
  assert.ok(compared>2500,String(compared));
  for(const kind of ['inactive','unavailable','complete/0/0/4/0','complete/0/1/3/0','partial/0/0/3/1'])assert.ok(seen.has(kind),kind);
  // and the journal's stage snapshot keeps that same validated comparison
  const m=model().ApexEvidence.create(),s=held(102,{},[peer('spot_orb45','against','PE',25100),peer('apex_edge','neutral'),peer('noise_brk','neutral')]);
  const st=m.next(s,'CE').reviews[0].stages.fill.peers;
  assert.deepEqual([st.state,st.known,st.expected],['partial',3,4]);         // Filler has no row: named unknown, not "none against"
  assert.equal(st.rows.find(r=>r.book==='spot_pb45').state,'unavailable');
});

test('H-02 a flat book is named, and one with a waiting order says so; a held position is never called a signal',()=>{
  const text=para(held(102,{},[peer('spot_orb45','neutral',null,null,{pending:true}),peer('apex_edge','for','CE',25000),
    peer('noise_brk','against','PE',25100),peer('spot_pb45','neutral')]));
  assert.ok(text.includes('Other books’ positions at 10:03:42 · against Breakout (25100 PE) · with it Pullback (25000 CE) · '+
    'flat Opening range (order pending), Filler · 4 of 4 verified. A position held now is not a new signal.'),text);
});

// ---------------------------------------------------------------- H-03
function facted(isObserver,value=85){
  const w=model(isObserver),facts={badges:[{text:'detail',tone:'plus'}],tables:[],record:{n:1}};
  w.ApexStocks=()=>({quality:1,value,detail:'known input',pending:false,facts});
  return w;
}
test('H-03 an exact observer answer for a non-ATM strike never strips the tab’s detail',()=>{
  const s={...data(102),reconnects:0,blackout:{on:false,gaps_today:0}};
  const tabW=facted(false),tab=tabW.ApexEvidence.create(),ui=panel(tabW,fakeDOM().document);
  const f=tab.next(s,'CE',25050);
  assert.equal(f.current.strike,25050);
  assert.ok(f.current.rows[1].facts && f.current.context && f.current.text);
  // the observer follows ATM: its 25050 reading is compact
  const obsW=facted(true),obs=obsW.ApexEvidence.create(),g=obs.next(s,'CE',null);
  const compact=g.candidates.get('NIFTY|OPT|2026-12-24|25050|CE');
  assert.equal(compact.rows[1].facts,undefined);assert.equal(compact.context,undefined);
  tabW.inject(JSON.parse(JSON.stringify({...packet(tabW,obs,s,g),build:'171.1'})));
  const chosen=ui.choose(s,f,tab);
  assert.equal(chosen.current,f.current);                  // the complete reading stays on screen
  assert.ok(chosen.current.rows[1].facts);assert.ok(chosen.pack);
  assert.equal(chosen.sessionStamp,undefined);             // and it is labelled as the tab's
  // every one of the eight selections, calls and puts
  for(const side of ['CE','PE'])for(const k of [24900,24950,25050,25100]){
    const t=facted(false),m=t.ApexEvidence.create(),u=panel(t,fakeDOM().document),ff=m.next(s,side,k);
    const o=facted(true).ApexEvidence.create(),gg=o.next(s,side,null);
    t.inject(JSON.parse(JSON.stringify({...packet(t,o,s,gg),build:'171.1'})));
    const c=u.choose(s,ff,m);
    assert.equal(c.current,ff.current,side+k);
  }
});

test('H-03 an observer with a different history is shown as the observer’s, and says the detail is absent',()=>{
  const s={...data(102),reconnects:0,blackout:{on:false,gaps_today:0}};
  const tabW=facted(false),tab=tabW.ApexEvidence.create(),ui=panel(tabW,fakeDOM().document);
  const f=tab.next(s,'CE',25050);
  const obsW=facted(true,40),obs=obsW.ApexEvidence.create(),g=obs.next(s,'CE',null);   // another stock history
  tabW.inject(JSON.parse(JSON.stringify({...packet(tabW,obs,s,g),build:'171.1'})));
  const chosen=ui.choose(s,f,tab);
  assert.notEqual(chosen.current,f.current);
  assert.equal(chosen.current.provenance,'observer');assert.equal(chosen.current.detailMissing,true);
  assert.match(chosen.current.text,/^Session observer reading of this strike\./);
  assert.notEqual(chosen.current.net,f.current.net);
  assert.equal(chosen.current.rows[1].facts,undefined);    // no table was borrowed from the other history
  assert.equal(chosen.sessionStamp,102);
});

console.log('PASS '+cases+' docs/183 model cases: C-01 controller, C-03 stages, H-01 controller wording, H-02 one comparison, H-03 selection');
