'use strict';
// docs/186 display fixes in insight-model.js (C1, B1, B2, E3, B3, B7, B6, C4, C2, C8).
// Constructed publications only. No gateway, engine, network or market data.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {test}=require('node:test');
function fixture(file,end,names) {
  const source=fs.readFileSync(path.join(__dirname,file+'.cjs'),'utf8');
  assert.ok(source.indexOf(end)>0);
  return new Function('require','__dirname',source.slice(0,source.indexOf(end))+';return {'+names+'}')(require,__dirname);
}
const {model,held,closedRow,flatWith}=fixture('ideas184_model',
  '// ---------------------------------------------------------------- C-01','model,held,closedRow,flatWith');
const A=()=>model().ApexEvidence;
function run(...steps){
  const m=A().create();
  for(const s of steps)m.next(s,'CE');
  return m;
}
const first=m=>m.journal().stages[0]?.[1]||{};
const close=(extra={})=>flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:103.7,...extra})]);
const para=s=>{const E=A();return E.brief({...E.assess({},false,true),side:'CE',strike:25000,qty:975,bidQty:null,context:E.context(s)});};
const P='SUMMIT opposing pressure';

test('C1 a profit lock of 0 is not listed; a real one is',()=>{
  const off=A().context(held(102,{exit_plan:'premium',premium_stop_pct:-10,premium_target_pct:20,lock_pct:0,time_exit:'15:00'})).next;
  assert.ok(!off.some(x=>/profit lock/.test(x)),off.join('|'));
  assert.ok(off.includes('flatten by 15:00'));
  const on=A().context(held(102,{exit_plan:'premium',lock_pct:8})).next;
  assert.ok(on.includes('profit lock from +8%'));
});
test('B1 a stale mark after the decision does not hide the reading before it',()=>{
  const st=first(run(held(102),held(103),held(103.5),held(104,{mark_stale:true,pending:{since:103.7,reason:'TEST stop'}})));
  assert.equal(st.decision.gap,undefined);
  assert.equal(st.decision.at,103.5);assert.equal(st.decision.age,.2);
  assert.equal(st.decision.cut,undefined);
});
test('B1 a stale mark before the decision is still a gap, and is named',()=>{
  const st=first(run(held(102),held(103.5,{mark_stale:true}),close()));
  assert.equal(st.decision.gap,true);assert.equal(st.decision.note,'stale mark before decision');
  assert.equal(st.close.gap,true);assert.equal(st.close.note,'stale mark before sale');
});
test('B2 a late closed row after a silence that began after the sale keeps the close reading',()=>{
  const st=first(run(held(103),held(104),flatWith(105,[]),flatWith(125,[closedRow({t_out:104.6,exit_trigger_t:104.3})])));
  assert.equal(st.close.at,104);assert.equal(st.close.age,.6);
  assert.equal(st.decision.at,104);
});
test('B2 a silence that began before the sale is still a publication break',()=>{
  const st=first(run(held(103),held(104),flatWith(125,[closedRow({t_out:112,exit_trigger_t:111})])));
  assert.equal(st.close.gap,true);
  const s=first(run(held(103),held(104),held(110),flatWith(111,[closedRow({t_out:108,exit_trigger_t:107})])));
  assert.equal(s.close.gap,true);assert.equal(s.close.note,'publication break before sale');
});
test('E3 a sale before the first paused publication is not behind a break',()=>{
  const term=s=>({...s,feed:'DONE',phase:'CLOSED'});
  const row=closedRow({t_out:104.2,exit_trigger_t:104.1});
  const a=first(run(held(103),held(104),term(held(104.5)),term(flatWith(105,[row]))));
  assert.equal(a.close.at,104);
  const b=first(run(held(103),held(104),term(flatWith(104.5,[])),term(flatWith(105,[row]))));
  assert.equal(b.close.at,104);
  // a sale later than the paused publication stays a gap
  const c=first(run(held(103),held(104),held(104.5,{stale:true}),flatWith(105.5,[closedRow({t_out:105,exit_trigger_t:104.9})])));
  assert.equal(c.close.gap,true);
});
test('B3 a restored record without a split needs a grade its net and coverage allow',()=>{
  const s=close(),base=run(held(102),held(103.5),held(104),s).journal();
  const load=edit=>{const j=structuredClone(base);edit(j.stages[0][1]);const n=run();n.merge(s,j);return first(n);};
  assert.ok(load(()=>{}).fill);
  const legacy=f=>{f.grade=f.strictGrade;delete f.gradeVersion;delete f.strictGrade;delete f.split;};
  assert.ok(load(st=>legacy(st.fill)).fill,'an honest legacy record without a split still loads');
  assert.equal(load(st=>{legacy(st.fill);st.fill.grade='Poorly supported';}).fill,undefined);
  assert.equal(load(st=>{const f=st.fill;legacy(f);f.factors=f.factors.map(v=>v===null?null:-v);f.net=-f.net;f.score=-f.score;}).fill,undefined);
  assert.equal(load(st=>{delete st.fill.split;}).fill,undefined,'v2 requires its split');
  assert.equal(load(st=>{st.fill.gradeVersion=99;}).fill,undefined);
  assert.equal(load(st=>{st.fill.strictGrade='forged';}).fill,undefined);
});
test('B3 the extras of a restored record are checked',()=>{
  const s=close(),base=run(held(102),held(103.5),held(104),s).journal();
  const load=edit=>{const j=structuredClone(base);edit(j.stages[0][1].decision);const n=run();n.merge(s,j);return first(n).decision;};
  assert.ok(load(()=>{}));
  assert.equal(load(d=>{d.qty=-1;}),undefined);
  assert.equal(load(d=>{d.qty=1.5;}),undefined);
  assert.equal(load(d=>{d.bidQty=1e9;}),undefined);
  assert.equal(load(d=>{d.bidQty='65';}),undefined);
  assert.equal(load(d=>{d.source='anything';}),undefined);
  assert.equal(load(d=>{d.source='pressure signal';d.eligible_t=9999;}),undefined);
  assert.equal(load(d=>{d.eligible_t=d.decision_t+1;}),undefined,'only a pressure signal carries an eligibility time');
  assert.equal(load(d=>{d.clock='99:99:99';}),undefined);
});
test('B7 a Pressure row without a coherent delay is not an exact decision',()=>{
  for(const extra of [{},{pressure_delay:2.4}]){
    const d=first(run(held(103),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,reason:P,...extra})]))).decision;
    assert.equal(d.source,'pressure eligibility');assert.equal(d.exact,false);assert.equal(d.decision_t,104.2);
    assert.equal(d.eligible_t,undefined);
  }
  const ok=first(run(held(103),held(104),flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,pressure_delay:1.4,reason:P})]))).decision;
  assert.equal(ok.source,'pressure signal');assert.equal(ok.exact,true);
  assert.equal(first(run(held(102),held(103.5),held(104),close())).decision.exact,true);
  // and it reloads
  const s=flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.2,reason:P})]);
  const n=run();n.merge(s,structuredClone(run(held(103),held(104),s).journal()));
  assert.equal(first(n).decision.source,'pressure eligibility');
});
test('B6 a recorded decision the closed row did not confirm is kept as superseded, also after a reload',()=>{
  const s=flatWith(105,[closedRow({t_out:104.6,exit_trigger_t:104.3,reason:'TRAIL y'})]);
  const m=run(held(102),held(103,{pending:{since:102.5,reason:'STOP x'}}),held(104),s);
  assert.equal(first(m).decision.decision_t,102.5);assert.equal(first(m).decision.superseded,true);
  const n=run();n.merge(s,structuredClone(m.journal()));
  assert.equal(first(n).decision?.decision_t,102.5);assert.equal(first(n).decision.superseded,true);
  n.next(flatWith(106,s.trades),'CE');
  assert.equal(first(n).decision.decision_t,102.5);assert.ok(first(n).close);
  // a confirmed decision is not marked
  assert.equal(first(run(held(102),held(103.5),held(104),close())).decision.superseded,undefined);
  // a superseded record never displaces what is already there
  const o=run(held(102),held(103.5),held(104),s),before=JSON.stringify(first(o).decision);
  o.merge(s,structuredClone(m.journal()));
  assert.equal(JSON.stringify(first(o).decision),before);
});
test('C4 a pending exit with an unusable time is still said, and Pressure is not called armed',()=>{
  const s=held(104,{exit_plan:'premium',pending:{since:999,reason:'TEST stop'},pressure_at:103});
  const c=A().context(s);
  assert.equal(c.exitPending.unverified,true);assert.equal(c.exitPending.clock,null);
  const text=para(s);
  assert.ok(text.includes('an exit is pending (time not verified) (TEST stop), closing price unknown'),text);
  assert.ok(!text.includes('Pressure exit is armed'));
  const good=para(held(104,{exit_plan:'premium',pending:{since:103.7,reason:'TEST stop'}}));
  assert.ok(good.includes('an exit is pending since ')&&!good.includes('not verified'),good);
});
test('C2 a published holding limit is listed before the flatten time, and nothing when absent',()=>{
  const n=A().context(held(102,{exit_plan:'premium',max_hold_s:1800,time_exit:'15:00'})).next;
  assert.deepEqual(n.slice(-2),['30 min holding limit','flatten by 15:00']);
  for(const v of [undefined,0,-5,'1800',NaN])
    assert.ok(!A().context(held(102,{exit_plan:'premium',max_hold_s:v,time_exit:'15:00'})).next.some(x=>/holding limit/.test(x)));
  const council=A().context(held(102,{exit_plan:'source',rules:{book:'council',hold_s:90},max_hold_s:1800})).next;
  assert.deepEqual(council.filter(x=>/holding limit/.test(x)),['90 s holding limit']);
});
test('C8 each peer row carries the instance actually reported',()=>{
  const v=A().peerView(held(102));
  assert.ok(v.rows.length>0);
  for(const r of v.rows)assert.equal(r.instance,r.book);
  // not enumerable: stored stage records and their comparisons do not change
  assert.ok(!Object.keys(v.rows[0]).includes('instance'));
  const s=held(102);s.conductor.alignment.rows[0].instance='some_other_instance';
  const odd=A().peerView(s).rows[0];
  assert.equal(odd.state,'unavailable');assert.equal(odd.instance,'some_other_instance');
});
