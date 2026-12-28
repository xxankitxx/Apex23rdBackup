"""Older cases that pinned what tester K3 proved wrong (K3-9 per cent base, K3-12 near stop). py -3.13 mend_tests_b.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
T = sys.argv[1].rstrip('/') + '/tests/'
sub(T + 'trade_view_25dec.cjs', [
 ("near(v.netPct,(110*130-101*130-40)/(101*130+40)*100);", "near(v.netPct,(110*130-101*130-40)/(101*130)*100);      // K3-9: over the price paid, as the engine and the receipt count it\n ", 1),
 ("test('NEAR STOP on the option stop: on at a quarter of the distance, off only after a second above 35 %',()=>{", "test('NEAR STOP on the option stop: on within 4 % of the entry price, when the voice says it (K3-12); off only after a second beyond 5.6 %',()=>{", 1),
 ("  assert.equal(at(92.6),null);assert.equal(at(92.5),'stop');assert.equal(at(93),'stop');assert.equal(at(94),'stop');\n  g.clock.ms+=1100;assert.equal(at(94),null);assert.equal(at(119),'target');",
  "  assert.equal(at(94.1),null);assert.equal(at(94),'stop');assert.equal(at(95),'stop');assert.equal(at(96),'stop');\n  g.clock.ms+=1100;assert.equal(at(96),null);assert.equal(at(119),'target');", 1),
])
