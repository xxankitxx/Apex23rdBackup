"""Step 10: the page changes of part 04, made on copies only, and saved as patches made of lines.
giveback_app.patch     apex/static/app.js        the missing fields (trade and day kept apart)
giveback_card.patch    apex/static/live-card.js  the words that show them
giveback_engine.patch  apex/engine_main.py       one more published field, so the trade's best survives a reload
locktag_app.patch      apex/static/app.js        the lock tag says what the floor keeps (applies after giveback_app.patch)
Every replacement must be found exactly once in the file as it is now; otherwise this stops."""
import os,shutil,subprocess
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; P=H+'patched/'
def edit(text,pairs):
    nl='\r\n' if '\r\n' in text else '\n'
    for a,b in pairs:
        a,b=a.replace('\n',nl),b.replace('\n',nl)
        assert text.count(a)==1,(text.count(a),a[:90]); text=text.replace(a,b)
    return text
def rd(p): return open(p,encoding='utf-8',newline='').read()
def wr(p,s): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8',newline='').write(s)
def diff(name,a,b,out):
    r=subprocess.run(['git','-c','core.autocrlf=false','-c','core.safecrlf=false','diff','--no-index','--no-color','-U2','--',a,b],cwd=H,capture_output=True)
    t=r.stdout.decode('utf-8'); i=t.index('--- '); body=t[t.index('\n@@',i)+1:]
    wr(H+out,f'--- a/{name}\n+++ b/{name}\n{body}'); print(out,'lines added',sum(l[:1]=='+' for l in body.splitlines()),'removed',sum(l[:1]=='-' for l in body.splitlines()))

APP='apex/static/app.js'; CARD='apex/static/live-card.js'; ENG='apex/engine_main.py'
for f in (APP,CARD,ENG):
    s=os.stat(R+f); print(f,s.st_size,'bytes'); os.makedirs(os.path.dirname(H+'orig_'+f),exist_ok=True); shutil.copy2(R+f,H+'orig_'+f)

