'use strict';
// 25 Dec evening, second part: the trade's own figures (app.js ApexTrade) and the card's use of them. Faults proven by the testers K1 and K3.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const src=fs.readFileSync(path.join(__dirname,'trade_view_25dec.cjs'),'utf8'),cutAt="test('Pullback: stop 10 %";A.ok(src.indexOf(cutAt)>0);
const {page,flat,held,P,PB,OR,near,app}=new Function('require','__dirname',src.slice(0,src.indexOf(cutAt)).replace("'use strict';","")+';return {page,flat,held,P,PB,OR,near,app}')(require,__dirname);
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,6).join(' '));}};
const sold={...PB,exit:120,fill_exit:119.5,fill_out:'touch',net_rs:2300,fees_rs:120,pnl_rs:2600,pnl_pts:20,reason:'TARGET (premium +20 %)',time_out:'11:17:00',hold_s:1030,capital_after:102300};
const after=()=>flat({trades:[sold],book:{trades:1,acct:{day_rs:2300,wins:1,losses:0}}});
test('K3-3, K1-9 after the sale the per cent stays beside the result: the result over the price paid, as the engine counts it',()=>{
  const g=page();g.set(held(PB,{pos:{last:120}}));g.refresh();g.set(after());const v=g.refresh();
  A.equal(v.status,'sold');near(v.netPct,100*2300/(101*130));near(v.receipt.pct,100*2300/(101*130));
  g.clock.ms+=61000;g.set({...after()});const w=g.refresh();A.equal(w.status,'flat');near(w.receipt.pct,100*2300/(101*130));
});
test('K3-9 while held the per cent is the profit over the price paid, the same base as after the sale',()=>{
  const g=page();g.set(held(PB,{pos:{last:110}}));const v=g.view();near(v.netRs,110*130-101*130-40);near(v.netPct,100*(110*130-101*130-40)/(101*130));
});
test('K1-10 a best that never paid the charge of buying is no best: nothing is shown, and nothing is "given back"',()=>{
  const g=page();g.set(held(PB,{pos:{last:101.2,best_prem:101.2}}));const v=g.view();near(v.netRs,101.2*130-101*130-40);A.equal(v.bestRs,null);A.equal(v.tradeBackRs,null);
  g.set(held(PB,{pos:{last:112,best_prem:112}}));near(g.refresh().bestRs,112*130-101*130-40);
});
test('K1-10, K3-6 in a data pause the price stands still, and so does the best: no gain is "given back" on a price that did not move',()=>{
  const g=page();g.set(held(PB,{pos:{last:110,best_prem:110}}));let v=g.refresh();near(v.bestRs,110*130-101*130-40);
  g.set(held(PB,{pos:{last:110,best_prem:118,mark_stale:true},s:{blackout:{on:true,why:'data gap'}}}));v=g.refresh();
  A.equal(v.state,'paused');near(v.now,110);near(v.bestRs,110*130-101*130-40);near(v.tradeBackRs,0);
  g.set(held(PB,{pos:{last:116,best_prem:118}}));v=g.refresh();A.equal(v.state,'live');near(v.bestRs,118*130-101*130-40);near(v.tradeBackRs,2*130);   // back: the engine's best counts again
});
test('K3-5, K3-6 a data pause in which the guard lets stops act: the engine sends the price and the page shows it, as live',()=>{
  const g=page();g.set(held(PB,{pos:{last:110}}));g.refresh();
  g.set(held(PB,{pos:{last:114},s:{blackout:{on:true,exits_ok:true,why:'data guard · resuming'}}}));let v=g.refresh();A.equal(v.state,'live');near(v.now,114);near(v.netRs,114*130-101*130-40);
  g.set(held(PB,{pos:{last:117,mark_stale:true},s:{blackout:{on:true,exits_ok:true}}}));v=g.refresh();A.equal(v.state,'paused');near(v.now,114);     // the engine itself calls the price old
  g.set(held(PB,{pos:{last:117},s:{blackout:{on:true}}}));v=g.refresh();A.equal(v.state,'paused');near(v.now,114);                                    // stops wait too: the old price stands
});
test('K3-12 NEAR STOP and NEAR TARGET come when the voice says so: within 4 % of the entry price, off after a second beyond 5.6 %',()=>{
  const g=page(),at=px=>{g.set(held(PB,{pos:{last:px}}));return g.refresh().near;};
  A.equal(at(94.1),null);A.equal(at(94),'stop');A.equal(at(95),'stop');A.equal(at(96),'stop');g.clock.ms+=1100;A.equal(at(96),null);
  A.equal(at(115.9),null);A.equal(at(116),'target');
});
test('K3-12 a stop on the Nifty keeps its own measure, a quarter of the way',()=>{
  const g=page(),at=spot=>{g.set(held(OR,{pos:{last:100},s:{spot}}));return g.refresh().near;};A.equal(at(24930),null);A.equal(at(24925),'stop');
});
test('K3-13 a result of a few paise is ₹0, without a sign and without a colour of its own',()=>{
  const f=n=>new Function(app.match(/^const nil = .*$/m)[0]+'\n'+app.match(/^const inr = .*$/m)[0]+'\n'+app.match(/^const sinr = .*$/m)[0]+'\nreturn [inr(arguments[0]),sinr(arguments[0])];')(n);
  A.deepEqual(f(-.4),['₹0','₹0']);A.deepEqual(f(.4),['₹0','₹0']);A.deepEqual(f(-.6),['−₹1','−₹1']);A.deepEqual(f(12.2),['₹12','+₹12']);
});
// 28 Dec: the header is painted before the card is refreshed, so it counts the open result itself from the same mark (the card's view could be a tick behind)
test('K3-10 the top line counts the open result from the same mark as the card',()=>{A.match(app,/const b = \(S && S\.book\) \|\| \{\}, open = pa \? own : rs;/);});
// ---- the card keeps it
const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(__dirname,'..','apex','static',f),'utf8'))(w);
const gg={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(gg);const {STATES,RIG}=gg,T0=1766554614.2;
w.ApexBooks={name:c=>c,short:c=>c};
test('K3-20 a minute after the sale, and on a page opened after it, the kept result still has its per cent',()=>{
  const box={o:{},getItem(k){return this.o[k]??null;},setItem(k,v){this.o[k]=v;}},k=w.ApexLiveCard.control({store:box,clock:()=>0,wall:()=>T0});k.step(...STATES.for);
  const r={...STATES.last[1].receipt,pct:21.4},m=k.step(STATES.last[0],{...STATES.last[1],receipt:r}).m;A.equal(m.status,'flat');A.equal(m.small[0].more,'25500 PUT · +21.4%');          // 28 Dec: the card is back at the market; the kept result and its per cent stand in LAST TRADE
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases, the trade figures');process.exit(bad?1:0);
