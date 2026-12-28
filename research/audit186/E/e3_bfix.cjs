'use strict';
// Auditor E, gap 3: a sale on the session boundary through the page's stage journal
// (apex/static/insight-model.js create().next -> finish/stage/settle/decide). Reuses auditor B's harness (h.cjs), which
// loads the fixtures of tests/ideas184_model.cjs and the CURRENT insight-model.js. Constructed publications only.
const {model,held,closedRow,flatWith,pos}=require('D:/ApexOptions/research/audit186/B/h.cjs');
const store=()=>{const m=new Map();return {getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),_m:m};};
const FIX=require('fs').readFileSync('D:/ApexOptions/research/audit186/B/fix/apex/static/insight-model.js','utf8');const mk=()=>{const w=model();new Function('window',FIX)(w);w.sessionStorage=store();const m=w.ApexEvidence.create();m.w=w;return m;};
const feed=(m,...steps)=>{for(const s of steps)m.next(s,'CE');return m;};
const d=x=>!x?'NONE':x.gap?`GAP (${x.note})`:`reading@${x.at} age ${x.age??'-'}${x.lag!==undefined?' lag '+x.lag:''}`;
const show=(name,m)=>{const st=m.journal().stages;
  if(!st.length){console.log(name.padEnd(58),'-> NO STAGE RECORD AT ALL');return;}
  const s=st[0][1];console.log(name.padEnd(58),'-> fill',d(s.fill||s.first),'| decision',d(s.decision),'| close',d(s.close));};
const term=(s,o={})=>({...s,feed:'DONE',phase:'CLOSED',...o});
const END=200;                                  // "the session-end second" on the fixtures' clock (pos.t_in = 101.2)
const row=(t_out,x={})=>closedRow({t_out,reason:'TIME (session end)',...x});
console.log('fixture position',JSON.stringify(pos));

console.log('\n(i) closed row with t_out exactly at the session-end second, arriving on a DONE/CLOSED publication');
show('i-a  held 199.5 | DONE@200 flat + row t_out=200',feed(mk(),held(198),held(199),held(199.5),term(flatWith(END,[row(END)]))));
show('i-b  same, phase CLOSED only (feed still LIVE)',feed(mk(),held(198),held(199),held(199.5),{...flatWith(END,[row(END)]),phase:'CLOSED'}));
show('i-c  last held reading AT 200 | DONE@200.5 row t_out=200',feed(mk(),held(199),held(END),term(flatWith(200.5,[row(END)]))));
show('i-d  only reading 194 (6 s before) | DONE@200 row=200',feed(mk(),held(193),held(194),term(flatWith(END,[row(END)]))));
show('i-e  same publication repeated 3x (gateway re-sends)',feed(mk(),held(199),held(199.5),term(flatWith(END,[row(END)])),term(flatWith(END,[row(END)])),term(flatWith(END,[row(END)]))));

console.log('\n(ii) still open on the last live publication; closed row only on a terminal publication');
show('ii-a held 199.5 | DONE@200.5 flat + row t_out=200.2',feed(mk(),held(199),held(199.5),term(flatWith(200.5,[row(200.2)]))));
show('ii-b DONE@200.5 STILL HELD | DONE@201 flat + row 200.2',feed(mk(),held(199),held(199.5),term(held(200.5)),term(flatWith(201,[row(200.2)]))));
show('ii-b live control: held 199.5 | LIVE flat@200.5 + row 200.2',feed(mk(),held(199),held(199.5),flatWith(200.5,[row(200.2)])));
show('ii-c DONE@200.5 flat, NO row | DONE@201 flat + row 200.2',feed(mk(),held(199),held(199.5),term(flatWith(200.5,[])),term(flatWith(201,[row(200.2)]))));
show('ii-d terminal publications never carry the row',feed(mk(),held(199),held(199.5),term(held(200.5)),term(flatWith(201,[])),term(flatWith(202,[]))));
{ // a paused but NOT terminal publication (live feed not LIVE, phase not CLOSED) carries the row
  const dead=s=>({...s,feed:'DEAD',phase:'CAS-MATCH'});
  const m=feed(mk(),held(199),held(199.5),dead(flatWith(200.5,[row(200.2)])),dead(flatWith(201,[row(200.2)])));
  show('ii-e feed DEAD (not DONE), phase CAS-MATCH, flat + row',m);
  feed(m,term(flatWith(202,[row(200.2)])));show('ii-e   ...then a CLOSED publication @202',m);
  const m2=feed(mk(),held(199),held(199.5),dead(flatWith(200.5,[row(200.2)])),flatWith(201,[row(200.2)]));
  show('ii-e   ...or the feed comes back LIVE @201',m2);
}

