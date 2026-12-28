W="D:/ApexOptions/research/ui30/build/B6_work/"
def edit(p,pairs):
    raw=open(p,encoding="utf-8",newline="").read(); crlf="\r\n" in raw; s=raw.replace("\r\n","\n")
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",p)
edit(W+"css.py",[
 (".summitMore { margin-top: 4px; }\n",
""".summitMore { margin-top: 4px; }
/* the paper accounts: name, then state and money on the second line, six of them in two rows. The live one is first and named so. */
.summitGrid[data-n="5"], .summitGrid[data-n="6"], .summitGrid[data-n="3"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.summitAccount { display: flex; flex-wrap: wrap; align-items: baseline; align-content: flex-start; gap: 0 8px; padding: 8px 12px; }
.summitAccount > b, .summitAccount > small, .summitAccount > .summitMore[open] { flex: 1 1 100%; }
.summitAccount > div { flex: 1 1 auto; margin: 0; }
.summitAccount > .summitMore { flex: 0 0 auto; margin: 0; }
.summitPrimary b::before { content: none; }
"""),
 (".jumps a[hidden] { display: none; }\n",
""".jumps a[hidden] { display: none; }
header.bar .bar-top .jumps:has(#liveJump) { flex-wrap: nowrap; gap: 4px; }      /* insights.css still squeezes these for the old header */
header.bar .bar-top .jumps:has(#liveJump) a { padding: 8px; font: 600 14px/1.2 var(--txt); }
"""),
])
