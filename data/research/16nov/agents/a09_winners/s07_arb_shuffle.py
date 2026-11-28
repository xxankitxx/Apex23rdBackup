"""s07: (1) the look-ahead ceiling of per-trade arbitration for every quick sibling; (2) what RANDOM routing to the
rent trail costs; (3) a shuffle test for the best single condition of s05; (4) eight pre-declared two-item conditions
built on it. Screens use fastacc (an exact copy of the simulator, checked); final numbers are re-run with lab.account."""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd
import arb
import fastacc as fa

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)

B = lab.books_by_day()
base = fa.account()
bsum = sum(base[d]["ret_day_pct"] for d in base)
print("baseline (fast copy): %.1f" % bsum)

# ---- 1. ceilings: per-trade oracle (LOOK-AHEAD, not a rule) for each quick sibling --------------------------------
print()
print("== 1. look-ahead ceiling of per-trade arbitration, by quick sibling (the sibling takes the trade only when it")
print("      ended better than c20_9y on that same trigger); 'always' = the sibling wins every tie it can")
rows = []
for q in ["c20_9t", "fx_c20_9y", "c20_9e", "c20_9h", "c20_9v", "pgb_c20_9y", "st15_c20_9y", "tp_c20_9y", "fr_c20_9y"]:
    fut = {}
    for day in lab.DISCOVERY:
        ty = {(round(float(t["trigger_t"])), t["key"]): t for t in B[day]["c20_9y"]["trades"]}
        for t in B[day][q]["trades"]:
            k = (round(float(t["trigger_t"])), t["key"])
            if k in ty:
                fut[k] = t["ret_pct"] - ty[k]["ret_pct"]
    mem = lab.LIVE_POOL + ([q] if q not in lab.LIVE_POOL else [])
    orc = fa.account(members=mem, admit=arb.make_admit(lambda w, t, k: fut.get((round(float(t["trigger_t"])), t["key"]), 0) > 0, quick=q))
    alw = fa.account(members=mem, admit=arb.make_admit(lambda w, t, k: True, quick=q))
    b2 = fa.account(members=mem)
    co, ca = fa.cmp(orc, b2), fa.cmp(alw, b2)
    rows.append(dict(quick=q, pairs=len(fut), quick_better=sum(v > 0 for v in fut.values()), quick_worse=sum(v < 0 for v in fut.values()),
                     pool_with_it_last=round(sum(b2[d]["ret_day_pct"] for d in b2), 1),
                     oracle_gain=co["sum_diff"], oracle_better=co["better"], oracle_worse=co["worse"],
                     always_gain=ca["sum_diff"], always_better=ca["better"], always_worse=ca["worse"]))
print(pd.DataFrame(rows).to_string(index=False))

# ---- 2. random routing to the rent trail ------------------------------------------------------------------------
print()
print("== 2. random routing: each trigger is given to the rent trail with probability p (500 accounts each)")
for p in (0.1, 0.25, 0.5, 0.75):
    sums = []
    for s in range(500):
        rnd = random.Random(1000 * s + int(p * 100))
        flag = {}

        def fn(w, t, k, flag=flag, rnd=rnd, p=p):
            key = round(float(t["trigger_t"]))
            if key not in flag:
                flag[key] = rnd.random() < p
            return flag[key]
        r = fa.account(admit=arb.make_admit(fn))
        sums.append(sum(r[d]["ret_day_pct"] for d in r) - bsum)
    sums.sort()
    print(f"   p {p:4.2f}: mean change {sum(sums) / len(sums):+7.1f}, median {sums[250]:+7.1f}, 5 % .. 95 % {sums[25]:+7.1f} .. {sums[475]:+7.1f}, "
          f"share of random accounts above the baseline {sum(v > 0 for v in sums) / 500:.2f}")

