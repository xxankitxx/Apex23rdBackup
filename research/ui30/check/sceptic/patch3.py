# Without the purchase time neither the held time nor the "leaves in" can be known (an empty t_in gave 1.8 billion seconds held and "leaves in 0 s").
import os
def edit(name,pairs):
    raw=open(name,'rb').read();s=raw.decode('utf-8');nl='\r\n' if '\r\n' in s else '\n'
    for a,b in pairs:
        a,b=a.replace('\n',nl),b.replace('\n',nl)
        assert s.count(a)==1,(name,s.count(a),a[:90])
        s=s.replace(a,b)
    t=name+'.sceptic.tmp';open(t,'wb').write(s.encode('utf-8'));assert open(name,'rb').read()==raw,'changed meanwhile';os.replace(t,name);print(name,len(raw),'->',len(s.encode()))
edit('oracle.mjs',[
("  const limits = pos ? [\n    num(pos.max_hold_s) && pos.max_hold_s > 0 ? pos.t_in + pos.max_hold_s : null,",
 "  const maxHold = pos && num(pos.max_hold_s) && pos.max_hold_s > 0;\n  const limits = pos && (num(pos.t_in) || !maxHold) ? [\n    maxHold ? pos.t_in + pos.max_hold_s : null,"),
("  put('heldS', pos ? Math.max(0, nowS - pos.t_in) : done ? done.hold_s ?? done.t_out - done.t_in : null,",
 "  put('heldS', pos ? num(pos.t_in) ? Math.max(0, nowS - pos.t_in) : null : done ? done.hold_s ?? (num(done.t_out) && num(done.t_in) ? done.t_out - done.t_in : null) : null,"),
])
edit('test_oracle.mjs',[
("      for (const k of ['fill_entry', 'buy_fee', 'last']) assert.equal(held(k).netRs.value, null, k);\n",
 "      for (const k of ['fill_entry', 'buy_fee', 'last']) assert.equal(held(k).netRs.value, null, k);\n      const u = expected({...s, pos: cut({...s.pos, max_hold_s: 1800}, 't_in')}, f).fields; assert.deepEqual([u.heldS.value, u.leavesInS.value], [null, null]);\n"),
])
