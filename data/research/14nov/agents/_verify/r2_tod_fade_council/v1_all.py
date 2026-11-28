"""Skeptic re-check of r2_tod_fade_council F1 gen_council_am.py. ONE pass, single process, single thread:
arena.evaluate on found / judged / window (both day types) with a wrapping generator that, on each session, also runs
on the SAME ctx:
  * the idea's signals delayed +30 s and +120 s (arena.run_day unchanged, exits unchanged);
  * a random-time null, 5 seeds: per day the SAME number of executed trades, the SAME (side, exit ladder) pairs, each
    at a random second inside its stream's active hours (orbL 10:15:00-12:59:59, every other stream 09:45:00-12:59:59);
    up to 40 redraws to match the count;
  * a coin-side null at the idea's own seconds and ladders, 5 seeds (extra).
Contract prices are memoised per (day, K, side, mode) - a pure function of the session, so trades are unchanged.
Writes v1_*.parquet / v1_eval.csv / v1_all.log here.   py -3.13 v1_all.py
"""
import os, sys, time, json, zlib
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_tod_fade_council\gen_council_am.py"
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orbL": (3600, 13499)}
WIN_DEF = (1800, 13499)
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
CHK = {"sig_after_i": 0}


def split_of(day):
    for sp, (a, b) in arena.SPLITS.items():
        if sp != "holdout" and a <= day <= b:
            return sp
    return None


def wrapped(ctx):
    sig = G(ctx) or []
    d = ctx["day"]; sp = split_of(d)
    NDAY[0] += 1
    if NDAY[0] % 10 == 0:
        print(f"{NDAY[0]} {d} {time.time() - t0:.0f}s", file=log, flush=True)
    if not sig:
        return sig
    exmap = {}
    for x in sig:
        exmap.setdefault((int(x[0]), x[1], x[2]), x[3] if len(x) > 3 else None)
    tr = arena.run_day(ctx, sig)
    for t in tr:
        t["split"] = sp
    EX["idea_direct"] += tr
    for sec in (30, 120):
        s2 = [(int(x[0]) + sec,) + tuple(x[1:]) for x in sig]
        tt = arena.run_day(ctx, s2)
        for t in tt:
            t["split"] = sp
        EX[f"d{sec}"] += tt
    for seed in SEEDS:
        if tr:
            r = np.random.default_rng(zlib.crc32(f"time|{seed}|{d}".encode()))
            k = len(tr); best = []
            for _ in range(40):
                picks = []
                for t in tr:
                    st = t["tag"].split(":")[1]
                    lo, hi = WIN.get(st, WIN_DEF)
                    ex = exmap.get((int(t["i_in"]) - 1, t["side"], t["tag"]))
                    i = int(r.integers(lo, hi + 1))
                    picks.append((i, t["side"], "null:" + st, ex) if ex else (i, t["side"], "null:" + st))
                picks.sort(key=lambda x: x[0])
                got = arena.run_day(ctx, picks)
                if len(got) > len(best):
                    best = got
                if len(got) == k:
                    break
            for t in best:
                t["split"] = sp; t["seed"] = seed
            EX[f"null_time_{seed}"] += best
        r2 = np.random.default_rng(zlib.crc32(f"side|{seed}|{d}".encode()))
        s3 = []
        for x in sig:
            sd = "CE" if r2.random() < 0.5 else "PE"
            s3.append((int(x[0]), sd, "nullside") + ((x[3],) if len(x) > 3 and x[3] else ()))
        tt = arena.run_day(ctx, s3)
        for t in tt:
            t["split"] = sp; t["seed"] = seed
        EX[f"null_side_{seed}"] += tt
    return sig


R = arena.evaluate(wrapped, name="F1_council_am", save=os.path.join(HERE, "v1_idea_trades.parquet"))
print("evaluate done", round(time.time() - t0), file=log, flush=True)
R.to_csv(os.path.join(HERE, "v1_eval.csv"), index=False)
with pd.option_context("display.width", 300, "display.max_columns", 40):
    print(R.to_string(index=False), file=log, flush=True)
for k, v in EX.items():
    if v:
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v1_{k}.parquet"))
print("saved", round(time.time() - t0), file=log, flush=True)
print("DONE", file=log, flush=True)
