import re,sys
R='D:/ApexOptions/'
s=open(R+'research/ui30/build/static_before/style.css',encoding='utf-8',newline='').read().replace('\r\n','\n')
def cut(a,b,new='',n=1):
    global s
    i=s.index(a); j=s.index(b,i+len(a)); s=s[:i]+new+s[j:]
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
def drop(*xs):
    for x in xs: rep(x+'\n','')
# ---- variables
rep('--ink-dim: #5d7888;','--ink-dim: #86a1b0;'); rep('--mist: #82a0b0;','--mist: #93afbe;')
rep('--fs-2xs: 10px;','--fs-2xs: 12px;'); rep('--fs-xs: 11px;','--fs-xs: 13px;')
# ---- header
cut('.bar { position: sticky;','/* the floor:','''.bar { position: sticky; top: 0; z-index: 40;
  background: #08141e; border-bottom: 1px solid var(--hair-2); box-shadow: 0 14px 32px -20px rgba(0, 0, 0, .95); }
.bar-top { display: flex; align-items: center; gap: 0 16px; min-height: 44px; padding: 3px 18px; white-space: nowrap; overflow-x: clip; }
''')
cut('/* FROZEN banner','/* brand mark */','''/* the strip under the header (25 Dec): always 32 px high, empty when there is nothing to say. The red warning and the BOUGHT /
   SOLD line are boxes in it, side by side, one line each: they never lie over the header or the live card, and nothing moves. */
.strip { display: flex; align-items: center; gap: 8px; height: 32px; padding: 0 18px; border-top: 1px solid var(--hair); background: #0b1a26; }
.stale-banner { flex: none; height: 26px; padding: 0 12px; border-radius: 6px; background: var(--frozen); color: #fff; font: 700 14px/26px var(--num); white-space: nowrap; }
.stale-banner[hidden] { display: none; }

''')
cut('.mark { grid-area: mark;','.tri {','.mark { display: flex; align-items: center; gap: 8px; flex: none; }\n')
cut('/* the anchor: Nifty futures','/* the six tiles:')
rep('.ht-spot { grid-area: spot; min-width: 176px;','.ht-spot {'); rep('.ht-ce   { grid-area: ce; min-width: 158px;','.ht-ce   {'); rep('.ht-pe   { grid-area: pe; min-width: 158px;','.ht-pe   {')
rep('.ht-vix  { grid-area: vix; min-width: 132px;','.ht-vix  {'); rep('.ht-iv   { grid-area: iv; min-width: 150px;','.ht-iv   {')
cut('/* Clock: a darker dial face','/* money + health (right) */','''.ht-clock { --acc: var(--c-clock); --ph: var(--refill); }
.ht-clock .chip[hidden] { display: none; }
.ht-clock .chip { white-space: nowrap; font: 600 13px/18px var(--txt); color: var(--ph); }
.ht-clock.ph-LATE, .ht-clock.ph-CAS { --ph: var(--beacon); }
.ht-clock.ph-PRE, .ht-clock.ph-POST, .ht-clock.ph-CLOSED { --ph: var(--mist); }

''')
cut('/* money + health (right) */','.health i { width','''/* money + health (right) */
.money { display: flex; align-items: center; gap: 8px; flex: none; }
.m-label { font: 500 13px/1.2 var(--txt); color: var(--mist); white-space: nowrap; }
.money b { font-size: 18px; font-weight: 600; color: var(--ink); white-space: nowrap; }
#daypnl { font: 600 14px/1.2 var(--num); font-variant-numeric: tabular-nums; }
.health { flex: none; display: flex; align-items: center; gap: 8px; font: 500 13px/1.25 var(--txt); color: var(--ink-2); min-width: 0; }
''')
rep('grid-row: span 2; align-self: center;\n','flex: none;\n')
cut('.health small {','.laptopalert {')
cut('.laptopalert {','.laptopalert[hidden]','''/* the laptop's own note (on battery, slow clock) sits in the strip too; it waits (.later) while it and the lines beside it do not both fit */
.laptopalert { flex: none; height: 26px; padding: 0 12px; border-radius: 6px; background: #b3261e; color: #fff; font: 700 14px/26px var(--num); white-space: nowrap; }
.laptopalert.short:not([hidden]) { display: flex; align-items: center; font-size: 0; }
.laptopalert.short::before { content: attr(data-short); font-size: 14px; }
.laptopalert.later:not([hidden]) { display: none; }
''')
cut('.health .dhealth.warn','/* stale:','.dhealth.warn { color: var(--amber); } .dhealth.bad { color: var(--down); font-weight: 600; }\n#feed.gap { color: var(--down); font-weight: 600; }\n\n')
cut('/* stale: keep every number','/* before the open','''/* stale (25 Dec, docs/188): the banner says it once. Every figure keeps its full strength; no grey filter, no fade, nothing hidden. */
''')
rep('.ht.nodata::before { opacity: .4; } ','')
cut('/* header sizing per width','/* ── grid ──')
# ---- page flow
cut('/* ── grid ──','/* the shared panel:','''/* ── page flow (25 Dec): one column, the same order held and flat; the closed folds sit two abreast ── */
main { display: grid; gap: 8px; padding: 8px 18px 32px; max-width: 1880px; margin: 0 auto; grid-template-columns: minmax(0, 1fr); }
main > section:empty { display: none; }
#liveCard, #liveTiles, #liveSmall { padding: 0; border: 0; background: none; box-shadow: none; }
#folds { display: grid; gap: 8px 10px; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-auto-flow: row dense; align-items: start; }
.fold { min-width: 0; background: var(--panel-bg); border: 1px solid var(--hair-2); border-radius: 10px; }
.fold[open] { grid-column: 1 / -1; }
/* Give large inner details a remembered height. Keep summaries, anchors and status checks in layout. */
@media screen {
  #folds details.fold details[open] > :is(div,section,article,ul,ol):not([aria-live]) {
    content-visibility:auto;
    contain-intrinsic-block-size:auto 240px;
  }
}
.fold > summary { display: flex; align-items: center; gap: 4px 14px; min-height: 42px; padding: 8px 16px; cursor: pointer; list-style: none; border-radius: 10px; }
.fold > summary::-webkit-details-marker { display: none; }
.fold > summary::before { content: "▸"; color: var(--mist); font-size: 14px; }
.fold[open] > summary::before { content: "▾"; }
.fold > summary:hover { background: var(--s3); }
.fold > summary b { font: 600 15px/1.3 var(--txt); color: var(--ink); flex: none; }
.fold > summary .glance, .fold > summary .fig { margin-left: auto; text-align: right; font: 500 14px/1.3 var(--num); font-variant-numeric: tabular-nums; color: var(--ink-2); overflow-wrap: anywhere; min-width: 0; }
.fold-in { display: grid; gap: 12px; padding: 4px 12px 14px; grid-template-columns: minmax(0, 1fr); }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; }
.ht-fut { --acc: var(--ink); }
@media (max-width: 1100px) { #folds { grid-template-columns: minmax(0, 1fr); } }
''')
s=re.sub(r'(?<=[{;}] )?grid-area: (vortex|ladder|pos|trace|oimap|heavy|trades|books|tape|straddle|cmt|ideas|fc|glance|held|voice|agree|swatch|tcard|phold|mmap|shadow|indc|indb); ?','',s)
s=re.sub(r'(?:^|(?<=\} ))\.[a-zA-Z-]+ \{ *\} ?','',s,flags=re.M)
cut('/* FROZEN: every plain','@media (max-width: 1280px) {\n  main {')
rep('  main { gap: 14px; padding: 14px 18px 36px; }\n',''); rep('  main { gap: 12px; padding: 12px 16px 32px; }\n','  main { padding: 10px 10px 28px; }\n')
cut('/* ── responsive ──','@media (prefers-reduced-motion: reduce) {\n  *, *::before')
cut('/* Dashboard navigation and compact','@media (min-width:1250px) {\n  .pb-open','''/* Header: one line at 1280 and wider. The full tiles (futures, call, put, IV) are in the fold "Market prices". */
.bar .ht { display: flex; flex-direction: row; justify-content: flex-start; align-items: baseline; gap: 7px; flex: none; overflow: visible; }
.bar .ht, .bar .ht.lv4 { padding: 0; border: 0; border-radius: 0; background: none; box-shadow: none; animation: none; }
.bar .ht::before { display: none; }
.bar .ht .lbl { width: auto; min-width: 0; font: 500 13px/1.2 var(--txt); letter-spacing: 0; text-transform: none; color: var(--mist); }
.bar .ht .val { font-size: 20px; color: var(--ink); }
.bar .ht .sub { width: auto; min-width: 0; min-height: 0; font-size: 14px; overflow: visible; }
.bar .ht .sub > * + * { margin-left: 5px; }
.bar .ht-spot .sub :is(.mist, .rng), .bar .ht-vix .sub, .bar .ht-clock .lbl, .bar .ht-clock #clocksub { display: none; }
.bar .ht-clock .val { font-size: 17px; }
.mark em { color: #aad7ec; }
#snd { flex: none; }
/* No figure in the header ever wraps or touches its neighbour. The words give way instead: "Paper capital" and the links leave at fixed
   widths, worked out for the longest values (₹12,34,567, −₹1,23,456 with this trade, last buys until 14:45, Enable tab sound), so
   nothing comes and goes during a day. A longer line still (feed trouble) takes the last link into the hidden second row of .links. */
.bar-top > * { flex: none; }
.bar-top > .jumps { display: flex; align-items: center; justify-content: center; gap: 4px; flex: 1 1 0; min-width: 82px; }
.jumps .links { display: flex; flex: 0 1 auto; flex-wrap: wrap; justify-content: flex-end; gap: 0 4px; min-width: 0; height: 34px; overflow: clip; }
.jumps .links a { flex: none; line-height: 18px; }
.jumps .links::before { content: ""; width: 0; height: 34px; margin-right: -4px; }      /* so that even a single link can go to the second row */
/* docs/194 panels 235 and 3: the futures' high and low of the day stand in the header again, and the word FEAR when the VIX is at the
   fear level. Each is a small line that hangs under its own tile and takes no room in the header's line, so the line is as wide as it
   was without them and no link gives way. (K2-17: as two boxes in the line they took the room the links had to spare, and a link came
   and went with every digit.) */
.bar .ht > .hunder { position: absolute; left: 0; top: 50%; margin-top: 9px; white-space: nowrap; color: var(--ink-2); font: 500 12px/12px var(--num); font-variant-numeric: tabular-nums; }
.bar .ht > .hunder:empty { display: none; }
.hunder small { margin-right: 5px; color: var(--mist); font: 500 12px/12px var(--txt); }
.hunder span { margin-left: 8px; }
.hunder b { font-weight: 600; } .hunder b.up { color: var(--up); } .hunder b.down { color: var(--down); }
.hunder i { font-style: normal; font-weight: 700; color: var(--down); } .hunder b + i { margin-left: 5px; }
header.bar #liveJump { width: 82px; font: 600 14px/1.25 var(--txt); padding: 3px 6px; }
.bar #phase { text-transform: none; letter-spacing: 0; padding-inline: 9px; }
.jumps a { color: #b6cede; font: 600 14px/1.2 var(--txt); text-decoration: none; padding: 8px 8px; border-radius: 7px; }
.jumps a:hover, .jumps a:focus-visible { color: #ecfbff; background: #1c3547; }
.jumps a:focus-visible { outline: 2px solid var(--focus); }
.jumps a[hidden] { display: none; }
header.bar .bar-top .jumps:has(#liveJump) { flex-wrap: nowrap; gap: 4px; justify-content: center; }      /* insights.css still squeezes these for the old header */
header.bar .bar-top .jumps:has(#liveJump) a { padding: 8px; font: 600 14px/18px var(--txt); }
@media (max-width: 1799px) { .bar .m-label { display: none; } }
@media (max-width: 1759px) { .jumps a:is([href="#voicecard"], [href="#fcsec"]) { display: none; } }
@media (max-width: 1619px) { .jumps a[href="#liveAccounts"] { display: none; } }
@media (max-width: 1399px) { .jumps a[href="#liveCard"] { display: none; } .bar .ht .val { font-size: 18px; } .money b { font-size: 17px; } }
.jumps a[aria-current="location"] { color: #82e0f7; background: #123144; }
html { scroll-padding-top: calc(var(--bar-height, 60px) + 12px); }
@media (max-width: 1500px) { .bar-top { gap: 0 10px; padding: 3px 12px; } .strip { padding: 0 12px; } }
@media (max-width: 1339px) { .bar-top { gap: 0 8px; } .jumps a[href="#sessionTrades"] { display: none; } #daypnl { font-size: 13px; } }
@media (max-width: 1279px) { .bar-top { flex-wrap: wrap; } .strip { height: auto; min-height: 32px; flex-wrap: wrap; } .strip > * { height: auto; min-height: 26px; line-height: 1.3; white-space: normal; } }
@media (max-width: 820px) { .bar { position: relative; } .jumps { flex-wrap: wrap; } }
''')
cut('.bar .ht .sub > span { white-space','.pb-basis {')
cut('@media (max-width:1550px) and','@media (max-width:719px) {\n  .bar .ht-spot'); rep('  .bar .ht-spot .sub > span { display:block; margin:0; }\n','')
# ---- the BOUGHT / SOLD flash: a box in the strip, one line (folds.js leaves out whole parts of a line that is too long)
cut('.tradeflash { position: sticky; top: 8px;','.tradeflash.tf-entry {','''.tradeflash { flex: 1 1 auto; min-width: 0; height: 26px; display: flex; align-items: center; gap: 12px; padding: 0 12px; overflow: hidden; white-space: nowrap;
  border-radius: 6px; border: 1px solid var(--line-strong); background: #101820; cursor: pointer; animation: tf-in .7s ease-out 2; }
.tradeflash[hidden], .tradeflash [hidden] { display: none; }
.tradeflash > * { flex: none; }
.tradeflash b { font: 700 16px/24px var(--num); letter-spacing: .03em; }
.tradeflash span { font: 600 15px/24px var(--txt); color: var(--ink); }
.tradeflash small { margin-left: auto; font: 500 13px/24px var(--num); color: var(--ink-2); }
''')
rep('@keyframes tf-in { from { transform: translateY(-10px); opacity: 0; } }','@keyframes tf-in { from { box-shadow: inset 0 0 0 26px rgba(255, 255, 255, .55); } }   /* a light that fades: nothing moves */')
rep('background: rgba(255,196,87,.12); } .tradeflash.tf-premium b','background: #2c2412; } .tradeflash.tf-premium b')
rep('.tradeflash.tf-win { border-color: var(--up); background: var(--up-tint); }','.tradeflash.tf-win { border-color: var(--up); background: #0d2c25; }')
rep('.tradeflash.tf-loss { border-color: var(--down); background: var(--down-tint); }','.tradeflash.tf-loss { border-color: var(--down); background: #331b1f; }')
# ---- grey, fade and hide rules
KEEP=('body.stale .netPause','body.stale .pos .pb-frozen')
def rule(m):
    sel,body=m.group(2),m.group(3)
    if 'body.stale' not in sel and 'lab-stale' not in sel: return m.group(0)
    parts=[p for p in re.split(r',(?![^()]*\))',sel) if p.strip() in KEEP or ('body.stale' not in p and 'lab-stale' not in p)]
    return m.group(1)+(','.join(parts).strip()+' {'+body+'}' if parts else '')
