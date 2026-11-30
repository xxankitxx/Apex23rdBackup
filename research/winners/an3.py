"""1 Dec: two more ways to look for what winners share. Reads out/src.pkl and out/wide.pkl, writes out/an3.txt.

  D. all the entry facts together: a model fitted on 25 days and asked about the 26th, each day in turn. If the facts
     hold anything jointly that no single one shows, this finds it; 0.50 means nothing.
  E. "wings": a trade whose option was up +40 % or more within the next hour, whatever the book did. Which entry fact
     marks those, and on which days and hours do they sit.

    py -3.13 research/winners/an3.py"""
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from an1 import auc                                                       # noqa: E402

OUT = os.path.join(HERE, "out")
RNG = np.random.default_rng(1)


def matrix(T, min_cov=0.85):
    names = sorted({k for t in T for k in t["facts"]})
    X, keep = [], []
    for k in names:
        if k.split(".")[-1] in ("pbx", "origin", "ext_px", "fut_ltp", "fut_mid", "px", "res", "sup", "entry", "premium",
                                "or_hi", "or_lo", "stop", "hi", "lo") or "wall_" in k:
            continue                                                      # price LEVELS: they only say which month it was
        v = np.array([t["facts"].get(k, np.nan) for t in T], float)
        if k.startswith("adv.") or "=" in k:
            v = np.where(np.isfinite(v), v, 0.0)
        if np.isfinite(v).mean() < min_cov or np.nanstd(v) == 0:
            continue
        X.append(np.where(np.isfinite(v), v, np.nanmedian(v))); keep.append(k)
    return np.array(X).T, keep


def lodo(X, y, days, make):
    p = np.full(len(y), np.nan)
    for d in sorted(set(days)):
        te = days == d; tr = ~te
        if y[tr].sum() < 5 or (~y[tr]).sum() < 5:
            continue
        m = make(); m.fit(X[tr], y[tr])
        p[te] = m.predict_proba(X[te])[:, 1]
    ok = np.isfinite(p)
    return auc(p[ok], y[ok]), p


def main():
    from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    src = pickle.load(open(os.path.join(OUT, "src.pkl"), "rb"))
    wide = pickle.load(open(os.path.join(OUT, "wide.pkl"), "rb"))
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    models = {
        "logistic (strong shrinkage)": lambda: make_pipeline(StandardScaler(), LogisticRegression(C=0.02, max_iter=2000)),
        "random forest": lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=2),
        "boosted trees": lambda: GradientBoostingClassifier(n_estimators=120, max_depth=2, learning_rate=0.05, subsample=0.7, random_state=0),
    }
    P("=== D. ALL ENTRY FACTS TOGETHER, each day predicted from the other days (0.50 = nothing) ===")
    sets = (("pullback book, 80 trades", [t for t in src if t["book"] == "apex_edge"]),
            ("both live books, 111 trades", src),
            ("every book's distinct pullback entries", [t for t in wide if t["ep_type"] == "SPOT-PULLBACK"]),
            ("every book's distinct opening-range entries", [t for t in wide if t["ep_type"] == "ORB"]))
    for name, T in sets:
        if len(T) < 60:
            continue
        X, keep = matrix(T); y = np.array([t["ret"] > 0 for t in T]); days = np.array([t["day"] for t in T])
        P(f"\n{name}: {len(T)} trades on {len(set(days))} days, {X.shape[1]} facts (price levels left out)")
        for mn, mk in models.items():
            a, _ = lodo(X, y, days, mk)
            # chance: the same with whole days' outcomes shuffled among the trades
            null = []
            for _ in range(12 if len(T) < 300 else 5):
                yy = y[RNG.permutation(len(y))]
                null.append(lodo(X, yy, days, mk)[0])
            P(f"    {mn:28s} {a:.3f}   (shuffled outcomes give {np.mean(null):.3f}, highest {np.max(null):.3f})")
    P("\n=== E. WINGS: the option was up +40 % or more within an hour of entry ===")
    for name, T in (("pullback book", [t for t in src if t["book"] == "apex_edge" and t["follow"]]),
                    ("both live books", [t for t in src if t["follow"]])):
        w = np.array([(t["follow"]["t_up40"] is not None and t["follow"]["t_up40"] <= 3600) for t in T])
        days = np.array([t["day"] for t in T])
        P(f"\n{name}: {len(T)} trades, {int(w.sum())} with wings, on {len(set(days[w]))} of {len(set(days))} days")
        byday = {}
        for t, ww in zip(T, w):
            byday.setdefault(t["day"], [0, 0]); byday[t["day"]][0] += int(ww); byday[t["day"]][1] += 1
        P("    days with wings: " + ", ".join(f"{d[5:]} {a}/{b}" for d, (a, b) in sorted(byday.items()) if a))
        hrs = np.array([int(t["time_in"][:2]) for t in T])
        P("    by hour of entry: " + ", ".join(f"{h}h {int(w[hrs == h].sum())}/{int((hrs == h).sum())}" for h in sorted(set(hrs))))
        won = np.array([t["ret"] > 0 for t in T])
        P(f"    of the wings, the book itself won {int((w & won).sum())} and lost {int((w & ~won).sum())}; "
          f"stopped first and winged later: {sum(1 for t, ww in zip(T, w) if ww and t['reason'] == 'STOP')}")
        X, keep = matrix(T)
        a = np.array([auc(X[:, i], w) for i in range(X.shape[1])])
        best = []
        for _ in range(300):
            ww = w[RNG.permutation(len(w))]
            best.append(np.nanmax(np.abs(np.array([auc(X[:, i], ww) for i in range(X.shape[1])]) - 0.5)))
        thr = float(np.quantile(best, 0.95))
        P(f"    best single facts (luck alone reaches {0.5 + thr:.3f} once in 20):")
        for i in np.argsort(-np.abs(a - 0.5))[:10]:
            P(f"      {keep[i]:30s} {a[i]:.3f}  wings' middle {np.median(X[w, i]):10.3f}  others' {np.median(X[~w, i]):10.3f}  "
              f"{'BEYOND LUCK' if abs(a[i] - 0.5) > thr else ''}")
    open(os.path.join(OUT, "an3.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
