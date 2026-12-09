"""7 Dec: fit and check the win-probability model of apex/engine/revprob.py on the tapes (grid.parquet).
Rows: every no-reason row (every 5th minute, two strikes a side) and every event minute (weight 0.25, they repeat).
Check: every day left out in turn (33 fits); Brier score and log loss on the left-out day against (a) the side's plain
rate and (b) the first-passage formula alone, for no-reason rows and for first-flag events separately; reliability
table from those left-out predictions. Band: 200 refits on resampled days. Writes data/learning/premium_prob.json."""
import os, sys, json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT)
from sklearn.linear_model import LogisticRegression
from apex import config, fsutil
from apex.engine import revprob as RP
OUT = os.path.join(ROOT, "research", "reprice7dec", "out")
R = pd.read_parquet(os.path.join(OUT, "grid.parquet"))
R = R[(R.src == "base") | (R.extra >= np.maximum(1.5, 0.015 * R.p1))].reset_index(drop=True)
Y = {"win5": R.u5 < R.d5, "lose5": R.d5 < R.u5, "win10": R.u10 < R.d10, "lose10": R.d10 < R.u10}
fe = []
for r in R.itertuples():
    ev = r.src != "base"
    fe.append(RP.features(r.side, r.p1, r.spread, r.F, r.strike, r.T, r.rv30, r.m, r.dte, r.src,
                          r.rng if ev else None, r.extra if ev else None, r.vol if ev else None, r.basis if ev else None))
ok = np.array([f is not None for f in fe])
print("rows", len(R), "priceable", int(ok.sum()), flush=True)
R = R[ok].reset_index(drop=True); fe = [f for f in fe if f is not None]; Y = {k: v[ok].values.astype(int) for k, v in Y.items()}
days = sorted(R.day.unique()); dcode = R.day.map({d: i for i, d in enumerate(days)}).values
wt = np.where(R.src == "base", 1.0, 0.25)
# first-flag events (what a new card is): first minute per day, side, kind after 10 minutes without one
E = R[R.src != "base"].sort_values(["src", "day", "side", "m", "extra"], ascending=[True, True, True, True, False]).drop_duplicates(["src", "day", "side", "m"])
prev = E.groupby(["src", "day", "side"]).m.shift(1)
first = np.zeros(len(R), bool); first[E[prev.isna() | (E.m - prev > 10)].index.values] = True
isb = (R.src == "base").values

def fit(X, y, w, C):
    mean, sd = X.mean(0), X.std(0); sd[sd < 1e-9] = 1.0
    m = LogisticRegression(C=C, max_iter=500).fit((X - mean) / sd, y, sample_weight=w)
    return mean, sd, np.r_[m.intercept_, m.coef_[0]]
def pred(X, mean, sd, coef):
    return 1.0 / (1.0 + np.exp(-(np.c_[np.ones(len(X)), (X - mean) / sd] @ coef)))