app1=edit(rd(R+APP),[
('''window.ApexTrade = (() => {
  const mem = { fill: "", stop: {}, target: {}, best: null, now: null, at: 0, held: false, soldAt: 0 };''',
'''// doc 195: THE DAY's own giveback, from its highest closed total to its total now. Closed trades only: the open one is not in it.
// Nothing until a sale has stood above zero, and nothing when the rows do not add up to the day's own figure.
function dayBest(rows, total) {
  let sum = 0, top = 0, at = null;
  for (const t of (rows || []).slice().reverse()) {          // sent newest first
    const x = t.true_fill ? t.net_rs : t.pnl_rs;
    if (!Number.isFinite(x)) return {};
    sum += x; if (sum > top) { top = sum; at = t.time_out || null; }
  }
  return top > 0 && Number.isFinite(total) && Math.abs(sum - total) < 1 ? { dayBestRs: top, dayBestAt: at, dayBackRs: Math.max(0, top - sum) } : {};
}

window.ApexTrade = (() => {
  const mem = { fill: "", leg: "", stop: {}, target: {}, best: null, now: null, at: 0, held: false, soldAt: 0 };'''),
('''receipt: null, today: { rs: null, won: null, lost: null } };
    if (!s) return v;''',
'''receipt: null, today: { rs: null, won: null, lost: null },
      tradeBackRs: null, dayBestRs: null, dayBestAt: null, dayBackRs: null };      // two different facts: this trade's giveback, the day's
    if (!s) return v;'''),
('''lost: a ? a.losses ?? null : Number.isFinite(b.wins) ? b.trades - b.wins : null } : { rs: 0, won: 0, lost: 0 };
''',
'''lost: a ? a.losses ?? null : Number.isFinite(b.wins) ? b.trades - b.wins : null } : { rs: 0, won: 0, lost: 0 };
    Object.assign(v, dayBest(s.trades, v.today.rs));
'''),
('''      v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;
''',
'''      v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;
      // a best under half a per cent never paid for buying and selling: that is a loser, not a gain given back
      v.tradeBackRs = v.netRs !== null && v.bestRs > .005 * debit ? Math.max(0, v.bestRs - v.netRs) : null; mem.leg = `${p.key}|${p.t_in}`;
'''),
('''      const l = soldLine(t), ac = acctOf(t);
      v.receipt = Object.freeze({ text: l.text,''',
'''      const l = soldLine(t), ac = acctOf(t);
      // the trade's best, valued like its result: after both charges. What this page saw and what the engine sends; else nothing.
      const top = Math.max(mem.leg === `${t.key}|${t.t_in}` ? mem.best : 0, Number.isFinite(t.peak_pts) ? t.entry + t.peak_pts : 0);
      const top1 = !(top > 0) ? NaN : ac ? (top - t.fill_entry) * t.qty - t.fees_rs : (top - t.entry) * t.qty, bestRs = Number.isFinite(top1) ? top1 : null;
      v.receipt = Object.freeze({ bestRs, backRs: bestRs > 0 && Number.isFinite(l.rs) ? Math.max(0, bestRs - l.rs) : null, text: l.text,'''),
('''units: t.qty ?? null, netRs: v.receipt.rs });''','''units: t.qty ?? null, netRs: v.receipt.rs, bestRs: v.receipt.bestRs, tradeBackRs: v.receipt.backRs });'''),
])
wr(H+'step1/'+APP,app1)
app2=edit(app1,[
('''const acctTag = (a) =>''',
'''// doc 195: what the profit lock keeps, in whole per cent of the price paid, rounded down (null = floor not known)
const lockGain = (p) => { const paid = p.true_fill === true && p.fill_entry > 0 ? p.fill_entry : p.entry; return p.lock_floor > 0 && paid > 0 ? Math.floor(100 * (p.lock_floor / paid - 1)) : null; };
const acctTag = (a) =>'''),
('''`<span class="lk">LOCK ${sgn(p.lock_pct, 0)} %${nil(p.lock_floor)''','''`<span class="lk">LOCK${lockGain(p) === null ? "" : ` ${sgn(lockGain(p), 0)} %`}${nil(p.lock_floor)'''),
('''p.lock_armed ? `LOCKED ${sgn(p.lock_pct, 0)} %${nil(p.lock_floor)''','''p.lock_armed ? `LOCKED${lockGain(p) === null ? "" : ` ${sgn(lockGain(p), 0)} %`}${nil(p.lock_floor)'''),
('''BE_LOCK: "Break-even floor (peaked +15 %, sold at entry)"''','''BE_LOCK: "Break-even floor: sold near the price paid"'''),
])
wr(P+APP,app2)
card=edit(rd(R+CARD),[
('''fill: t.fill ?? w1.fill, bestRs: t.bestRs ?? w1.bestRs };''','''fill: t.fill ?? w1.fill, bestRs: t.bestRs ?? r.bestRs ?? w1.bestRs, tradeBackRs: t.tradeBackRs ?? r.backRs ?? null };'''),
('''M.aTone = tHard ? 'none' : M.tone; M.b = num(t?.bestRs) ? 'best ' + rs(t.bestRs) : '';''','''M.aTone = tHard ? 'none' : M.tone; M.b = best(t);'''),
('''M.aTone = M.tone; M.b = num(t.bestRs) ? 'best ' + rs(t.bestRs) : '';''','''M.aTone = M.tone; M.b = best(t);'''),
('''M.c = today(t); M.d = '';''','''M.c = today(t); M.d = dayBack(t);'''),
('''M.c = wait ? 'No money in this yet' : 'No money in a trade'; M.d = '';''','''M.c = wait ? 'No money in this yet' : 'No money in a trade'; M.d = dayBack(t);'''),
('''put(N.mb, M.b); put(N.mc, M.c);''','''put(N.mb, M.b); tip(N.mb, /▼/.test(M.b) ? 'This trade only: its best, and how much of that is gone.' : ''); put(N.mc, M.c);'''),
('''{ label: 'TODAY', text: day1, more: won(t), tone: sign(t?.today?.rs), tip: '' },''',
'''{ label: 'TODAY' + dayBack(t).replace('Day best', ' · BEST'), text: day1, more: won(t), tone: sign(t?.today?.rs), tip: dayBack(t) ? `Closed trades only, after charges. The best total was at ${txt(t.dayBestAt).slice(0, 5)}. The trade held now is not in it.` : '' },'''),
('''  const won = t => num(t?.today?.won)''',
'''  // Doc 195: two facts, two places. This trade gave back so much of its own best; the day gave back so much of its best closed total.
  // Nobody can give back more than the best: from there on it is ALL, and the big figure shows the loss.
  // Shapes, not words: at 1280 and 1366 wide a longer line would be cut off.
  const fell = (back, top) => Math.round(back) >= Math.round(top) ? 'ALL' : rs(back).replace('+', '');
  const best = t => !num(t?.bestRs) ? '' : 'best ' + rs(t.bestRs) + (num(t.tradeBackRs) && Math.round(t.tradeBackRs) > 0 ? ` ▼ ${fell(t.tradeBackRs, t.bestRs)}` : '');
  const dayBack = t => num(t?.dayBestRs) && num(t.dayBackRs) && Math.round(t.dayBackRs) > 0 ? `Day best ${rs(t.dayBestRs)} ▼ ${fell(t.dayBackRs, t.dayBestRs)}` : '';
  const won = t => num(t?.today?.won)'''),
])
wr(P+CARD,card)
eng=edit(rd(R+ENG),[('''                                              "fill_in_age")}
''','''                                              "fill_in_age",
                                              # doc 195: the best points of the rule's price, so the page can say after a
                                              # reload how much of its best a sold trade gave back. Display only.
                                              "peak_pts")}
''')])
wr(P+ENG,eng)
diff(APP,'orig_'+APP,'step1/'+APP,'giveback_app.patch'); diff(APP,'step1/'+APP,'patched/'+APP,'locktag_app.patch')
diff(CARD,'orig_'+CARD,'patched/'+CARD,'giveback_card.patch'); diff(ENG,'orig_'+ENG,'patched/'+ENG,'giveback_engine.patch')
import ast; ast.parse(eng); print('engine copy parses')
