"""Skeptic re-check of r2_orb_late_plus/gen_orbl_rev45.py (F1: orb_late entries + reversion ladder, e45 on expiry).
ONE pass: arena.evaluate on found / judged / window (both day types) with a wrapping generator that, on each session,
also runs on the SAME ctx:
  * the idea's signals delayed +30 s and +120 s (the exits dict fixed at the decision second, arena.run_day unchanged);
  * a random-time null, 5 seeds: per day the SAME number of executed trades and the SAME sides, each at a random second
    inside its range's active hours (orb30: 10:15:00-12:59:59, orb60: 10:15:00-13:29:59), the SAME exit rule (rev45 on
    normal days with the range width turned into a target by the greeks at the random second; e45 on expiry days);
  * a coin-side null at the idea's own seconds, 5 seeds, the same exit rule for the drawn side.
Contract prices are memoised per (day, K, side, mode) - a pure function of the session, so trades are unchanged.
Single process, single thread. Writes v3_*.parquet / v3_eval.csv here.   py -3.13 v3_all.py
"""
import os, sys, time, zlib
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import olp

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus\gen_orbl_rev45.py"
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orb30": (60 * 60, 225 * 60 - 1), "orb60": (60 * 60, 255 * 60 - 1)}
t0 = time.time()
log = open(os.path.join(HERE, "v3_all.log"), "w", encoding="utf-8")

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


def widths(fs):
    out = {}
    for Nm in (30, 60):
        seg = fs[:Nm * 60]; seg = seg[np.isfinite(seg)]
        out[f"orb{Nm}"] = float(seg.max() - seg.min()) if len(seg) else None
    return out


def sig_for(D, i, side, tag, W):
    kind = "e45" if D["dte0"] else "rev45"
    ex = olp.exits(D, i, side, kind, W.get(tag))
    return (i, side, tag, ex) if ex else (i, side, tag)


def wrapped(ctx):
    sig = G(ctx) or []
    d = ctx["day"]; sp = split_of(d); D = ctx["D"]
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
    W = widths(D["fs"])
    for seed in SEEDS:
        # random time, same count, sides and exit rule per day
        if tr:
            r = np.random.default_rng(zlib.crc32(f"time|{seed}|{d}".encode()))
            k = len(tr); best = []
            for _ in range(40):
                picks = []
                for t in tr:
                    lo, hi = WIN[t["tag"]]
                    picks.append(sig_for(D, int(r.integers(lo, hi + 1)), t["side"], t["tag"], W))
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
        s3 = [sig_for(D, x[0], "CE" if r2.random() < 0.5 else "PE", x[2], W) for x in sig]
        tt = arena.run_day(ctx, s3)
        for t in tt:
            t["split"] = sp; t["seed"] = seed
        EX[f"null_side_{seed}"] += tt
    return sig


R = arena.evaluate(wrapped, name="orbl_rev45", save=os.path.join(HERE, "v3_idea_trades.parquet"))
print("evaluate done", round(time.time() - t0), file=log, flush=True)
R.to_csv(os.path.join(HERE, "v3_eval.csv"), index=False)
with pd.option_context("display.width", 300, "display.max_columns", 40):
    print(R.to_string(index=False), file=log, flush=True)
for k, v in EX.items():
    if v:
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v3_{k}.parquet"))
print("saved", round(time.time() - t0), file=log, flush=True)
