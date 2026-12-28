"""Older cases that pinned what the testers proved wrong (K1-3, K1-4, K3-2, K3-7, K3-14). py -3.13 mend_tests.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
T = sys.argv[1].rstrip('/') + '/tests/'
sub(T + 'live_card_25dec.cjs', [
 ("A.match(words(v).since,/^▲ 6 up since bought \\(was \\+44\\)$/);", "A.match(words(v).since,/^▲ 6 up since the first full score \\(was \\+44\\)$/);", 1),      # K1-3: its first full total came 3 s after the purchase
 ("test('sold: the receipt, the total at the sale and the line stay; the next candidate does not replace them',()=>{const c=ctl();c.step(...STATES.for,0);",
  "test('sold: the receipt, the total at the sale and the line stay; the next candidate does not replace them',()=>{const c=ctl();c.step(RIG.view(RIG.FOR,{at:T+1015}),STATES.for[1],0);", 1),      # K3-7: a total seen two seconds before the sale
 ("another purchase’s score is not lent to it',()=>{const c=ctl();c.step(...STATES.for,0);c.k.save();", "another purchase’s score is not lent to it',()=>{const c=ctl();c.step(RIG.view(RIG.FOR,{at:T+1015}),STATES.for[1],0);c.k.save();", 1),
])
sub(T + 'live_view_25dec.cjs', [
 ("assert.deepEqual(r.map(v=>v.word),Array(5).fill('HOLD'));assert.equal(r[1].note,'at the +20 line');", "assert.deepEqual(r.map(v=>v.word),Array(5).fill('HOLD'));assert.equal(r[1].note,'');      // K1-4: the small text came and went with every wobble", 1),
 ("test('back from a gap: three answers or five seconds before a new total takes the place of the old one',()=>{", "test('back from a gap: as many answers as before it, or five seconds, before a new total takes the place of the old one',()=>{", 1),
 ("  k=4;total=10;v=at(124.5);assert.deepEqual([v.shown,v.at],['+10',124.5]);\n  at(125,{feed:'DOWN'});k=1;total=-80;at(140);",
  "  k=4;total=10;v=at(124.5);assert.deepEqual([v.shown,v.at],['+30',102]);      // K3-2: four are fewer than the five before the gap\n  k=5;v=at(125.5);assert.deepEqual([v.shown,v.at],['+10',125.5]);\n  at(126,{feed:'DOWN'});k=1;total=-80;at(140);", 1),
])
sub(T + 'live187_panel.cjs', [
 ("assert.deepEqual([v.word,v.tone,v.shown,v.answered,v.note],['TOO FEW ANSWERS','none','+50',1,'1 of 9 answered']);", "assert.deepEqual([v.word,v.tone,v.shown,v.answered,v.note],['TOO FEW ANSWERS','none','+50',1,'']);      // K3-14: the count stands once, beside the word", 1),
])
