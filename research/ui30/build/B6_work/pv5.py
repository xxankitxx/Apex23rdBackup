p="D:/ApexOptions/apex/preview_server.py"; s=open(p,encoding="utf-8",newline="").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep("OPEN_AT, PRICE_FROM, BUY_AT, SHOW_FROM = 555 * 60, 3480, 3571, 3720      # seconds: 09:15 · 10:13:00 · 10:14:31 · 10:17:00\n",
"""OPEN_AT, BUY_AT, SHOW_FROM = 555 * 60, 3571, 3720                          # seconds: 09:15 · 10:14:31 · 10:17:00
# The quarter of an hour the observer is given before the page opens, so its readings have the history a live one has: every
# second around the purchase and just before the page opens, every fifth second elsewhere (a longer step would be a gap).
HISTORY = (*range(2790, 3500, 5), *range(3500, 3575), *range(3575, 3650, 5), *range(3650, SHOW_FROM))
""")
rep("            for i in range(PRICE_FROM, SHOW_FROM):               # four made-up minutes first, so the observer has the history a live one has\n",
    "            for n, i in enumerate(HISTORY):\n")
rep("                self._publish(t, 0, full=i % 10 == 0)","                self._publish(t, 0, full=n % 10 == 0)")
open(p,"w",encoding="utf-8",newline="").write(s); print("ok")
