# Makes the change on copies and writes a patch of lines. Exact text only: every replacement must be found exactly once.
#   py -3.13 make_patch.py            against today's files      -> even_price.patch            (orig/  -> patched/)
#   py -3.13 make_patch.py after04    after giveback_card.patch  -> even_price_after04.patch    (orig04/ -> patched04/)
import subprocess, pathlib, sys
W=pathlib.Path('D:/ApexOptions/research/ui30/doc195/05_work'); v='04' if sys.argv[1:]==['after04'] else ''
A,B='orig'+v,'patched'+v; O,P=W/A/'apex/static',W/B/'apex/static'; P.mkdir(parents=True,exist_ok=True)
def edit(name,pairs):
    s=(O/name).read_bytes().decode('utf-8')
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a[:80]); s=s.replace(a,b)
    (P/name).write_bytes(s.encode('utf-8'))
edit('insight-research.js',[
("  const SOURCE_BASIS='basis: source reference price,",
"""  // Docs 195. The average sale price, for the WHOLE quantity, that gives back exactly what was paid: the purchase, its
  // charge and the charge of selling. That charge is a fixed part and a share of the sale, both read from fees().
  function evenPrice(debit,qty,slice){
    if(!positive(debit)||!units(qty)||!units(slice))return null;
    const fixed=fees(qty,0,false,slice),share=(fees(qty,1e6,false,slice)-fixed)/1e6;
    return (debit+fixed)/(qty*(1-share));
  }
  const SOURCE_BASIS='basis: source reference price,"""),
("debit:p.fill_entry*qty+p.buy_fee,unpriced,","debit:p.fill_entry*qty+p.buy_fee,unpriced,even:unpriced?null:evenPrice(p.fill_entry*qty+p.buy_fee,qty,slice),"),
("debit:price(hb?.debit),buyFee:price(hb?.buyFee),","debit:price(hb?.debit),buyFee:price(hb?.buyFee),even:price(hb?.even),"),
])
edit('insights.js',[
("points:Math.round((r.buyFee+r.sellFees)/p.qty*100)/100};",
 "points:Math.round((r.buyFee+r.sellFees)/p.qty*100)/100,even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep'};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones"),
])
edit('live-card.js',[
# the words: the price that gives the money back, then the charges under their right name
("M.d = k && num(k.rs) ? `Cost in and out ₹${inr.format(Math.round(Math.abs(k.rs)))}` : 'Cost in and out: not known yet';",
 "M.d = (num(k?.even) ? `Break-even ${k.est ? 'about ' : ''}${paisaUp(k.even)} · charges ` : 'Charges in and out ') + (num(k?.rs) ? '₹' + inr.format(Math.round(Math.abs(k.rs))) : 'not known yet');"),
# the colours: green only when a sale now would leave money
("    m.rail = held ? rail(t) : null;",
 "    const net = held && mine && num(v.sale?.net) && !(v.sale.ageMs >= 10000) ? v.sale.net : null;\n"
 "    if (net != null && Math.round(net) <= 0 && M.tone === 'for') { M.tone = 'even'; if (M.aTone === 'for') M.aTone = 'even'; }      // green only when a sale now would leave money\n"
 "    m.rail = held ? rail(t, mine ? v.cost?.even : null, net) : null;"),
("  const locked = t =>","  const paisaUp = x => (Math.ceil(x * 100 - 1e-6) / 100).toFixed(2);      // rounded up: never a price that still loses\n  const locked = t =>"),
("  function rail(t) {","  // even: the sale price that gives the money back. net: what a sale now would leave, when it is known.\n  function rail(t, even = null, net = null) {"),
("out.now = at(t.now); out.marks =",
 "out.now = at(t.now); out.even = num(even) && even > lo && even < hi ? at(even) : null;\n"
 "    out.tone = num(t.paid) && t.now >= t.paid && (num(net) ? net > 0 : t.now >= (num(even) ? even : t.paid)) ? 'for' : 'against';\n    out.marks ="),
('<div class="lc-mk"><i></i></div><div class="lc-mk lc-mnow">','<div class="lc-mk"><i></i></div><div class="lc-mk lc-even"><i></i></div><div class="lc-mk lc-mnow">'),
("const nowMark = g('.lc-mnow'),","const nowMark = g('.lc-mnow'), evenMark = g('.lc-even'),"),
("data(done, 'tone', paid && r.now >= paid.at ? 'for' : 'against');",
 "data(done, 'tone', r.tone ?? 'against');\n      css(evenMark, 'transform', `translateX(${(r.even ?? 0).toFixed(2)}%)`); css(evenMark, 'visibility', r.even == null ? 'hidden' : 'inherit');"),
])
edit('live-card.css',[(".lc-mk.lc-mnow i {",".lc-mk.lc-even i { width:2px; top:-7px; height:24px; background:var(--up); } .lc-mk.lc-mnow i {")])
out=b''
for n in ('insight-research.js','insights.js','live-card.js','live-card.css'):
    d=subprocess.run(['git','diff','--no-index','--no-color','-U1','--',f'{A}/apex/static/{n}',f'{B}/apex/static/{n}'],cwd=W,capture_output=True).stdout
    d=b'\n'.join(l for l in d.split(b'\n') if not l.startswith((b'diff --git',b'index '))); out+=d.replace(b'a/'+A.encode()+b'/apex',b'a/apex').replace(b'b/'+B.encode()+b'/apex',b'b/apex')
f=W/('even_price_after04.patch' if v else 'even_price.patch'); f.write_bytes(out); print(f.name,len(out),'bytes,',out.count(b'\n@@'),'places')