# ---- 3. the best single of s05: 'the account's last trade lost' --------------------------------------------------
print()
print("== 3. shuffle test of 'the account's last trade today was a loss -> the rent trail owns the next trade'")
best = lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0
obs = fa.account(admit=arb.make_admit(best))
co = fa.cmp(obs, base)
print("   observed: change %+.1f, better %d, worse %d, exact sign-flip p %.3f" % (co["sum_diff"], co["better"], co["worse"], fa.signflip_exact(co["diff"])))
print("   by day:", co["by_day"])
# how many decision points and how many were routed, per day, on the observed path
rate = {}
for day in lab.DISCOVERY:
    n_dec = n_q = 0
    for x in obs[day]["trades"]:
        twin = arb.has_twin("c20_9t", x["trigger_t"], x["key"]) and arb.has_twin("c20_9y", x["trigger_t"], x["key"])
        if twin:
            n_dec += 1
            n_q += x["src"] == "c20_9t"
    rate[day] = (n_q, n_dec)
print("   routed / decision points by day:", rate, " total routed", sum(a for a, b in rate.values()))
day_of = {}
for day in lab.DISCOVERY:
    for t in B[day]["c20_9t"]["trades"]:
        day_of[round(float(t["trigger_t"]))] = day
    for t in B[day]["c20_9y"]["trades"]:
        day_of[round(float(t["trigger_t"]))] = day
N = 2000
hits = 0
sums = []
for s in range(N):
    rnd = random.Random(7 + s)
    flag = {}

    def fn(w, t, k, flag=flag, rnd=rnd):
        key = round(float(t["trigger_t"]))
        if key not in flag:
            a, b = rate[day_of[key]]
            flag[key] = rnd.random() < (a / b if b else 0.0)
        return flag[key]
    r = fa.account(admit=arb.make_admit(fn))
    v = sum(r[d]["ret_day_pct"] for d in r) - bsum
    sums.append(v)
    hits += v >= co["sum_diff"] - 1e-9
sums.sort()
print(f"   {N} random routings at the same daily rate: mean change {sum(sums) / N:+.1f}, 95th percentile {sums[int(N * 0.95)]:+.1f}; "
      f"shuffle p (random at least as good) = {hits / N:.3f}")

# neighbours of the same idea (a plateau test), all counted
print()
print("== 4. neighbours and two-item conditions built on it (pre-declared, all counted)")
C = {
    "last trade lost (the single)": best,
    "last trade lost by 8 % or more": lambda w, t, k: bool(k) and (k[-1]["ret_pct"] or 0) <= -8,
    "last two trades lost": lambda w, t, k: len(k) >= 2 and k[-1]["pnl_rs"] < 0 and k[-2]["pnl_rs"] < 0,
    "last trade lost within the last 30 min": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and float(t["trigger_t"]) - k[-1]["t_out"] <= 1800,
    "last trade lost AND expiry day": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and bool(w["expiry_day"]),
    "last trade lost AND normal day": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and not w["expiry_day"],
    "last trade lost AND er_day < 0.08": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["er_day"] < 0.08,
    "last trade lost AND er_day >= 0.08": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["er_day"] >= 0.08,
    "last trade lost AND mins_open < 120": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["mins_open"] < 120,
    "last trade lost AND mins_open >= 120": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["mins_open"] >= 120,
    "last trade lost AND regime DIRECTIONAL": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["regime"] == "DIRECTIONAL",
    "last trade lost AND regime not DIRECTIONAL": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["regime"] != "DIRECTIONAL",
    "last trade lost AND same side as this one": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and k[-1]["rr"] == t["rr"],
    "last trade lost AND other side": lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and k[-1]["rr"] != t["rr"],
}
rows = []
for name, fn in C.items():
    r = fa.account(admit=arb.make_admit(fn))
    c = fa.cmp(r, base)
    rows.append(dict(name=name, change=c["sum_diff"], better=c["better"], worse=c["worse"], p_exact=round(fa.signflip_exact(c["diff"]), 3),
                     d26=r["2026-10-26"]["ret_day_pct"], d27=r["2026-10-27"]["ret_day_pct"],
                     n_rent=sum(x["src"] == "c20_9t" for d in r for x in r[d]["trades"])))
print(pd.DataFrame(rows).to_string(index=False))
print("conditions in this block:", len(C))

# confirm the single with the engine's own simulator
print()
print("== 5. the best single, confirmed with lab.account / lab.compare")
r = arb.run(best)
lab.summary(r, show=True)
lab.compare(r, lab.account())
