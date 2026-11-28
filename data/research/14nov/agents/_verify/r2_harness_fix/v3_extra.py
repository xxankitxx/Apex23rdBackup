"""Extra skeptic checks on orb_late (days with idea trades only, arena.run_day, realiv as the harness):
  * flip: the idea's own signal seconds with the OPPOSITE side (does the fade direction matter?)
  * nullT: time-of-day-matched null - each idea trade gets an entry second drawn from the idea's entry seconds on
    OTHER days (the idea's own time-of-day profile), the idea's own side; count-matched; seeds 11..53
Read-only; writes only into this folder."""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_orig_mf = arena._minute_feats
arena._minute_feats = lambda day: _orig_mf(day) if os.path.exists(os.path.join(arena.FE, f"{day}.parquet")) else None
import v1_all as V                     # reuse rows_of and the read-only guard (its main() is not run)

GEN = V.GEN
gen = arena.load_gen(GEN)
SEEDS = V.SEEDS
TI = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet")).sort_values(["day", "i_in"]).reset_index(drop=True)
SIG_SEC = TI.i_in.to_numpy() - 1
ST = {"flip": []}
for s in SEEDS:
    ST[f"nullT_{s}"] = []
t0 = time.time()
for d, g in TI.groupby("day", sort=True):
    ctx = arena.context(d)
    sp = V.SPLIT_OF[d]
    sig = gen(ctx) or []
    fl = arena.run_day(ctx, [(x[0], "CE" if x[1] == "PE" else "PE", x[2] + "_flip") for x in sig])
    for t in fl:
        t["split"] = sp
    ST["flip"] += fl
    pool_secs = SIG_SEC[(TI.day != d).to_numpy()]
    sides = g.side.tolist()
    for s in SEEDS:
        rng = V.dayseed(s + 7000, d)
        best = []
        for att in range(60):
            secs = np.sort(rng.choice(pool_secs, len(sides)))
            tr = arena.run_day(ctx, [(int(x), sd, "nullT") for x, sd in zip(secs, sides)])
            if len(tr) > len(best):
                best = tr
            if len(tr) == len(sides):
                break
        for t in best:
            t["split"] = sp
        ST[f"nullT_{s}"] += best
print("secs", round(time.time() - t0), flush=True)
rows = []
for k, L in ST.items():
    T = pd.DataFrame(L)
    T.to_parquet(os.path.join(HERE, f"tr_{k}.parquet")) if len(T) else None
    rows += V.rows_of(T, k)
RR = pd.DataFrame(rows)
RR.to_csv(os.path.join(HERE, "res_extra.csv"), index=False)
R = RR[RR.days == "normal"]
print(R[["idea", "split", "trades", "winners", "per_trade", "day_sum", "t", "pooled_gain"]].to_string(index=False))
for sp in ("found", "judged", "window"):
    y = R[(R.split == sp) & R.idea.str.startswith("nullT")]
    print(sp, "nullT per_trade mean", round(y.per_trade.mean(), 2), "sd", round(y.per_trade.std(ddof=1), 2), "max", y.per_trade.max(),
          "day_sum mean", round(y.day_sum.mean(), 1), "sd", round(y.day_sum.std(ddof=1), 1), "max", y.day_sum.max())
