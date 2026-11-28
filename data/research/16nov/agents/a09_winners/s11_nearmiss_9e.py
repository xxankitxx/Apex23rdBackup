"""s11: the largest near-miss of s10 looked at closely: on expiry days, the tight points trail c20_9e (arm +5 pts, give
6 pts) owns the trade when the day's efficiency so far is high (er_day >= 0.08). Threshold plateau, the reverse
condition, by-day effect, and a shuffle test (random routing at the same daily rate). 1 of 240 conditions; 4 days."""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import arb
import fastacc as fa

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)

Q = "c20_9e"
mem = lab.LIVE_POOL + [Q]
base = fa.account()
bsum = sum(base[d]["ret_day_pct"] for d in base)
rows = []
for thr in (0.03, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20):
    for name, fn in ((f"er_day >= {thr}", lambda w, t, k, thr=thr: w["er_day"] >= thr), (f"er_day < {thr}", lambda w, t, k, thr=thr: w["er_day"] < thr)):
        r = fa.account(members=mem, admit=arb.make_admit(fn, quick=Q, strict=True))
        c = fa.cmp(r, base)
        rows.append(dict(name=name, change=c["sum_diff"], better=c["better"], worse=c["worse"], p_exact=round(fa.signflip_exact(c["diff"]), 3),
                         **{d[5:]: c["by_day"][d] for d in sorted(lab.EXPIRY)}, n_quick=sum(x["src"] == Q for d in r for x in r[d]["trades"])))
print(pd.DataFrame(rows).to_string(index=False))
print("threshold variants here:", len(rows))

fn = lambda w, t, k: w["er_day"] >= 0.08
obs = fa.account(members=mem, admit=arb.make_admit(fn, quick=Q, strict=True))
co = fa.cmp(obs, base)
print()
print("observed (er_day >= 0.08): change %+.1f; by day %s" % (co["sum_diff"], {d: v for d, v in co["by_day"].items() if abs(v) > 0.05}))
# decision points on the observed path
B = lab.books_by_day()
rate, day_of = {}, {}
for day in lab.DISCOVERY:
    n_dec = n_q = 0
    for x in obs[day]["trades"]:
        if arb.has_twin(Q, x["trigger_t"], x["key"]) and arb.has_twin("c20_9y", x["trigger_t"], x["key"]):
            n_dec += 1
            n_q += x["src"] == Q
    rate[day] = (n_q, n_dec)
    for b in (Q, "c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"):
        for t in B[day][b]["trades"]:
            day_of[round(float(t["trigger_t"]))] = day
print("routed / decision points by day:", {d: v for d, v in rate.items() if d in lab.EXPIRY})
N = 2000
sums = []
for s in range(N):
    rnd = random.Random(101 + s)
    flag = {}

    def rf(w, t, k, flag=flag, rnd=rnd):
        key = round(float(t["trigger_t"]))
        if key not in flag:
            a, b = rate[day_of[key]]
            flag[key] = rnd.random() < (a / b if b else 0.0)
        return flag[key]
    r = fa.account(members=mem, admit=arb.make_admit(rf, quick=Q, strict=True))
    sums.append(sum(r[d]["ret_day_pct"] for d in r) - bsum)
sums.sort()
print(f"{N} random routings at the same daily rate: mean change {sum(sums) / N:+.1f}, median {sums[N // 2]:+.1f}, 95th percentile {sums[int(N * 0.95)]:+.1f}; "
      f"shuffle p = {sum(v >= co['sum_diff'] - 1e-9 for v in sums) / N:.3f}")

# the same condition for the rent trail (is the hint shared by the other quick exit?)
print()
for q, strict in (("c20_9t", False), ("c20_9h", True), ("fx_c20_9y", True)):
    m2 = lab.LIVE_POOL + ([q] if q not in lab.LIVE_POOL else [])
    for name, f2 in (("expiry day AND er_day >= 0.08", lambda w, t, k: bool(w["expiry_day"]) and w["er_day"] >= 0.08),
                     ("expiry day AND er_day < 0.08", lambda w, t, k: bool(w["expiry_day"]) and w["er_day"] < 0.08)):
        r = fa.account(members=m2, admit=arb.make_admit(f2, quick=q, strict=strict))
        c = fa.cmp(r, base)
        print(f"   {q:10s} owns when {name:32s}: change {c['sum_diff']:+7.1f}, better {c['better']}, worse {c['worse']}, exact p {fa.signflip_exact(c['diff']):.3f}")
print("conditions in this script: 16 thresholds + 6 = 22")
