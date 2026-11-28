"""Second stage for FINAL2: stats of base / delayed trades, random nulls built from the exact per-minute outcome
table (a CE bought at minute-end second 60m+59, the idea's own exits, gated exactly as arena.run_day gates), and
concentration. Reads f2_store.pkl and f2_base_trades.parquet in this folder."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, pickle
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\oi_flow"
S = pickle.load(open(os.path.join(OUT, "f2_store.pkl"), "rb"))
store, cool, t0, t1 = S["store"], S["cool"], S["t0"], S["t1"]
DD = json.load(open(os.path.join(OUT, "f2_days.json")))
SPL = ("found", "judged", "window")
KEYS = ("trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day", "best_day")


def st(T, days):
    s = arena.stats(T, days)
    return {k: (float(s[k]) if isinstance(s.get(k), (np.floating, float, np.integer, int)) else s.get(k)) for k in KEYS if k in s}


def frame(which):
    rows = []
    for d, v in store.items():
        for t in v[which]:
            rows.append(dict(day=d, split=v["split"], ret=float(t["ret"]), i_in=int(t["i_in"]), i_out=int(t["i_out"]), minute=int(t["minute"])))
    return pd.DataFrame(rows, columns=["day", "split", "ret", "i_in", "i_out", "minute"])


B = frame("base")
E = pd.read_parquet(os.path.join(OUT, "f2_base_trades.parquet"))
same = len(B) == len(E) and np.allclose(np.sort(B.ret.to_numpy()), np.sort(E.ret.to_numpy()))
print("loop trades == evaluate trades:", same, len(B), len(E))
# the claim's judged run saw 12 sessions (history for 2026-01-20, 01-27, 02-03, 02-17 arrived later on 14 Nov)
CJ = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\oi_flow\res\FINAL2_cwab_nf_hold1800_judged.parquet")
NEW = ["2026-01-20", "2026-01-27", "2026-02-03", "2026-02-17"]
J12 = [d for d in DD["judged"] if d not in NEW]
print("claim judged trades", len(CJ), "days", sorted(CJ.day.unique()))
print("judged on the claim's 12 sessions:", json.dumps(st(B[B.split == "judged"], J12)))
print("judged on the 4 sessions added since:", json.dumps(st(B[B.split == "judged"], NEW)))
for d in NEW:
    x = B[B.day == d]
    print("   ", d, len(x), x.ret.round(1).tolist())
res = {}
for which in ("base", "d30", "d120"):
    T = frame(which)
    res[which] = {sp: st(T[T.split == sp], DD[sp]) for sp in SPL}
    print(which, json.dumps(res[which]))


def sim(tab, mins):
    free = t0; out = []
    for m in mins:
        i = 60 * m + 59
        if i < free or i > t1 or m not in tab:
            continue
        i_in, i_out, ret = tab[m]
        out.append(ret); free = i_out + cool
    return out


def draw(rng, tab, n, sampler, tries=3000):
    best = []
    for _ in range(tries):
        mins = np.sort(sampler(rng, n))
        r = sim(tab, mins)
        if len(r) == n:
            return r
        if len(r) > len(best):
            best = r
    return best


nday = B.groupby("day").size().to_dict()
fj = B[B.split.isin(["found", "judged"])]
LO, HI = int(fj.minute.min()), int(fj.minute.max())
EMP = B.minute.to_numpy()
print("active minutes (found+judged entries):", LO, HI, "| entry-minute quartiles", np.percentile(fj.minute, [10, 25, 50, 75, 90]).tolist())


def uni(rng, n):
    return rng.choice(np.arange(LO, HI + 1), size=n, replace=False)


def tm(rng, n):
    for _ in range(100):
        x = np.clip(rng.choice(EMP, size=n) + rng.integers(-10, 11, size=n), 15, (t1 - 59) // 60)
        if len(set(x.tolist())) == n:
            return x
    return x


SEEDS = [1009, 2027, 3041, 4057, 5077]


def null_split(sampler, seed, sp):
    rows = []; short = 0
    for d in DD[sp]:
        n = nday.get(d, 0)
        if n == 0:
            continue
        rng = np.random.default_rng([seed, int(d.replace("-", ""))])
        r = draw(rng, store[d]["tab"], n, sampler)
        short += n - len(r)
        rows += [dict(day=d, ret=x) for x in r]
    T = pd.DataFrame(rows, columns=["day", "ret"])
    return st(T, DD[sp]), short


nulls = {}
for nm, smp in (("uniform", uni), ("timematched", tm)):
    nulls[nm] = {}
    for sp in SPL:
        per = [null_split(smp, s, sp) for s in SEEDS]
        pt = [p[0].get("per_trade", 0.0) for p in per]; ds = [p[0].get("day_sum", 0.0) for p in per]
        nulls[nm][sp] = dict(per_trade_seeds=pt, day_sum_seeds=ds, per_trade_mean=round(float(np.mean(pt)), 2), per_trade_sd=round(float(np.std(pt, ddof=1)), 2),
                             day_sum_mean=round(float(np.mean(ds)), 1), day_sum_sd=round(float(np.std(ds, ddof=1)), 1),
                             trades=[p[0].get("trades", 0) for p in per], shortfall=[p[1] for p in per])
        print("null", nm, sp, json.dumps(nulls[nm][sp]))
# a wider null distribution (200 draws) for percentiles, same samplers
pct = {}
for nm, smp in (("uniform", uni), ("timematched", tm)):
    pct[nm] = {}
    for sp in SPL:
        pts, dss = [], []
        for s in range(200):
            x, _ = null_split(smp, 90000 + s, sp)
            pts.append(x.get("per_trade", 0.0)); dss.append(x.get("day_sum", 0.0))
        b = res["base"][sp]
        pct[nm][sp] = dict(pt_mean=round(float(np.mean(pts)), 2), pt_sd=round(float(np.std(pts)), 2), pt_pctile=round(100 * float(np.mean(np.array(pts) < b["per_trade"])), 1),
                           ds_mean=round(float(np.mean(dss)), 1), ds_sd=round(float(np.std(dss)), 1), ds_pctile=round(100 * float(np.mean(np.array(dss) < b["day_sum"])), 1))
        print("null200", nm, sp, json.dumps(pct[nm][sp]))
# every tradable minute's CE outcome (the unconditional baseline on these sessions)
em = {}
for sp in SPL:
    v = [r[2] for d in DD[sp] for r in store[d]["tab"].values()]
    em[sp] = dict(n=len(v), mean=round(float(np.mean(v)), 2), win=round(100 * float(np.mean(np.array(v) > 0)), 1))
print("every minute CE (hold 1800)", em)
# incremental value of nf15 > 0 over FINAL1: FINAL1 signals randomly thinned to the same signal count per day
inc = {}
for sp in SPL:
    out = []
    for s in SEEDS + list(range(100, 300)):
        rows = []
        for d in DD[sp]:
            w = store[d]["wall_min"]; k = len(store[d]["wall_nf_min"])
            if k == 0 or not w:
                continue
            rng = np.random.default_rng([s, int(d.replace("-", ""))])
            mins = np.sort(rng.choice(np.array(w), size=k, replace=False))
            rows += [dict(day=d, ret=x) for x in sim(store[d]["tab"], mins)]
        T = pd.DataFrame(rows, columns=["day", "ret"])
        x = st(T, DD[sp]); out.append((x.get("per_trade", 0.0), x.get("day_sum", 0.0), x.get("trades", 0)))
    a = np.array(out)
    b = res["base"][sp]
    inc[sp] = dict(pt_mean=round(float(a[:, 0].mean()), 2), ds_mean=round(float(a[:, 1].mean()), 1), trades_mean=round(float(a[:, 2].mean()), 1),
                   pt_pctile=round(100 * float(np.mean(a[:, 0] < b["per_trade"])), 1), ds_pctile=round(100 * float(np.mean(a[:, 1] < b["day_sum"])), 1))
    print("FINAL1 thinned at random to FINAL2's signal count", sp, json.dumps(inc[sp]))
# concentration on found + judged
dsum = res["base"]["found"]["day_sum"] + res["base"]["judged"]["day_sum"]
top = fj.sort_values("ret", ascending=False).head(5)
share = 100 * top.ret.sum() / dsum if dsum else np.nan
rest = fj.drop(top.index)
ds_wo = sum(st(rest[rest.split == sp], DD[sp]).get("day_sum", 0.0) for sp in ("found", "judged"))
conc = dict(total=round(dsum, 1), top5_rets=top.ret.round(1).tolist(), top5_days=top.day.tolist(), top5_sum=round(float(top.ret.sum()), 1),
            share_simple_pct=round(float(share), 1), total_without_top5=round(float(ds_wo), 1),
            share_removal_pct=round(100 * (dsum - ds_wo) / dsum, 1) if dsum else None)
print("concentration", conc)
# per-day table
pdays = []
for sp in SPL:
    for d in DD[sp]:
        x = B[B.day == d]
        dr = 100 * (np.prod(1 + x.ret.to_numpy() / 100) - 1) if len(x) else 0.0
        v = [r[2] for r in store[d]["tab"].values()]
        pdays.append(dict(day=d, split=sp, n=len(x), day_ret=round(dr, 1), every_min_mean=round(float(np.mean(v)), 2) if v else None,
                          caus_bad=store[d]["caus_bad"]))
print(pd.DataFrame(pdays).to_string(index=False))
json.dump(dict(res=res, nulls=nulls, pct=pct, every_minute=em, thinned=inc, conc=conc, active=[LO, HI], caus=S["caus"]),
          open(os.path.join(OUT, "f2_verdict_numbers.json"), "w"), indent=1, default=float)