console.log('\n(iii) the day rolls before the closed row is seen; and what reset("session") does to an unsettled held trade');
{
  const m=feed(mk(),held(198),held(199),held(199.5));
  const scope1=m.journal().scope;
  show('iii-a day 1, held, unsettled',m);
  const next=flatWith(90000,[]);next.now='2026-12-24 09:00:05';
  feed(m,next);
  show('iii-a first publication of 2026-12-24 (flat, new list)',m);
  console.log('     scope changed:',scope1!==m.journal().scope,'| day-1 stages left in sessionStorage:',m.w.sessionStorage.getItem(scope1+'#stages'));
  // the old day's row turning up under the new date (engine not restarted, list not cleared)
  const late=flatWith(90001,[row(200.2)]);late.now='2026-12-24 09:00:06';
  feed(m,late);show('iii-b day 2 publication that still lists the old row',m);
  console.log('     review() for that row -> stages:',JSON.stringify(m.next(late,'CE').reviews[0]?.stages??null));
}
{ // scope flips for ONE publication while the trade is held (conductor.fault is part of the scope key), then flips back
  const m=mk();feed(m,held(198),held(199),held(199.5));
  const f=held(200);f.conductor.fault='x';
  feed(m,f);show('iii-c one publication with conductor.fault set (held)',m);
  feed(m,held(200.5));show('iii-c fault clears, still held @200.5',m);
  feed(m,flatWith(201.5,[row(201)]));show('iii-c sale 201, row @201.5',m);
  const m2=mk();feed(m2,held(198),held(199),held(199.5));const f2=held(200);f2.conductor.fault='x';
  feed(m2,f2,flatWith(201.5,[row(200.2)]));show('iii-d fault publication, then the sale with NO held reading after',m2);
  const m3=mk();feed(m3,held(198),held(199),held(199.5));const f3=flatWith(200.5,[row(200.2)]);f3.conductor.fault='x';
  feed(m3,f3);show('iii-e the closed row arrives ON the publication whose scope changed',m3);
  const back=flatWith(201,[row(200.2)]);feed(m3,back);show('iii-e   ...and the scope then returns',m3);
}

console.log('\n(iv) expiry-day contract cut-off: sale at "15:25" (t=150), the session continues to 200');
{
  const m=feed(mk(),held(148),held(149),held(149.6),flatWith(150.4,[row(150,{reason:'TIME (expiry contract 15:25)'})]));
  show('iv-a normal live close at the cut-off',m);
  for(let t=151;t<200;t+=4)feed(m,flatWith(t,[row(150)]));
  feed(m,term(flatWith(END,[row(150)])));show('iv-a ...session runs on flat, then CLOSED',m);
  const roll=flatWith(151,[row(150)]);roll.w0='2026-12-31';
  const m2=feed(mk(),held(148),held(149),held(149.6),flatWith(150.4,[row(150)]),roll);
  show('iv-b HYPOTHETICAL: w0 moves to the next expiry afterwards',m2);
  const m3=feed(mk(),held(148),held(149),held(149.6),{...roll,published_s:150.4});
  show('iv-c HYPOTHETICAL: w0 moves ON the publication with the row',m3);
}

console.log('\n(v) t_out one second AFTER the last published_s');
{
  const m=feed(mk(),held(198),held(199),held(199.5),flatWith(END,[row(END+1)]));
  show('v-a flat@200, row t_out=201',m);
  feed(m,flatWith(END,[row(END+1)]),flatWith(END,[row(END+1)]));show('v-a ...same publication re-sent',m);
  const mt=feed(mk(),held(198),held(199),held(199.5),term(flatWith(END,[row(END+1)])),term(flatWith(END,[row(END+1)])));
  show('v-b terminal@200, row t_out=201 (last publication ever)',mt);
  feed(m,flatWith(201,[row(END+1)]));show('v-c a later publication @201 arrives',m);
  const m4=feed(mk(),held(198),held(199),held(199.5),flatWith(END,[row(END+1)]),flatWith(206,[row(END+1)]));
  show('v-d next publication only @206 (silence > 4.5 s)',m4);
  const m5=feed(mk(),held(198),held(199),held(199.5),flatWith(END,[row(END+1)]),flatWith(205,[]),flatWith(1101,[]),flatWith(1102,[row(END+1)]));
  show('v-e row usable only after 900 s parked',m5);
}
