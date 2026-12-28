# one time: names in the evidence fold, the glances agree and hold, the laptop's note into the strip, wider links
import re
W="D:/ApexOptions/research/ui30/build/B6_work/"
def edit(p,pairs):
    raw=open(p,encoding="utf-8",newline="").read(); crlf="\r\n" in raw; s=raw.replace("\r\n","\n")
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s); print("ok",p)
edit(W+"mk.py",[
 ("fold('trade','About this trade',g('voice'),","fold('trade','About this trade',g('agree'),"),
 ("fold('before','Before a trade',g('side'),","fold('before','Before a trade','<span class=\"glance\"><span data-glance=\"side\">waiting</span> · held up: <span data-glance=\"hold\">waiting</span></span>',"),
 ("evid=evid.replace(el('details','insHow'),HOW).replace(el('details','insMethod'),METHOD)\n",
  "evid=evid.replace(el('details','insHow'),HOW).replace(el('details','insMethod'),METHOD)\n"
  "assert '<span>LIVE scores</span>' in evid and 'see LIVE scores for the Nifty 50' in old\n"
  "evid=evid.replace('<span>LIVE scores</span>','<span>The six rows (one of the nine readings)</span>')   # 25 Dec: never a second total\n"),
 ("""    <div class="tradeflash" id="tradeflash" role="alert" aria-live="assertive" hidden></div>
""","""    <div id="laptopalert" class="laptopalert" role="alert" hidden></div>
    <div class="tradeflash" id="tradeflash" role="alert" aria-live="assertive" hidden></div>
"""),
 ("""'<div id="laptopalert" class="laptopalert" role="alert" hidden></div>\\n</body>""","""'</body>"""),
 ("  <!-- always there and always the same height, so nothing moves: the red warning first, then the BOUGHT / SOLD line -->","  <!-- always there and always the same height, so nothing moves: the red warning, the laptop's note, then the BOUGHT / SOLD line -->"),
 ("new=head+tail\n","new=(head+tail).replace('see LIVE scores for the Nifty 50','all fifty are under Fifty stocks, above')\n"),
])
