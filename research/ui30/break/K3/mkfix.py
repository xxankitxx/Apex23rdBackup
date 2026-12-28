# K3: my proposed smallest repairs, applied to a private copy (fix/static), never to apex/
import re
B='D:/ApexOptions/research/ui30/break/K3/fix/static/'
def sub(f,pairs):
    s=open(B+f,encoding='utf-8',newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(B+f,'w',encoding='utf-8',newline='').write(s)
sub('insights.js',[
 # K3-2: after a silence the last total stands with its age until as many readings answer as before it, five seconds at most
 ("    m.seen=at; if(c) m.idle=","    if(m.seen!=null && at-m.seen>3) m.back={at,n:m.call?.n||0};\n    m.seen=at; if(c) m.idle="),
 ("    if(!settled && c && c.n<callCfg.min && at-coldAt<SETTLE_S){","    if(c && (!settled && c.n<callCfg.min && at-coldAt<SETTLE_S || m.back && at-m.back.at<SETTLE_S && c.n<m.back.n)){"),
 # K3-1: the cost of getting in and out holds the gap between the offer and the bid too
 ("    if(p && q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && Number.isFinite(r?.buyFee) && Number.isFinite(r?.sellFees))\n      m.cost={rs:Math.round((r.buyFee+r.sellFees)*100)/100,points:Math.round((r.buyFee+r.sellFees)/p.qty*100)/100};",
  "    const h=p && s.heroes?.find?.(x=>x.strike===p.strike && x.rr===p.rr);\n    if(p && q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && Number.isFinite(r?.buyFee) && Number.isFinite(r?.sellFees) && h?.bid>0 && h.ask>h.bid){\n      const rs=(h.ask-h.bid)*p.qty+r.buyFee+r.sellFees;\n      m.cost={rs:Math.round(rs*100)/100,points:Math.round(rs/p.qty*100)/100};\n    }"),
])
sub('app.js',[
 # K3-3 and K3-9: the per cent is the record's: money after charges on the premium paid
 ("v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;","v.netPct = v.netRs === null || !(paid * qty > 0) ? null : 100 * v.netRs / (paid * qty);"),
 ("rs: l.rs, words: l.words, at: t.time_out","rs: l.rs, pct: Number.isFinite(l.rs) && (ac ? t.fill_entry : t.entry) * t.qty > 0 ? 100 * l.rs / ((ac ? t.fill_entry : t.entry) * t.qty) : null, words: l.words, at: t.time_out"),
])
sub('live-card.js',[
 ("netRs: t.netRs ?? r.rs, lots:","netRs: t.netRs ?? r.rs, netPct: t.netPct ?? r.pct, lots:"),
 # K3-4: the age of the sale figure from three seconds, like every other figure on the card
 ("q.ageMs >= 10000) M.c","q.ageMs >= 1000 * LIM.tag) M.c"),
])
print('ok')
