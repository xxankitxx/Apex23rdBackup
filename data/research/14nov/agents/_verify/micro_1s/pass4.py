"""pass 4: (a) concentration of the idea's found + judged day_sum in its 5 best trades (pass-3 snapshot trades);
(b) a time-of-day-matched null: same per-day count as the idea, entry seconds drawn from the idea's OWN pooled
signal-second distribution (found + judged, all days), sides iid with the idea's CE share; snapshot pricing fixed per
session (the pass-3 modes), 5 seeds."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

t0 = time.time()
SEEDS = [11, 23, 37, 53, 71]


def ddays(split):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


FJ = {"found": ddays("found"), "judged": ddays("judged")}
O = pd.read_parquet(os.path.join(HERE, "p3_snap_orig.parquet"))
O["split"] = np.where(O.day.isin(FJ["found"]), "found", "judged")
tot = sum(arena.stats(O, FJ[sp])["day_sum"] for sp in ("found", "judged"))
top = O.nlargest(5, "ret")
print("total day_sum found+judged", round(tot, 1))
print("5 best trades:\n", top[["day", "split", "side", "i_in", "ret", "why"]].to_string(index=False))
print("5 best rets sum", round(top.ret.sum(), 1), "share of total day_sum %", round(100 * top.ret.sum() / tot, 1))
R = O.drop(top.index)
tot2 = sum(arena.stats(R, FJ[sp])["day_sum"] for sp in ("found", "judged"))
print("day_sum without the 5 best trades", round(tot2, 1), "-> share removed %", round(100 * (tot - tot2) / tot, 1))
for sp in ("found", "judged"):
    print(sp, "without top5:", arena.stats(R, FJ[sp]))
print("found by month:")
F = O[O.split == "found"].copy(); F["mo"] = F.day.str[:7]
print(F.groupby("mo").ret.agg(["size", "sum", "mean"]).round(2).to_string())
print("judged by month:")
J = O[O.split == "judged"].copy(); J["mo"] = J.day.str[:7]
print(J.groupby("mo").ret.agg(["size", "sum", "mean"]).round(2).to_string())

# (b) time-of-day-matched null
modes = dict(pd.read_csv(os.path.join(HERE, "pass3_modes.csv")).values)
pool_sec = (O.i_in.to_numpy() - 1).astype(int)
PCE = float((O.side == "CE").mean())
per = O.groupby("day").size().to_dict()
_orig_price = arena._price
_PC = {}


def _price_memo(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        if len(_PC) > 400:
            _PC.clear()
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price_memo
out = {s: [] for s in SEEDS}; miss = {s: 0 for s in SEEDS}
for d, nd in per.items():
    ctx = arena.context(d)
    if ctx is None:
        continue
    mode = modes[d]
    for s in SEEDS:
        rng = np.random.default_rng(s * 1000003 + int(d.replace("-", "")) * 5)
        best = None
        for a in range(60):
            x = np.sort(rng.choice(pool_sec, nd) + rng.integers(-30, 31, nd))
            sd = np.where(rng.random(nd) < PCE, "CE", "PE")
            tr = arena.run_day(ctx, [(int(x[k]), sd[k], "nullT") for k in range(nd)], mode)
            if len(tr) == nd:
                best = tr; break
            if best is None or abs(len(tr) - nd) < abs(len(best) - nd):
                best = tr
        miss[s] += abs(len(best) - nd)
        out[s] += best
rows = []
for s in SEEDS:
    X = pd.DataFrame(out[s]); X.to_parquet(os.path.join(HERE, f"p4_T{s}.parquet"))
    for sp in ("found", "judged"):
        rows.append(dict(run=f"T{s}", split=sp, miss=miss[s], **arena.stats(X, FJ[sp])))
S = pd.DataFrame(rows); S.to_csv(os.path.join(HERE, "S_pass4.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(S.to_string(index=False))
print(f"done {time.time() - t0:.0f}s")
