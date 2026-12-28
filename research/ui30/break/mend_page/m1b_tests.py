"""Mender of page, 25 Dec: one more expectation that follows panel 59 (the rows made by the real engine code). py -3.13 m1b_tests.py ROOT"""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
ROOT = sys.argv[1].rstrip('/')
p = ROOT + '/tests/ideas184_accounts.cjs'
s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
a = '''    assert(o.rows[0].includes(`<td class="r rs ${cls(t.net_rs)}"${tip(t.net_rs)}>${s0(t.net_rs)}<small>`), o.rows[0]);
'''
b = '''    // docs/194 panel 59 (25 Dec): the exact figure and the basis are the cell's tooltip. Under the result stands only a basis that is not
    // the usual one ("full-size prices" stood under every result and told nothing).
    const cell = o.rows[0].match(/<td class="r rs ([^"]*)"(?: title="([^"]*)")?>([^<]*)(?:<small>([^<]*)<\\/small>)?<\\/td>/);
    assert(cell && cell[1] === cls(t.net_rs) && cell[3] === s0(t.net_rs), o.rows[0]);
    const basis = (cell[2] || '').split(' · ').pop();
    assert.equal(cell[2], (Number.isFinite(t.net_rs) ? s2(t.net_rs) + ' · ' : '') + basis, o.rows[0]);
    assert(['full-size prices', 'best-price estimate', 'unpriced', 'basis unknown', 'recovery adjustment'].includes(basis), o.rows[0]);
    assert.equal(cell[4], basis === 'full-size prices' ? undefined : basis, o.rows[0]);
'''
if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
assert s.count(a) == 1, s.count(a)
t = p + '.new195p'
open(t, 'w', encoding='utf-8', newline='').write(s.replace(a, b)); replace(t, p); print('written', p)
