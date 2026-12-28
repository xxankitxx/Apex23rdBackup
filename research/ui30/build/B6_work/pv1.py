import re
p="D:/ApexOptions/apex/preview_server.py"; s=open(p,encoding="utf-8",newline="").read()
a='''        path = [float(m.price(p["strike"], p["rr"], j)) for j in range(BUY_AT, int(i) + 1, 15)] + [o["mid"]]
'''
b='''        for j in range(max(self._seen, default=BUY_AT - 15) + 15, int(i) + 1, 15):      # its price every 15 s since the purchase
            self._seen[j] = float(m.price(p["strike"], p["rr"], j))
        path = [x for j, x in self._seen.items() if j <= i] + [o["mid"]]
'''
assert a in s; s=s.replace(a,b)
a='''        self.pos["conviction"] = self._card()
'''
assert a in s; s=s.replace(a,a+'''        self._seen = {}
''')
open(p,"w",encoding="utf-8",newline="").write(s)
