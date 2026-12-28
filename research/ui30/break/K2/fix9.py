# The open repairs of tester K2 on a COPY of the page of 25 Dec 22:21:46 (copy9fix/static). Nothing under apex/ is touched.
P="D:/ApexOptions/research/ui30/break/K2/copy9fix/static/"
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
print("ok")
