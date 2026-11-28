"""s05: should membership depend on the day type?  Behind the leader (ts_c20_9y = tp on expiry days, st15 on normal
days), every ordered subset of the four live siblings (and 9e, 8x, fx as outsiders), scored separately on the 4 expiry
days and the 9 normal days. Then the day-typed pools as one account, against the baseline."""
import itertools
from common import *

NORM = [d for d in DAYS if d not in EXP]
EXPD = [d for d in DAYS if d in EXP]
base = acct(LIVE)
L = acct([TS])
print("baseline          :", short(base))
print("ts alone          :", short(L))
SIB = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]
res = {}
for k in range(0, 5):
    for sub in itertools.permutations(SIB, k):
        r = acct([TS] + list(sub))
        res[sub] = r
n_var = len(res)
print(f"\nordered subsets of the four siblings behind ts_c20_9y: {n_var}")
print(f"  {'siblings (in order)':40s} {'normal 9d':>9s} {'b/w vs ts':>9s} {'n':>3s} {'W':>3s} | {'expiry 4d':>9s} {'b/w vs ts':>9s} {'n':>3s} {'W':>3s}")
def row(sub):
    r = res[sub]
    o = []
    for dd in (NORM, EXPD):
        s = tot(r, dd); b = sum(r[d]["ret_day_pct"] > L[d]["ret_day_pct"] + 1e-9 for d in dd); w = sum(r[d]["ret_day_pct"] < L[d]["ret_day_pct"] - 1e-9 for d in dd)
        o.append((s, b, w, sum(r[d]["n"] for d in dd), sum(r[d]["wins"] for d in dd)))
    return o
rows = sorted(((row(s), s) for s in res), key=lambda x: -x[0][0][0])
seen = set()
for (a, e), sub in rows:
    sig = (round(a[0], 1), round(e[0], 1))
    if sig in seen:
        continue
    seen.add(sig)
    print(f"  {' > '.join(x[4:] for x in sub) or '(none)':40s} {a[0]:+9.1f} {a[1]:4d}/{a[2]:<4d} {a[3]:3d} {a[4]:3d} | {e[0]:+9.1f} {e[1]:4d}/{e[2]:<4d} {e[3]:3d} {e[4]:3d}")
print(f"  distinct outcomes: {len(seen)} of {n_var}")

# day-typed accounts: expiry days = leader alone; normal days = leader + siblings
def typed(norm_members, exp_members):
    a = acct(norm_members, days=NORM); b = acct(exp_members, days=EXPD)
    a.update(b)
    return a

print("\nDAY-TYPED POOLS (expiry days: the leader alone), each against the baseline:")
cands = {
    "A  ts alone (both day types)": typed([TS], [TS]),
    "B  ts + 9s,9v,9x,9t on normal days (17 Nov draft, ts leading)": typed([TS] + SIB, [TS]),
    "B' st15 + 9s,9v,9x,9t normal (17 Nov draft as written)": typed(["st15_c20_9y"] + SIB, ["st15_c20_9y"]),
    "C  ts + 9t on normal days": typed([TS, "c20_9t"], [TS]),
    "D  ts + 9v,9t on normal days": typed([TS, "c20_9v", "c20_9t"], [TS]),
    "E  ts + 9t,9v on normal days": typed([TS, "c20_9t", "c20_9v"], [TS]),
    "F  ts + 9s,9v,9x normal (no 9t)": typed([TS, "c20_9s", "c20_9v", "c20_9x"], [TS]),
    "G  c20_9y + 9s,9v,9x,9t normal (R-021 alone, old leader)": typed(["c20_9y"] + SIB, ["c20_9y"]),
    "H  ts + all four, BOTH day types (new leader, no R-021)": typed([TS] + SIB, [TS] + SIB),
}
out = {}
for name, r in cands.items():
    print(f"\n{name}\n   {short(r)}")
    print("   " + by_day_line(r))
    c = lab.compare(r, base, show=False)
    print(f"   vs baseline: {c['sum_diff']:+.1f}, better {c['better']}, worse {c['worse']}, same {c['same']}, sign-flip p {c['p_signflip']:.3f}")
    c2 = lab.compare(r, L, show=False)
    print(f"   vs ts alone: {c2['sum_diff']:+.1f}, better {c2['better']}, worse {c2['worse']}, same {c2['same']}, sign-flip p {c2['p_signflip']:.3f}   " +
          "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c2["by_day"].items() if abs(v) > 0.05))
    out[name] = {"sum": lab.summary(r), "vs_base": c, "vs_ts": c2}
json.dump(out, open(os.path.join(HERE, "s05_daytype.json"), "w"), indent=1, default=str)

# leave-one-NORMAL-day-out over the 65 ordered subsets: choose on 8 normal days, score on the ninth
print("\nleave-one-normal-day-out, 'the sibling set and order with the best sum on the other 8 normal days':")
t_ = 0.0; picks = []
for d in NORM:
    best = max(res, key=lambda s: sum(res[s][x]["ret_day_pct"] for x in NORM if x != d))
    t_ += res[best][d]["ret_day_pct"]; picks.append((d[5:], ">".join(x[4:] for x in best) or "(none)", round(res[best][d]["ret_day_pct"] - L[d]["ret_day_pct"], 1)))
print(f"  held-out normal-day sum {t_:+.1f}  against ts alone {tot(L, NORM):+.1f} and ts + four siblings {tot(res[tuple(SIB)], NORM):+.1f}")
for p in picks:
    print("    ", p)
