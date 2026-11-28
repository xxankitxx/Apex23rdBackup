"""skeptic re-check of exits_fade/gen_fade3_tp20.py (independent of verify.py, which checked rt60).
ONE pass: arena.evaluate itself on found/judged/window (both day types), with a wrapper generator that, on the same
context, also runs the 30 s / 120 s delayed signals and a random-entry null (5 seeds). The null keeps, per session,
the SAME number of taken trades and the same side (and tag) sequence, one position at a time, by drawing random entry
seconds inside each tag's active window and re-drawing until arena.run_day takes exactly that many trades.
Writes only into this folder; never builds shared feature files (the generator never reads ctx["M"])."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

arena._minute_feats = lambda day: None          # generator never reads ctx["M"]; do not write shared feature files

_PC = {}
_orig_price = arena._price


def _price(D, K, side, mode):                    # pure memo of the same function, cleared every session
    k = (D["day"], float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _price

GEN = r"D:\ApexOptions\data\research\14nov\agents\exits_fade\gen_fade3_tp20.py"
gen = arena.load_gen(GEN)
TP, SL, HOLD, EXP_HOLD, NO = 0.20, 0.25, 2700, 2700, 999.0
SEEDS = [7, 19, 31, 43, 59]
LAGS = (30, 120)
MAXTRY = 300
EXTRA = {f"lag{l}": [] for l in LAGS}
EXTRA.update({f"null_{m}_{s}": [] for m in ("tag", "all") for s in SEEDS})
NULLFIT = []
LOG = open(os.path.join(HERE, "verify_tp20.log"), "w", encoding="utf-8")
T0 = time.time()


def split_of(d):
    for sp in ("found", "judged", "window"):
        a, b = arena.SPLITS[sp]
        if a <= d <= b:
            return sp
    return "other"


def exits(D):
    return dict(hold=EXP_HOLD) if D["dte0"] else dict(tp=TP, sl=SL, hold=HOLD, trail=NO, floor=None)


def win(tag, t1, mode):
    if mode == "tag":
        return {"orb": (959, 8939), "f20": (1259, t1), "f60": (3659, t1)}[tag]
    return (959, t1)


def wrapped(ctx):
    sig = gen(ctx) or []
    D = ctx["D"]; d = ctx["day"]; sp = split_of(d)
    _PC.clear()
    base = arena.run_day(ctx, sig)
    for l in LAGS:
        tl = arena.run_day(ctx, [(s[0] + l,) + tuple(s[1:]) for s in sig])
        for t in tl:
            t["split"] = sp
        EXTRA[f"lag{l}"] += tl
    k = len(base)
    t1 = (arena.EXP if D["dte0"] else arena.NORM)["t1"]
    ex = exits(D)
    for mode in ("tag", "all"):
        for seed in SEEDS:
            if k == 0:
                continue
            rng = np.random.default_rng([seed, int(d.replace("-", "")), 1 if mode == "tag" else 2])
            best = None
            for att in range(MAXTRY):
                cand = []
                for t in base:
                    lo, hi = win(t["tag"], t1, mode)
                    cand.append((int(rng.integers(lo, hi + 1)), t["side"], t["tag"], dict(ex)))
                tr = arena.run_day(ctx, cand)
                if best is None or abs(len(tr) - k) < abs(len(best) - k):
                    best = tr
                if len(tr) == k:
                    break
            NULLFIT.append(dict(day=d, mode=mode, seed=seed, k=k, got=len(best), tries=att + 1))
            for x in best:
                x["split"] = sp; x["seed"] = seed
            EXTRA[f"null_{mode}_{seed}"] += best
    print(f"{sp} {d} {'expiry' if D['dte0'] else 'normal'} base={k} {time.time() - T0:.0f}s", file=LOG, flush=True)
    return sig


if __name__ == "__main__":
    R = arena.evaluate(wrapped, name="fade3_tp20", splits=("found", "judged", "window"),
                       save=os.path.join(HERE, "tp20_T_base.parquet"))
    R.to_csv(os.path.join(HERE, "tp20_eval.csv"), index=False)
    for k_, v in EXTRA.items():
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"tp20_T_{k_}.parquet"))
    pd.DataFrame(NULLFIT).to_csv(os.path.join(HERE, "tp20_nullfit.csv"), index=False)
    arena.report(R)
    print(f"DONE {time.time() - T0:.0f}s", file=LOG, flush=True)
