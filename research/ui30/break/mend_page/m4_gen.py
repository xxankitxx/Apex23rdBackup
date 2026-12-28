"""Mender of page, 25 Dec, fourth batch, the two generators (K2-17). py -3.13 m4_gen.py
The futures' high and low and the VIX word leave the header's line: each hangs under its own tile and takes no room in the line."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
B = 'D:/ApexOptions/research/ui30/build/B6_work/'
def sub(name, pairs):
    p = B + name
    s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
    for a, b in pairs:
        if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
        assert s.count(a) == 1, (name, s.count(a), a[:90])
        s = s.replace(a, b)
    t = p + '.new195p'
    with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s)
    replace(t, p); print('written', name, len(pairs))

sub('mk.py', [(
"""'''+'  '+E1('t-spot').replace('<span class="lbl">Spot</span>','<span class="lbl">Nifty</span>').replace(' The champion book trades on this number.','')+'''
  <div class="hgive"><span id="hdrange" title="Nifty futures: the high and the low of today. The futures usually stand above the index."></span></div>
  '''+E1('t-vix')+'''
  <div class="hgive first"><span id="vixchg"></span></div>
""",
"""'''+'  '+under(E1('t-spot').replace('<span class="lbl">Spot</span>','<span class="lbl">Nifty</span>').replace(' The champion book trades on this number.',''),'spotsub','<span class="hunder" id="hdrange" title="Nifty futures: the high and the low of today. The futures usually stand above the index."></span>')+'''
  '''+under(E1('t-vix').replace(' The tile turns from violet to magenta and pulses as fear rises.',''),'vixsub','<span class="hunder" id="vixchg"></span>')+'''
"""), (
"""E1=lambda i:el('div',i)
""",
"""E1=lambda i:el('div',i)
def under(tile,sub,line):
    # a small line that hangs under a header tile (the futures' high and low, the VIX word): the tile's last child
    a='<span class="sub" id="%s"></span>'%sub; assert tile.count(a)==1,sub
    return tile.replace(a,a+'\\n    '+line)
""")])

sub('css.py', [(
"""/* docs/194 panels 235 and 3: the futures' high and low of the day and the VIX change (with the word FEAR) stand in the header again. Each
   has a box that gives way whole when the line is full: its figure goes to a second row that is cut off, so it is there complete or not
   at all and nothing is pushed. The links go first (they only get the room that is left), then the VIX change, last the high and low. */
.bar-top > .hgive { display: flex; flex: 0 1 auto; flex-wrap: wrap; align-items: center; min-width: 0; height: 34px; overflow: clip; margin-left: calc(0px - var(--hg)); }
.bar-top { --hg: 16px; }      /* the header's own gap: each box carries it inside, so a box that has given way costs the line nothing */
@media (max-width: 1500px) { .bar-top { --hg: 10px; } }
@media (max-width: 1339px) { .bar-top { --hg: 8px; } }
.bar-top > .hgive.first { flex-shrink: 1000; }
.hgive:has(> span:empty) { display: none; }
.hgive::before { content: ""; width: 0; height: 34px; }
.hgive::after { content: ""; width: 2px; height: 1px; }      /* 2 px to spare: the high and low stay whole while the VIX change is still giving way */
.hgive > span { flex: none; white-space: nowrap; margin-left: var(--hg); }
#vixchg { font: 500 14px/1.2 var(--num); }
#vixchg i { margin-left: 6px; font-style: normal; font-weight: 700; color: var(--down); }
#hdrange { display: flex; align-items: center; gap: 6px; color: var(--ink-2); font: 500 12px/14px var(--num); font-variant-numeric: tabular-nums; }
#hdrange small { color: var(--mist); font: 500 12px/14px var(--txt); }
""",
"""/* docs/194 panels 235 and 3: the futures' high and low of the day stand in the header again, and the word FEAR when the VIX is at the
   fear level. Each is a small line that hangs under its own tile and takes no room in the header's line, so the line is as wide as it
   was without them and no link gives way. (K2-17: as two boxes in the line they took the room the links had to spare, and a link came
   and went with every digit.) */
.bar .ht > .hunder { position: absolute; left: 0; top: 100%; margin-top: -1px; white-space: nowrap; color: var(--ink-2); font: 500 12px/12px var(--num); font-variant-numeric: tabular-nums; }
.bar .ht > .hunder:empty { display: none; }
.hunder small { margin-right: 5px; color: var(--mist); font: 500 12px/12px var(--txt); }
.hunder span { margin-left: 8px; }
.hunder b { font-weight: 600; } .hunder b.up { color: var(--up); } .hunder b.down { color: var(--down); }
.hunder i { font-style: normal; font-weight: 700; color: var(--down); } .hunder b + i { margin-left: 5px; }
""")])
