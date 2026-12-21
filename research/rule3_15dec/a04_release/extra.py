"""extra variants: the Breakout book's rest alone made shorter or lifted (the early releases were nearly all Breakout signals)."""
import json, lib, sweep
from lib import R
S = json.load(open(sweep.OUT, encoding="utf-8")); VV = S["variants"]
def split(brk_rule, other=None):
    other = other or lib.make_rule(60)
    return lambda day, trig, m, t, closed, ctx: (brk_rule(day, trig, m, t, closed, ctx) if brk_rule and m["book"] == "noise_brk" else None if m["book"] == "noise_brk" else other(day, trig, m, t, closed, ctx))
X = {"others rest 60; Breakout never rests": split(None)}
for b in (10, 15, 20, 30, 45): X[f"others rest 60; Breakout rests {b}"] = split(lib.make_rule(b))
for x in (20, 30, 40): X[f"others rest 60; Breakout rests 60, lifted at {x}+ in favour since the loss"] = split(lib.make_rule(60, rel=sweep.ge("mv_out", x)))
for x in (20, 30): X[f"others rest 60; Breakout rests 120, lifted at {x}+ in favour since the loss"] = split(lib.make_rule(120, rel=sweep.ge("mv_out", x)))
for x in (20, 30): X[f"Leader rests 60 with no release; all others lifted at {x}+ in favour"] = (lambda rr: (lambda day, trig, m, t, closed, ctx: (lib.make_rule(60) if R.fam(m["book"]) == "Leader" else rr)(day, trig, m, t, closed, ctx)))(lib.make_rule(60, rel=sweep.ge("mv_out", x)))
for name, rl in X.items():
    by, ref = R.run(rl); r = lib.figures(by, ref); VV[name] = r
    print(f"{r['all36']/1e7:7.1f}cr L{r['lost']}/{r['trades']} live {r['live10']/1e5:5.2f}L h1 {r['first18']/1e5:6.1f}L h2 {r['last18']/1e5:6.1f}L nobig {r['no_big']/1e5:6.1f}L cost {r['costs']/1e5:6.1f}L ref L{r['ref_losers']} W{r['ref_winners']} big{r['ref_big_winners']} | {name}")
acc = S["checks"]["other_accounts"]; uniq = {json.dumps(v, sort_keys=True) for v in acc.values() if "error" not in v and v["no_rule"][0] > 2e5}
u = [json.loads(x) for x in uniq]
S["checks"]["other_accounts_distinct"] = {"distinct_accounts_with_money": len(u), "fav30_better_than_plain": sum(v["fav30"][0] > v["plain"][0] for v in u), "fav30_worse": sum(v["fav30"][0] < v["plain"][0] for v in u),
    "fav30_fewer_or_same_losers": sum(v["fav30"][1] <= v["plain"][1] for v in u), "dayext10_better_than_plain": sum(v["dayext10"][0] > v["plain"][0] for v in u), "dayext10_worse": sum(v["dayext10"][0] < v["plain"][0] for v in u)}
print(S["checks"]["other_accounts_distinct"])
S["count"] = len(VV); print("variants in all", S["count"], "+ 120 placebo runs")
json.dump(S, open(sweep.OUT, "w", encoding="utf-8"), indent=1, default=str)
