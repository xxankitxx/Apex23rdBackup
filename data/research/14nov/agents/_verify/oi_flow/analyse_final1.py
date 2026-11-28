"""Second stage (after verify_final1.py): delay table, random null (5 fixed seeds + 300-seed distribution), time-matched
null, concentration, causality / alignment summaries. Pure post-processing of store.pkl (no pricing)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, pickle
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\oi_flow"
S = pickle.load(open(os.path.join(OUT, "store.pkl"), "rb"))
store, caus = S["store"], S["caus"]
DD = json.load(open(os.path.join(OUT, "days.json")))
SPL = ("found", "judged", "window")
COOL = 60; T0 = arena.EXP["t0"]


def df(key):
    rows = []
    for d, v in store.items():
        for t in v[key]:
            rows.append(dict(day=d, split=v["split"], i_in=t["i_in"], i_out=t["i_out"], ret=t["ret"]))
    return pd.DataFrame(rows, columns=["day", "split", "i_in", "i_out", "ret"])


def st(T, sp):
    s = arena.stats(T[T.split == sp] if len(T) else T, DD[sp])
    return {k: s.get(k) for k in ("trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day", "best_day")}


out = {}
B = df("base")
ev = pd.read_parquet(os.path.join(OUT, "base_trades.parquet"))
same = len(ev) == len(B) and np.allclose(np.sort(ev.ret.to_numpy()), np.sort(B.ret.to_numpy()))
print("loop trades == evaluate trades:", same, len(ev), len(B))
for key in ("base", "d30", "d120"):
    T = df(key)
    out[key] = {sp: st(T, sp) for sp in SPL}
    print(key, json.dumps(out[key]))


def greedy(ms, tab):
    free = T0; ex = []
    for m in sorted(ms):
        i = 60 * m + 59
        if i < free:
            continue
        ii, io, r = tab[m]
        ex.append(m); free = io + COOL
    return ex


def null_once(rng, weights=None):
    rows = []
    for d, v in store.items():
        n = len(v["base"])
        if n == 0:
            continue
        tab = v["tab"]
        c = np.array(sorted(tab))
        if weights is None:
            perm = rng.permutation(c)
        else:
            w = np.array([weights[v["split"]].get(int(m), 1e-9) for m in c])
            perm = c[np.argsort(-(np.log(w) + rng.gumbel(size=len(c))))]
        Sx = []; best = None
        for m in perm:
            Sx.append(int(m))
            ex = greedy(Sx, tab)
            if best is None or abs(len(ex) - n) < abs(len(best) - n):
                best = ex
            if len(ex) == n:
                break
        for m in best:
            ii, io, r = tab[m]
            rows.append(dict(day=d, split=v["split"], i_in=ii, i_out=io, ret=r))
    return pd.DataFrame(rows, columns=["day", "split", "i_in", "i_out", "ret"])


SEEDS = [11, 23, 37, 41, 59]
nul5 = []
for s in SEEDS:
    T = null_once(np.random.default_rng(s))
    nul5.append({sp: st(T, sp) for sp in SPL})
out["null5"] = nul5
out["null5_mean"] = {sp: {k: float(np.mean([n[sp][k] for n in nul5])) for k in ("trades", "per_trade", "day_sum", "winners")} for sp in SPL}
print("null5 mean", json.dumps(out["null5_mean"]))

# time-of-day matched null: candidate minutes weighted by the idea's own entry-minute histogram (split-pooled, +-10 min)
W = {}
for sp in SPL:
    mins = [t["i_in"] // 60 for d, v in store.items() if v["split"] == sp for t in v["base"]]
    h = np.zeros(400)
    for m in mins:
        h[max(0, m - 10):m + 11] += 1
    W[sp] = {m: h[m] + 1e-3 for m in range(400)}


def dist(nseeds, weights, base_seed):
    R = {sp: dict(pt=[], ds=[]) for sp in SPL}
    for s in range(nseeds):
        T = null_once(np.random.default_rng(base_seed + s), weights)
        for sp in SPL:
            x = st(T, sp)
            R[sp]["pt"].append(x["per_trade"] if x["trades"] else 0.0); R[sp]["ds"].append(x["day_sum"] if x["trades"] else 0.0)
    return R


for nm, w, bs in (("uniform", None, 1000), ("timematched", W, 5000)):
    R = dist(300, w, bs)
    res = {}
    for sp in SPL:
        pt, ds = np.array(R[sp]["pt"]), np.array(R[sp]["ds"])
        ip, idd = out["base"][sp]["per_trade"], out["base"][sp]["day_sum"]
        res[sp] = dict(pt_mean=round(pt.mean(), 2), pt_sd=round(pt.std(), 2), pt_pctile=round(100 * (pt < ip).mean(), 1),
                       ds_mean=round(ds.mean(), 1), ds_sd=round(ds.std(), 1), ds_pctile=round(100 * (ds < idd).mean(), 1))
    out[f"null300_{nm}"] = res
    print(nm, json.dumps(res))

# every-minute CE (what a CE at any active minute made on these days, hold 1800)
out["every_minute"] = {}
for sp in SPL:
    r = [x[2] for d, v in store.items() if v["split"] == sp for x in v["tab"].values()]
    out["every_minute"][sp] = dict(n=len(r), mean=round(float(np.mean(r)), 2), win=round(100 * float(np.mean(np.array(r) > 0)), 1))
print("every minute", out["every_minute"])

# concentration: share of found+judged day_sum from the 5 best trades
FJ = B[B.split.isin(["found", "judged"])].copy()
tot = out["base"]["found"]["day_sum"] + out["base"]["judged"]["day_sum"]
top = FJ.nlargest(5, "ret")
wo = FJ.drop(top.index)
tot_wo = st(wo, "found")["day_sum"] + st(wo, "judged")["day_sum"]
out["concentration"] = dict(total=tot, top5_rets=top.ret.round(1).tolist(), top5_days=top.day.tolist(), top5_sum=round(top.ret.sum(), 1),
                            share_simple_pct=round(100 * top.ret.sum() / tot, 1), total_without_top5=tot_wo,
                            share_removal_pct=round(100 * (tot - tot_wo) / tot, 1))
print("concentration", out["concentration"])

# per-day
pdays = []
for d, v in sorted(store.items()):
    r = [t["ret"] for t in v["base"]]
    pdays.append(dict(day=d, split=v["split"], n=len(r), day_ret=round(100 * (np.prod(1 + np.array(r) / 100) - 1), 1) if r else 0.0,
                      every_min_mean=round(float(np.mean([x[2] for x in v["tab"].values()])), 2) if v["tab"] else None,
                      pcATM=round(v["pc"] / 50) * 50 if v["pc"] else None, cen=v["cen"], openATM=round(v["open"] / 50) * 50,
                      caus_bad=v["caus_bad"], align=v["align"]))
P = pd.DataFrame(pdays)
with pd.option_context("display.width", 250, "display.max_columns", 20, "display.max_colwidth", 120):
    print(P.to_string(index=False))
out["causality_failures"] = caus
out["centre_minus_pcATM"] = P.assign(x=P.cen - P.pcATM).x.describe().to_dict()
out["centre_minus_openATM"] = P.assign(x=P.cen - P.openATM).x.describe().to_dict()
al = pd.DataFrame([v["align"] for v in store.values()])
out["align_mean"] = al.mean(numeric_only=True).round(3).to_dict()
print("align", out["align_mean"], "centre-pcATM", out["centre_minus_pcATM"], "centre-openATM", out["centre_minus_openATM"])
json.dump(out, open(os.path.join(OUT, "verdict_numbers.json"), "w"), indent=1, default=str)
