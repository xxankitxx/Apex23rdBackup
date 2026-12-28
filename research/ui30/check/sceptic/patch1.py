# Expiry day: both live books stop buying at 14:45. The stop sits in the choice of the contract (paper.choose_contract, ZERO_DTE_NO_ENTRY), which the calculator had not read.
import os,sys
def edit(name,pairs):
    raw=open(name,'rb').read();s=raw.decode('utf-8');nl='\r\n' if '\r\n' in s else '\n'
    for a,b in pairs:
        a,b=a.replace('\n',nl),b.replace('\n',nl)
        assert s.count(a)==1,(name,s.count(a),a[:80])
        s=s.replace(a,b)
    t=name+'.sceptic.tmp';open(t,'wb').write(s.encode('utf-8'));assert open(name,'rb').read()==raw,'changed meanwhile';os.replace(t,name);print(name,len(raw),'->',len(s.encode()))
edit('oracle.mjs',[
("  buysUntil: '14:45',                                                   // config pb_entry_end of BOTH live books\n",
 "  buysUntil: '14:45',                                                   // config pb_entry_end of BOTH live books; on an expiry day also ZERO_DTE_NO_ENTRY (paper.choose_contract)\n"),
("  if (expiryDay) row('apex_edge', null, null, null, {why: 'expiry day: this book buys a break of the last 12 minutes after a return to it, two steps and no single distance'});\n  else if (over) row('apex_edge', null, 'done', null, done);\n",
 "  if (over) row('apex_edge', null, 'done', null, done);\n  else if (expiryDay) row('apex_edge', null, null, null, {why: 'expiry day: this book buys a break of the last 12 minutes after a return to it, two steps and no single distance'});\n"),
("  const until = s.voice?.buys_until ?? null, both = `expiry day: the Opening range stops at ${RULES.buysUntil}, the Pullback book's expiry rule has no end of its own (paper.evaluate_spot_breakout)`;\n  put('buysUntil', expiryDay ? null : RULES.buysUntil, {state: 'LIVE', unit: 'clock time', from: 'pb_entry_end of both live books (published as voice.buys_until), NOT entry_window',\n    ...(expiryDay ? {why: both, choices: [RULES.buysUntil, String(s.entry_window || '').split('-')[1] || '15:30']} : {})});\n  if (!expiryDay && until && until !== RULES.buysUntil) checks.push(",
 "  const until = s.voice?.buys_until ?? null;                              // the same on an expiry day: no contract is chosen from 14:45 on (paper.choose_contract, ZERO_DTE_NO_ENTRY)\n  put('buysUntil', RULES.buysUntil, {state: 'LIVE', unit: 'clock time', from: 'pb_entry_end of both live books, on an expiry day also ZERO_DTE_NO_ENTRY (published as voice.buys_until), NOT entry_window'});\n  if (until && until !== RULES.buysUntil) checks.push("),
])
edit('test_oracle.mjs',[
("    assert.deepEqual([e.trade.waits[0].kind, e.trade.buysUntil, e.fields.buysUntil.choices], [null, null, ['14:45', '15:30']]);\n",
 "    assert.deepEqual([e.trade.waits[0].kind, e.trade.buysUntil, e.fields.buysUntil.choices], [null, '14:45', undefined]);     // the entry window says 15:30, the choice of the contract stops at 14:45\n    const l = Date.parse(x + 'T14:50:00+05:30') / 1000; assert.deepEqual(expected({...base(x, l), w0: x, spot: 25328}).trade.waits.map(w => w.kind), ['done', 'done']);\n"),
])
