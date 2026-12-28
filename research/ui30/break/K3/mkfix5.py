# K3: all my repairs on a private copy of the page of 17:47 (snap2). Each text must stand there exactly once.
B='D:/ApexOptions/research/ui30/break/K3/fix2/static/'
def sub(f,pairs):
    s=open(B+f,encoding='utf-8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(B+f,'w',encoding='utf-8',newline='').write(s)
sub('insights.js',[   # K3-2
 ("    m.seen=at; if(c) m.idle=","    if(m.seen!=null && at-m.seen>3) m.back={at,n:m.call?.n||0};\n    m.seen=at; if(c) m.idle="),
 ("if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S){","if(c && (!settled && c.n<callCfg.min && at-coldAt<SETTLE_S || m.back && at-m.back.at<SETTLE_S && c.n<m.back.n)){"),
])
sub('app.js',[
 ("v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;","v.netPct = v.netRs === null || !(paid * qty > 0) ? null : 100 * v.netRs / (paid * qty);"),          # K3-9
 ("rs: l.rs, words: l.words,","rs: l.rs, pct: Number.isFinite(l.rs) && (ac ? t.fill_entry : t.entry) * t.qty > 0 ? 100 * l.rs / ((ac ? t.fill_entry : t.entry) * t.qty) : null, words: l.words,"),     # K3-3
 ("netRs: v.receipt.rs, bestRs:","netRs: v.receipt.rs, netPct: v.receipt.pct, bestRs:"),                          # K3-3
 ('const inr = (x) => nil(x) ? "—" : (x < 0 ? "−" : "") +','const inr = (x) => nil(x) ? "—" : (x < 0 && Math.round(-x) ? "−" : "") +'),          # K3-13
 ('const sinr = (x) => nil(x) ? "—" : (x > 0 ? "+" : "") + inr(x);','const sinr = (x) => nil(x) ? "—" : (x > 0 && Math.round(x) ? "+" : "") + inr(x);'),
])
sub('live-card.js',[
 ("netRs: t.netRs ?? r.rs, lots:","netRs: t.netRs ?? r.rs, netPct: t.netPct ?? r.pct, lots:"),                    # K3-3
 ("done ? 'AT THE SALE' :","done ? late > 10 ? 'LAST SEEN ' + when.slice(0, 5) : 'AT THE SALE' :"),               # K3-7
 ("when = s ? clock(secs(s.at)) : '';","when = s ? clock(secs(s.at)) : '', day0 = q => { const z = txt(q).split(':'); return z.length === 3 ? z[0] * 3600 + z[1] * 60 + +z[2] : NaN; }, late = day0(t?.receipt?.at) - day0(when);"),
 ("q.ageMs >= 10000) M.c","q.ageMs >= 1000 * LIM.tag) M.c"),                                                     # K3-4
 ("to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${Math.round(q.away) ? Math.round(q.away) + ' to' : 'at'} ${inr.format(q.at)}` : '';",
  "gap = q => num(lv?.price) ? Math.abs(Math.round(q.at) - Math.round(lv.price)) : Math.round(q.away), to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${gap(q) ? gap(q) + ' to' : 'at'} ${inr.format(q.at)}` : '';"),   # K3-8
 ("${num(t.niftyToTarget) ? ` · ${Math.round(t.niftyToTarget)} points away` : ''}","${num(t.niftyToTarget) ? Math.round(t.niftyToTarget) > 0 ? ' · ' + away(t.niftyToTarget) : ' · reached' : ''}"),       # K3-15
])
sub('score-trail.js',[   # K3-11
 ("      text(N.back, w.back); cls(","      text(N.ends, w.ends); text(N.back, w.back); cls("),
 ("      text(N.ends, w.ends); text(N.x0, w.x0);","      text(N.x0, w.x0);"),
])
print('ok')
