"""For the owner of live-card.js (group card). The second mender of score may not change that file.
py -3.13 for_card.py ROOT     ROOT = a copy of the tree (tried 26 Dec 00:10 on a copy of the tree, since deleted: mend_25dec, live_card_25dec, even_price_195, live_view_25dec pass); never run by me on D:/ApexOptions.
Row 151, second half: view().cost.basis is there now (insights.js, installed 26 Dec 00:06): 'sweep' (the order book's offers for the
whole quantity), 'touch' (the best offer), 'ltp' (the last traded price, no quote), or null when the trade does not say.
With this replacement the pointer on PAID says which price it is. A cost without basis reads as before, so case 151 of
tests/mend_25dec.cjs stays as it is; the second pair adds three lines to that case."""
import sys, os
R = sys.argv[1].rstrip('/')
FILES = {
 'apex/static/live-card.js': [
  ("    m.paidTip = !k0 || typeof k0.est !== 'boolean' ? '' : k0.est ? 'PAID is an estimate: not the order book’s prices for the whole quantity.' : 'PAID: the order book’s prices for the whole quantity.';",
   "    const paidBy = {sweep: 'PAID: the order book’s prices for the whole quantity.', touch: 'PAID is an estimate: the best offer at the purchase, not the order book’s prices for the whole quantity.', ltp: 'PAID is an estimate: the last traded price. No quote was there to buy at.'};   // row 151: view().cost.basis\n"
   "    m.paidTip = !k0 || typeof k0.est !== 'boolean' ? '' : paidBy[k0.basis] || (k0.est ? 'PAID is an estimate: not the order book’s prices for the whole quantity.' : 'PAID: the order book’s prices for the whole quantity.');"),
 ],
 'tests/mend_25dec.cjs': [
  ("  A.equal(p(null),'');A.equal(p({rs:612.6,points:.86}),'');A.equal(ctl().step(...STATES.flat).m.paidTip,'');\n",
   "  A.equal(p(null),'');A.equal(p({rs:612.6,points:.86}),'');A.equal(ctl().step(...STATES.flat).m.paidTip,'');\n"
   "  A.match(p({rs:612.6,sell:300,even:137.1,est:false,basis:'sweep'}),/^PAID: the order book/);A.match(p({rs:612.6,sell:300,even:137.1,est:true,basis:'touch'}),/^PAID is an estimate: the best offer at the purchase/);\n"
   "  A.match(p({rs:612.6,sell:300,even:null,est:true,basis:'ltp'}),/^PAID is an estimate: the last traded price/);A.match(p({rs:612.6,sell:300,even:137.1,est:true,basis:null}),/^PAID is an estimate: not the order book/);\n"),
 ],
}
for rel, pairs in FILES.items():
    p = os.path.join(R, rel); s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
    for a, b in pairs:
        a, b = a.replace('\n', nl), b.replace('\n', nl)
        if b in s: continue
        assert s.count(a) == 1, (rel, s.count(a), a[:80])
        s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('ok', p)
