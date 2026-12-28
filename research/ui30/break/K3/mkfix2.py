# K3: the smaller repairs, on the private copy only
B='D:/ApexOptions/research/ui30/break/K3/fix/static/'
def sub(f,pairs):
    s=open(B+f,encoding='utf-8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(B+f,'w',encoding='utf-8',newline='').write(s)
sub('live-card.js',[
 # K3-7: the kept total is "at the sale" only if it is from the last ten seconds before it; a best below the result is an old one
 ("done ? 'AT THE SALE' :","done ? late > 10 ? 'LAST SEEN ' + when.slice(0, 5) : 'AT THE SALE' :"),
 ("when = s ? clock(secs(s.at)) : '';","when = s ? clock(secs(s.at)) : '', day0 = q => { const z = txt(q).split(':'); return z.length === 3 ? z[0] * 3600 + z[1] * 60 + +z[2] : NaN; }, late = day0(t?.receipt?.at) - day0(when);"),
 ("bestRs: t.bestRs ?? w1.bestRs }","bestRs: t.bestRs ?? (w1.bestRs >= (t.netRs ?? r.rs) ? w1.bestRs : null) }"),
 # K3-8: the distance is the difference of the two printed numbers
 ("to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${Math.round(q.away) ? Math.round(q.away) + ' to' : 'at'} ${inr.format(q.at)}` : '';",
  "gap = q => num(lv?.price) ? Math.abs(Math.round(q.at) - Math.round(lv.price)) : Math.round(q.away), to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${gap(q) ? gap(q) + ' to' : 'at'} ${inr.format(q.at)}` : '';"),
 # K3-14: a passed target is not a negative distance
 ("${num(t.niftyToTarget) ? ` · ${Math.round(t.niftyToTarget)} points away` : ''}","${num(t.niftyToTarget) ? Math.round(t.niftyToTarget) > 0 ? ' · ' + away(t.niftyToTarget) : ' · reached' : ''}"),
 # whole quantity seen but the money unknown: not "only 845 of 845"
 (": q && num(q.units) && num(q.of) ? `Bids seen",": q && num(q.units) && num(q.of) && q.units < q.of ? `Bids seen"),
 # an option worth little is not a Nifty level
 ("const index = num(t.stop) && num(t.now) && t.stop > 5 * t.now,","const index = num(t.stop) && num(t.now) && t.stop > 5000 && t.stop > 5 * t.now,"),
])
sub('app.js',[
 # K3-12: near = 4 % of the rule's entry price to go, as the engine's own word
 ("const nearS = nearHold(mem.stop, lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.targetFrac, nowMs);",
  "const nearS = nearHold(mem.stop, lv.stop > 0 && Number.isFinite(px) ? (px - lv.stop) / (.16 * p.entry) : lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.target > 0 && Number.isFinite(px) ? (lv.target - px) / (.16 * p.entry) : lv.targetFrac, nowMs);"),
])
print('ok')
