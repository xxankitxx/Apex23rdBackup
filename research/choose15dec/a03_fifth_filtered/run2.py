"""one factor at a time from the plain fifth-book rule, then 230 random mixes of all the tests (seeded)."""
import lib as L, json, os, time, random
K = L.K
t0 = time.time()
sc4 = K.evaluate(K.four_days()); print(K.line("today's four", sc4), flush=True)
assert sc4["all36"]["end_rs"] == 339132844 and sc4["live10"]["end_rs"] == 283326
print("four first18", sc4["first18"], "last18", sc4["last18"], "nobig", sc4["no_big_days"]["end_rs"], "costs live", sc4["real_costs_live10"]["end_rs"])
L.prep()
grid = [dict(), dict(timing="exit")]
for tm in ("flat", "exit"):
    g = [dict(mint=x) for x in (2, 3)] + [dict(up=x) for x in (5, 10, 20, 40)] + [dict(wins=x) for x in (1, 2, 3)]
    g += [dict(fast=x) for x in (3, 5, 8)] + [dict(prev=x) for x in (3, 5, 10)] + [dict(fam=True)]
    g += [dict(after=x) for x in (10, 11, 12)] + [dict(quiet=x) for x in (15, 30, 60, 120)] + [dict(n_add=2), dict(drop=True)]
    grid += [dict(x, timing=tm) for x in g]
n1 = len(grid)
rnd = random.Random(15122026); seen = {json.dumps(dict(L.BASE, **g), sort_keys=True) for g in grid}
SP = dict(mint=(1, 2, 3), up=(0.0, 5, 10, 20, 40), wins=(0, 1, 2, 3), fast=(None, 3, 5, 8), prev=(None, 3, 5, 10), fam=(False, True),
          after=(None, 10, 11, 12), quiet=(None, 15, 30, 60), n_add=(1, 2), drop=(False, True), timing=("flat", "exit"))
while len(grid) < n1 + 230:
    g = {k: rnd.choice(v) for k, v in SP.items()}; s = json.dumps(g, sort_keys=True)
    if s not in seen: seen.add(s); grid.append(g)
rows = []
for i, g in enumerate(grid):
    if time.time() - t0 > 530: print("time guard: stopped at", i); break
    r, by, sc = L.run(dict(L.BASE, **g)); r["stage"] = "one factor" if i < n1 else "random mix"; rows.append(r)
    print(L.show(r), flush=True)
json.dump({"four": {k: sc4[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")}, "rows": rows},
          open(os.path.join(L.HERE, "run2.json"), "w"), indent=1, default=str)
print("done", round(time.time() - t0), len(rows))
