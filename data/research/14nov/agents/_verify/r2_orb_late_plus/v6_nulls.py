"""Extra nulls for gen_orbl_rev45 (the v3 same-side random-time null knows the fade side BEFORE the break, which is
anti-informative, so it is biased low). Here, 5 seeds each, both day types, same exit rule as the idea:
  * post: the SAME side, a random second AFTER the idea's own signal second, up to the range's last active second;
  * coin: a coin side at a random second inside the range's active hours (10:15 - 12:59:59 / 13:29:59);
same number of executed trades per day (40 tries). Single process.   py -3.13 v6_nulls.py"""
import os, sys, time, zlib
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
import olp

HERE = os.path.dirname(os.path.abspath(__file__))
G = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\r2_orb_late_plus\gen_orbl_rev45.py")
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orb30": (60 * 60, 225 * 60 - 1), "orb60": (60 * 60, 255 * 60 - 1)}
t0 = time.time()
log = open(os.path.join(HERE, "v6_nulls.log"), "w", encoding="utf-8")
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


def widths(fs):
    out = {}
    for Nm in (30, 60):
        seg = fs[:Nm * 60]; seg = seg[np.isfinite(seg)]
        out[f"orb{Nm}"] = float(seg.max() - seg.min()) if len(seg) else None
    return out


def sig_for(D, i, side, tag, W):
    ex = olp.exits(D, i, side, "e45" if D["dte0"] else "rev45", W.get(tag))
    return (i, side, tag, ex) if ex else (i, side, tag)


EX = {"post": [], "coin": []}
n = 0
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        if d not in lab1s.meta():
            continue
        if arena.is_expiry(d) and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        n += 1
        if n % 20 == 0:
            print(n, d, round(time.time() - t0), file=log, flush=True)
        D = ctx["D"]
        sig = G(ctx) or []
        if not sig:
            continue
        tr = arena.run_day(ctx, sig)
        if not tr:
            continue
        W = widths(D["fs"]); k = len(tr)
        for kind in ("post", "coin"):
            for seed in SEEDS:
                r = np.random.default_rng(zlib.crc32(f"{kind}|{seed}|{d}".encode()))
                best = []
                for _ in range(40):
                    picks = []
                    for t in tr:
                        lo, hi = WIN[t["tag"]]
                        if kind == "post":
                            lo = max(lo, int(t["i_in"]) - 1)
                            side = t["side"]
                        else:
                            side = "CE" if r.random() < 0.5 else "PE"
                        picks.append(sig_for(D, int(r.integers(lo, hi + 1)), side, t["tag"], W))
                    picks.sort(key=lambda x: x[0])
                    got = arena.run_day(ctx, picks)
                    if len(got) > len(best):
                        best = got
                    if len(got) == k:
                        break
                for t in best:
                    t["split"] = sp; t["seed"] = seed
                EX[kind] += best
for k, v in EX.items():
    pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v6_{k}.parquet"))
print("saved", round(time.time() - t0), file=log, flush=True)
