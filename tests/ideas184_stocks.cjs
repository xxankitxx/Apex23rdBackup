'use strict';
// docs/183 C-01 (stocks) and H-07 (stocks half). Constructed publications
// only: no feed, timer, engine or stored market sample. The real shared model
// (insight-model.js) drives the stock calculator in the cases marked "model";
// the others call window.ApexStocks.interrupt() / .reset() exactly as it does.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={sessionStorage:{getItem:()=>null,setItem(){}}};
for(const f of ['insight-stocks.js','insight-model.js'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static',f),'utf8'))(w);
const ROSTER=fs.readFileSync(path.join(__dirname,'../apex/rules/nifty50_20261125.csv'),'utf8').trim().split(/\r?\n/).slice(1)
  .map(l=>l.split(',')).map(([sym,,wt,group])=>[sym,Number(wt),group]);
assert.equal(ROSTER.length,50);
const BY=ROSTER.slice().sort((a,b)=>b[1]-a[1] || (a[0]<b[0]?-1:1));
const W=Object.fromEntries(ROSTER.map(r=>[r[0],r[1]]));
const DAY='2026-12-22', T0=100020;                                   // a whole clock minute
const near=(a,b,e=1e-9)=>assert.ok(Math.abs(a-b)<=e,a+' differs from '+b);

// One publication of the main stream, with the stock process's packet beside it.
function state(sec,o={}) {
  const day=o.day||DAY, t=T0+sec+(o.shift||0), lag=o.lag||0, px=o.px||(()=>100), age=o.age||(()=>lag+.5);
  w.niftyBreadth=o.packets||[{day,made:t-lag,stream:o.stream||'g1',status:'Streaming',asof:o.asof||'2026-11-25',
    verified:'2026-12-21',resolved:o.resolved??50,stats:o.stats,cash_health:o.health,
    stocks:(o.roster||ROSTER).map(([sym,wt,g],i)=>{
      const p=px(sym,sec,i);
      return p==null ? [sym,wt,g,null,null] : [sym,wt,g,t-age(sym,sec,i),p];
    })}];
  const s={now:day+' 10:01:00',feed:o.feed||'LIVE',mode:o.mode||'live',published_s:t,reconnects:o.reconnects??1,
    blackout:{on:!!o.blackout,gaps_today:o.gaps??0},eq:o.eq||[],atm:25000,w0:o.w0||'2026-12-24',
    health:{lag_s:.2},phase:'OPEN',champion:'conductor',trades:[],conductor:o.conductor,pos:o.pos};
  if(o.fut!=null)Object.assign(s,{fut_ltp:o.fut,fut_age:.1,fut_trade_age_s:.1});
  return s;
}
// Straight into the calculator.
const pub=(sec,o={})=>o.side==='both' ? ['CE','PE'].map(x=>w.ApexStocks(state(sec,o),x)) : w.ApexStocks(state(sec,o),o.side||'CE');
// Through the shared model: the stock row of its consolidated reading.
const via=(calc,sec,o={})=>calc.next(state(sec,o),o.side||'CE',null).current.rows.find(r=>r.id==='stocks');
const fresh=()=>{w.ApexStocks.reset();w.niftyBreadth=[];return w.ApexEvidence.create();};
const table=(r,title)=>r.facts.tables.find(x=>x.title.startsWith(title));
const row=(r,title,name)=>table(r,title).rows.find(x=>x[0].startsWith(name));
const badge=(r,re)=>r.facts.badges.find(b=>re.test(b.text));
const prov=r=>Object.fromEntries(r.facts.record.prov.split(';').map(x=>x.split('=')));
const ROST='The 50-name index roster', SRC='Price source by name', REL='Relative performance (same minute)';
let passed=0, total=0;
function check(name,fn) {
  total++;w.ApexStocks.reset();w.niftyBreadth=[];
  try{fn();console.log('ok',name);passed++;}
  catch(e){console.error('FAIL',name,'\n',e.stack||e.message);process.exitCode=1;}
}
check('D229 dated CSV weights show their true age and never claim a live verification',()=>{
  const sample=sec=>{
    const s=state(sec);
    const p=w.niftyBreadth[0];
    p.weights_source='dated_csv';delete p.verified;
    return w.ApexStocks(s,'CE');
  };
  for(let i=0;i<60;i+=5)sample(i);
  const row=sample(60);
  assert.equal(row.facts.record.weights_asof,'2026-11-25');
  assert.match(badge(row,/scored/).text,/static weights 27d old/);
});
// Two thirds of the names rise 0.04% over the first minute, one third fall.
const drift=(sym,sec,i)=>100*(1+(i%3?1:-1)*Math.min(sec,60)/60*.0004);
const expected=100*ROSTER.reduce((n,r,i)=>n+(i%3?1:-1)*r[1]*.4,0)/100;     // 0.04% against the plain 0.10% scale

// The interruptions the controller reports, each ending in a good publication at 60 s.
const CUTS={
  'ordinary reconnect':(step)=>{for(let s=0;s<60;s+=2)step(s);return {reconnects:2};},
  'counted gap':(step)=>{for(let s=0;s<60;s+=2)step(s);return {gaps:1};},
  '4.6 s without a publication':(step)=>{for(let s=0;s<=54;s+=2)step(s);step(55.4);return {};},
  'blackout':(step)=>{for(let s=0;s<56;s+=2)step(s);step(56,{blackout:true,gaps:1});step(58,{blackout:true,gaps:1});return {gaps:1};},
  'feed not LIVE':(step)=>{for(let s=0;s<56;s+=2)step(s);step(56,{feed:'STALE'});step(58,{feed:'STALE'});return {};},
  'conductor inputs paused':(step)=>{for(let s=0;s<58;s+=2)step(s);step(58,{conductor:{inputs:{paused:true}}});return {};},
  'stale held position':(step)=>{for(let s=0;s<58;s+=2)step(s);step(58,{pos:{stale:true,rr:'CE',strike:25000}});return {};},
};

check('C-01 reproduced: a controller that resets on a reconnect leaves the stock row blank for a minute',()=>{
  // What the shared model did before docs/184: every interruption called reset().
  for(let s=0;s<60;s+=2)pub(s,{px:drift});
  w.ApexStocks.reset();
  const blank=pub(60,{px:drift,reconnects:2});
  assert.equal(blank.value,null);assert.equal(blank.quality,0);
  assert.match(blank.reason,/Waiting for matched 1m quotes/);
  for(let s=62;s<120;s+=2)assert.equal(pub(s,{px:drift,reconnects:2}).value,null);
  assert.notEqual(pub(120,{px:drift,reconnects:2}).value,null);          // first numeric reading 60 s later
  // The calculator on its own kept the pair all along, which is all docs/182 section 8.2.1 had shown.
  w.ApexStocks.reset();
  for(let s=0;s<60;s+=2)pub(s,{px:drift});
  near(pub(60,{px:drift,reconnects:2}).value,expected);
});

check('model · every interruption keeps valid candle pairs; the row is numeric on the first publication after it',()=>{
  let calc=fresh();
  for(let s=0;s<60;s+=2)via(calc,s,{px:drift});
  const whole=via(calc,60,{px:drift}), wholePut=via(calc,60,{px:drift,side:'PE'});
  near(whole.value,expected);near(whole.quality,.60);near(wholePut.value,-expected);
  assert.equal(prov(whole).cut,'0');assert.equal(prov(whole).kept,'0');
  for(const [name,cut] of Object.entries(CUTS)) {
    calc=fresh();
    let before=null;                                              // wipes after the first publication opened the session
    const post=cut((s,o={})=>{const r=via(calc,s,{px:drift,...o});before??=calc.recovery?.().hard;return r;});
    const ce=via(calc,60,{px:drift,...post}), pe=via(calc,60,{px:drift,...post,side:'PE'});
    assert.equal(ce.scope,'50/50 scored',name);
    near(ce.value,whole.value);near(ce.quality,.60);              // the same reading as the unbroken stream
    near(pe.value,-ce.value);near(pe.quality,.60);                // and its mirror for the put
    const p=prov(ce);
    assert.equal(p.kept,'50',name);                               // every pair rests on a pre-interruption candle
    assert.match(p.cut,/^1@\d+$/,name);                           // one interruption, however many publications it lasted
    assert.equal(row(ce,SRC,BY[0][0])[7],'interruption',name);
    assert.equal(badge(ce,/before an interruption/).text,'50 intervals rest on candles from before an interruption');
    assert.equal(badge(ce,/before an interruption/).tone,'need');
    assert.match(ce.items.join('|'),/50 matched intervals start at a candle stored before an interruption/);
    if(calc.recovery){assert.equal(calc.recovery().hard,before,name);assert.ok(calc.recovery().soft>=1,name);}
    // One minute on, both ends are after the interruption and nothing is marked.
    for(let s=62;s<120;s+=2)via(calc,s,{px:drift,...post});
    const later=via(calc,120,{px:drift,...post});
    assert.equal(prov(later).kept,'0',name);assert.equal(badge(later,/before an interruption/),undefined);
    assert.match(prov(later).cut,/^1@6\d$/,name);
  }
});

check('interrupt(): a main-feed quote never pairs across it; first numeric 60 s after the first publication behind it',()=>{
  const a=BY[0][0], quote=ltp=>[{id:1,sym:a,ltp,age_s:.4,wn:W[a],wtag:'exact'}];
  for(const side of ['CE','PE']) {
    for(const roster of [true,false]) {                           // the dated roster with no candle, and no roster at all
      const o=ltp=>({side,eq:quote(ltp),...(roster?{px:()=>null}:{packets:[]})});
      w.ApexStocks.reset();
      for(let s=0;s<60;s+=5)pub(s,o(100));
      near(pub(60,o(101)).quality,.60*W[a]/100);                  // unbroken: it pairs
      w.ApexStocks.reset();
      for(let s=0;s<60;s+=5)pub(s,o(100));
      w.ApexStocks.interrupt();
      for(let s=60;s<120;s+=5)assert.equal(pub(s,o(101)).value,null,side+' '+s);
      const back=pub(120,o(102));                                 // 60 s after the first publication behind the cut
      near(back.quality,.60*W[a]/100);near(back.value,side==='CE'?100:-100);
      assert.equal(prov(back).kept,'0');                          // both ends are after it
    }
  }
});

check('valid same-source endpoints survive an interruption; incompatible ones fail',()=>{
  const [a,b,c]=[BY[0][0],BY[1][0],BY[2][0]];
  const quote=(sym,id,ltp)=>({id,sym,ltp,age_s:.4,wn:W[sym],wtag:'exact'});
  // a: primary quote at both ends. b: candle before, primary after. c and the rest: candles at both ends.
  const before={px:sym=>sym===a?null:100,eq:[quote(a,1,100)]};
  const after={px:sym=>sym===a||sym===b?null:100.05,eq:[quote(a,1,100.05),quote(b,2,100.05)]};
  for(let s=0;s<60;s+=5)pub(s,before);
  const [whole]=[pub(60,after)];
  assert.equal(whole.scope,'49/50 scored');                       // without an interruption only b fails (two sources)
  assert.equal(row(whole,SRC,a)[3],'scored 1/3');assert.equal(row(whole,SRC,a)[4],'primary');
  w.ApexStocks.reset();
  for(let s=0;s<60;s+=5)pub(s,before);
  w.ApexStocks.interrupt();
  const [ce,pe]=pub(60,{...after,side:'both'});
  assert.equal(ce.scope,'48/50 scored');
  assert.equal(row(ce,SRC,a)[3],'fresh, no 1m pair');             // a main-feed quote does not cross
  assert.equal(row(ce,SRC,b)[3],'fresh, no 1m pair');             // a candle and a quote never pair
  assert.equal(row(ce,SRC,b)[7],'source changed');
  assert.equal(row(ce,SRC,c)[3],'scored 1/3');assert.equal(row(ce,SRC,c)[4],'candle');
  assert.equal(row(ce,SRC,c)[7],'interruption');
  near(ce.quality,.60*(100-W[a]-W[b])/100);near(ce.value,50);near(pe.value,-50);
  assert.equal(prov(ce).kept,'48');assert.equal(prov(ce).chg,'1');
  assert.equal(row(ce,ROST,'Names whose price source changed')[1],1);
  // A candle too old for the moment it stands for fails on its own stamp, interruption or not.
  w.ApexStocks.reset();
  pub(0,{age:sym=>sym===c?9.9:.5});
  w.ApexStocks.interrupt();
  const old=pub(60.2,{px:()=>100.05});
  assert.equal(row(old,SRC,c)[3],'fresh, no 1m pair');assert.equal(old.scope,'49/50 scored');
  // A stream generation that returns behind a later one is still refused.
  w.ApexStocks.reset();
  pub(0,{stream:'9-1'});pub(.4,{stream:'9-2',px:()=>102});
  w.ApexStocks.interrupt();
  assert.equal(pub(60.5,{stream:'9-1',px:()=>101}).value,null);
});

check('the future is a main-feed price: no same-minute comparison and no usual gap across an interruption',()=>{
  const calm=sec=>100*(1+(Math.floor(sec/60)%2 ? .0002 : 0));
  const run=cutAt=>{
    w.ApexStocks.reset();
    for(let s=0;s<600;s+=5){ if(s===cutAt)w.ApexStocks.interrupt(); pub(s,{px:(sym,sec)=>calm(sec),fut:25000}); }
    if(cutAt===600)w.ApexStocks.interrupt();
    return pub(600,{px:()=>calm(540)*1.001,fut:25005});
  };
  const whole=run(-1);
  assert.equal(row(whole,REL,'Top 10')[8],'Stronger than future');assert.equal(row(whole,REL,'Top 10')[7],9);
  const now=run(600);                                             // the cut falls inside the minute being compared
  assert.equal(row(now,REL,'Top 10')[8],'Future not fresh at both ends');
  assert.equal(row(now,REL,'Top 10')[3],null);
  near(now.value,whole.value);near(now.quality,whole.quality);    // the score never used the future
  const mid=run(300);                                             // the cut falls five minutes back
  assert.equal(row(mid,REL,'Top 10')[8],'Stronger than future');
  assert.equal(row(mid,REL,'Top 10')[7],8);                       // the minute pair that spans it is not counted
});

check('the usual one-minute move survives an interruption for candles and dies with a reset',()=>{
  const [a,b]=[BY[0][0],BY[1][0]], T=1500;
  const swing={[a]:.0005,[b]:.002};
  const base=(sym,sec)=>100*(1+(Math.floor(sec/60)%2 ? swing[sym]||0 : 0));
  const px=(sym,sec)=>sec>=T ? base(sym,T-60)*1.001 : base(sym,sec);
  const run=(at,how)=>{
    w.ApexStocks.reset();
    for(let s=0;s<T;s+=5){ if(s===at)w.ApexStocks[how](); pub(s,{px}); }
    if(at===T)w.ApexStocks[how]();
    return pub(T,{px,side:'both'});
  };
  const [whole]=run(-1), [cut,cutPut]=run(T,'interrupt'), [wiped]=run(T,'reset');
  assert.equal(whole.facts.record.own_scale,50);
  assert.equal(cut.facts.record.own_scale,50);                    // every name still has its own scale
  near(cut.value,whole.value);near(cut.quality,whole.quality);near(cutPut.value,-cut.value);
  for(const sym of [a,b])near(row(cut,'Heavyweights',sym)[3],row(whole,'Heavyweights',sym)[3],1e-12);
  assert.equal(prov(cut).kept,'150');                             // all three intervals of all 50 names
  assert.equal(wiped.value,null);assert.equal(wiped.facts.record.own_scale,0);
  // A usual move built on main-feed quotes: minutes wholly on one side of the
  // interruption still count, the minute that spans it never does. Here the
  // quote jumps 5% across it, which would swamp the stock's usual 0.05%.
  const quote=(sec)=>[{id:1,sym:a,ltp:base(a,sec)*(sec>=600?1.05:1),age_s:.4,wn:W[a],wtag:'exact'}];
  const primary=at=>{
    w.ApexStocks.reset();
    let r;
    for(let s=0;s<=900;s+=5){ if(s===at)w.ApexStocks.interrupt(); r=pub(s,{px:()=>null,eq:quote(s)}); }
    return r;
  };
  const joined=primary(-1), split=primary(600);
  assert.equal(joined.facts.record.own_scale,1);assert.equal(split.facts.record.own_scale,1);
  assert.ok(row(joined,'Heavyweights',a)[3]>1);                   // one connection: the 5% minute is a real return
  near(row(split,'Heavyweights',a)[3],.05,1e-3);                  // across an interruption it is not a return at all
});

check('how long after a silence the row is numeric again: at once, or at the first matched one-minute endpoint',()=>{
  const px=(sym,sec)=>100+sec/1000;
  const resume=(gap,candles)=>{
    w.ApexStocks.reset();
    const o=candles ? {px} : {px:()=>null,eq:[{id:1,sym:BY[0][0],ltp:100,age_s:.4,wn:BY[0][1],wtag:'exact'}]};
    for(let s=0;s<=120;s+=2)pub(s,o);
    w.ApexStocks.interrupt();                                     // what the model does when now-last > 4.5
    for(let s=120+gap;s<=120+gap+70;s+=2) if(pub(s,o).value!=null)return s-(120+gap);
    return null;
  };
  assert.equal(resume(4.6,true),0);                               // candles: the pair is there on the first publication
  assert.equal(resume(30,true),0);
  assert.equal(resume(66,true),0);                                // the last candle before the silence is within 10 s of its moment
  assert.equal(resume(72,true),60);                               // otherwise: 60 s after the first publication behind it
  assert.equal(resume(300,true),60);
  for(const gap of [4.6,30,300])assert.equal(resume(gap,false),60);   // a main-feed quote: always 60 s
});

check('model · a backwards clock, a new day and another expiry wipe everything; no earlier vote returns',()=>{
  const up=(sym,sec)=>100+sec/100;
  // Backwards clock, straight after an interruption: the calculator sees it even though the model's clock was cleared.
  let calc=fresh();
  for(let s=100;s<=160;s+=2)via(calc,s,{px:up});
  assert.notEqual(via(calc,160,{px:up}).value,null);
  let r=via(calc,60,{px:()=>99,reconnects:2});
  assert.equal(r.value,null);assert.equal(prov(r).cut,'0');       // reset: not even the interruption count is left
  for(let s=62;s<120;s+=2)assert.equal(via(calc,s,{px:()=>99,reconnects:2}).value,null);
  r=via(calc,120,{px:()=>99,reconnects:2});
  assert.equal(r.scope,'50/50 scored');near(r.value,0);           // only the two publications after the reset are compared
  // Directly.
  w.ApexStocks.reset();
  pub(100);pub(160,{px:()=>101});
  w.ApexStocks.interrupt();
  assert.equal(pub(60,{px:()=>99}).value,null);
  assert.equal(pub(100,{px:()=>99}).value,null);                  // the earlier frame at this very second is gone
  // New day: yesterday's candles, marks and interruption are all gone.
  for(const viaModel of [true,false]) {
    calc=fresh();
    const step=(s,o)=>viaModel ? via(calc,s,o) : pub(s,o);
    for(let s=0;s<=1500;s+=4)step(s,{px:(sym,sec)=>100*(1+(Math.floor(sec/60)%2?.001:0))});
    w.ApexStocks.interrupt();
    const next={day:'2026-12-23',shift:86400-1500};               // the same clock second, one day on
    r=step(1500,{...next,px:()=>250});
    assert.equal(r.value,null);assert.equal(r.facts.record.matched_1m,0);
    assert.equal(prov(r).cut,'0');assert.equal(prov(r).chg,'0');
    for(let s=1504;s<1560;s+=4)step(s,{...next,px:()=>250});
    r=step(1560,{...next,px:()=>250.25});
    assert.equal(r.scope,'50/50 scored');near(r.value,100);near(r.quality,.60);
    assert.equal(r.facts.record.own_scale,0);                     // yesterday's usual moves do not scale today
    assert.equal(prov(r).kept,'0');
    // Yesterday's packet is never read for today.
    const stale=state(1620,{day:DAY,shift:next.shift,px:()=>999});
    stale.now='2026-12-23 10:01:00';
    assert.equal(w.ApexStocks(stale,'CE').facts.record.fresh,0);
  }
  // Expiry switch: the model resets, the calculator starts again.
  calc=fresh();
  for(let s=0;s<60;s+=2)via(calc,s,{px:up});
  const hard=calc.recovery?.().hard;
  r=via(calc,60,{px:up,w0:'2026-12-31'});
  assert.equal(r.value,null);
  if(calc.recovery)assert.equal(calc.recovery().hard,hard+1);
});

check('a changed weight or weight date never pairs with the old one, for returns or the usual move',()=>{
  const [a,b]=[BY[0][0],BY[1][0]];
  const px=(sym,sec)=>100*(1+(Math.floor(sec/60)%2?.0006:0));
  const moved=ROSTER.map(r=>r[0]===a?[r[0],r[1]-1,r[2]]:r[0]===b?[r[0],r[1]+1,r[2]]:r);    // still 100 in all
  for(const cut of [false,true]) {
    w.ApexStocks.reset();
    for(let s=0;s<600;s+=5)pub(s,{px});
    if(cut)w.ApexStocks.interrupt();
    let [ce,pe]=pub(600,{px,roster:moved,side:'both'});
    assert.equal(ce.scope,'48/50 scored');                        // the two re-weighted names have no compatible earlier end
    for(const sym of [a,b])assert.equal(row(ce,SRC,sym)[3],'fresh, no 1m pair');
    near(pe.value,-ce.value);
    for(let s=605;s<660;s+=5)pub(s,{px,roster:moved});
    ce=pub(660,{px,roster:moved});
    assert.equal(ce.scope,'50/50 scored');
    assert.equal(row(ce,'Heavyweights',a)[3],null);               // usual move: earlier minutes were another weight
    assert.notEqual(row(ce,'Heavyweights',BY[2][0])[3],null);     // an unchanged name keeps its own
    assert.equal(ce.facts.record.own_scale,48);assert.equal(ce.facts.record.plain_scale,2);
    // Another weight date: nothing pairs with the old list at all.
    w.ApexStocks.reset();
    for(let s=0;s<600;s+=5)pub(s,{px});
    if(cut)w.ApexStocks.interrupt();
    ce=pub(600,{px,asof:'2026-12-16'});
    assert.equal(ce.value,null);assert.equal(ce.facts.record.fresh,50);assert.equal(ce.facts.record.matched_1m,0);
    for(let s=605;s<660;s+=5)pub(s,{px,asof:'2026-12-16'});
    ce=pub(660,{px,asof:'2026-12-16'});
    assert.equal(ce.scope,'50/50 scored');assert.equal(ce.facts.record.own_scale,0);
    assert.equal(ce.facts.record.weights_asof,'2026-12-16');
  }
});

check('interrupt() is idempotent, counted once and shown; reset() clears the count',()=>{
  pub(0);
  for(let i=0;i<5;i++)w.ApexStocks.interrupt();                   // the model repeats it on every bad publication
  let r=pub(30);
  assert.equal(prov(r).cut,'1@30');
  assert.match(row(r,ROST,'Intervals resting on a candle')[3],/^last interruption 30 s ago · 1 so far$/);
  w.ApexStocks.interrupt();w.ApexStocks.interrupt();
  r=pub(60,{px:()=>100.1});
  assert.equal(prov(r).cut,'2@30');assert.equal(prov(r).kept,'50');
  assert.equal(row(r,ROST,'Intervals resting on a candle')[1],50);
  // Before anything was accepted there is nothing to separate.
  w.ApexStocks.reset();
  w.ApexStocks.interrupt();
  r=pub(0);
  assert.equal(prov(r).cut,'0');
  assert.match(row(r,ROST,'Intervals resting on a candle')[3],/^no interruption since the last reset$/);
  // An unusable publication is an interruption, not a new session (it used to wipe the history).
  w.ApexStocks.reset();
  for(let s=0;s<60;s+=5)pub(s);
  assert.equal(w.ApexStocks({published_s:NaN},'CE').value,null);
  assert.equal(w.ApexStocks(null,'CE').value,null);
  r=pub(60,{px:()=>100.1});
  assert.equal(r.scope,'50/50 scored');assert.equal(prov(r).cut,'1@5');assert.equal(prov(r).kept,'50');
});

check('H-07 · freshness: what the stock process refused, each name’s age and endpoints, weight per horizon',()=>{
  const [x,y,z]=[BY[0][0],BY[1][0],BY[2][0]];
  // y's candle was refused on arrival (over 5 s late): the page sees no price for it and cannot get it back.
  const health={[y]:[40,3,2,'stale'],[x]:[60,1,0,null]};
  pub(0,{age:sym=>sym===x?9.9:.5});
  const o={px:sym=>sym===y?null:100.1,age:sym=>sym===x?7.5:sym===z?2.3:.5,stats:{accepted:5000,stale:37,bad:0},health};
  const [ce,pe]=pub(60,{...o,side:'both'});
  for(const r of [ce,pe]) {
    assert.equal(r.scope,'49/50 scored');
    assert.equal(row(r,SRC,y)[3],'stale or missing');assert.equal(row(r,SRC,y)[5],null);
    assert.equal(row(r,SRC,y)[7],'late');
    assert.match(table(r,SRC).note,/Late: the stock process refused its latest candle\./);assert.ok(table(r,SRC).note.length<=320);
    near(row(r,SRC,x)[5],7.5);near(row(r,SRC,z)[5],2.3);        // age by name, by the price's own stamp
    near(row(r,SRC,x)[6],62.4);near(row(r,SRC,z)[6],58.2);      // seconds between that name's two ends
    assert.equal(row(r,SRC,BY[5][0])[6],60);assert.equal(row(r,SRC,BY[5][0])[7],null);
    const b=badge(r,/^Stock process refused/);
    assert.equal(b.text,'Stock process refused 37 late candles (over 5s) · 1 name now');assert.equal(b.tone,'need');
    const late=row(r,ROST,'Late candles refused');
    assert.equal(late[1],37);assert.match(late[3],/over 5 s late on arrival · never reach this page · latest refused for 1 name$/);
    assert.deepEqual(prov(r),{late:'37/1',cut:'0',kept:'0',ep:'58.2-62.4',chg:'0'});
    assert.equal(r.facts.record.limit_s,10);near(r.facts.record.oldest_s,7.5);
    assert.deepEqual(row(r,ROST,'Oldest price used').slice(1,3),[7.5,10]);
    assert.match(row(r,ROST,'Matched weight · last 1m')[3],/^ends 58\.2–62\.4 s apart · nominal 60$/);
    near(row(r,ROST,'Matched weight · last 1m')[1],100-W[y],.006);
    assert.equal(row(r,ROST,'Matched weight · prior 4m')[1],0);assert.equal(row(r,ROST,'Matched weight · prior 4m')[3],null);
    near(row(r,ROST,'Unseen allocation')[1],100-.60*(100-W[y]),.006);
    // All 49 scored names moved one way: 54.09 covered against 45.91 unseen cannot flip, and the row says only the size.
    assert.equal(row(r,ROST,'Unseen allocation')[3],'±'+Number((.20*(100-.60*(100-W[y]))).toFixed(2))+' pts');
    assert.equal(r.facts.record.can_flip,0);
    // The independent 50-name roster is named as such.
    assert.match(table(r,ROST).note,/separate stock process’s dated index list/);
    assert.match(table(r,ROST).note,/main feed’s own stock quotes and each book’s own list are smaller/);
  }
  // No count published (an older stock process): say so, never show zero.
  w.ApexStocks.reset();
  pub(0);
  const bare=pub(60,{px:()=>100.1});
  assert.equal(row(bare,ROST,'Late candles refused')[1],null);assert.equal(row(bare,ROST,'Late candles refused')[3],'not reported');
  assert.equal(prov(bare).late,'?/0');assert.equal(badge(bare,/^Stock process refused/),undefined);
  // A count of zero is a count.
  w.ApexStocks.reset();
  pub(0);
  assert.equal(prov(pub(60,{stats:{stale:0}})).late,'0/0');
  // The two limits are what they were: 10 s on the page, by the price's own stamp.
  w.ApexStocks.reset();
  pub(0);
  assert.equal(pub(60,{age:()=>10}).scope,'50/50 scored');
  w.ApexStocks.reset();
  pub(0);
  assert.equal(pub(60,{age:()=>10.001}).facts.record.fresh,0);
});

check('H-07 · 50 mapped / 50 fresh / 50 matched / 50 scored are four separate facts, on screen and in the record',()=>{
  const flags=r=>[r.facts.record.all50,...['Mapped by','Fresh price','Matched one-minute','Scored'].map(k=>row(r,ROST,k)[3])];
  const first=pub(0);
  assert.deepEqual(flags(first),['1100','all 50','all 50','not all 50','not all 50']);      // nothing to pair with yet
  assert.deepEqual(flags(pub(60,{px:()=>100.1})),['1111','all 50','all 50','all 50','all 50']);
  const gone=BY[49][0];
  const some=pub(120,{px:sym=>sym===gone?null:100.2,resolved:49});
  assert.deepEqual(flags(some),['0000','not all 50','not all 50','not all 50','not all 50']);
  assert.deepEqual(['Mapped by','Fresh price','Matched one-minute','Scored'].map(k=>row(some,ROST,k).slice(1,3)),
    [[49,50],[49,50],[49,50],[49,50]]);
  assert.deepEqual([some.facts.record.mapped,some.facts.record.fresh,some.facts.record.matched_1m,some.facts.record.scored],[49,49,49,49]);
  // Fresh but unmatched: a name that returns has a price and no earlier end.
  const back=pub(180,{px:()=>100.3});
  assert.deepEqual(flags(back),['1100','all 50','all 50','not all 50','not all 50']);
  assert.match(badge(back,/mapped/).text,/^50 mapped · 50 fresh · 49 matched 1m · /);
  for(const [sym,,]of [BY[0]])assert.equal(row(back,SRC,sym)[3].startsWith('scored'),true);
  assert.equal(row(back,SRC,gone)[3],'fresh, no 1m pair');
  // A put reports the same four facts.
  const put=pub(180,{px:()=>100.3,side:'PE'});
  assert.equal(put.facts.record.all50,'1100');
});

check('H-07 · time order is counted against the reverse order and never called a lead',()=>{
  // Stocks move in minute m, the future makes the same move in minute m+1.
  const leg=k=>[0,.03,-.02,.04,-.03,.02,.05,-.04,.03,-.02,.04,.01][k]||0;              // percent, by minute
  const level=(k)=>{let p=1;for(let i=1;i<=k;i++)p*=1+leg(i)/100;return p;};
  const px=(sym,sec)=>100*level(Math.floor(sec/60));
  const fut=sec=>25000*level(Math.floor(sec/60)-1);
  let ce,pe;
  for(let s=0;s<=660;s+=5)[ce,pe]=pub(s,{px,fut:fut(s),side:'both'});
  // Independent count from the same legs: minutes 1..11 are complete at 660 s.
  let first=0,firstN=0,after=0,afterN=0,same=0,sameN=0;
  for(let m=1;m<=11;m++) {
    const b=leg(m), f=leg(m-1);
    if(b&&f){sameN++;if(b*f>0)same++;}
    if(m>1){
      if(leg(m-1)&&f){firstN++;if(leg(m-1)*f>0)first++;}          // basket minute m-1, future minute m
      if(leg(m-2)&&b){afterN++;if(leg(m-2)*b>0)after++;}          // future minute m-1, basket minute m
    }
  }
  assert.equal(first,firstN);assert.ok(firstN>=9 && after<afterN);
  for(const r of [ce,pe]) {
    const a=row(r,ROST,'Basket minute, then future next minute'), b=row(r,ROST,'Future minute, then basket next minute');
    assert.deepEqual(a.slice(1,3),[first,firstN]);assert.deepEqual(b.slice(1,3),[after,afterN]);
    assert.deepEqual(row(r,ROST,'Same minute · same direction').slice(1,3),[same,sameN]);
    assert.equal(a[3],'time order not established');             // even here: one session, overlapping minutes
    assert.equal(b[3],'the fair comparison for the row above');
    assert.equal(r.facts.record.order,`${first}/${firstN};${after}/${afterN};same ${same}/${sameN}`);
    // Nothing the owner reads calls it a lead.
    const seen=JSON.stringify(r.facts.badges)+JSON.stringify(r.facts.tables)+r.detail+r.reason+r.items.join('|');
    assert.doesNotMatch(seen.replaceAll('not a lead',''),/\blead|\blag(s|ging)?\b/i);
    assert.match(table(r,REL).note,/does not show which moved first/);
  }
  assert.deepEqual(table(pe,ROST).rows.slice(13),table(ce,ROST).rows.slice(13));      // a market fact, the same for both sides
  // Counting is display only: the score is the same with no future at all.
  w.ApexStocks.reset();
  let bare;
  for(let s=0;s<=660;s+=5)bare=pub(s,{px});
  near(bare.value,ce.value);near(bare.quality,ce.quality);
  assert.equal(bare.facts.record.order,'0/0;0/0;same 0/0');
  // An interruption removes the minute pairs that span it from the count.
  w.ApexStocks.reset();
  let cut;
  for(let s=0;s<=660;s+=5){ if(s===300)w.ApexStocks.interrupt(); cut=pub(s,{px,fut:fut(s)}); }
  assert.ok(row(cut,ROST,'Basket minute, then future next minute')[2]<firstN);
});

check('the score itself is unchanged: same value and quality as the docs/182 arithmetic, calls and puts',()=>{
  const px=(sym,sec,i)=>{
    const up=i%3!==0, k=sec>=900?3:sec>=840?2:sec>=600?1:0;
    return 100*(1+(up?1:-1)*[0,.001,.0015,.002][k]);
  };
  for(const sec of [0,600,840])pub(sec,{px});
  const [ce,pe]=pub(900,{px,side:'both'});
  // By hand, on the plain 0.10% scale: 60%, 25% and 15% of each weight on the
  // last minute, the four before and the ten before, each against 0.10% x sqrt(minutes).
  const P=(sign,k)=>100*(1+sign*[0,.001,.0015,.002][k]);
  const vote=sign=>[[3,2,1,.60],[2,1,4,.25],[1,0,10,.15]].reduce((n,[to,from,mins,share])=>
    n+share*Math.max(-1,Math.min(1,100*(P(sign,to)/P(sign,from)-1)/(.10*Math.sqrt(mins)))),0);
  const byHand=ROSTER.reduce((n,r,i)=>n+r[1]*vote(i%3?1:-1),0);
  near(ce.value,byHand,1e-9);near(pe.value,-byHand,1e-9);near(ce.quality,1);near(pe.quality,1);
  near(.20*ce.quality*ce.value,ce.attribution.reduce((n,x)=>n+x.net,0));
  // With no numeric comparison the old field and the named one give the same reason.
  assert.equal(ce.facts.record.lead,'Future not fresh at both ends');assert.equal(ce.facts.record.rel_1m,ce.facts.record.lead);
});

check('facts stay bounded in the fullest state: ten badges, six tables, forty record keys',()=>{
  const health=Object.fromEntries(ROSTER.map(r=>[r[0],[1,1,0,'stale']]));
  const px=(sym,sec,i)=>100+(i%2?1:-1)*sec/700;
  for(const sec of [5,600,840])pub(sec,{px,fut:25000,stream:'9-'+sec});
  w.ApexStocks.interrupt();
  const gone=BY[40][0];
  for(const r of pub(900,{px:(sym,sec,i)=>sym===gone?null:px(sym,sec,i),fut:25010,stream:'9-9',side:'both',stats:{stale:123456},health})) {
    const f=r.facts;
    assert.equal(f.badges.length,10);
    for(const b of f.badges){assert.ok(b.text.length<=72,b.text);assert.ok(['plus','minus','need','quiet'].includes(b.tone));}
    for(const re of [/scored/,/mapped/,/^Weight 1m/,/^Same/,/^Missing:/,/^Unseen weight/,/kept across a candle reconnect/,
      /before an interruption/,/^Stock process refused 123456 late candles \(over 5s\) · 50 names now$/,/^Oldest price/])
      assert.ok(badge(r,re),String(re));
    assert.equal(f.tables.length,6);
    for(const t of f.tables) {
      assert.ok(t.head.length<=12 && t.rows.length<=60 && (t.note||'').length<=320 && t.title.length<=160,t.title);
      for(const x of t.rows){assert.equal(x.length,t.head.length);for(const c of x)assert.ok(c==null || String(c).length<=120);}
    }
    const keys=Object.keys(f.record);
    assert.equal(keys.length,40);
    for(const k of keys){
      assert.ok(f.record[k]===null || ['number','string'].includes(typeof f.record[k]),k);
      if(typeof f.record[k]==='string')assert.ok(f.record[k].length<=60,k+' '+f.record[k]);
    }
    for(const k of ['lead','rel_1m','all50','order','prov','mapped','fresh','matched_1m','scored','w_1m','w_4m','w_10m','unseen','oldest_s','limit_s','bridged'])
      assert.ok(k in f.record,k);
    const text=JSON.stringify(f);
    assert.deepEqual(JSON.parse(text),f);
    assert.ok(text.length<11000,String(text.length));
  }
});

console.log(passed===total && !process.exitCode ? 'PASS '+total+' constructed stock cases for docs/183 C-01 and H-07' :
  'FAILED '+(total-passed)+' of '+total+' stock cases');
if(passed!==total)process.exitCode=1;
