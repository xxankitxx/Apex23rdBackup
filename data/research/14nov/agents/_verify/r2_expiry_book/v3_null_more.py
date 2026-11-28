"""part 3: the judged null margin decides the verdict, so widen the null: 20 more seeds per variant (found + judged only),
same construction as v2 (same trades per day, same stream/side mix, same exits, uniform entry seconds in the active
window / each stream's window). Then the idea's rank among all 25 seeds. Plus a by-stream breakdown of the delay runs."""
import os, sys, time, json
OUT = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0]]
import importlib.util
import numpy as np, pandas as pd
SRC = r"D:\ApexOptions\data\research\14nov\agents\r2_expiry_book"
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, SRC)
import arena, lab1s
import xlib as L

T = pd.read_parquet(os.path.join(OUT, "repro_trades.parquet")); T["sig"] = T.i_in - 1
FJ = T[T.split.isin(["found", "judged"])]
LO, HI = int(FJ.sig.min()), int(FJ.sig.max())
TW = {t: (int(g.sig.min()), int(g.sig.max())) for t, g in FJ.groupby("tag")}
_PM = {}; _op = arena._price


def _pm(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PM:
        if len(_PM) > 400:
            _PM.clear()
        _PM[k] = _op(D, K, side, mode)
    return _PM[k]


arena._price = _pm


def split_days(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) and arena.has_wx(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def null_day(ctx, items, rng, per_tag):
    n = len(items); best = []
    for _ in range(400):
        its = [items[p] for p in rng.permutation(n)]
        ts = [int(rng.integers(TW[t][0], TW[t][1] + 1)) for t, s in its] if per_tag else [int(x) for x in rng.integers(LO, HI + 1, n)]
        sig = sorted([(ts[k], its[k][1], "null_" + its[k][0], {"dt": 0.80} if its[k][0].startswith("gk") else {}) for k in range(n)], key=lambda s: s[0])
        tr = arena.run_day(ctx, L.apply_exits(ctx, sig, q=0.10))
        if len(tr) == n:
            return tr
        if len(tr) > len(best):
            best = tr
    return best


SEEDS = list(range(101, 121))
NULL = {(v, s): [] for v in ("overall", "pertag") for s in SEEDS}
RNG = {(v, s): np.random.default_rng(s * 7919 + (0 if v == "overall" else 1)) for v in ("overall", "pertag") for s in SEEDS}
t0 = time.time()
for sp in ("found", "judged"):
    for d in split_days(sp):
        td = T[T.day == d].sort_values("sig")
        if not len(td):
            continue
        ctx = arena.context(d)
        items = list(zip(td.tag, td.side))
        for key in NULL:
            for t in null_day(ctx, items, RNG[key], key[0] == "pertag"):
                t["split"] = sp; NULL[key].append(t)
        print(sp, d, f"{time.time() - t0:.0f}s", flush=True)

prev = pd.read_csv(os.path.join(OUT, "v2_null.csv"))
rows = []
for sp in ("found", "judged"):
    dd = split_days(sp)
    si = arena.stats(T[T.split == sp], dd)
    for v in ("overall", "pertag"):
        pt, ds = [], []
        p0 = prev[(prev.split == sp) & prev.what.str.match(rf"null_{v}_s\d+$")]
        pt += list(p0.per_trade); ds += list(p0.day_sum)
        for s in SEEDS:
            N_ = pd.DataFrame(NULL[(v, s)]); st = arena.stats(N_[N_.split == sp], dd)
            pt.append(st["per_trade"]); ds.append(st["day_sum"])
        pt, ds = np.array(pt), np.array(ds)
        rows.append(dict(split=sp, null=v, seeds=len(pt), idea_per_trade=si["per_trade"], null_pt_mean=round(pt.mean(), 2),
                         null_pt_sd=round(pt.std(ddof=1), 2), pt_z=round((si["per_trade"] - pt.mean()) / pt.std(ddof=1), 2),
                         pt_seeds_beaten=int((si["per_trade"] > pt).sum()),
                         idea_day_sum=si["day_sum"], null_ds_mean=round(ds.mean(), 1), null_ds_sd=round(ds.std(ddof=1), 1),
                         ds_z=round((si["day_sum"] - ds.mean()) / ds.std(ddof=1), 2), ds_seeds_beaten=int((si["day_sum"] > ds).sum())))
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "v3_null25.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(X.to_string(index=False))

# delay runs by stream
for nm in ("repro", "delay30", "delay120"):
    D_ = pd.read_parquet(os.path.join(OUT, f"{nm}_trades.parquet"))
    g = D_[D_.split.isin(["found", "judged"])].groupby(["split", "tag"]).ret.agg(["count", "mean", "sum"]).round(2)
    print(nm); print(g.to_string())
# the writer-flow exit's share (a TIME exit before the 900-s clock)
R_ = T.copy(); R_["oi_exit"] = (R_.why == "TIME") & (R_.hold_s < 900)
print(R_.groupby(["split", "oi_exit"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
print("done", f"{time.time() - t0:.0f}s")
