"""Mender of page, 25 Dec: the tests that pinned what K5-4 and K5-7 call wrong follow the mend. py -3.13 m3_tests.py ROOT"""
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

# K5-4: the header's day figure with a trade on says "today" (it said "with this trade" and was read as the trade's own result)
sub('tests/ideas184_accounts.cjs', [(' with this trade<', ' today<', 3)])
sub('tests/ideas186_accounts.cjs', [(' with this trade<', ' today<', 2)])
# K5-7: a remark stands its minute, a warning too; the warning comes first when the minute is over, or at once when nothing stands
sub('tests/panels_25dec.cjs', [
    ('''test('one remark: a warning at once, otherwise at most one change a minute; never another trade\\'s after a sale',()=>{''',
     '''test('one remark: at most one change a minute, a warning too; then the warning first; never another trade\\'s after a sale',()=>{''', 1),
    ('''  assert.equal(pick.pickOne([w,b,a],T+31,a,T+1).key,'w');
''', '''  // K5-7 (25 Dec): this line expected 'w', a warning at once. On the day's own remarks that gave a new text every 17 s (27 in 225 s).
  assert.equal(pick.pickOne([w,b,a],T+31,a,T+1).key,'a');assert.equal(pick.pickOne([w,b,a],T+62,a,T+1).key,'w');
  assert.equal(pick.pickOne([w,b],T+31,a,T+1).key,'w');      // nothing stands (the old remark has left the list): the warning at once
''', 1),
])
