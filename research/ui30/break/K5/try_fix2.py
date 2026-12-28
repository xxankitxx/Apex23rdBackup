# K5: second lot of tried mends, on copy3/static after try_fix.py
import sys
D='D:/ApexOptions/research/ui30/break/K5/copy3/static/'
def rep(f,pairs):
    s=open(D+f,encoding='utf8',newline='').read(); nl='\r\n' in s
    for a,b in pairs:
        if nl: a,b=a.replace('\n','\r\n'),b.replace('\n','\r\n')
        n=s.count(a)
        if n!=1: print('NOT ONCE',n,f,a[:90]); sys.exit(1)
        s=s.replace(a,b)
    open(D+f,'w',encoding='utf8',newline='').write(s)
# after the close: the label says that the figure is the day, not the last trade in the heading
rep('live-card.js',[("M.label = 'TODAY AFTER CHARGES'; show(t.today.rs); M.b = won(t);","M.label = 'TODAY · ' + (t.today.won + t.today.lost) + ' TRADES · AFTER CHARGES'; show(t.today.rs); M.b = won(t);")])
rep('live-card.css',[(".lc-body > .lc-money { padding-left:20px;",".lc-body > .lc-score { padding-right:20px; } .lc-body > .lc-money { padding-left:20px;")])
# the score line: one arrow (the last minute, that is 'rising or falling'), the change since the purchase as a plain signed number
rep('score-trail.js',[
 ("    return { since, way, back, dir, ends:","    return { since, way, back, dir, plain: s ? (sg(s.change) || '0') + (s.atStart ? ' since bought' : ' since ' + hm(s.at)) : '', ends:"),
 ("      text(N.since, w.since); cls(N.since, 'sct-since' + (w.way > 0 ? ' sct-good' : w.way < 0 ? ' sct-bad' : ''));",
  "      const live = /last minute|Steady/.test(w.back), turn = live ? w.dir : w.way; text(N.since, live ? w.back : w.since); cls(N.since, 'sct-since' + (turn > 0 ? ' sct-good' : turn < 0 ? ' sct-bad' : ''));"),
 ("text(N.back, w.back); cls(N.back, 'sct-back' + (w.dir > 0 ? ' sct-good' : w.dir < 0 ? ' sct-bad' : ''));",
  "text(N.back, live ? w.plain : w.back); cls(N.back, 'sct-back');"),
])
# one remark stands a whole minute, a warning too; the word is the page's own word, not an alarm
rep('commentary.js',[
 ("""  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;
  if (here && now - curAt < CMT.ONE_S) return here;""",
  """  if (here && now - curAt < CMT.ONE_S) return here;
  const warn = its.find(x => x.tone === "warning" && now - at(x) < CMT.ONE_S);
  if (warn) return warn;"""),
 ('const ONE_WORD = { warning: "WARNING", caution: "CAREFUL", lesson: "LESSON", praise: "GOOD", confidence: "GOOD", information: "NOTE" };',
  'const ONE_WORD = { warning: "AGAINST", caution: "CAREFUL", lesson: "LESSON", praise: "FOR", confidence: "FOR", information: "NOTE" };'),
])
# the strip: an option that holds up, in words; and whether it is the owner's trade
rep('app.js',[
 ("""  const f = kind === "learn" || kind === "premium" ? { head: { learn: "DAY LEARNED", premium: "PREMIUM GROWING, INDEX AT THE SAME LEVEL" }[kind], main: window.ApexBooks ? window.ApexBooks.text(e.x) : String(e.x), more: "" } : flashText(e, kind);""",
  """  const up = kind === "premium" && /^(\\d+) (CE|PE) costs ([\\d.]+) at index (\\d+); it cost ([\\d.]+) here at ([\\d:]+)/.exec(e.x || ""), own = S?.pos;
  const f = up ? { head: "OPTION HOLDING UP", main: `${up[1]} ${sideWord(up[2])} costs ${up[3]} now, ${up[5]} at ${up[6]}, with Nifty at the same ${up[4]}`, more: own ? (String(own.strike) === up[1] && own.rr === up[2] ? "your option" : "not your option") : "" } :
    kind === "learn" || kind === "premium" ? { head: { learn: "DAY LEARNED", premium: "OPTION HOLDING UP" }[kind], main: window.ApexBooks ? window.ApexBooks.text(e.x) : String(e.x), more: "" } : flashText(e, kind);"""),
 ("bestRs = Number.isFinite(top1) ? top1 : null;","bestRs = Number.isFinite(top1) && top1 > 0 ? top1 : null;"),
])
print('ok 2')