s=re.sub(r'(\*/\s*|^|\n[ ]*|[{}] *)([^{}/]*?)\{([^{}]*)\}',rule,s)
s=re.sub(r'\n[^\n]*/\* (?:FROZEN|frozen|stale)[^*]*\*/(?=\n)','',s)
rep('.sw-top.old .sw-b, .sw-top.old .sw-o { opacity: .4; filter: grayscale(1); }   /* 17 Dec: a reading the engine no longer renews */','.sw-top.old .sw-b, .sw-top.old .sw-o { border-style: dashed; }   /* an old reading: full strength, its time is printed (25 Dec) */')
rep('body.holding .v-stage { opacity: .45; transition: opacity .6s; }','')
rep('.v-ladder.stale { opacity: .55; }','.v-ladder.stale { border-style: dashed; }')
rep('.id-card.off { opacity: .62;','.id-card.off {')
rep('@keyframes cn-pulse { 50% { opacity: .55; } }','')
s=re.sub(r' ?animation: cn-pulse[^;]*;','',s)
DECO=('::before','.seg {','pg-scale','.track i','.tc-arw','@keyframes','linear-gradient')
s='\n'.join(l if any(d in l for d in DECO) else re.sub(r' ?(?<![-a-z])opacity: ?0?\.\d+;','',l) for l in s.split('\n'))
# ---- text under 12 px
def small(m): return re.sub(r'(?<![\d.])(?:8|9|10|11)(?:\.\d+)?px',lambda k:'12px',m.group(0),1)
s=re.sub(r'font(?:-size)?:[^;{}]*',small,s)
s=re.sub(r'(--lab-axfs, )11px',r'\g<1>12px',s)
s=s.replace('--cmt-h-feed: 300px;      /* FIXED feed height: the page never jumps while holding */\n','')
s=s.replace('var(--cmt-h-feed)','auto')
s=re.sub(r'\n\.cmt[^\n{]*\{ --cmt-h-feed: [^}]*\}[^\n]*','',s)
s=re.sub(r'\n body\.stale \.pr-when[^\n]*','',s)
s=re.sub(r'\n{3,}','\n\n',s)
rep('@media (min-width: 821px) and (max-width: 1500px) { #tt th, #tt td { padding-inline: 5px; } #tt th { white-space: normal; vertical-align: bottom; } }   /* the last column was cut at 1366 */\n','')
rep(' .trades tr.t.ce td.ct { color: var(--up); } .trades tr.t.pe td.ct { color: var(--down); }',' .trades tr.t td.ct { color: var(--ink); }   /* 25 Dec: red means a loss, never a put */')
# ---- the folds: a panel you opened is shown at full length, one scroll only (the page)
for a in ('max-height: 360px; overflow: auto; overscroll-behavior: contain; }','max-height: 210px; overflow-y: auto; }','max-height: 330px; overflow-y: auto; }'): assert s.count(a)>=1,a; s=s.replace(a,'}')
s=s.replace('.sh-scroll { max-height: 520px; overflow: auto; }','.sh-scroll { overflow-x: auto; }').replace('max-height: 240px; overflow: auto; ','').replace('max-height: 9.5em; overflow-y: auto; ','')
s=s.replace('/* 4. the feed: FIXED height */','')
s+="""
/* ── the forecast: a slim strip, then its "if you buy now" line, then the full table (docs/188) ── */
#fold-forecast .lab-glance { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px; min-height: 40px; padding: 6px 4px; border: 0; background: none; box-shadow: none; overflow: visible; }
/* docs/194 panel 175: one row, what the held option gains or loses from here if the Nifty moves */
.lab-if { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 20px; min-height: 22px; margin: 8px 0 4px; color: var(--mist); font: 500 14px/1.4 var(--txt); }
.lab-if > small { font: 600 12.5px/1.4 var(--num); letter-spacing: var(--track-label); text-transform: uppercase; color: var(--ink-2); }
.lab-if > span { white-space: nowrap; }
.lab-if b { margin-left: 6px; font-weight: 600; color: var(--ink); }
.lab-if b.up { color: var(--up); } .lab-if b.down { color: var(--down); }
.lab-if:empty { display: none; }

/* ── what the two live books wait for, the receipt after a sale, "more" lines (markup in app.js, 25 Dec) ── */
.waits { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.wait-row { min-width: 0; padding: 10px 14px; border: 1px solid var(--line); border-radius: 10px; background: var(--s2); }
.wait-row b { display: block; font: 600 15px/1.35 var(--txt); color: var(--ink); overflow-wrap: anywhere; }
.wait-row span { display: block; font: 600 16px/1.4 var(--num); color: var(--ink); }
.wait-row small { display: block; font: 500 13px/1.4 var(--txt); color: var(--ink-2); overflow-wrap: anywhere; }
.wait-foot { grid-column: 1 / -1; margin: 0; font: 500 14px/1.4 var(--txt); color: var(--ink-2); }
.sold-rs { font: 700 24px/1.2 var(--num); }
.sold-line { font: 500 15px/1.4 var(--txt); color: var(--ink); overflow-wrap: anywhere; }
.sold-book { margin: 2px 0 6px; font: 600 15px/1.4 var(--txt); color: var(--ink); }
.sold-more, .summitMore, .tt-more { min-width: 0; }
.sold-more > summary, .summitMore > summary, .tt-more > summary { cursor: pointer; font: 500 13px/1.5 var(--txt); color: var(--ink-2); }
.summitMore { margin-top: 4px; }
/* the paper accounts: name, then state and money on the second line, six of them in two rows. The live one is first and named so. */
.summitGrid[data-n="5"], .summitGrid[data-n="6"], .summitGrid[data-n="3"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.summitAccount { display: flex; flex-wrap: wrap; align-items: baseline; align-content: flex-start; gap: 0 8px; padding: 8px 12px; }
.summitAccount > b, .summitAccount > small, .summitAccount > .summitMore[open] { flex: 1 1 100%; }
.summitAccount > div { flex: 1 1 auto; margin: 0; }
.summitAccount > .summitMore { flex: 0 0 auto; margin: 0; }
.summitPrimary b::before { content: none; }
#fold-system p.small { display: flex; flex-wrap: wrap; gap: 2px 18px; }
@media (max-width: 1340px) { .summitAccount > .summitMore { flex-basis: 100%; } }
.tt-more > summary { color: var(--refill); text-decoration: underline; text-decoration-color: rgba(108, 184, 255, .45); text-underline-offset: 3px; font-size: 14px; list-style: none; }
.tt-more > summary::-webkit-details-marker { display: none; }
.trades #tt td.rs.up { color: var(--up); } .trades #tt td.rs.down { color: var(--down); }
.trades #tt td.rs small { color: var(--ink-2); }
.near-w { color: var(--amber); font: 700 14px/1.3 var(--num); margin-right: 8px; white-space: nowrap; }
#tt td.when { white-space: nowrap; font-variant-numeric: tabular-nums; }
.trades #tt th, .trades #tt td { padding-inline: 12px; }
.trades #tt th:first-child, .trades #tt td:first-child { padding-left: 14px; }
@media (max-width: 720px) { .waits { grid-template-columns: minmax(0, 1fr); } }

/* the wide fact tables (AVWAP, support and resistance): cells wrap, and what is still too wide scrolls inside its own box; the page is never pushed */
.ins-facts td, .sessionTable table :is(td, th) { white-space: normal; }
.mm-tbl tr:not(:first-child) th { white-space: normal; vertical-align: bottom; }      /* the money map's headings take two lines, so all 17 columns fit from 1280 */
table.ins-facts { display: block; overflow-x: auto; }
table.ins-facts caption { display: block; }
#insWatch #insAnchors { grid-template-columns: minmax(0, 1fr); }

/* the live card between 1280 and 1400: the line of the total keeps to its own column, and "steady for a minute" gives way first */
#liveCard .sct { grid-template-columns: minmax(0, 1fr); }
#liveCard .sct-head { flex-wrap: wrap; min-height: 0; overflow: hidden; }
"""
# ---- 25 Dec, the mender of page: faults of K4 and K5
# K5-17, K4-1: "+13,338 after charges" was cut off in the middle of a word (266 px of text in a line of 198 px): it takes a second line now
rep('color: var(--ink); white-space: nowrap; }\n.cmt-review .cmt-review-rs.up','color: var(--ink); white-space: normal; text-wrap: balance; }\n.cmt-review .cmt-review-rs.up')
# K4-9: the small red "PUT" of the box Day direction stood at contrast 4.4 on its red ground; 4.6 now
rep('.sidenow.sn-pe { --sn: var(--down);','.sidenow.sn-pe { --sn: #ff7266;')
# K4-10: the label before the chips under the fourteen heavyweights
rep('.hw2:empty { display: none; }','.hw2:empty { display: none; }\n.hw2 small { align-self: center; font: inherit; }')
# 28 Dec: the link to the comparison of the 24 shadow books (docs/211), beside the heading "Shadow books today"
rep('.sec-head > span b { color: var(--ink-2); font-weight: 500; }\n','.sec-head > span b { color: var(--ink-2); font-weight: 500; }\n.shadow24-link { color: var(--ink-2); font: 600 var(--fs-sm)/1.4 var(--txt); text-underline-offset: 3px; }\n.shadow24-link:hover, .shadow24-link:focus-visible { color: var(--ink); }\n')
assert s.count('{')==s.count('}')
if len(sys.argv)>1: open(sys.argv[1],'w',encoding='utf-8',newline='').write(s.replace('\n','\r\n'))
open('style_wip.css','w',encoding='utf-8',newline='').write(s)
