import json, sys
sys.path.insert(0, "D:/ApexOptions")
sys.dont_write_bytecode = True
from apex.option_swings import OptionSwings
EXP = "2026-12-29"
def K(k, rr): return "%s|%d|%s" % (EXP, k, rr)
STRIKES = [24850, 24900, 24950, 25000, 25050, 25100, 25150]
KEYS = [K(k, rr) for k in STRIKES for rr in ("CE", "PE")]
PREV = {k: (100., 1e6) for k in KEYS}

def feed(h, upto, price, start=0, skip=lambda i, key: False, prev=PREV, gen=0, back=None):
    view = None
    for i in range(start, upto):
        samples = {}
        for j, key in enumerate(KEYS):
            if skip(i, key): continue
            p = price(i, key)
            if p is None: continue
            samples[key] = (str(j), p, 100., 10*(i+1))
        view = h.update(i+.4, EXP, gen, samples, prev)
        if back and i == back:
            h.update(i-1+.4, EXP, gen, samples, prev)   # wall clock steps back one second
    return view

def bounce(m0, sell="PE", under_from=0):
    """sell side at 95 from minute under_from (105 before); buy side bounces in minutes m0..m0+4, follows m0+5."""
    seq = {0: 102., 1: 100.5, 2: 99.5, 3: 101., 4: 103.}
    def price(i, key):
        m = i//60
        if key.endswith(sell):
            return 95. if m >= under_from else 105.
        if m0 <= m < m0+5: return seq[m-m0]
        return 104. if m == m0+5 else 105. if m > m0+5 else 102.
    return price

