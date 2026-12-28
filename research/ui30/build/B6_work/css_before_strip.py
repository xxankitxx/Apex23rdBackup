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
cut('.bar { position: sticky;','/* the floor:','''.bar { position: sticky; top: 0; z-index: 40; display: flex; align-items: center; gap: 0 16px; min-height: 52px; padding: 4px 18px;
  background: #08141e; border-bottom: 1px solid var(--hair-2); box-shadow: 0 14px 32px -20px rgba(0, 0, 0, .95); }
''')
cut('/* FROZEN banner','/* brand mark */','''/* the frozen banner lies over the links, so it never moves the page and never covers a price or the live card */
.stale-banner { position: absolute; z-index: 2; top: 5px; bottom: 5px; left: 330px; right: 460px; display: flex; align-items: center; justify-content: center;
  padding: 0 14px; border-radius: 8px; background: var(--frozen); color: #fff; font: 700 15px/1.2 var(--num); text-align: center; overflow-wrap: anywhere; }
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
.money { display: flex; align-items: center; gap: 8px; flex: 0 1 auto; min-width: 0; }
.m-label { font: 500 13px/1.2 var(--txt); color: var(--mist); white-space: nowrap; }
.money b { font-size: 18px; font-weight: 600; color: var(--ink); white-space: nowrap; }
#daypnl { min-width: 0; font: 600 14px/1.2 var(--num); font-variant-numeric: tabular-nums; }   /* wraps to a second line inside the 52 px; the header never grows and nothing leaves the screen */
.health { flex: none; display: flex; align-items: center; gap: 8px; font: 500 13px/1.25 var(--txt); color: var(--ink-2); min-width: 0; }
''')
rep('grid-row: span 2; align-self: center;\n','flex: none;\n')
cut('.health small {','.laptopalert {')
cut('.health .dhealth.warn','/* stale:','.dhealth.warn { color: var(--amber); } .dhealth.bad { color: var(--down); font-weight: 600; }\n#feed.gap { color: var(--down); font-weight: 600; }\n\n')
cut('/* stale: keep every number','/* before the open','''/* stale (25 Dec, docs/188): the banner says it once. Every figure keeps its full strength; no grey filter, no fade, nothing hidden. */
''')
rep('.ht.nodata::before { opacity: .4; } ','')
cut('/* header sizing per width','/* ── grid ──')
# ---- page flow
cut('/* ── grid ──','/* the shared panel:','''/* ── page flow (25 Dec): one column, the same order held and flat; the closed folds sit two abreast ── */
main { display: grid; gap: 10px; padding: 10px 18px 32px; max-width: 1880px; margin: 0 auto; grid-template-columns: minmax(0, 1fr); }
main > section:empty { display: none; }
#liveCard, #liveTiles, #liveSmall { padding: 0; border: 0; background: none; box-shadow: none; }
#folds { display: grid; gap: 8px 10px; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-auto-flow: row dense; align-items: start; }
.fold { min-width: 0; background: var(--panel-bg); border: 1px solid var(--hair-2); border-radius: 10px; }
.fold[open] { grid-column: 1 / -1; }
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
.jumps { display: flex; align-items: center; gap: 2px; margin: 0 auto; flex: none; }
.jumps a { color: #b6cede; font: 600 14px/1.2 var(--txt); text-decoration: none; padding: 8px 8px; border-radius: 7px; }
.jumps a:hover, .jumps a:focus-visible { color: #ecfbff; background: #1c3547; }
.jumps a:focus-visible { outline: 2px solid var(--focus); }
.jumps a[hidden] { display: none; }
.jumps a[aria-current="location"] { color: #82e0f7; background: #123144; }
html { scroll-padding-top: calc(var(--bar-height, 60px) + 12px); }
@media (max-width: 1500px) { .bar { gap: 0 10px; padding: 4px 12px; } .bar #phase { padding-inline: 8px; letter-spacing: 0; } .jumps a { padding: 8px 5px; font-size: 13px; } .jumps a:nth-of-type(n+5) { display: none; } .bar .m-label { display: none; } .stale-banner { left: 290px; right: 440px; } }
@media (max-width: 1279px) { .bar { flex-wrap: wrap; } .stale-banner { left: 0; right: 0; top: 0; bottom: 0; border-radius: 0; } }
@media (max-width: 820px) { .bar { position: relative; } .jumps { flex-wrap: wrap; } }
''')
cut('.bar .ht .sub > span { white-space','.pb-basis {')
cut('@media (max-width:1550px) and','@media (max-width:719px) {\n  .bar .ht-spot'); rep('  .bar .ht-spot .sub > span { display:block; margin:0; }\n','')
# ---- the BOUGHT / SOLD flash: pinned under the header, full width
rep('.tradeflash { position: sticky; top: 8px; z-index: 60; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin: 8px 0; padding: 14px 18px;',
 '.tradeflash { position: absolute; left: 0; right: 0; top: 100%; z-index: 60; display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin: 0; padding: 12px 24px;')
rep('  border-radius: 10px; border: 2px solid var(--line-strong); background: var(--bg-2, #101820);','  border-radius: 0 0 10px 10px; border: 2px solid var(--line-strong); background: #101820;')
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
.lab-if { font: 500 14px/1.4 var(--txt); color: var(--ink); }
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
.tt-more > summary { color: var(--ink); }
#tt td.when { white-space: nowrap; font-variant-numeric: tabular-nums; }
.trades #tt th, .trades #tt td { padding-inline: 12px; }
.trades #tt th:first-child, .trades #tt td:first-child { padding-left: 14px; }
@media (max-width: 720px) { .waits { grid-template-columns: minmax(0, 1fr); } }
"""
assert s.count('{')==s.count('}')
if len(sys.argv)>1: open(sys.argv[1],'w',encoding='utf-8',newline='').write(s.replace('\n','\r\n'))
open('style_wip.css','w',encoding='utf-8',newline='').write(s)
