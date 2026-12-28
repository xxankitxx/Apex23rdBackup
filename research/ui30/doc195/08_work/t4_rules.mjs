// The hold and break rules at their edges, through the page's exported function. Level 25400 (round number), half-width 3 points (no volatility reading).
// So +2.5 widths = 25407.5, -2 widths = 25394, band = 25397 to 25403. All prices are made up.
import {load,pub,row,OPEN} from './rig.mjs';
let bad=0; const say=(n,ok,got)=>{ if(!ok)bad++; console.log(ok?'ok  ':'FAIL',n,'|',got); };
const at=(a,p=25400)=>{ const z=a.re.FUT?.support, u=a.ruler?.below; return z&&Math.abs((z.p??z.level??z.at??p)-p)<1?{held:z.count,failed:z.failed,stalled:z.stalled,D:z.depth,S:z.strength}:{held:0,below:u?[u.at,u.held,u.failed]:null}; };
function go(){ const w=load(); let t=OPEN+60, last; return {hold(px,n=1){for(let i=0;i<n;i++){last=row(w,pub(w,t,px));t++;}return last;},w}; }
const start=()=>{const g=go(); g.hold(25420,2); g.hold(25410); g.hold(25401); return g;};               // left the band, came back: a visit has begun
{ const g=start(); g.hold(25401,89); const a=g.hold(25407.5); say('+2.5 widths exactly 90 s after the touch is a hold',at(a).held===1,JSON.stringify(at(a))); }
{ const g=start(); g.hold(25401,90); const a=g.hold(25407.5); say('one second later (91 s) is no hold',at(a).held===0,JSON.stringify(at(a))); }
{ const g=start(); const a=g.hold(25407.4,20); say('+2.47 widths is no hold',at(a).held===0,JSON.stringify(at(a))); }
{ const g=go(); g.hold(25401,5); const a=g.hold(25420,3); say('a price that never left the band first earns no hold when it leaves',at(a).held===0,JSON.stringify(at(a))); }
{ const g=start(); g.hold(25420); g.hold(25401); g.hold(25394.1,3); const a=g.hold(25420); say('-1.97 widths and back is still a hold, not a break',at(a).held===2&&at(a).failed===0,JSON.stringify(at(a))); }
{ const g=start(); g.hold(25420); g.hold(25401); g.hold(25394); const a=g.hold(25420,2); say('-2 widths is a break',at(a).held===1&&at(a).failed===1,JSON.stringify(at(a))); }
{ const g=start(); g.hold(25420); g.hold(25401,92); const a=g.hold(25420,2); say('90 s in the band without a result is a stall and counts half a test',at(a).stalled===1,JSON.stringify(at(a))); }
{ const g=start(); g.hold(25420); const a0=g.hold(25380), a=g.hold(25420,2); say('a jump straight through a level that held is a break too',at(a).failed===1,JSON.stringify(at(a))); }
{ const g=go(); g.hold(25420,2); let a; for(let i=0;i<20;i++){g.hold(25410);g.hold(25401);a=g.hold(25420);} say('twenty holds are counted as twelve',at(a).held===12,JSON.stringify(at(a))); }
{ const g=start(); let a=g.hold(25420,2699); const x=at(a); a=g.hold(25420,3); say('a hold is dropped after 45 minutes',x.held===1&&at(a).held===0,'before '+JSON.stringify(x)+' after '+JSON.stringify(at(a))); }
{ // travel keeps the largest distance of the next five minutes: strength can rise after the hold without a new test
  const g=start(); const a=g.hold(25408), s1=at(a).S; g.hold(25418,5); const b=g.hold(25408), s2=at(b).S; say('strength rises after the hold while the price runs away (no new test)',s2>s1,`${s1} -> ${s2} at the same price, 6 s later`); }
{ // covered points show the budget shares: futures side .3 of 15, one premium side .025 of 15, both times depth .5
  const g=start(); const a=g.hold(25420); say('budget share: one held futures side covers 15 x 0.30 x 0.5 = 2.25',Math.abs(a.covered-2.25)<.02,a.covered.toFixed(3)); }
console.log(bad?bad+' failed':'all as the document says'); process.exitCode=bad?1:0;
