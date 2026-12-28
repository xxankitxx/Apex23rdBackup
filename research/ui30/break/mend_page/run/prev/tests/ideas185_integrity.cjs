'use strict';
// In-memory packets only. Reuse the same test doubles as the earlier audits.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {test}=require('node:test');
function fixture(file,end,names) {
  const source=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(source.indexOf(end)>0);
  return new Function('require','__dirname',source.slice(0,source.indexOf(end))+';return {'+names+'}')(require,__dirname);
}
const {model,panel,packet,fakeDOM,data,pos,held,closedRow,flatWith}=fixture('ideas184_model',
  '// ---------------------------------------------------------------- C-01','model,panel,packet,fakeDOM,data,pos,held,closedRow,flatWith');
const close=(extra={})=>flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7,...extra})]);
function run(...steps){
  const m=model().ApexEvidence.create();
  for(const s of steps)m.next(s,'CE');
  return m;
}
const first=m=>m.journal().stages[0]?.[1]||{};
test('exact lag decides whether the first observation was within two seconds',()=>{
  const a=first(run(held(103.2004)));
  assert.equal(a.first?.at,103.2004);
  assert.equal(a.fill,undefined);
});
test('a closed publication can settle a previously held contract without scoring another quote',()=>{
  const s={...close(),feed:'DONE',phase:'CLOSED'};
  const m=run(held(102),held(103.5),held(104));
  const f=m.next(s,'CE');
  assert.equal(f.current.score,null);
  assert.equal(f.reviews[0].stages.decision?.at,103.5);
  assert.equal(f.reviews[0].stages.close?.at,104);
});
test('future pending and sale timestamps do not freeze a false decision or sale',()=>{
  const m=run(held(102,{pending:{since:104}}),flatWith(103,[closedRow({t_out:104.6,exit_trigger_t:103.7})]));
  assert.equal(first(m).decision,undefined);
  assert.equal(first(m).close,undefined);
  m.next(close(),'CE');
  assert.equal(first(m).decision.decision_t,103.7);
});
test('a pressure signal is earlier than the earliest eligible quote',()=>{
  const t=close({reason:'SUMMIT opposing pressure',exit_trigger_t:104.2,pressure_delay:1.4});
  const st=first(run(held(103),held(104),t));
  assert.equal(st.decision.decision_t,103.2);
  assert.equal(st.decision.at,103);
  assert.equal(st.decision.eligible_t,104.2);
  assert.equal(st.close.at,104);
});
test('a break cannot make a pre-break reading explain a later decision',()=>{
  const m=run(held(102),held(103,{stale:true}),held(104,{pending:{since:103.5}}));
  assert.equal(first(m).decision.gap,true);
  assert.equal(first(m).fill.at,102);
});
test('regressing a clock hides later stages, even following an interruption',()=>{
  const m=run(held(102),held(104),close());
  m.interrupt('page pause');
  const f=m.next(held(103),'CE');
  assert.equal(f.reviews[0].stages.close,undefined);
});
test('exit commentary keeps the correct second within a fractional publication',()=>{
  const s=held(104.9,{pending:{since:104.1}});
  assert.equal(model().ApexEvidence.context(s).exitPending.clock,s.now.slice(11));
});
test('stale marks cannot stand in for a decision and a close',()=>{
  const st=first(run(held(102),held(103.5,{mark_stale:true}),close()));
  assert.equal(st.decision.gap,true);assert.equal(st.close.gap,true);
});
test('peer-only amendments retain the alternate peers and observation identity',()=>{
  const m=run(held(102)), j=structuredClone(m.journal()), x=j.stages[0][1].fill;
  x.capturedBy='observer';x.worker='432';x.sequence=6;
  x.peers.rows[0].pending=true;
  m.merge(held(102),j);
  const alt=first(m).fill.also[0];
  assert.equal(alt.peers?.rows[0].pending,true);assert.equal(alt.worker,'432');assert.equal(alt.sequence,6);
  assert.equal(first(m).fill.peers.rows[0].pending,false);
});
test('an expiry mismatch blocks the comparison even when the position and alignment agree',()=>{
  assert.equal(model().ApexEvidence.peerView({...held(102),w0:'2026-12-31'}).state,'unavailable');
});
test('the paragraph distinguishes OI proxies and ambiguous chronology without adding a vote',()=>{
  const w=model(),m=w.ApexEvidence.create(), f=m.next(held(102),'CE').current;
  const net=f.net,score=f.score;
  f.rows[3].facts={record:{oi_changed:2,oi_confirmed:0,oi_half:1,oi_set_aside:1}};
  f.rows[5].facts={record:{sell_stressed_legs:2,sell_oi_timing:'ambiguous',sell_oi_from:5,sell_oi_to:95,sell_span_s:60}};
  const words=w.ApexEvidence.brief(f);
  assert.match(words,/1 counted at half weight, 1 set aside/);
  assert.match(words,/cannot establish that writers covered/);
  assert.equal(f.net,net);assert.equal(f.score,score);
});
test('the source Council clock, stop and bid floor never leak into a Plan override',()=>{
  const p={exit_plan:'source',rules:{book:'council',hold_s:900,clock_left_s:120,sl_px:86.5,
    floor_px:113.4,pt_armed:true,pt_trail_px:116.8,flat_at:'15:00'},time_exit:'15:00'};
  const a=model().ApexEvidence.create(),text=a.next(held(102,p),'CE').current.text;
  for(const s of ['stop ₹86.5','bid floor ₹113.4','premium trail ₹116.8','900 s holding limit','120 s left','flatten by 15:00'])
    assert.ok(text.includes(s),s);
  const other=a.next(held(103,{...p,exit_plan:'structure',stop_pts:-2,on_spot:true}),'CE').current.text;
  assert.doesNotMatch(other,/₹86.5|₹113.4|₹116.8|900 s holding limit/);
  assert.match(other,/2 pts beyond the spot stop/);
});
const mutations={
  'fill lag':s=>{s.fill.lag=.2;},
  'fill factor sum':s=>{s.fill.factors[0]-=1;},
  'fill score':s=>{s.fill.score=4;},
  'fill grade':s=>{s.fill.grade='Poorly supported';},
  'fill coverage':s=>{s.fill.coverage-=2;},
  'decision age':s=>{s.decision.age=0;},
  'decision future':s=>{s.decision.decision_t=110;},
  'close future':s=>{s.close.t_out=110;},
  'close false time':s=>{s.close.t_out=104.4;s.close.age=.4;},
  'close gap':s=>{s.close={gap:true,t_out:111,capturedBy:'tab'};}
};
for(const [label,mutate] of Object.entries(mutations))test('reject invalid restored '+label,()=>{
  const s=close(),j=structuredClone(run(held(102),held(103.5),held(104),s).journal());
  mutate(j.stages[0][1]);
  const n=run();n.merge(s,j);
  assert.equal(first(n)[label.split(' ')[0]]===undefined,true);
  assert.ok(first(n)[label.startsWith('fill')?'close':'fill']);
});
test('equally strong totals with a different explanation are distinguished on a non-ATM card',()=>{
  const s={...data(102),reconnects:0,blackout:{on:false,gaps_today:0}};
  const tab=model(),calc=tab.ApexEvidence.create(),ui=panel(tab,fakeDOM().document);
  const f=calc.next(s,'CE',25050),o=model(true),flow=o.ApexFlows;
  o.ApexStocks=()=>({quality:1,value:80,pending:false});
  o.ApexFlows=(...args)=>{
    const a=flow(...args);
    a.flow.value+=5*tab.ApexEvidence.budgets[1]/tab.ApexEvidence.budgets[2];
    return a;
  };
  const obs=o.ApexEvidence.create(),g=obs.next(s,'CE',null);
  const compact=g.candidates.get(pos.key.replace('25000','25050'));
  assert.ok(Math.abs(compact.net-f.current.net)<1e-8);
  tab.inject(JSON.parse(JSON.stringify({...packet(tab,obs,s,g),build:'171.1'})));
  assert.equal(ui.choose(s,f,calc).current.detailMissing,true);
});
