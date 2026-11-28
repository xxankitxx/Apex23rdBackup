"""skeptic re-check of exits_fade/gen_fade3_rt60.py: base re-run, 30/120 s delay, random-entry null (5 seeds), concentration.
One pass per session (one context load), every trade through arena.run_day; stats through arena.stats / arena.pool,
the same functions arena.evaluate uses. Writes only into this folder."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

arena._minute_feats = lambda day: None          # the generator never reads ctx["M"]; never build shared feature files

_PC = {}
_orig_price = arena._price


def _price(D, K, side, mode):                    # memo only (same result), cleared every session
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price

GEN = r"D:\ApexOptions\data\research\14nov\agents\exits_fade\gen_fade3_rt60.py"
gen = arena.load_gen(GEN)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\exits_fade")
import xf

R_RETRACE, SL, HOLD, EXP_HOLD = 0.60, 0.25, 2700, 2700
SEEDS = [101, 202, 303, 404, 505]
LAGS = (30, 120)
SPL = ("found", "judged", "window")


def exits_at(D, r, side, z):
    if D["dte0"]:
        return dict(hold=EXP_HOLD)
    ex = dict(sl=SL, hold=HOLD, trail=xf.NO, floor=None)
    o = xf.opt_at(D, r, side, arena.NORM["dt"])
    if o and z > 0:
        ex["tp"] = xf.tp_of(o, R_RETRACE * z)
    return ex


def win(tag, t1, mode):
    if mode == "tag":
        return {"orb": (959, 8999), "f20": (1259, t1), "f60": (3659, t1)}[tag]
    return (959, t1)


def main(limit=None):
    log = open(os.path.join(HERE, "verify.log"), "a", encoding="utf-8")
    out = {k: [] for k in ["base"] + [f"lag{l}" for l in LAGS] + [f"null_{m}_{s}" for m in ("tag", "all") for s in SEEDS]}
    t0 = time.time(); n = 0
    for sp in SPL:
        days = arena.sessions(sp)
        if limit:
            days = days[:limit]
        for d in days:
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ == "expiry" and not arena.has_wx(d):
                continue
            ctx = arena.context(d)
            if ctx is None:
                continue
            _PC.clear()
            D = ctx["D"]
            sig = gen(ctx) or []
            base = arena.run_day(ctx, sig)
            for t in base:
                t["split"] = sp
            out["base"] += base
            for l in LAGS:
                tl = arena.run_day(ctx, [(s[0] + l,) + tuple(s[1:]) for s in sig])
                for t in tl:
                    t["split"] = sp
                out[f"lag{l}"] += tl
            zmap = {(s[0], s[2]): s[3] for s in xf.streams(D)["all"]}
            t1 = (arena.EXP if D["dte0"] else arena.NORM)["t1"]
            for mode in ("tag", "all"):
                for seed in SEEDS:
                    rng = np.random.default_rng([seed, int(d.replace("-", "")), 1 if mode == "tag" else 2])
                    for t in base:
                        z = zmap.get((t["i_in"] - 1, t["tag"]), 0.0)
                        lo, hi = win(t["tag"], t1, mode)
                        r = int(rng.integers(lo, hi + 1))
                        tr = arena.run_day(ctx, [(r, t["side"], t["tag"], exits_at(D, r, t["side"], z))])
                        for x in tr:
                            x["split"] = sp; x["seed"] = seed
                        out[f"null_{mode}_{seed}"] += tr
            n += 1
            print(f"{sp} {d} {typ} base={len(base)} {time.time() - t0:.0f}s", file=log, flush=True)
    for k, v in out.items():
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"T_{k}.parquet"))
    print(f"DONE {n} sessions {time.time() - t0:.0f}s", file=log, flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
