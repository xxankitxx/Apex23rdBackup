// Tries the proposed fixes on a COPY of the page (work/static); nothing under apex/ is touched.
import fs from 'node:fs'; const D = 'work/static/', did = [];
const put = (f, a, b, id) => { const s = fs.readFileSync(D + f, 'utf8'), n = s.split(a).length - 1; if (n !== 1) throw Error(`${id}: ${n} places in ${f}`); fs.writeFileSync(D + f, s.replace(a, () => b)); did.push(id); };
// 1 the box of the book that gave the signal
put('live-card.js', "txt(w.text) || (w.used ? 'done for today' : 'no signal near')", "wait ? (w.src === t.src ? 'signal now' : 'after this signal') : txt(w.text) || (w.used ? 'done for today' : '–')", 'F1');
// 2 the option of the signal keeps its own score between the signal and the purchase; 5 the strike shown waits 10 s
put('insights.js', "    const near=rr=>[own.current,own.other].find(v=>v?.side===rr && v.strike===s.atm) ||\n      own.candidates?.get(`NIFTY|OPT|${s.w0}|${s.atm}|${rr}`) ||",
  "    const called=s.pos_pending?.key ? own.candidates?.get(s.pos_pending.key) : null;\n    if(called){ const o=own.candidates.get(`NIFTY|OPT|${s.w0}|${called.strike}|${called.side==='CE'?'PE':'CE'}`); note(called); if(o) note(o);\n      pick={side:called.side,strike:called.strike,since:null,other:o?{side:o.side,strike:o.strike}:null}; shelve(s.published_s); return; }\n" +
  "    if(shownAt==null || !own.candidates?.has(`NIFTY|OPT|${s.w0}|${shownAt}|CE`) && !own.candidates?.has(`NIFTY|OPT|${s.w0}|${shownAt}|PE`)) { shownAt=s.atm; atmSince=null; }\n" +
  "    else if(s.atm===shownAt) atmSince=null; else if((atmSince??=s.published_s)<=s.published_s-10) { shownAt=s.atm; atmSince=null; }\n" +
  "    const near=rr=>[own.current,own.other].find(v=>v?.side===rr && v.strike===shownAt) ||\n      own.candidates?.get(`NIFTY|OPT|${s.w0}|${shownAt}|${rr}`) ||", 'F2+F5');
put('insights.js', "const memory=new Map(); let pick=null,", "const memory=new Map(); let shownAt=null, atmSince=null, pick=null,", 'F5 state');
// 3 the small text at the line of 20
put('insights.js', "    else if(said.crossing) line='at the '+whole(said.crossing)+' line';\n", '', 'F3');
// 6 the reason of a pause
put('insights.js', "replace(/^data guard · /,'data check · '):'';", "replace(/^data guard · .*/,'data check'):'';", 'F6');
// 4 the caption of the line
put('score-trail.js', "(s.atStart ? ' since bought' : ' since ' + hm(s.at)) + ' (was ' + (sg(s.v) || '0') + (s.n !== v.n ? ' on ' + s.n + ' answers' : '') + ')'", "(!s.atStart ? ' since ' + hm(s.at) : s.at - v.tin <= 1.5 ? ' since bought' : ' since the first ' + s.n + ' answers') + ' (was ' + (sg(s.v) || '0') + (s.n !== v.n && !(s.atStart && s.at - v.tin > 1.5) ? ' on ' + s.n + ' answers' : '') + ')'", 'F4');
// 7 the percent after the sale; 8 a negative best
put('app.js', "units: t.qty ?? null, netRs: v.receipt.rs });", "units: t.qty ?? null, netRs: v.receipt.rs, netPct: mem.debit > 0 && Number.isFinite(v.receipt.rs) ? 100 * v.receipt.rs / mem.debit : null });", 'F7');
put('app.js', "v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;", "v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit; mem.debit = debit;", 'F7b');
put('app.js', "bestRs: debit === null || !(mem.best > 0) ? null : mem.best * qty - debit,", "bestRs: debit === null || !(mem.best > 0) || mem.best * qty <= debit ? null : mem.best * qty - debit,", 'F8');
console.log(did.join(' '));
put('live-card.js', "trail.push({ key: own, tin: Math.min(tin, at), at, total: v.total, n: v.answered", "trail.push({ key: own, tin: Math.min(tin, at), at, total: parse(v.shown) ?? v.total, n: v.answered", 'F13');
