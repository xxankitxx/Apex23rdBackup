"""Task K step 3: checks around sim.py's tables (dip profile, chance level, per book, without best days). py -3.13 -I extra.py"""
import os, sys, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim, numpy as np
from sim import *
ts = load(); sim.DAYS[:] = json.load(open(os.path.join(H, "days.json"))); D = sim.DAYS; sim.FILL = "through"
base = account(ts, V[0], "own"); B = [r for d in D for r in base[d]]; b0 = score(base)
print("signals", len(ts), "| baseline own exits", b0["lose"], b0["n"], f"{b0['sum']:+.1f} {b0['comp']:,.0f}")
r0 = account(ts, V[0], "rec"); s0 = score(r0); print("baseline recorded exits", s0["lose"], s0["n"], f"{s0['sum']:+.1f} {s0['comp']:,.0f}")
print("\ndip below the trigger ask (best ask seen), winners / losers of buy-at-once: share that dipped 1,2,3,5 %")
for w in (30, 60, 180):
    for nm, sel in (("won", lambda r: r["net"] > 0), ("won 15+", lambda r: r["ret"] >= 15), ("lost", lambda r: r["net"] <= 0)):
        dp = []
        for r in B:
            t = r["t"]
            if not sel(r): continue
            a, b = np.searchsorted(t.qt, [t.t_in, t.trig + w], "right"); k = t.q[t.at(t.trig), 4]
            dp.append(100 * (1 - t.q[max(a - 1, 0):b, 4].min() / k))
        dp = np.array(dp); print(w, "s", nm, len(dp), [f"{(dp >= x).mean():.0%}" for x in (1, 2, 3, 5)], f"median dip {np.median(dp):.2f}")
print("\nask change from the buy moment, all baseline signals, mean / median %")
for s in (1, 5, 15, 30, 60, 180):
    x = np.array([100 * (r["t"].q[r["t"].at(r["t"].t_in + s), 4] / r["t"].q[r["t"].at(r["t"].t_in), 4] - 1) for r in B]); print(s, f"{x.mean():+.2f} {np.median(x):+.2f}")
print("\nper book, signal by signal at 1 lakh each (sum of net %)")
for v in V:
    o = []
    for bk in ("apex_edge", "spot_orb45"):
        q = [play(r["t"], v, START, "own") for r in B if r["t"].book == bk]; q = [x for x in q if x]; o.append(f"{bk} n {len(q)} {sum(x['ret'] for x in q):+.1f}")
    print(NAMES[v], "|", " | ".join(o))
print("\nbootstrap of whole days, 4000 draws: share in which the variant ends above buy at once; and without its own 2 best days (relative)")
rng = np.random.default_rng(1); ix = rng.integers(0, len(D), (4000, len(D))); L = {}
for v in V:
    s = score(account(ts, v, "own")); L[v] = np.array([math.log(s["f"][d]) for d in D])
M = np.array([L[v] - L[V[0]] for v in V[1:]])
for v, m in zip(V[1:], M):
    x = np.sort(m)[::-1]; print(f"{NAMES[v]} | x{math.exp(m.sum()):.2f} | {(m[ix].sum(1) > 0).mean():.0%} | without 2 best days x{math.exp(x[2:].sum()):.2f}")
c = M - M.mean(1, keepdims=True); best = np.array([c[:, i].sum(1).max() for i in ix])
print("best of the variants when none has any real effect (days resampled, means removed): median x%.2f, 90th pct x%.2f; best seen x%.2f, chance of that or better %.0f %%" % (math.exp(np.median(best)), math.exp(np.percentile(best, 90)), math.exp(M.sum(1).max()), 100 * (best >= M.sum(1).max()).mean()))
print("\nrandom skipping: buy-at-once with the same number of signals dropped at random, 200 runs")
rnd = random.Random(2)
for v in V:
    if v[0] == "now" or v[3]: continue
    s = score(account(ts, v, "own")); k = sum(play(t, v, START, "own") is not None for t in ts); xs = []; ls = []
    for _ in range(200):
        keep = sorted(rnd.sample(range(len(ts)), k)); z = score(account([ts[i] for i in keep], V[0], "own")); xs.append(z["comp"]); ls.append(z["lose"])
    print(f"{NAMES[v]}: filled {k}/{len(ts)} ends {s['comp']:,.0f} losing {s['lose']}; random middle {np.median(xs):,.0f} losing {np.median(ls):.0f}; beats {np.mean(np.array(xs) < s['comp']):.0%} of random")
