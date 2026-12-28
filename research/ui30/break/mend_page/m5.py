"""Mender of page, 26 Dec 00:15: K2-18, second half (tester K2 raised it to grade A at 23:45). py -3.13 m5.py ROOT"""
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
sub('apex/static/app.js', [('''  if (px && px > 0) {
    futHi = futHi === null ? px : Math.max(futHi, px);
    futLo = futLo === null ? px : Math.min(futLo, px);
  }
''', '''  // K2-18: a price counts for the day's high and low only once the engine has sent its first ones (09:15); between two publications
  // it shows a new high at once. Prices from before the open stood as the day's: wrong on 7 of 15 recorded days, on 21 December
  // "H 28,195.00" from one stray price at 09:00:00 (the day's own high was 25,793.2).
  if (px && px > 0) {
    if (futHi !== null) futHi = Math.max(futHi, px);
    if (futLo !== null) futLo = Math.min(futLo, px);
  }
''', 1)])
p = ROOT + '/tests/mend_page2_25dec.cjs'
s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s; s = s.replace('\r\n', '\n')
a = """  two();last[7]=25555;two();A.equal(els.hdrange.innerHTML,'');                // 08:58: a price is there, the engine has no high and low of today yet
"""
b = """  two();last[7]=28195;two();last[7]=25555;two();                              // 09:00: a stray price, then the pre-open's; the engine has no high and low of today yet
  A.equal(els.hdrange.innerHTML,'');A.equal((els.dayrange||{}).textContent||'','');      // nothing in the header, nothing in the fold
"""
assert s.count(a) == 1; s = s.replace(a, b)
t = p + '.new195p'
with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s.replace('\n', '\r\n') if crlf else s)
replace(t, p); print('written tests/mend_page2_25dec.cjs')
