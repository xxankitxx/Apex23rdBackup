p="D:/ApexOptions/apex/preview_server.py"; s=open(p,encoding="utf-8",newline="").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep('''        shape = np.interp(i, (0, 240, 1080, 2460, 2700, 2765, 3060, 3420, 3500, BUY_AT, SHOW_FROM, 5400, SECONDS),
                          (25262, 25249, 25286, 25352, 25349, 25338, 25381, 25344, 25338, 25346, 25371, 25374, 25382))
''','''        # a rise to 10:06, a fall back to the day's average price at 10:13, the purchase, and a rise after it
        shape = np.interp(i, (0, 240, 1080, 2460, 2700, 2765, 3060, 3420, 3480, 3500, BUY_AT, SHOW_FROM, 5400, SECONDS),
                          (25262, 25249, 25286, 25352, 25349, 25338, 25381, 25333, 25326, 25314.5, 25331, 25357, 25365, 25388))
''')
rep("origin=_r5(m.spot[2765])","origin=_r5(m.spot[360])")
rep("rng=round(float(m.spot[3060] - m.spot[2765]), 2)","rng=round(float(m.spot[3060] - m.spot[360]), 2)")
open(p,"w",encoding="utf-8",newline="").write(s); print("ok")
