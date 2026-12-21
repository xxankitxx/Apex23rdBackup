import lib as L, json, os, time
K = L.K
t0 = time.time()
sc4 = K.evaluate(K.four_days()); print(K.line("today's four", sc4), flush=True)
assert sc4["all36"]["end_rs"] == 339132844 and sc4["live10"]["end_rs"] == 283326
L.prep(); print("prep", round(time.time() - t0), "s", flush=True)
from collections import Counter
print(Counter(L.fam(b) for b in K.BOOKS)); print("other:", [b for b in K.BOOKS if L.fam(b) == "other"]); print("pool families", L.POOLFAM, "kinds", Counter(K.KIND.values()), K.LIVE[0])
grid = [dict()]
grid += [dict(timing="exit")]
grid += [dict(mint=x) for x in (2, 3)] + [dict(up=x) for x in (5, 10, 20, 40)] + [dict(wins=x) for x in (1, 2, 3)]
grid += [dict(fast=x) for x in (3, 5, 8)] + [dict(prev=x) for x in (3, 5, 10)] + [dict(fam=True)]
grid += [dict(after=x) for x in (10, 11, 12)] + [dict(quiet=x) for x in (15, 30, 60, 120)] + [dict(n_add=2), dict(drop=True)]
rows = []
for g in grid:
    if time.time() - t0 > 500: print("time guard: stopped before", g); break
    cfg = dict(L.BASE, **g); t1 = time.time()
    r, by, sc = L.run(cfg); r["secs"] = round(time.time() - t1, 1); rows.append(r)
    print(L.show(r), r["secs"], flush=True)
by = {d: L.run_day(d, dict(L.BASE, up=1e9)) for d in K.DAYS}
print("four through my path:", K.evaluate(by)["all36"])
json.dump(rows, open(os.path.join(L.HERE, "run1.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0))
