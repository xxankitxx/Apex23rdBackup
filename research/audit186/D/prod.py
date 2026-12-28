"""Auditor D: own scenarios through the real producer. Read-only import of apex.option_swings."""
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

def out(view):
    return dict(through=view["through"], days={k: v for k, v in view["days"].items()})

def run(price, minute, **kw):
    return out(feed(OptionSwings(), minute*60+1, price, **kw))

S = {}
# 1 first candle of the day: 09:15-09:30 under, bounce 09:30-09:35, follow to 09:36
S["first_0936"] = run(bounce(15), 21)
S["first_0936_late1s"] = run(bounce(15), 21, start=1)            # sampler's first look at 09:15:01
# 2 reference aligned at 10:21 with real per-strike records
S["aligned_1021"] = run(bounce(60, under_from=37), 66)
S["aligned_1025"] = run(bounce(60, under_from=37), 70)
S["aligned_1026"] = run(bounce(60, under_from=37), 71)
S["mirror_1021"] = run(bounce(60, sell="CE", under_from=37), 66)
# 3 every minute thin: 45 of 60 looks, never more than 2 s apart
S["allthin_1021"] = run(bounce(60, under_from=37), 66, skip=lambda i, key: i % 4 == 3)
# 4 a 6 s silence on the SELL leg only, at 10:17:10 (after its 15m candle closed, during the bounce)
S["sellgap_1021"] = run(bounce(60, under_from=37), 66, skip=lambda i, key: key.endswith("PE") and 62*60+10 <= i < 62*60+16)
# 5 same 6 s silence on the BUY leg, before the bounce candle (10:12:10)
S["buygap_1021"] = run(bounce(60, under_from=37), 66, skip=lambda i, key: key.endswith("CE") and 57*60+10 <= i < 57*60+16)
# 6 6 s silence on both inside the 15m candle
S["gap15_1021"] = run(bounce(60, under_from=37), 66, skip=lambda i, key: 50*60+10 <= i < 50*60+16)
# 7 wall clock steps back one second at 10:18:30
S["clockback_1021"] = run(bounce(60, under_from=37), 66, back=63*60+30)
# 8 15m candle closes AFTER the bounce began: under from 10:01, first whole chart candle 10:15-10:30
S["late15_1021"] = run(bounce(60, under_from=46), 66)
S["late15_1031"] = run(bounce(60, under_from=46), 76)
# 9 sell leg reclaims after confirmation
def reclaim(i, key):
    p = bounce(60, under_from=37)(i, key)
    return 101. if key.endswith("PE") and i//60 >= 67 else p
S["reclaim_1023"] = run(reclaim, 68)
# 10 sell leg does not trade (qty flat) but quote fresh: candle without trade
json.dump(S, open(sys.argv[1], "w"), allow_nan=False)
for name, v in S.items():
    d = v["days"]
    print(name, v["through"], "CE", json.dumps(d.get("25000|CE", {}).get("stages")), "\n    PE", json.dumps(d.get("25000|PE", {}).get("stages")), "cover", {k: d["25000|PE"].get(k) for k in ("bars","holes","breaks","why")} if "25000|PE" in d else None)
