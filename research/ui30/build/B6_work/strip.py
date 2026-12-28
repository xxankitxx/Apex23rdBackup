# one time: the strip under the header (coordinator, 25 Dec) and B3's list, put into the generators mk.py and css.py
W='D:/ApexOptions/research/ui30/build/B6_work/'
def edit(f,pairs):
    s=open(W+f,encoding='utf-8',newline='').read().replace(chr(13)+chr(10),chr(10))
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(W+f,'w',encoding='utf-8',newline='').write(s)
edit('mk.py',[
("""<header class="bar">
  <div class="mark">""","""<header class="bar">
  <div class="bar-top">
  <div class="mark">"""),
("""  <div id="stale" class="stale-banner" role="alert" hidden></div>
  <div class="tradeflash" id="tradeflash" role="alert" aria-live="assertive" hidden></div>
</header>""","""  </div>
  <!-- always there and always the same height, so nothing moves: the red warning first, then the BOUGHT / SOLD line -->
  <div class="strip" id="strip">
    <div id="stale" class="stale-banner" role="alert" hidden></div>
    <div class="tradeflash" id="tradeflash" role="alert" aria-live="assertive" hidden></div>
  </div>
</header>"""),
("fold('chart','Futures chart and next signals'","fold('chart','Futures chart, what the books wait for'"),
("""'''+re.search(r'  <section class="trades".*?</section>',old,re.S).group(0)+'''""","""'''+re.sub(r'<thead>.*?</thead>','<thead><tr><th>Bought → sold</th><th>Book</th><th>Option</th><th class="r">Result</th><th>Why it sold</th></tr></thead>',re.search(r'  <section class="trades".*?</section>',old,re.S).group(0),flags=re.S)+'''"""),
])
edit('css.py',[
("""cut('.bar { position: sticky;','/* the floor:','''.bar { position: sticky; top: 0; z-index: 40; display: flex; align-items: center; gap: 0 16px; min-height: 52px; padding: 4px 18px;
  background: #08141e; border-bottom: 1px solid var(--hair-2); box-shadow: 0 14px 32px -20px rgba(0, 0, 0, .95); }
''')""","""cut('.bar { position: sticky;','/* the floor:','''.bar { position: sticky; top: 0; z-index: 40;
  background: #08141e; border-bottom: 1px solid var(--hair-2); box-shadow: 0 14px 32px -20px rgba(0, 0, 0, .95); }
.bar-top { display: flex; align-items: center; gap: 0 16px; min-height: 44px; padding: 3px 18px; }
''')"""),
("""'''/* the frozen banner lies over the links, so it never moves the page and never covers a price or the live card */
.stale-banner { position: absolute; z-index: 2; top: 5px; bottom: 5px; left: 330px; right: 460px; display: flex; align-items: center; justify-content: center;
  padding: 0 14px; border-radius: 8px; background: var(--frozen); color: #fff; font: 700 15px/1.2 var(--num); text-align: center; overflow-wrap: anywhere; }
.stale-banner[hidden] { display: none; }
""","""'''/* the strip under the header (25 Dec): always 32 px high, empty when there is nothing to say. The red warning and the BOUGHT /
   SOLD line are boxes in it, side by side, one line each: they never lie over the header or the live card, and nothing moves. */
.strip { display: flex; align-items: center; gap: 8px; height: 32px; padding: 0 18px; border-top: 1px solid var(--hair); background: #0b1a26; }
.stale-banner { flex: none; height: 26px; padding: 0 12px; border-radius: 6px; background: var(--frozen); color: #fff; font: 700 14px/26px var(--num); white-space: nowrap; }
.stale-banner[hidden] { display: none; }
"""),
(".bar { gap: 0 10px; padding: 4px 12px; } .bar #phase",".bar-top { gap: 0 10px; padding: 3px 12px; } .strip { padding: 0 12px; } .bar #phase"),
(" .stale-banner { left: 290px; right: 440px; } }"," }"),
("@media (max-width: 1279px) { .bar { flex-wrap: wrap; } .stale-banner { left: 0; right: 0; top: 0; bottom: 0; border-radius: 0; } }","@media (max-width: 1279px) { .bar-top { flex-wrap: wrap; } .strip { height: auto; min-height: 32px; flex-wrap: wrap; } .strip > * { height: auto; min-height: 26px; line-height: 1.3; white-space: normal; } }"),
("""# ---- the BOUGHT / SOLD flash: pinned under the header, full width
rep('.tradeflash { position: sticky; top: 8px; z-index: 60; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin: 8px 0; padding: 14px 18px;',
 '.tradeflash { position: absolute; left: 0; right: 0; top: 100%; z-index: 60; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin: 0; padding: 12px 24px;')
rep('  border-radius: 10px; border: 2px solid var(--line-strong); background: var(--bg-2, #101820);','  border-radius: 0 0 10px 10px; border: 2px solid var(--line-strong); background: #101820;')
""","""# ---- the BOUGHT / SOLD flash: a box in the strip, one line (folds.js leaves out whole parts of a line that is too long)
cut('.tradeflash { position: sticky; top: 8px;','.tradeflash.tf-entry {','''.tradeflash { flex: 1 1 auto; min-width: 0; height: 26px; display: flex; align-items: center; gap: 12px; padding: 0 12px; overflow: hidden; white-space: nowrap;
  border-radius: 6px; border: 1px solid var(--line-strong); background: #101820; cursor: pointer; animation: tf-in .7s ease-out 2; }
.tradeflash[hidden], .tradeflash [hidden] { display: none; }
.tradeflash > * { flex: none; }
.tradeflash b { font: 700 16px/24px var(--num); letter-spacing: .03em; }
.tradeflash span { font: 600 15px/24px var(--txt); color: var(--ink); }
.tradeflash small { margin-left: auto; font: 500 13px/24px var(--num); color: var(--ink-2); }
''')
rep('@keyframes tf-in { from { transform: translateY(-10px); opacity: 0; } }','@keyframes tf-in { from { box-shadow: inset 0 0 0 26px rgba(255, 255, 255, .55); } }   /* a light that fades: nothing moves */')
"""),
("""main { display: grid; gap: 10px; padding: 10px 18px 32px;""","""main { display: grid; gap: 8px; padding: 8px 18px 32px;"""),
(""".tt-more > summary { color: var(--ink); }
""",""".tt-more > summary { color: var(--refill); text-decoration: underline; text-decoration-color: rgba(108, 184, 255, .45); text-underline-offset: 3px; font-size: 14px; list-style: none; }
.tt-more > summary::-webkit-details-marker { display: none; }
.trades #tt td.rs.up { color: var(--up); } .trades #tt td.rs.down { color: var(--down); }
.trades #tt td.rs small { color: var(--ink-2); }
.near-w { color: var(--amber); font: 700 14px/1.3 var(--num); margin-right: 8px; white-space: nowrap; }
"""),
])
print('ok')
