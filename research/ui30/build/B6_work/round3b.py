W="D:/ApexOptions/research/ui30/build/B6_work/"
def edit(p,pairs):
    raw=open(p,encoding="utf-8",newline="").read(); crlf="\r\n" in raw; s=raw.replace("\r\n","\n")
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",p)
edit(W+"css.py",[
 ("cut('.health small {','.laptopalert {')\n",
  "cut('.health small {','.laptopalert {')\n"
  "cut('.laptopalert {','.laptopalert[hidden]','''/* the laptop's own note (on battery, slow clock) sits in the strip too; it waits (.later) while it and the lines beside it do not both fit */\n"
  ".laptopalert { flex: none; height: 26px; padding: 0 12px; border-radius: 6px; background: #b3261e; color: #fff; font: 700 14px/26px var(--num); white-space: nowrap; }\n"
  ".laptopalert.later { display: none; }\n''')\n"),
 (".jumps { display: flex; align-items: center; gap: 2px;",".jumps { display: flex; align-items: center; gap: 4px;"),
 (".jumps a { padding: 8px 5px; font-size: 13px; } .jumps a:nth-of-type(n+5) { display: none; }",".jumps a:nth-of-type(n+3):not(#jumpScores) { display: none; }"),
 ("@media (max-width: 1340px) { .jumps a:nth-of-type(n+3):not(#jumpScores) { display: none; } }\n",""),
])
edit("D:/ApexOptions/apex/static/folds.js",[
 ("// 4. The strip under the header: the red warning and the BOUGHT / SOLD line are each one line, side by side, with nothing cut.",
  "// 4. The strip under the header: the red warning, the laptop's note and the BOUGHT / SOLD line are each one line, side by side, with nothing cut."),
 ("  const flash = $('tradeflash'), warning = $('stale');\n","  const flash = $('tradeflash'), warning = $('stale'), laptop = $('laptopalert'), strip = $('strip');\n"),
 ("""  function fit() {
    const main = flash.querySelector('span'), small = flash.querySelector('small');
""","""  function fit() {
    const head = flash.querySelector('b'), main = flash.querySelector('span'), small = flash.querySelector('small');
    // the laptop's note is the least urgent of the three: it waits when the warning, or the heading of a trade, would not fit beside it
    if (laptop) {
      laptop.classList.remove('later');
      if (!laptop.hidden && !(warning.hidden && flash.hidden))
        laptop.classList.toggle('later', strip.scrollWidth > strip.clientWidth || !flash.hidden && !!head && flash.clientWidth < head.offsetWidth + 26);
    }
"""),
 ("    new MutationObserver(fit).observe(warning, { childList: true, attributes: true, attributeFilter: ['hidden'] });\n",
  "    for (const n of [warning, laptop]) if (n) new MutationObserver(fit).observe(n, { childList: true, attributes: true, attributeFilter: ['hidden'] });\n"),
])
