"""Mender of page, 25 Dec: the tests that pinned what the owner called wrong follow the mends of m1.py. py -3.13 m1_tests.py ROOT
Every changed expectation is named in research/ui30/break/mend_page.md. Nothing is weakened: each new line asks for more than the old one."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace

ROOT = sys.argv[1].rstrip('/')

def sub(rel, pairs):
    p = ROOT + '/' + rel
    s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
    for a, b, n in pairs:
        if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
        assert s.count(a) == n, (rel, s.count(a), a[:90])
        s = s.replace(a, b)
    t = p + '.new195p'
    with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s)
    replace(t, p)
    print('written', rel)

QUIET = "assert.equal({0}.dataset.state,'inactive');assert.doesNotMatch({0}.innerHTML,/In favour|Against|Source ·|verified/)"

# ---- docs/194 rows 35, 105, 177: the strip keeps one line; it used to be hidden
sub('tests/peer171.cjs', [
    ('''const current=s=>w.ApexEvidence.create().next(s,'CE').current;
''', '''const current=s=>w.ApexEvidence.create().next(s,'CE').current;
// docs/194 rows 35, 105, 177 (25 Dec): with nothing to compare the strip no longer empties and vanishes. It keeps its place and says
// so in one line. Nothing of a comparison stands in it, and it can never pass as verified.
const quiet=()=>{assert.equal(target.hidden,false);assert.equal(target.dataset.state,'inactive');
  assert.match(target.innerHTML,/^<span>Conductor books · (no trade on|not compared now|waiting for data)<\\/span>$/);};
''', 1),
    ('assert(target.hidden);', 'quiet();', 5),
])
sub('tests/acceptance171.cjs', [
    ("assert.ok(d.get('peerBooks').hidden);", QUIET.format("d.get('peerBooks')") + ";      // docs/194 rows 35, 105, 177: one line, not an empty place", 2),
])
sub('tests/dashboard_169.cjs', [
    ("w.ApexPeers.show({...s,pos:null});assert(peer.hidden);",
     "w.ApexPeers.show({...s,pos:null});assert.equal(peer.dataset.state,'inactive');assert.equal(peer.innerHTML,'<span>Conductor books · no trade on</span>');   // docs/194 rows 35, 105, 177: one line, not an empty place", 1),
    ("w.ApexPeers.show({...s,champion:'trial_entry'});assert(peer.hidden);",
     "w.ApexPeers.show({...s,champion:'trial_entry'});assert.equal(peer.dataset.state,'inactive');assert.equal(peer.innerHTML,'<span>Conductor books · not compared now</span>');", 1),
    ("assert(get('peerBooks').hidden);                                        // another purchase: nothing of the last one",
     QUIET.format("get('peerBooks')") + ";      // another purchase: nothing of the last one, one line in its place", 1),
    ("pos:{...pos,unresolved:true}});assert(get('peerBooks').hidden);   // not verified: gone at once",
     "pos:{...pos,unresolved:true}});" + QUIET.format("get('peerBooks')") + ";   // not verified: gone at once", 1),
])
DOC = [("q.w.ApexInsights.update(data(105));assert.equal(box.hidden,true);",
        "q.w.ApexInsights.update(data(105));assert.equal(box.dataset.state,'inactive');assert.match(box.innerHTML,/^<span>Conductor books · (no trade on|waiting for data)<\\/span>$/);      // rows 35, 105, 177 (mended 25 Dec): one line in the strip's place, nothing of the sold trade", 1)]
sub('tests/doc194_missing_cases_25dec.cjs', DOC)

# ---- docs/194 panel 59: "full-size prices" under every result told nothing
sub('tests/ideas184_accounts.cjs', [
    ('''  assert.match(o.rows[0], /<td class="r rs down" title="−₹1,576\\.25">−₹1,576<small>full-size prices<\\/small>/);
''', '''  // docs/194 panel 59 (25 Dec): the usual basis is no longer printed under every result; it is the tooltip. Another basis is still printed.
  assert.match(o.rows[0], /<td class="r rs down" title="−₹1,576\\.25 · full-size prices">−₹1,576<\\/td>/);
''', 1),
    ('''assert.match(o.rows[0], /<td class="r rs ">—<small>/);''', '''assert.match(o.rows[0], /<td class="r rs " title="full-size prices">—<\\/td>/);''', 1),
])

# ---- docs/194 row 40: the forecaster's own order words are not printed
sub('tests/js/lab_payload_contract_test.js', [
    ('''  ok(t.indexOf(P.flat.plain.head) > 0 && t.indexOf(P.flat.plain.verdict.word) < t.indexOf(P.flat.plain.head), "flat: the read and headline are not at the top");
''', '''  // docs/194 row 40 (25 Dec): the forecaster's own order (here WAIT) is not printed any more; its label, confidence and reason are.
  ok(t.indexOf(P.flat.plain.head) > 0 && t.indexOf("Forecaster's read") >= 0 && t.indexOf("Forecaster's read") < t.indexOf(P.flat.plain.head), "flat: the read and headline are not at the top");
  ok(P.flat.plain.verdict.word === "WAIT" && !/WAIT/.test(S.els.labplain.children[0].children[0].innerHTML) && /confidence/.test(S.els.labplain.children[0].children[0].innerHTML), "flat: the forecaster's own WAIT is printed");
  ok(t.indexOf(P.flat.plain.verdict.why) > 0, "flat: the forecaster's reason is not printed");
''', 1),
    ('''  ok(/Forecaster's read/.test(visible(S.els.labglance)) && /HOLD|PROTECT GAINS|WATCH|UNDER PRESSURE/.test(visible(S.els.labglance)), "held: the read chip should give a holding read");
''', '''  // docs/194 row 40 (25 Dec): one voice gives the order. The chip gives the first part of the forecaster's reason, not HOLD and the like.
  ok(/Forecaster's read/.test(visible(S.els.labglance)) && !/\\b(HOLD|PROTECT GAINS|WATCH|UNDER PRESSURE)\\b/.test(visible(S.els.labglance)), "held: the read chip prints an order of its own");
  ok(visible(S.els.labglance).indexOf(P.held.plain.verdict.why.split(/[,:;]|\\.(?:\\s|$)/)[0].trim()) >= 0, "held: the read chip should give the first part of the reason");
  ok(!/<b>(HOLD|PROTECT GAINS|WATCH|UNDER PRESSURE)<\\/b>/.test(S.els.labplain.children[0].children[0].innerHTML) && visible(S.els.labplain).indexOf(P.held.plain.verdict.why) > 0, "held: the plain card prints the forecaster's order, or not its reason");
''', 1),
])
if len(sys.argv) > 2 and sys.argv[2] == 'check-copy':      # the same file is kept under research/ui30/check
    ROOT = 'D:/ApexOptions/research/ui30'
    sub('check/doc194_missing_cases_25dec.cjs', DOC)
