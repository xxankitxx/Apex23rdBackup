"""Card, line and score: the faults fresh testers proved on the evening of 25 December. py -3.13 mend_a.py ROOT (the copy, or D:/ApexOptions)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
S = sys.argv[1].rstrip('/') + '/apex/static/'
sub(S + 'live-card.js', [
 # K1-1
 ("txt(w.text) || (w.used ? 'done for today' : 'no signal near')", "wait ? (w.src === t.src ? 'signal now' : 'waits its turn') : txt(w.text) || (w.used ? 'done for today' : DASH)", 1),
 # 46, K3-17: a sale that waits for a price
 ("const st = t ? t.status : v?.held ? 'held' : 'flat', names = c.names || {}", "const st = t ? t.status : v?.held ? 'held' : 'flat', selling = st === 'held' && /^selling/.test(txt(t?.why)), names = c.names || {}", 1),
 ("m.own = held ? '● HOLDING' :", "m.own = selling ? '● SELLING, WAITING FOR A PRICE' : held ? '● HOLDING' :", 1),
 ("num(t?.leavesInS) ? 'leaves in ' + span(t.leavesInS) : ''", "selling || !num(t?.leavesInS) ? '' : t.leavesInS >= 1 ? 'leaves in ' + span(t.leavesInS) : 'leaves now'", 1),
 ("m.word = s && !done && !hard ? txt(s.word) : '';", "m.word = s && !done && !hard && !selling ? txt(s.word) : ''; m.selling = selling;", 1),
 ("m.alt = m.word ? '' : !s ?", "m.alt = m.word ? '' : selling ? 'BEING SOLD' : !s ?", 1),
 ("mark(N.wtext, 'word', m.mirror);", "mark(N.wtext, 'word', m.mirror && !m.selling);", 1),
 ("s && !hard && !paused && !done && txt(s.word) ?", "s && !hard && !paused && !done && !selling && txt(s.word) ?", 1),
 # 24, K3-18: the last day of the option
 ("o?.expiry ? 'expires ' + day(o.expiry) : ''", "o?.expiry ? 'expires ' + (iso(o.expiry) === c.day ? 'TODAY' : day(o.expiry)) : ''", 1),
 ("names: root.ApexBooks, now, other:", "names: root.ApexBooks, now, day: isoDay(at ?? secs(t?.at) ?? wall()), other:", 1),
 ("  const clock = at => {", "  const isoDay = at => new Date((at + 19800) * 1000).toISOString().slice(0, 10), sod = s => { const q = /^(\\d\\d):(\\d\\d):(\\d\\d)/.exec(txt(s)); return q ? q[1] * 3600 + q[2] * 60 + +q[3] : NaN; };\n  const clock = at => {", 1),
 # K3-7: the last total seen is not the total at the sale
 ("done ? 'AT THE SALE' :", "done ? sod(t?.receipt?.at) - sod(when) > 10 ? 'LAST SEEN ' + when.slice(0, 5) : 'AT THE SALE' :", 1),
 # K1-11, K3-4, K3-19: what a sale now would leave
 ("      const q = mine ? v.sale : null, k = mine ? v.cost : null;\n      M.c = q && num(q.net) ? `If sold now, after charges ${q.est || q['+est'] ? 'about ' : ''}${rs(q.net)}",
  "      const q = mine ? v.sale : null, k = mine ? v.cost : null;\n      M.c = net != null ? `If sold now, after charges ${q.est || q['+est'] ? 'about ' : ''}${rs(net)}", 1),
 ("q && num(q.units) && num(q.of) ? `Bids seen take only", "q && num(q.units) && num(q.of) && q.units >= q.of ? 'If sold now: not known yet' : q && num(q.units) && num(q.of) ? `Bids seen take only", 1),
 ("if (q && num(q.ageMs) && q.ageMs >= 10000) M.c +=", "if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag) M.c +=", 1),
 ("    if (held) {\n      M.label = 'PROFIT NOW';", "    // The bids come about once a second, the price more often: never more than the price now would leave after the charge of selling.\n    const net = held && mine && num(v.sale?.net) ? num(t?.netRs) ? Math.min(v.sale.net, t.netRs - (num(v.cost?.sell) ? v.cost.sell : 0)) : v.sale.net : null;\n    if (held) {\n      M.label = 'PROFIT NOW';", 1),
 ("    const net = held && mine && num(v.sale?.net) && num(v.sale.ageMs) && v.sale.ageMs <= 3000 ? v.sale.net : null, evenAt =", "    const net3 = net != null && num(v.sale.ageMs) && v.sale.ageMs <= 1000 * LIM.tag ? net : null, evenAt =", 1),
 ("(net != null ? Math.round(net) <= 0 :", "(net3 != null ? Math.round(net3) <= 0 :", 1),
 ("rail(t, mine ? v.cost?.even : null, net)", "rail(t, mine ? v.cost?.even : null, net3)", 1),
 # K3-8, K1-8: levels
 ("to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${Math.round(q.away) ? Math.round(q.away) + ' to' : 'at'} ${inr.format(q.at)}` : '';",
  "gap = q => num(lv.price) ? Math.abs(Math.round(q.at) - Math.round(lv.price)) : Math.round(q.away), to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${gap(q) ? gap(q) + ' to' : 'at'} ${inr.format(q.at)}` : '';", 1),
 ("age = num(lv?.ageMs) && lv.ageMs >= 1000 * LIM.tag && !over ?", "age = num(lv?.ageMs) && lv.ageMs >= 1000 * LIM.say && !over ?", 1),
 # K3-15, K3-16: the bar
 ("num(t.niftyToTarget) ? ` · ${Math.round(t.niftyToTarget)} points away` : ''", "num(t.niftyToTarget) ? Math.round(t.niftyToTarget) > 0 ? ' · ' + away(t.niftyToTarget) : ' · reached' : ''", 1),
 ("const locked = t => num(t?.stop) && num(t.paid) && num(t.now) && t.stop >= t.paid && t.stop <= 5 * t.now;", "const onNifty = t => num(t.stop) && num(t.now) && t.stop > 5 * t.now && t.stop > 5000;      // an option that lost most of its price keeps its own stop\n  const locked = t => num(t?.stop) && num(t.paid) && num(t.now) && t.stop >= t.paid && !onNifty(t);", 1),
 ("const index = num(t.stop) && num(t.now) && t.stop > 5 * t.now, kind =", "const index = onNifty(t), kind =", 1),
 # 152: what stands under the pointer on the total
 ("    m.pct = s ?", "    m.totalTip = 'From −100, all against, to +100, all for. It buys nothing and sells nothing.' + (s && s === v && num(v.lo) && num(v.hi) && Math.round(v.hi) > Math.round(v.lo) ? ` The answers still missing can move it to between ${sg(Math.round(v.lo) + 0) || 0} and ${sg(Math.round(v.hi) + 0) || 0}.` : '');\n    m.pct = s ?", 1),
 ("put(N.total, m.total); cls(N.total,", "put(N.total, m.total); tip(N.total, m.totalTip); cls(N.total,", 1),
 # K1-13
 ("trail.push({ key: own, tin: Math.min(tin, at), at, total: v.total,", "trail.push({ key: own, tin: Math.min(tin, at), at, total: parse(v.shown) ?? v.total,", 1),
])
sub(S + 'score-trail.js', [
 ("    old: 5,          //", "    once: 1.5,       // the first full total this soon after the purchase is the one at the purchase\n    old: 5,          //", 1),
 # K1-3: the count starts with the first total that has all its answers; that is the purchase only when it came at once
 ("start: F && { v: R(F.v), n: F.n, at: F.at, atStart: t.open - t.tin <= CFG.late,", "start: F && { v: R(F.v), n: F.n, full: F.n === F.of, at: F.at, atStart: t.open - t.tin <= CFG.late,", 1),
 ("(s.atStart ? ' since bought' : ' since ' + hm(s.at))", "(!s.atStart ? ' since ' + hm(s.at) : s.at - v.tin <= CFG.once ? ' since bought' : s.full ? ' since the first full score' : ' since the first score')", 1),
 # K3-11: the extremes move with the total, the drawing once a second
 ("      text(N.back, w.back); cls(N.back,", "      text(N.ends, w.ends); text(N.back, w.back); cls(N.back,", 1),
 ("      text(N.ends, w.ends); text(N.x0, w.x0);", "      text(N.x0, w.x0);", 1),
])
sub(S + 'insights.js', [
 # K1-2, K1-5: which option the card speaks of while nothing is held
 ("const memory=new Map(); let pick=null, told='', fault=false;", "const memory=new Map(); let pick=null, told='', fault=false, shownAt=null, awaySince=null, nearMap=null;", 1),
 ("    if(s.pos){ pick=null; note(own.current); shelve(s.published_s); return; }\n    const near=rr=>[own.current,own.other].find(v=>v?.side===rr && v.strike===s.atm) ||\n      own.candidates?.get(`NIFTY|OPT|${s.w0}|${s.atm}|${rr}`) ||",
  "    if(s.pos){ pick=null; shownAt=null; note(own.current); shelve(s.published_s); return; }\n"
  "    const option=(k,rr)=>own.candidates?.get(`NIFTY|OPT|${s.w0}|${k}|${rr}`);\n"
  "    // From the signal to its purchase: the option of the signal, wherever it lies, with its own score.\n"
  "    const called=s.pos_pending?.key?own.candidates?.get(s.pos_pending.key):null;\n"
  "    if(called){\n"
  "      const o=option(called.strike,called.side==='CE'?'PE':'CE'); note(called); if(o) note(o);\n"
  "      pick={side:called.side,strike:called.strike,since:null,other:o?{side:o.side,strike:o.strike}:null}; shelve(s.published_s); return;\n"
  "    }\n"
  "    // Between two strikes the nearest one changes every few seconds: the one shown follows after ten, at once when it is two away.\n"
  "    if(shownAt==null || !option(shownAt,'CE') && !option(shownAt,'PE') || Math.abs(s.atm-shownAt)>=100){ shownAt=s.atm; awaySince=null; }\n"
  "    else if(s.atm===shownAt) awaySince=null;\n"
  "    else if((awaySince??=s.published_s)<=s.published_s-10){ shownAt=s.atm; awaySince=null; }\n"
  "    const near=rr=>[own.current,own.other].find(v=>v?.side===rr && v.strike===shownAt) || option(shownAt,rr) ||", 1),
 # K1-4
 ("    else if(said.crossing) line='at the '+whole(said.crossing)+' line';\n", "", 1),
 # K3-14: the count stands beside it already
 ("    else if(!enough) line=m.call.n+' of '+m.call.of+' answered';\n", "    else if(!enough) line='';\n", 1),
 # K1-6
 ("replace(/^data guard · /,'data check · '):'';", "replace(/^data guard · .*/,'data check'):'';", 1),
 # K1-12, K3-2: after a silence
 ("    m.seen=at; if(c) m.idle=", "    if(m.seen!=null && at-m.seen>3 && !m.back) m.back={at,n:m.call?.n||0};\n    m.seen=at; if(c) m.idle=", 1),
 ("    if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S){ m.part=[c.n,c.of]; c=null; } else settled=true;",
  "    // After a silence it is the same: until as many answers are back as before it.\n"
  "    if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back && at-m.back.at<SETTLE_S && c.n<m.back.n){ m.part=[c.n,c.of]; c=null; } else { settled=true; if(c) m.back=null; }", 1),
 # K1-8: the levels are those of the Nifty future, the same for every option
 ("for(const [k,v] of [['levels',map&&{...map,line:room(map,a.side)}]", "if(map) nearMap={v:map,at};\n    else if(nearMap && at>=nearMap.at && at-nearMap.at<OLD_S && (!m.levels || m.levels.at<nearMap.at)) m.levels={v:{...nearMap.v,line:room(nearMap.v,a.side)},at:nearMap.at};\n    for(const [k,v] of [['levels',map&&{...map,line:room(map,a.side)}]", 1),
 # K1-11: the charge of selling alone
 ("m.cost={rs:Math.round((r.buyFee+r.sellFees)*100)/100,", "m.cost={rs:Math.round((r.buyFee+r.sellFees)*100)/100,sell:Math.round(r.sellFees*100)/100,", 1),
])
