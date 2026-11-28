"""ml_gbm round 1b: (a) out-of-sample skill of the walk-forward scorers (Spearman of score vs result, top-decile result
vs the month's blind buy), (b) a SMALL-input tree on the stretch inputs that the four-year fades use (a learned fade:
moves over 5-60 min, place in the day and the opening range, range, efficiency, time of day), shallow and heavily
regularised, both ladders.        py -3.13 learn2.py"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import learn

STRETCH_S = ["m5", "m15", "m30", "m60", "dpos", "from_open"]
STRETCH_P = [("dhi", "dlo"), ("or_up", "or_dn")]
STRETCH_U = ["minute", "rng60", "er20", "drng", "dte"]
_cols0, _mirror0 = learn.cols, learn.mirror


def cols(fs):
    if fs == "stretch":
        return STRETCH_S + [a for p in STRETCH_P for a in p] + STRETCH_U
    return _cols0(fs)


def mirror(F, fs):
    if fs != "stretch":
        return _mirror0(F, fs)
    G = F.copy()
    for c in STRETCH_S:
        G[c] = -F[c]
    for a, b in STRETCH_P:
        G[a], G[b] = -F[b], -F[a]
    return G


learn.cols, learn.mirror = cols, mirror


def skill(T, kw, months=("2026-07", "2026-08", "2026-09", "2026-10")):
    T = T.copy(); T["month"] = T.day.str[:7]
    out = []
    for M in months:
        tr, te = T[T.month < M], T[T.month == M]
        S = learn.Scorer(**kw).fit(tr)
        sc = S.score(te)
        lad = kw["lad"]
        s = np.r_[sc["CE"], sc["PE"]]; y = np.r_[te[f"y_CE_{lad}"], te[f"y_PE_{lad}"]]
        ok = np.isfinite(y)
        s, y = s[ok], y[ok]
        rho = pd.Series(s).corr(pd.Series(y), method="spearman")
        top = y[s >= np.quantile(s, 0.9)].mean()
        out.append(dict(month=M, rho=round(rho, 3), top10=round(top, 2), base=round(y.mean(), 2), lift=round(top - y.mean(), 2)))
    return pd.DataFrame(out)


if __name__ == "__main__":
    import arena
    t0 = time.time()
    T = pd.read_parquet(os.path.join(HERE, "table_found.parquet"))
    T = T[T.expiry == 0].reset_index(drop=True)
    print("(a) out-of-sample skill, test months Jul-Oct")
    sk = []
    for kw in (dict(fs="px", style="sym", lad="def"), dict(fs="all", style="sym", lad="def"), dict(fs="px", style="sym", lad="short"),
               dict(fs="all", style="sym", lad="short"), dict(fs="stretch", style="sym", lad="def", max_depth=2, min_samples_leaf=800, max_iter=100),
               dict(fs="stretch", style="sym", lad="short", max_depth=2, min_samples_leaf=800, max_iter=100)):
        S = skill(T, kw)
        S.insert(0, "cfg", f"{kw['fs']}/{kw['lad']}")
        sk.append(S)
        print(S.to_string(index=False), f"  mean rho {S.rho.mean():+.3f} lift {S.lift.mean():+.2f}  {time.time() - t0:.0f}s", flush=True)
    SK = pd.concat(sk, ignore_index=True); SK.to_csv(os.path.join(HERE, "oos_skill.csv"), index=False)
    print("(b) learned fade (stretch inputs), walk-forward trading")
    rows = []
    for lad in ("def", "short"):
        kw = dict(fs="stretch", style="sym", lad=lad, max_depth=2, min_samples_leaf=800, max_iter=100)
        R, days = learn.walk(T, kw, ths=(0.0, 1.0, 2.0), qs=(0.9, 0.95, 0.98))
        for k, Tr in R.items():
            rows.append(dict(fs="stretch", style="sym", lad=lad, th=f"{k[0]}{k[1]}", **learn.stats(Tr, days)))
    W = pd.DataFrame(rows)
    W.to_csv(os.path.join(HERE, "walk_forward_stretch.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(W.to_string(index=False))
    arena.record("ml_gbm", "walk-forward stretch-input trees (label sim, found half Jul-Oct)", W.drop(columns=["months"]),
                 note=f"{len(W)} rows = 2 ladders x 6 thresholds; label-table sim with arena pricing; not arena.evaluate")
    arena.record("ml_gbm", "out-of-sample skill (Spearman, top decile)", SK, note="diagnostic, 6 configs x 4 test months")
    print(f"{time.time() - t0:.0f}s")
