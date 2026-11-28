"""s11: (1) is the take-over worth it?  The same pool with the filler, with and without the take-over (without it a
main-family trigger that fires while the filler's trade is held is 'occupied' and lost).
(2) shuffle test of the 'unanimity with c20_9s' refusal on the leader's own account trades.
(3) what c20_9t adds on normal days once the filler is in the pool."""
import random
from common import *
from s10_filler_tiers import run, M, TS as _TS, res as _res10   # re-runs s10's pools (prints them again above)

lead = M(TS, 1, None, "full"); fill = M("lvl_trail_re", 2, "R-022")
print("\n\n================ s11 ================")
pool = [lead, M("c20_9t", 1, "R-021"), fill]
with_to = run(pool, takeover=True)
no_to = run(pool, takeover=False)
print("(1) ts + 9t(R-021) + filler, take-over ON :", short(with_to))
print("    ts + 9t(R-021) + filler, take-over OFF:", short(no_to))
print("    ON - OFF:"); lab.compare(with_to, no_to)
print("    occupied counts without the take-over:", {d[5:]: no_to[d]["counts"]["occupied"] for d in DAYS})

print("\n(3) c20_9t on normal days, filler present: [ts, 9t(R-021), filler] against [ts, filler]")
p5 = run([lead, fill])
lab.compare(with_to, p5)

print("\n(2) unanimity with c20_9s on the leader's own trades: shuffle test (same number refused at random inside each day, 5,000 times)")
def unanimous(trig, m, t, taken, books):
    for x in (books.get("c20_9s") or {}).get("trades") or []:
        tt = x.get("trigger_t") or x["t_in"]
        if (abs(tt - trig) < 1.5 and x["key"] == t["key"]) or (tt < trig - 1.5 and trig < x["t_out"]):
            return None
    return "c20_9s did not fire"
B = books_with_ts()
obs = 0.0; by_day = {}; nblk = 0
for d in DAYS:
    tr = B[d][TS]["trades"]
    blk = [t for t in tr if unanimous(t.get("trigger_t") or t["t_in"], {"book": TS}, t, [], B[d]) is not None]
    by_day[d] = ([t["ret_pct"] for t in tr], len(blk)); obs += sum(t["ret_pct"] for t in blk); nblk += len(blk)
    for t in blk:
        print(f"    refused {d} {t['time_in']} {t['key'].split('|', 3)[3]} {t['ret_pct']:+.1f} %  [{t['why']}] -> [{t['reason']}]")
rnd = random.Random(7); hits = 0
for _ in range(5000):
    s = sum(sum(rnd.sample(v, k)) for v, k in by_day.values() if k)
    hits += s <= obs + 1e-12
print(f"    refused {nblk} of {sum(len(v) for v, k in by_day.values())} leader trades in its own book, sum {obs:+.1f} %; shuffle p {hits / 5000:.3f}")
