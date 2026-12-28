p="D:/ApexOptions/apex/preview_server.py"; s=open(p,encoding="utf-8",newline="").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep('''        for j in range(1080, i + 1, 60):
            c, p = float(m.price(atm, "CE", j)), float(m.price(atm, "PE", j))
            ser.append([int(m.t0 + j), round(c + p, 2), round(c, 2), round(p, 2), round(246.0 - 0.0006 * (j - 1080), 2)])
''','''        for j in range(1080, i + 1, 60):
            x = self._pairs.get((atm, j))
            if x is None:
                c, p = float(m.price(atm, "CE", j)), float(m.price(atm, "PE", j))
                x = self._pairs[(atm, j)] = [int(m.t0 + j), round(c + p, 2), round(c, 2), round(p, 2), round(246.0 - 0.0006 * (j - 1080), 2)]
            ser.append(x)
''')
rep('''        self._voice = self._agree = self._map = None
''','''        self._voice = self._agree = self._map = None
        self._pairs = {}
''')
rep('''    def _lines(self, k, rr, i):
        """an option's average-price lines: today, the session before, and the one before that"""
        m = self.m
        return [round(float(m.price(k, rr, i, F)), 2) for F in (float(m.cum[i]), 25291.0, 25268.0)]

''','''    def _lines(self, i):
        """the options' average-price lines: {(strike, side): [today, the session before, the one before that]}"""
        m, out = self.m, {}
        for rr in ("CE", "PE"):
            cols = [np.asarray(m.price(m.K, rr, i, F), float) for F in (float(m.cum[i]), 25291.0, 25268.0)]
            for j, k in enumerate(m.K):
                out[(int(k), rr)] = [round(float(c[j]), 2) for c in cols]
        return out

''')
rep('''        opts, swings, marks = {}, {}, {"FUT": [_r5(m.F[i]), int(t)]}
        for (k, rr), o in q.items():
            if abs(k - 25350) > 400:
                continue
            key, up = f"{k}|{rr}", rr == "CE"
            opts[key], marks[key] = self._lines(k, rr, i), [o["ltp"], int(t)]
            piv = []
            for b, kind in [(b, "low" if up else "high") for b in lows] + [(b, "high" if up else "low") for b in highs]:
                F = float(np.mean(m.F[b * 60:i + 1]))
                piv.append(dict(kind=kind, t=hm(b), known=hm(b + 3), line=round(float(m.price(k, rr, i, F)), 2), rank=2.4, broke=False, prominence=4.0, departure=9.0))
            swings[key] = dict(minutes=min(n, 60), pivots=piv, timing=dict(latest=True, prior=None, bounce=up, follow=up), continuous=min(n, 60))
''','''        opts, swings, marks, lines = {}, {}, {"FUT": [_r5(m.F[i]), int(t)]}, self._lines(i)
        since = {(b, rr): np.asarray(m.price(m.K, rr, i, float(np.mean(m.F[b * 60:i + 1]))), float) for b in lows + highs for rr in ("CE", "PE")}
        for (k, rr), o in q.items():
            if abs(k - 25350) > 400:
                continue
            key, up, j = f"{k}|{rr}", rr == "CE", (k - int(m.K[0])) // STEP
            opts[key], marks[key] = lines[(k, rr)], [o["ltp"], int(t)]
            piv = [dict(kind=kind, t=hm(b), known=hm(b + 3), line=round(float(since[(b, rr)][j]), 2), rank=2.4, broke=False, prominence=4.0, departure=9.0)
                   for b, kind in [(b, "low" if up else "high") for b in lows] + [(b, "high" if up else "low") for b in highs]]
            swings[key] = dict(minutes=min(n, 60), pivots=piv, timing=dict(latest=True, prior=None, bounce=up, follow=up), continuous=min(n, 60))
''')
rep('''            px, line = m.options(i)[(k, rr)]["ltp"], self._lines(k, rr, i)[1]
''','''            px, line = m.options(i)[(k, rr)]["ltp"], lines[(k, rr)][1]
''')
rep('''        kc, kp = 25300, 25400

        def one(k, rr):
''','''        kc, kp, lines = 25300, 25400, self._lines(i)

        def one(k, rr):
''')
open(p,"w",encoding="utf-8",newline="").write(s)
print("ok")
