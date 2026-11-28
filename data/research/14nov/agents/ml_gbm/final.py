"""ml_gbm: freeze a config. Fits the scorer on ALL found-half normal sessions (the deliverable) and the walk-forward
scorers (each test month fitted on the found months before it), pickles them, and writes the two generator files.

    py -3.13 final.py NAME FS STYLE LAD TH [expiry]
"""
import os, sys, pickle
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import learn

GEN = '''"""ml_gbm generator {name} ({mode}): gradient-boosted scorer, inputs {fs}, style {style}, ladder {lad}, threshold {th} %.
See gbm_core.py (frozen = fitted on found-half normal sessions only)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gbm_core


def signals(ctx):
    return gbm_core.signals_for(ctx, "{name}", "{mode}")
'''


def _q(S, q):
    """threshold = the q-quantile of the scorer's own training scores (both sides), as learn.walk does."""
    if q is not None:
        S.th = float(np.quantile(np.r_[S.train_scores["CE"], S.train_scores["PE"]], q))
    return S


def main(name, fs, style, lad, th, expiry=False, months=("2026-07", "2026-08", "2026-09", "2026-10"), q=None, **kw):
    T = pd.read_parquet(os.path.join(HERE, "table_found.parquet"))
    if not expiry:
        T = T[T.expiry == 0]
    T = T.reset_index(drop=True); T["month"] = T.day.str[:7]
    keys = ["px"] + (["all"] if fs == "all" else [])
    B = dict(name=name, fs=fs, style=style, lad=lad, th=float(th), expiry=expiry, full={}, wf={k: {} for k in ("px", "all")})
    for k in keys:
        B["full"][k] = _q(learn.Scorer(fs=k, style=style, lad=lad, **kw).fit(T), q)
        for M in months:
            B["wf"][k][M] = _q(learn.Scorer(fs=k, style=style, lad=lad, **kw).fit(T[T.month < M]), q)
    if fs != "all":
        B["full"]["all"] = B["full"]["px"]; B["wf"]["all"] = B["wf"]["px"]
    pickle.dump(B, open(os.path.join(HERE, f"model_{name}.pkl"), "wb"))
    for mode in ("frozen", "wf"):
        fn = f"gen_{name}.py" if mode == "frozen" else f"gen_{name}_wf.py"
        open(os.path.join(HERE, fn), "w").write(GEN.format(name=name, mode=mode, fs=fs, style=style, lad=lad, th=th))
    print("saved", name)


if __name__ == "__main__":
    a = sys.argv[1:]
    th = a[4]
    q = float(th[1:]) if th.startswith("q") else None
    main(a[0], a[1], a[2], a[3], 0.0 if q is not None else float(th), expiry=len(a) > 5 and a[5] == "expiry", q=q)
    B = __import__("pickle").load(open(os.path.join(HERE, f"model_{a[0]}.pkl"), "rb"))
    print({k: round(getattr(S, "th", B["th"]), 3) for k, S in B["full"].items()}, {m: round(getattr(S, "th", B["th"]), 3) for m, S in B["wf"]["px"].items()})
