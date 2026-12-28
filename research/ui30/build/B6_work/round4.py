W="D:/ApexOptions/research/ui30/build/B6_work/"
def edit(p,pairs):
    raw=open(p,encoding="utf-8",newline="").read(); crlf="\r\n" in raw; s=raw.replace("\r\n","\n")
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",p)
edit(W+"mk.py",[('''  <nav class="jumps" aria-label="Dashboard">
    <a href="#liveCard">Trade</a>
    <a href="#sessionTrades">Trades</a>
    <a href="#liveAccounts">Accounts</a>
    <a href="#marketEvidence" id="jumpScores" aria-controls="marketEvidence">Scores</a>
    <a href="#voicecard">Decision</a>
    <a href="#fcsec">Forecast</a>
    <select id="liveJump"''','''  <nav class="jumps" aria-label="Dashboard">
    <span class="links">
    <a href="#liveCard">Trade</a>
    <a href="#sessionTrades">Trades</a>
    <a href="#liveAccounts">Accounts</a>
    <a href="#marketEvidence" id="jumpScores" aria-controls="marketEvidence">Scores</a>
    <a href="#voicecard">Decision</a>
    <a href="#fcsec">Forecast</a>
    </span>
    <select id="liveJump"''')])
edit(W+"css.py",[
 ('''.bar-top { display: flex; align-items: center; gap: 0 16px; min-height: 44px; padding: 3px 18px; }
''','''.bar-top { display: flex; align-items: center; gap: 0 16px; min-height: 44px; padding: 3px 18px; white-space: nowrap; overflow-x: clip; }
'''),
 ('''.money { display: flex; align-items: center; gap: 8px; flex: 0 1 auto; min-width: 0; }
''','''.money { display: flex; align-items: center; gap: 8px; flex: none; }
'''),
 ('''#daypnl { min-width: 0; font: 600 14px/1.2 var(--num); font-variant-numeric: tabular-nums; }   /* wraps to a second line inside the 52 px; the header never grows and nothing leaves the screen */
''','''#daypnl { font: 600 14px/1.2 var(--num); font-variant-numeric: tabular-nums; }
'''),
 ('''.jumps { display: flex; align-items: center; gap: 4px; margin: 0 auto; flex: none; }
''','''/* No figure in the header ever wraps or touches its neighbour. The words give way instead: "Paper capital" and the links leave at fixed
   widths, worked out for the longest values (₹12,34,567, −₹1,23,456 with this trade, last buys until 14:45, Enable tab sound), so
   nothing comes and goes during a day. A longer line still (feed trouble) takes the last link into the hidden second row of .links. */
.bar-top > * { flex: none; }
.bar-top > .jumps { display: flex; align-items: center; justify-content: center; gap: 4px; flex: 1 1 0; min-width: 82px; }
.jumps .links { display: flex; flex: 0 1 auto; flex-wrap: wrap; justify-content: flex-end; gap: 0 4px; min-width: 0; height: 34px; overflow: clip; }
.jumps .links a { flex: none; line-height: 18px; }
header.bar #liveJump { width: 82px; font: 600 14px/1.25 var(--txt); padding: 3px 6px; }
.bar #phase { text-transform: none; letter-spacing: 0; padding-inline: 9px; }
'''),
 ('''header.bar .bar-top .jumps:has(#liveJump) a { padding: 8px; font: 600 14px/1.2 var(--txt); }
''','''header.bar .bar-top .jumps:has(#liveJump) a { padding: 8px; font: 600 14px/18px var(--txt); }
@media (max-width: 1799px) { .bar .m-label { display: none; } }
@media (max-width: 1759px) { .jumps a:is([href="#voicecard"], [href="#fcsec"]) { display: none; } }
@media (max-width: 1619px) { .jumps a[href="#liveAccounts"] { display: none; } }
@media (max-width: 1399px) { .jumps a[href="#liveCard"] { display: none; } .bar .ht .val { font-size: 18px; } .money b { font-size: 17px; } }
@media (max-width: 1339px) { .jumps a[href="#sessionTrades"] { display: none; } #daypnl { font-size: 13px; } }
'''),
 (''' .bar #phase { padding-inline: 8px; letter-spacing: 0; } .jumps a:nth-of-type(n+3):not(#jumpScores) { display: none; } .bar .m-label { display: none; } }''',''' }'''),
 (''' .bar .jumps a[href="#liveCard"] { display: none; } #daypnl { font-size: 13px; } }''',''' }'''),
])
