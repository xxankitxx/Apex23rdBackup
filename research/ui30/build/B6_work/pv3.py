p="D:/ApexOptions/apex/preview_server.py"; s=open(p,encoding="utf-8",newline="").read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep("OPEN_AT, PRICE_FROM, BUY_AT, SHOW_FROM = 555 * 60, 3300, 3571, 3900      # seconds: 09:15 · 10:10:00 · 10:14:31 · 10:20:00",
    "OPEN_AT, PRICE_FROM, BUY_AT, SHOW_FROM = 555 * 60, 3480, 3571, 3720      # seconds: 09:15 · 10:13:00 · 10:14:31 · 10:17:00")
rep("Its clock starts at 10:20 whatever","Its clock starts at 10:17 whatever")
rep('''                with open(p + ".tmp", "w", encoding="utf-8") as f:
                    json.dump(v, f, allow_nan=False, default=_plain)
''','''                with open(p + ".tmp", "w", encoding="utf-8") as f:
                    f.write(json.dumps(v, allow_nan=False, default=_plain))
''')
rep("            for i in range(PRICE_FROM, SHOW_FROM):               # ten made-up minutes first, so the observer has the history a live one has",
    "            for i in range(PRICE_FROM, SHOW_FROM):               # four made-up minutes first, so the observer has the history a live one has")
rep("                self._publish(t, 0, full=i % 5 == 0)","                self._publish(t, 0, full=i % 10 == 0)")
rep("        st = s.state(t)\n","        st = s.state(t, full)\n")
rep('''    def state(self, t):
        m, a = self.m, self.a
''','''    def state(self, t, full=True):
        """full=False: the voice, the books' table and the straddle's line stay as they were (used while the history is made)"""
        m, a = self.m, self.a
''')
rep("published_s=round(t, 3), straddle_watch=self._straddle(i, atm), ideas=None,\n            variants=self._variants(i),","published_s=round(t, 3), ideas=None,")
rep('''        s["voice"] = self._say(s, pos, t, i, q)
        return s
''','''        if full or not self._kept:
            self._kept = dict(straddle_watch=self._straddle(i, atm), variants=self._variants(i), voice=self._say(s, pos, t, i, q))
        return dict(s, **self._kept)
''')
rep('''        self._pairs = {}
''','''        self._pairs, self._kept = {}, {}
''')
open(p,"w",encoding="utf-8",newline="").write(s); print("ok")
