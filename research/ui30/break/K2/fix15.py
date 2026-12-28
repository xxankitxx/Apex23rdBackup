# The open repairs of tester K2, tried on a COPY of the installed page (25 Dec, 23:38). Nothing under apex/ is touched: P is my copy.
# Each old text occurs exactly once in the installed file; to apply one by hand, take its pair of texts.
P="D:/ApexOptions/research/ui30/break/K2/copy15fix/static/"
def sub(name,old,new):
    b=open(P+name,"rb").read().decode("utf-8"); crlf="\r\n" in b; b=b.replace("\r\n","\n"); assert b.count(old)==1,(name,b.count(old),old[:80]); b=b.replace(old,new)
    open(P+name,"wb").write((b.replace("\n","\r\n") if crlf else b).encode("utf-8"))
# K2-13: the bids carry exchange stamps of 1 to 5 s: at 3 s the age comes and goes every second
sub("live-card.js","if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.tag && !(tTag","if (q && num(q.ageMs) && q.ageMs >= 6000 && !(tTag")
# K2-14: on an expiry day the watched options stop trading at 15:30; that is not a frozen feed
sub("app.js","function renderHealth(h) {","function renderHealth(h, s) {")
sub("app.js","renderHealth(s.health);","renderHealth(s.health, s);")
sub("app.js",'const why = fr.length ? "Frozen quotes"','const ended = !!s?.expiry_close && String(s.now || "").slice(11, 16) >= s.expiry_close, why = fr.length && !ended ? "Frozen quotes"')
# K2-11: closing auction, the Nifty in the header runs on estimates
sub("app.js",'  hdrNum("spot", spot);\n','  hdrNum("spot", spot);\n  put($("t-spot").querySelector(".lbl"), /^CAS/.test(s.phase || "") ? "Nifty, auction" : "Nifty");\n')
# K2-15: after the last purchase time the two book rows are not a bare dash
sub("live-card.js","|| (w.used ? 'done for today' : DASH), points:","|| (w.used ? 'done for today' : t?.buysOpen === false ? 'not buying now' : DASH), points:")
# K2-16: a pause while the stocks are still "Waiting": the words about buyers and sellers get the age
sub("live-card.js","stock || 'Waiting for the stocks', more: two ? '' : orders, long,","stock || 'Waiting for the stocks', more: two ? '' : orders + (!stale && num(vAge) && vAge >= LIM.say && orders && !/^Waiting/.test(orders) ? ' · ' + ago(vAge) + ' old' : ''), long,")
# K2-17: the links in the header must not live from "the room that is left": at fixed widths as before, now with the two new boxes counted in
sub("style.css",".bar-top > .hgive.first { flex-shrink: 1000; }\n",""".bar-top > .hgive.first { flex-shrink: 1000; }
/* K2-17: the links used the room these boxes take now, and came and went with every digit (28 times in 70 s at 1536). Fixed widths again, with
   the boxes counted in; every link stands in the Panels list too. Below 1480 the two boxes go (their figures are in the fold "Market prices"),
   the word FEAR stays. */
@media (max-width: 1919px) { .bar-top .jumps a:is([href="#voicecard"], [href="#fcsec"]) { display: none; } }
@media (max-width: 1759px) { .bar-top .jumps a:is([href="#liveAccounts"], [href="#liveCard"]) { display: none; } }
@media (min-width: 1480px) and (max-width: 1619px) { .bar-top .jumps a[href="#sessionTrades"] { display: none; } }
@media (max-width: 1479px) { .bar-top > .hgive:not(:has(i)) { display: none; } }
""")
# K2-18: a price tick counts for the day's high and low only after the engine has sent its first ones (09:15). The pre-open's prices stood in the
# header all day: wrong on 7 of 15 recorded days, on 21 December "H 28,195.00" with the day's own high at 25,793.2
sub("app.js","futHi = futHi === null ? px : Math.max(futHi, px);","if (futHi !== null) futHi = Math.max(futHi, px);")
sub("app.js","futLo = futLo === null ? px : Math.min(futLo, px);","if (futLo !== null) futLo = Math.min(futLo, px);")
print("ok")
# K2-20: "until as many answers are back as before" is for a silence of the DATA; it also fired when the page had only looked at another option
# for more than 3 s (flat, the candidate comes back): PAUSED and a total of 54 s ago for 5 s on live data
sub("insights.js","const lent=new Map(); let coldAt=null;","const lent=new Map(); let coldAt=null, readAt=null, wokeAt=null;   // wokeAt: the first reading after a silence of the data")
sub("insights.js","    if(m.seen!=null && at-m.seen>3 && !m.back) m.back={at,n:m.call?.n||0};","    if(readAt==null || at>readAt || readAt-at>5){ if(readAt!=null && at-readAt>3) wokeAt=at; readAt=at; }\n    if(m.seen!=null && wokeAt!=null && m.seen<wokeAt && at-wokeAt<SETTLE_S && at-m.seen>3 && !m.back) m.back={at:wokeAt,n:m.call?.n||0};")
print("ok 2")
# K2-22: the card printed the engine's own words for a pause ("feed stale: futures quote 346 s old", 09:15:00 to 09:15:20 on 10 of 13 days)
sub("app.js","  function compute(s, tick) {",'''  // K2-22: the engine's reasons for a pause, in words for the card
  const whyPaused = (w) => !w ? "data gap" : /^feed stale: futures quote/.test(w) ? "waiting for fresh futures prices" : /^feed silent/.test(w) ? "no prices are coming" :
    /^engine paused/.test(w) ? "the engine stood still for a moment" : /^feed (not live|has no)/.test(w) ? "the price feed is down" : /^implausible/.test(w) ? "a price that cannot be right" : w;
  function compute(s, tick) {''')
sub("app.js",'v.why = p.pending ? "selling, waiting for a price" : bo.on ? bo.why || "data gap" :','v.why = p.pending ? "selling, waiting for a price" : bo.on ? whyPaused(bo.why) :')
sub("app.js",'closed ? "the market is closed" : bo.on ? bo.why || "data gap" :','closed ? "the market is closed" : bo.on ? whyPaused(bo.why) :')
print("ok 3")
