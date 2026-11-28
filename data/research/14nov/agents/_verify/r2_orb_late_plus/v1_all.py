"""Skeptic re-check of gen_orb_late.py (orb_late ORIGINAL, real-IV re-score). ONE pass:
arena.evaluate on found / judged / window (both day types; the idea itself returns [] on expiry days) with a wrapping
generator that, on each session, also runs on the SAME ctx:
  * the idea's signals delayed +30 s and +120 s (arena.run_day unchanged);
  * a random-time null, 5 seeds: per day the SAME number of executed trades and the SAME sides, each at a random second
    inside its range's active hours (orb30: 10:15:00-12:59:59, orb60: 10:15:00-13:29:59), champion ladder;
  * a coin-side null at the idea's own seconds, 5 seeds (extra).
Contract prices are memoised per (day, K, side, mode) - a pure function of the session, so trades are unchanged.
Single process, single thread. Writes v1_*.parquet / v1_summary.json here.   py -3.13 v1_all.py
"""
import os, sys, time, json, zlib
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orb30": (60 * 60, 225 * 60 - 1), "orb60": (60 * 60, 255 * 60 - 1)}
t0 = time.time()
log = open(os.path.join(HERE, "v1_all.log"), "w", encoding="utf-8")

_PC = {}; _DAY = [None]
_orig_price = arena._price


def _memo(D, K, side, mode):
    if D["day"] != _DAY[0]:
        _PC.clear(); _DAY[0] = D["day"]
    k = (float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _memo
G = arena.load_gen(GEN)
EX = {"idea_direct": [], "d30": [], "d120": []}
for s in SEEDS:
    EX[f"null_time_{s}"] = []; EX[f"null_side_{s}"] = []
NDAY = [0]


def split_of(day):
    for sp, (a, b) in arena.SPLITS.items():
        if sp != "holdout" and a <= day <= b:
            return sp
    return None


def wrapped(ctx):
    sig = G(ctx) or []
    d = ctx["day"]; sp = split_of(d)
    NDAY[0] += 1
    if NDAY[0] % 20 == 0:
        print(f"{NDAY[0]} {d} {time.time() - t0:.0f}s", file=log, flush=True)
    if not sig:
        return sig
    tr = arena.run_day(ctx, sig)
    for t in tr:
        t["split"] = sp
    EX["idea_direct"] += tr
    for sec in (30, 120):
        s2 = [(x[0] + sec,) + tuple(x[1:]) for x in sig]
        tt = arena.run_day(ctx, s2)
        for t in tt:
            t["split"] = sp
        EX[f"d{sec}"] += tt
    for seed in SEEDS:
        # random time, same count and sides per day
        if tr:
            r = np.random.default_rng(zlib.crc32(f"time|{seed}|{d}".encode()))
            k = len(tr); best = []
            for _ in range(40):
                picks = []
                for t in tr:
                    lo, hi = WIN[t["tag"]]
                    picks.append((int(r.integers(lo, hi + 1)), t["side"], "null_time"))
                picks.sort(key=lambda x: x[0])
                got = arena.run_day(ctx, picks)
                if len(got) > len(best):
                    best = got
                if len(got) == k:
                    break
            for t in best:
                t["split"] = sp; t["seed"] = seed
            EX[f"null_time_{seed}"] += best
        # coin side at the idea's own seconds
        r2 = np.random.default_rng(zlib.crc32(f"side|{seed}|{d}".encode()))
        s3 = [(x[0], "CE" if r2.random() < 0.5 else "PE", "null_side") for x in sig]
        tt = arena.run_day(ctx, s3)
        for t in tt:
            t["split"] = sp; t["seed"] = seed
        EX[f"null_side_{seed}"] += tt
    return sig


R = arena.evaluate(wrapped, name="orb_late", save=os.path.join(HERE, "v1_idea_trades.parquet"))
print("evaluate done", round(time.time() - t0), file=log, flush=True)
R.to_csv(os.path.join(HERE, "v1_eval.csv"), index=False)
with pd.option_context("display.width", 300, "display.max_columns", 40):
    print(R.to_string(index=False), file=log, flush=True)
for k, v in EX.items():
    if v:
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v1_{k}.parquet"))
print("saved", round(time.time() - t0), file=log, flush=True)
