# A field that is not published must give "missing", never a number made from the rest (a missing quantity gave net -76 = the charge alone, and percent = minus infinity), and must not stop the calculator.
import os
def edit(name,pairs):
    raw=open(name,'rb').read();s=raw.decode('utf-8');nl='\r\n' if '\r\n' in s else '\n'
    for a,b in pairs:
        a,b=a.replace('\n',nl),b.replace('\n',nl)
        assert s.count(a)==1,(name,s.count(a),a[:90])
        s=s.replace(a,b)
    t=name+'.sceptic.tmp';open(t,'wb').write(s.encode('utf-8'));assert open(name,'rb').read()==raw,'changed meanwhile';os.replace(t,name);print(name,len(raw),'->',len(s.encode()))
edit('oracle.mjs',[
("book, `${t.strike} ${word(t.rr)}`, `${minutes} min`","book, `${t.strike ?? '–'} ${word(t.rr) ?? '–'}`, `${minutes ?? '–'} min`"),
("${book} ${t.strike} ${word(t.rr)} · ${reason} · ${minutes} min · ${basis}`","${book} ${parts[2]} · ${reason} · ${minutes ?? '–'} min · ${basis}`"),
("put('moneyIn', num(paid) && num(fee) ? paid","put('moneyIn', num(paid) && num(fee) && num(units) ? paid"),
("  if (pos && num(paid) && num(fee) && num(pos.last)) {","  if (pos && num(paid) && num(fee) && num(units) && num(pos.last)) {"),
("    if (num(net) && num(done.fill_exit) && num(paid)) {","    if (num(net) && num(done.fill_exit) && num(paid) && num(units)) {"),
("  put('netPct', num(net) ? 100","  put('netPct', num(net) && paid > 0 && units > 0 ? 100"),
("put('bestRs', pos && num(paid) && num(fee) && num(pos.best_prem)","put('bestRs', pos && num(paid) && num(fee) && num(units) && num(pos.best_prem)"),
("const m = mem.near?.t_in === pos.t_in && mem.near.key === pos.key ? mem.near : null","const m = mem.near && mem.near.t_in === pos.t_in && mem.near.key === pos.key ? mem.near : null"),
("costOf(who, mk, pos ? units : null) : null, noCost","costOf(who, mk, pos ? units ?? 0 : null) : null, noCost"),
("const atSale = done && mem.lastHeld?.key === done.key &&","const atSale = done && mem.lastHeld && mem.lastHeld.key === done.key &&"),
("put('waitingRs', pos && num(pos.g?.theta_min) ?","put('waitingRs', pos && num(units) && num(pos.g?.theta_min) ?"),
])
edit('test_oracle.mjs',[
("  waits() {\n",
"""  // One thing is not published: its figures are missing, never a number made from the rest, and nothing stops.
  missing() {
    const T = h => Date.parse(`2026-12-24T${h}+05:30`) / 1000, one = h => { for (const r of tape('orb', T(h), T(h) + .01)) return r; };
    const {s, f} = one('10:24:30'), sold = one('10:26:49'), empty = [(o, k) => { const c = {...o}; delete c[k]; return c; }, (o, k) => ({...o, [k]: null})]; let n = 0;
    assert.ok(expected(s, f).fields.netRs.value > 20000);
    for (const cut of empty) {
      const held = k => { n++; return expected({...s, pos: cut(s.pos, k)}, f).fields; }, over = k => { n++; return expected({...sold.s, trades: [cut(sold.s.trades[0], k), ...sold.s.trades.slice(1)]}, sold.f); };
      const q = held('qty'); for (const k of ['netRs', 'netPct', 'bestRs', 'moneyIn', 'costRs', 'waitingRs', 'saleNet']) assert.equal(q[k].value, null, `quantity missing: ${k}`);
      for (const k of ['fill_entry', 'buy_fee', 'last']) assert.equal(held(k).netRs.value, null, k);
      for (const k in s.pos) held(k);
      for (const k of ['qty', 'fill_entry']) assert.equal(over(k).fields.netPct.value, null, k);
      for (const k in sold.s.trades[0]) assert.doesNotMatch(over(k).trade.receipt?.text ?? '', /null|undefined|NaN/, k);
      for (const k in s) { n++; expected(cut(s, k), f); }
      for (const k in f) { n++; expected(s, cut(f, k)); }
    }
    return `${n} publications with one thing left out: no stop, no figure made from the rest`;
  },
  waits() {
"""),
])
