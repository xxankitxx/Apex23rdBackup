# K5: my proposed mends on MY copy only (copy3/static), to see them on the screen before proposing them.
import re,sys
D='D:/ApexOptions/research/ui30/break/K5/copy3/static/'
def rep(f,pairs):
    s=open(D+f,encoding='utf8',newline='').read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: print('NOT ONCE',n,f,a[:80]); sys.exit(1)
        s=s.replace(a,b)
    open(D+f,'w',encoding='utf8',newline='').write(s)
# 1 words that describe, the same three with and without a trade
rep('insight-model.js',[("""    const badge=holding ? {take:'HOLD',cheaper:'SPLIT',away:'AGAINST'}[bucket] :
      {take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[bucket];""".replace('\n','\r\n') if '\r\n' in open(D+'insight-model.js',encoding='utf8',newline='').read() else """    const badge=holding ? {take:'HOLD',cheaper:'SPLIT',away:'AGAINST'}[bucket] :
      {take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[bucket];""",
 "    const badge={take:'MOSTLY FOR',cheaper:'SPLIT',away:'MOSTLY AGAINST'}[bucket];")])
lc=[
 # 2 near a line: what happens there, at which price
 ("put(N.near, m.near === 'stop' ? '⚠ NEAR STOP' : m.near === 'lock' ? '◆ NEAR PROFIT LOCK' : m.near === 'target' ? '◎ NEAR TARGET' : '');",
  "put(N.near, m.near ? { stop: '⚠ NEAR STOP', lock: '◆ PROFIT LOCKED', target: '◎ NEAR TARGET' }[m.near] + m.sells : '');"),
 ("held && t?.near === 'target' ? 'target' : '';",
  "held && t?.near === 'target' ? 'target' : '';\n    const sellAt = !m.near ? null : m.near === 'target' ? t.target ?? t.targetNifty : t.stop; m.sells = num(sellAt) ? ' · SELLS AT ' + (num(t.now) && sellAt > 5 * t.now && sellAt > 5000 ? 'NIFTY ' : '') + px(sellAt) : '';"),
 # 3 closed trades only: say so
 ("{ label: 'TODAY' + dayBack(t).replace('Day best', ' · BEST'), text: day1", "{ label: 'SOLD TODAY', text: day1"),
 # 4 before the open, and until the first answers of the day
 ("    let s = null, sAge = null, dated = false;",
  "    const early = st === 'flat' && (txt(t?.why) === 'the market is not open yet' ? 'pre' : !!v && sod(clock(secs(v.at))) < 33300 ? 'first' : ''); if (early === 'pre') { m.name = 'Market opens at 09:15'; m.time = 'Buys from 09:25'; } if (early) { m.leg = 'No option yet'; m.side = ''; m.lots = early === 'pre' ? 'no prices yet' : 'waiting for the first prices'; v = null; }\n    let s = null, sAge = null, dated = false;"),
 # 5 one to three points: a pale tile
 ("out.hollow = hollow; };", "out.hollow = hollow; out.low = p !== 0 && Math.abs(p) <= 3; };"),
 ("cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : ''));", "cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : '') + (q.low ? ' low' : ''));"),
 # 6 the total decides nothing, and nobody has to do anything: said where the eye is, in one line
 ("m.foot = t?.receipt && done ? txt(t.receipt.text) : '';",
  "m.foot = t?.receipt && done ? txt(t.receipt.text) : held ? 'The program sells by itself at the stop, at the target or when the time is up. Nothing to do.' : shut || done ? '' : wait ? 'The program buys this by itself. Nothing to do.' : 'The program buys by itself when one of the two books gives a signal. Nothing to do.';"),
 ("m.proof = held || done ? 'Not proven · sells nothing' : 'Not proven · buys nothing';", "m.proof = done || shut ? '' : held ? 'The total score is not proven and sells nothing' : 'The total score is not proven and buys nothing';"),
 ("<small>TOTAL SCORE</small>", "<small>TOTAL SCORE <em>only information</em></small>"),
 # 8 after the close the day stands big
 ("    } else if (done) {\n", "    } else if (done && shut && num(t.today?.rs)) {\n      M.label = 'TODAY AFTER CHARGES'; show(t.today.rs); M.b = won(t); M.c = 'Last trade ' + rs(t.netRs); M.d = dayBack(t);\n    } else if (done) {\n"),
 ("return [done ? { label: 'NEXT CANDIDATE, NOT BOUGHT', text: over ? DASH :", "return [done && !over ? { label: 'BEST SCORE NOW, NOT BOUGHT', text: over ? DASH :"),
 # 9 one name for one book
 ("name: (names.short ? short(w.src) : txt(w.short) || short(w.src)).toUpperCase()", "name: name(w.src)"),
 # 10 a loss is called a loss
 ("show(t?.netRs);\n      M.a = num(t?.netPct)", "show(t?.netRs); if (Math.round(t?.netRs) < 0) M.label = 'LOSS NOW';\n      M.a = num(t?.netPct)"),
 # flat: 'best candidate' is only the best score, not what the program will buy
 ("leg(o) ? 'best candidate' : shut", "leg(o) ? 'best score now' : shut"),
]
s0=open(D+'live-card.js',encoding='utf8',newline='').read(); crlf='\r\n' in s0
rep('live-card.js',[(a.replace('\n','\r\n'),b.replace('\n','\r\n')) if crlf else (a,b) for a,b in lc])
css=open(D+'live-card.css',encoding='utf8',newline='').read(); nl='\r\n' if '\r\n' in css else '\n'
css+=nl+nl.join([".lc-cap small em { font-style:normal; font-weight:500; letter-spacing:0; text-transform:none; color:var(--ink-2); margin-left:8px; }",
 ".lc-tiles .low { background:var(--s2); border-color:var(--line-strong); } .lc-tiles .low::before { opacity:.4; }",
 "@media (min-width:700px) and (max-width:1100px) { .lc-body { grid-template-columns:1fr 1fr; } .lc-body > .lc-money { padding-left:20px; border-left:1px solid var(--hair-2); border-top:0; } .lc-body > .lc-mid { order:3; grid-column:1/-1; } .lc-line { row-gap:4px; padding-top:6px; } }"])+nl
open(D+'live-card.css','w',encoding='utf8',newline='').write(css)
rep('app.js',[('sinr(day) + " with this trade"','sinr(day) + " today"')])
print('ok')
