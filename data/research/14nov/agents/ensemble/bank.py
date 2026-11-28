"""ensemble step 1: the signal bank on ONE split (default found). Every signal of every family in fams.FAMS, each
priced through arena.run_day ALONE (one signal per call, so the trade is exactly the one the harness would book if
that signal were the account's next entry) under every exit variant in fams.EXITS. Plus the features known at the
decision second (for a time-of-day / regime scheduler). The scheduler (sched.py) then replays one-position-at-a-time
accounts from this bank, exactly as run_day does (signal skipped while i < free, free = exit + cool)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, fams
from apex import fastlab as FL

SPLIT = sys.argv[1] if len(sys.argv) > 1 else "found"
_orig = arena._price
_PC = {}


def _price_cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PC:
        _PC[k] = _orig(D, K, side, mode)
    return _PC[k]


arena._price = _price_cached


def feats(ctx, i):
    D, X = ctx["D"], ctx["X"]
    em = ctx["meta"].get("em") or np.nan
    fs = D["fs"]
    w = np.flatnonzero(np.isfinite(fs[: i + 1]))
    op = fs[w[0]] if len(w) else np.nan
    fw = np.asarray(D["fwd"][: i + 1], float)
    fw = fw[np.isfinite(fw)]
    rng = (fw.max() - fw.min()) if len(fw) else np.nan
    r1 = np.diff(fs[max(0, i - 900): i + 1]); r1 = r1[np.isfinite(r1)]
    rv = np.sqrt((r1 * r1).sum()) / X["em15"][i] if len(r1) and X["em15"][i] == X["em15"][i] else np.nan
    return dict(er1200=X["er1200"][i], er3600=X["er3600"][i], z60=X["mom3600"][i] / em, z20=X["mom1200"][i] / em,
                zop=(fs[i] - op) / em, drng=rng / em, rvr=rv, em=em)


def main():
    days = arena.sessions(SPLIT)
    rows = []; t0 = time.time(); errs = {}
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _PC.clear()
        for fname, f in fams.FAMS.items():
            try:
                sig = f(ctx) or []
            except Exception as e:
                errs[fname] = f"{type(e).__name__}: {e}"
                continue
            for i, side in sig:
                i = int(i)
                fe = None
                for xname, ex in fams.EXITS.items():
                    T = arena.run_day(ctx, [(i, side, fname, ex)])
                    if not T:
                        continue
                    t = T[0]
                    if fe is None:
                        fe = feats(ctx, i)
                    rows.append(dict(day=d, typ=typ, dte=int(ctx["D"]["dte"]), fam=fname, exit=xname, i=i, side=side, i_in=t["i_in"],
                                     i_out=t["i_out"], ret=t["ret"], peak=t["peak"], why=t["why"], price=t["price"], K=t["K"], **fe))
        if n % 10 == 0:
            print(f"{n+1}/{len(days)} {d} rows={len(rows)} {time.time()-t0:.0f}s", flush=True)
    B = pd.DataFrame(rows)
    B.to_parquet(os.path.join(HERE, f"bank_{SPLIT}.parquet"))
    print("errors:", errs)
    print("done", len(B), f"{time.time()-t0:.0f}s")
    print(B.groupby(["typ", "fam", "exit"]).ret.agg(["count", "mean"]).unstack("exit").round(2).to_string())


if __name__ == "__main__":
    main()
