"""FINAL2 extras: the delay and random null restricted to the claim's own 12 judged sessions."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, pickle
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena
OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\oi_flow"
S = pickle.load(open(os.path.join(OUT, "f2_store.pkl"), "rb")); store, cool, t0, t1 = S["store"], S["cool"], S["t0"], S["t1"]
DD = json.load(open(os.path.join(OUT, "f2_days.json")))
NEW = ["2026-01-20", "2026-01-27", "2026-02-03", "2026-02-17"]
J12 = [d for d in DD["judged"] if d not in NEW]
def frame(w, days):
    return pd.DataFrame([dict(day=d, ret=float(t["ret"]), minute=int(t["minute"])) for d in days for t in store[d][w]], columns=["day", "ret", "minute"])
def st(T, days):
    s = arena.stats(T, days); return {k: s.get(k) for k in ("trades", "per_trade", "day_sum", "t")}
for w in ("base", "d30", "d120"):
    print("J12", w, st(frame(w, J12), J12))
def sim(tab, mins):
    free = t0; out = []
    for m in mins:
        i = 60 * m + 59
        if i < free or i > t1 or m not in tab: continue
        a, b, r = tab[m]; out.append(r); free = b + cool
    return out
B = pd.concat([frame("base", DD[s]) for s in ("found", "judged", "window")])
fj = pd.concat([frame("base", DD[s]) for s in ("found", "judged")])
LO, HI = int(fj.minute.min()), int(fj.minute.max())
nday = B.groupby("day").size().to_dict()
def null(seed, days):
    rows = []
    for d in days:
        n = nday.get(d, 0)
        if not n: continue
        rng = np.random.default_rng([seed, int(d.replace("-", ""))]); best = []
        for _ in range(3000):
            r = sim(store[d]["tab"], np.sort(rng.choice(np.arange(LO, HI + 1), size=n, replace=False)))
            if len(r) == n: best = r; break
            if len(r) > len(best): best = r
        rows += [dict(day=d, ret=x) for x in best]
    return st(pd.DataFrame(rows, columns=["day", "ret"]), days)
five = [null(s, J12) for s in [1009, 2027, 3041, 4057, 5077]]
print("J12 null uniform 5 seeds per_trade", [x["per_trade"] for x in five], "mean", round(np.mean([x["per_trade"] for x in five]), 2),
      "day_sum", [x["day_sum"] for x in five], "mean", round(np.mean([x["day_sum"] for x in five]), 1))
wide = [null(90000 + s, J12) for s in range(200)]
b = st(frame("base", J12), J12)
print("J12 null200 pt_mean", round(np.mean([x["per_trade"] for x in wide]), 2), "pt_pctile", 100 * np.mean([x["per_trade"] < b["per_trade"] for x in wide]),
      "ds_mean", round(np.mean([x["day_sum"] for x in wide]), 1), "ds_pctile", 100 * np.mean([x["day_sum"] < b["day_sum"] for x in wide]))
# day-direction dependence: idea day result vs the session's every-minute CE mean
rows = []
for sp in ("found", "judged"):
    for d in DD[sp]:
        x = frame("base", [d]); v = [r[2] for r in store[d]["tab"].values()]
        if len(x): rows.append((np.mean(x.ret), np.mean(v)))
a = np.array(rows); print("corr(idea mean ret, every-minute CE mean) on traded days:", round(np.corrcoef(a[:, 0], a[:, 1])[0, 1], 2), len(a))
