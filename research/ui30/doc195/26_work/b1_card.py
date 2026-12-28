"""Agent 26: agent 04's card patch made to fit the page as it stands now (its fourth block no longer fitted: a builder changed the line below it)."""
import subprocess,os
W='D:/ApexOptions/research/ui30/doc195/26_work/'
p=W+'t/apex/static/live-card.js'; s=open(p,encoding='utf-8',newline='').read()
P=[("{ label: 'TODAY', text: day1, more: won(t), tone: sign(t?.today?.rs), tip: '' },",
"{ label: 'TODAY' + dayBack(t).replace('Day best', ' · BEST'), text: day1, more: won(t), tone: sign(t?.today?.rs), tip: dayBack(t) ? `Closed trades only, after charges. The best total was at ${txt(t.dayBestAt).slice(0, 5)}. The trade held now is not in it.` : '' },"),
("  const won = t => num(t?.today?.won)",
"""  // Doc 195: two facts, two places. This trade gave back so much of its own best; the day gave back so much of its best closed total.
  // Nobody can give back more than the best: from there on it is ALL, and the big figure shows the loss.
  // Shapes, not words: at 1280 and 1366 wide a longer line would be cut off.
  const fell = (back, top) => Math.round(back) >= Math.round(top) ? 'ALL' : rs(back).replace('+', '');
  const best = t => !num(t?.bestRs) ? '' : 'best ' + rs(t.bestRs) + (num(t.tradeBackRs) && Math.round(t.tradeBackRs) > 0 ? ` ▼ ${fell(t.tradeBackRs, t.bestRs)}` : '');
  const dayBack = t => num(t?.dayBestRs) && num(t.dayBackRs) && Math.round(t.dayBackRs) > 0 ? `Day best ${rs(t.dayBestRs)} ▼ ${fell(t.dayBackRs, t.dayBestRs)}` : '';
  const won = t => num(t?.today?.won)""")]
for a,b in P:
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
open(p,'w',encoding='utf-8',newline='').write(s)
r=subprocess.run(['git','-c','core.autocrlf=false','-c','core.safecrlf=false','diff','--no-index','--no-color','-U2','--','now/apex/static/live-card.js','t/apex/static/live-card.js'],cwd=W,capture_output=True).stdout.decode('utf-8')
i=r.index('--- '); body=r[r.index('\n@@',i)+1:]
open(W+'giveback_card_now.patch','w',encoding='utf-8',newline='').write('--- a/apex/static/live-card.js\n+++ b/apex/static/live-card.js\n'+body); print('blocks',body.count('\n@@')+1)
