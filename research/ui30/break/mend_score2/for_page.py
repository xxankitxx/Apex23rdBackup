"""For the owner of app.js and index.html (group page). The second mender of score may not change those files.
py -3.13 for_page.py ROOT     ROOT = a copy of the tree (tried 26 Dec 00:25 on a copy of the tree, since deleted: both files change, node --check passes, the nine test files of the strip and the list pass); never run by me on D:/ApexOptions.
index.html is built by research/ui30/build/B6_work/mk.py from static_before/index.html: the pairs for index.html go into mk.py as
replacements on its result (as its line 136 does), or into static_before/index.html. No test pins any of the old texts below.

K4-5  The strip of the books (app.js, ApexPeers): "Source · Opening range 25450 PE" says PUT / CALL. Written out in the line itself,
      because tests cut this block out of app.js and run it alone, where sideWord (app.js 2681) does not exist.
K4-3  The aria-labels say what the heading on the page says. The Panels list (insights.js, installed 25 Dec 23:33) already takes
      each section's own heading (h2) and only falls back on the aria-label, so the list is right without these; they are for
      a screen reader, and for the four boxes that have no heading: vortex (the list read "Trigger" until app.js 794 wrote the
      real label), cmt, liveProof and heldcard.

NOT in the pairs, for the coordinator to decide (K4-5, the tester's wish "Conductor books · 1/1 verified" -> "The two live books"):
  app.js 2506, 2509, 2548-2549 hold the words "Conductor books · ..." and "N/N verified" / "matched to roster".
  They are pinned by tests/dashboard_169.cjs 207-208, tests/mend_page2_25dec.cjs 30-43, tests/doc194_missing_cases_25dec.cjs 45,
  and the Panels list names the strip "Conductor books" (insights.js `links`, checked by tests/mend_score2_25dec.cjs against app.js).
  A plain form would be: "The live books · 1 of 1 other book read" (declared) / "... · list of books not confirmed" (roster only).
Still printing CE / PE in boxes that are not the score's (seen 25 Dec 23:12, held and flat, every fold open; see logs/cepe_*_after.txt):
  agreebody, swatchbody, fcgrid, qpo, qflow, qgreeks, swlegs, shbody, t-ce, t-pe, explflow."""
import sys, os
R = sys.argv[1].rstrip('/')
FILES = {
 'apex/static/app.js': [
  ("      esc(name(p.src))+' '+p.strike+' '+p.rr+'</strong></div>'+\n",
   "      esc(name(p.src))+' '+p.strike+' '+(p.rr==='CE'?'CALL':p.rr==='PE'?'PUT':esc(p.rr))+'</strong></div>'+      // K4-5: CALL and PUT, not CE and PE\n"),
 ],
 'apex/static/index.html': [
  ('<section class="trades" id="sessionTrades" aria-label="Paper trades">', '<section class="trades" id="sessionTrades" aria-label="Today\'s paper trades">'),
  ('<section class="heavy" id="heavy" aria-label="Heavyweights">', '<section class="heavy" id="heavy" aria-label="Heavyweights, last 15 seconds">'),
  ('<section class="trace" id="trace" aria-label="Futures trace">', '<section class="trace" id="trace" aria-label="Futures, last 5 minutes">'),
  ('<section class="vortex" id="vortex" aria-label="Trigger">', '<section class="vortex" id="vortex" aria-label="What the two live books wait for">'),
  ('<section class="indb" id="indb" aria-label="Indicator breaches">', '<section class="indb" id="indb" aria-label="Indicator breaches and setups">'),
  ('<section class="mmap" id="mmap" aria-label="Open-interest money map">', '<section class="mmap" id="mmap" aria-label="OI money map">'),
  ('<section class="oimap" id="oimap" aria-label="Open interest map">', '<section class="oimap" id="oimap" aria-label="Where the walls are">'),
  ('<section class="ladder" id="ladder" aria-label="Hero contracts">', '<section class="ladder" id="ladder" aria-label="Ten hero contracts">'),
  ('<section class="shadow" id="shadow" aria-label="Shadow books">', '<section class="shadow" id="shadow" aria-label="Shadow books today">'),
  ('<section class="books" id="comparison" aria-label="Parallel books">', '<section class="books" id="comparison" aria-label="Comparison books">'),
  ('<section class="cmt" id="cmt" aria-label="Live-trade commentary">', '<section class="cmt" id="cmt" aria-label="Remarks">'),
  ('<aside id="liveProof" aria-label="Dashboard status">', '<aside id="liveProof" aria-label="System and events: status">'),
  ('<div class="heldcard" id="heldcard" role="group" aria-label="Held trade · factor changes">', '<div class="heldcard" id="heldcard" role="group" aria-label="The six market readings, at entry and now">'),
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
