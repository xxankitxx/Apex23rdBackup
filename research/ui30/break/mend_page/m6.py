"""Mender of page, 26 Dec 00:25: K2-22 (B page, in K2.md since 00:20; the three replacements are tester K2's own, K2/fix17.py). py -3.13 m6.py ROOT"""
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
    print('written', rel, len(pairs), 'replacements')
sub('apex/static/app.js', [
    ('''  function compute(s, tick) {
''', '''  // K2-22: the engine's reasons for a pause, in words for the card. "Not buying now · feed stale: futures quote 346 s old" stood there
  // from 09:15:00 to 09:15:20 on 10 of 13 days.
  const whyPaused = (w) => !w ? "data gap" : /^feed stale: futures quote/.test(w) ? "waiting for fresh futures prices" : /^feed /.test(w) ? "prices are stopped or just back" :
    /^engine paused/.test(w) ? "the engine stood still for a moment" : /^implausible/.test(w) ? "a price that cannot be right" : w;
  function compute(s, tick) {
''', 1),
    ('''v.why = p.pending ? "selling, waiting for a price" : bo.on ? bo.why || "data gap" :''', '''v.why = p.pending ? "selling, waiting for a price" : bo.on ? whyPaused(bo.why) :''', 1),
    ('''closed ? "the market is closed" : bo.on ? bo.why || "data gap" :''', '''closed ? "the market is closed" : bo.on ? whyPaused(bo.why) :''', 1),
])
sub('tests/mend_page2_25dec.cjs', [('''// ---- second batch (22:50): the header's two new figures''', '''test('K2-22 the card says a pause in words, not in the engine\\'s own ("feed stale: futures quote 346 s old" stood there at 09:15 on 10 of 13 days)',()=>{
  const why=(w,trade)=>{const g=page();g.set(trade?held(PB,{pos:{last:110,mark_stale:true},s:{blackout:{on:true,why:w}}}):flat({blackout:{on:true,why:w}}));return g.refresh().why;};
  for(const t of [false,true]){
    A.equal(why('feed stale: futures quote 346 s old',t),'waiting for fresh futures prices');
    A.equal(why('feed silent: no quote on any instrument for 12 s',t),'prices are stopped or just back');A.equal(why('feed not live',t),'prices are stopped or just back');
    A.equal(why('engine paused 14 s',t),'the engine stood still for a moment');A.equal(why('implausible futures jump to 28195.0',t),'a price that cannot be right');
    A.equal(why(undefined,t),'data gap');A.equal(why('data gap',t),'data gap');
  }
});
// ---- second batch (22:50): the header's two new figures''', 1)])