brier = lambda p, y: float(np.mean((p - y) ** 2))
ll = lambda p, y: float(-np.mean(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1))))
BINS = [0, .15, .25, .35, .45, .55, .65, .75, 1.0001]
model = {"ok": True, "feats": list(RP.FEATS), "days": len(days), "from": days[0], "to": days[-1], "hold_min": RP.HOLD_MIN, "targets": {}}
L = [f"{len(days)} taped days {days[0]} to {days[-1]}; rows {len(R)} (no-reason {int(isb.sum())}, event minutes {int((~isb).sum())}, first-flag events {int(first.sum())})", ""]
rng = np.random.default_rng(11)
for t in RP.TARGETS:
    X = np.array([[f[t][k] for k in RP.FEATS] for f in fe]); y = Y[t]; st = np.array([f[t]["struct"] for f in fe])
    best = None
    for C in (0.01, 0.03, 0.1, 0.3, 1.0):
        cv = np.zeros(len(y))
        for d in range(len(days)):
            te = dcode == d
            cv[te] = pred(X[te], *fit(X[~te], y[~te], wt[~te], C))
        s = ll(cv[isb | first], y[isb | first])
        if best is None or s < best[0]: best = (s, C, cv)
    _, C, cv = best
    # (7 Dec: a further monotone step, isotonic regression on the left-out predictions, was tried and made the left-out
    #  Brier score worse on all four targets, so it is not used. Instead the model only speaks inside the range where
    #  it was checked 300+ times: p_min / p_max below.)
    const = np.zeros(len(y))                                   # the plain rate of that side and kind of row, from the other days
    for d in range(len(days)):
        te = dcode == d
        for side in ("CE", "PE"):
            for grp in (isb, ~isb):
                k = (R.side == side).values & grp
                const[te & k] = y[~te & k].mean()
    L.append(f"===== {t}  (C={C}) =====")
    for nm, k in (("no-reason rows", isb), ("first-flag events", first), ("first-flag sat-still", first & (R.src == "sat").values), ("first-flag came-back", first & (R.src == "away").values)):
        L.append(f"  {nm:22s} n={int(k.sum()):5d} happened {100*y[k].mean():5.1f}%  model said {100*cv[k].mean():5.1f}%  | Brier: model {brier(cv[k], y[k]):.4f}  plain rate {brier(const[k], y[k]):.4f}  formula alone {brier(st[k], y[k]):.4f}"
                 f"  | log loss: model {ll(cv[k], y[k]):.4f}  plain {ll(const[k], y[k]):.4f}  formula {ll(st[k], y[k]):.4f}")
    rel = []
    L.append("  reliability, left-out days (all no-reason rows and first-flag events):       and first-flag events alone")
    k = isb | first
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        a = k & (cv >= lo) & (cv < hi); b = first & (cv >= lo) & (cv < hi)
        if a.sum():
            rel.append(dict(lo=lo, hi=min(hi, 1.0), n=int(a.sum()), said=float(cv[a].mean()), happened=float(y[a].mean()),
                            ev_n=int(b.sum()), ev_happened=float(y[b].mean()) if b.sum() else None))
            L.append(f"    said {100*lo:3.0f}-{100*min(hi,1):3.0f}%: n={int(a.sum()):5d} said {100*cv[a].mean():5.1f}% happened {100*y[a].mean():5.1f}%" +
                     (f"      | events n={int(b.sum()):4d} said {100*cv[b].mean():5.1f}% happened {100*y[b].mean():5.1f}%" if b.sum() else ""))
    mean, sd, coef = fit(X, y, wt, C)
    boot = []
    for _ in range(200):
        dd = rng.integers(0, len(days), len(days)); idx = np.concatenate([np.flatnonzero(dcode == d) for d in dd])
        m2 = LogisticRegression(C=C, max_iter=500).fit((X[idx] - mean) / sd, y[idx], sample_weight=wt[idx])
        boot.append(np.r_[m2.intercept_, m2.coef_[0]].tolist())
    bs = np.array(boot)
    L.append("  weights (per standard deviation of each input; 90 % band from resampled days):")
    for i, nm in enumerate(("intercept",) + RP.FEATS):
        lo, hi = np.quantile(bs[:, i], [.05, .95])
        L.append(f"    {nm:11s} {coef[i]:+.3f}  ({lo:+.3f} to {hi:+.3f}){'' if lo * hi > 0 or i == 0 else '   band crosses zero'}")
    model["targets"][t] = dict(C=C, mean=mean.tolist(), sd=sd.tolist(), coef=coef.tolist(), boot=boot, reliability=rel,
                               p_min=min(r["lo"] for r in rel if r["n"] >= 300), p_max=max(r["hi"] for r in rel if r["n"] >= 300),
                               cv=dict(n_events=int(first.sum()), brier_model=brier(cv[first], y[first]), brier_plain=brier(const[first], y[first]),
                                       brier_formula=brier(st[first], y[first]), happened=float(y[first].mean()), said=float(cv[first].mean())))
    L.append("")
path = os.path.join(config.LEARN_DIR, "premium_prob.json")
with open(path + ".tmp", "w", encoding="utf-8") as f:
    json.dump(model, f)
fsutil.replace(path + ".tmp", path)
txt = "\n".join(L); open(os.path.join(OUT, "prob_fit.txt"), "w", encoding="utf-8").write(txt); print(txt)
