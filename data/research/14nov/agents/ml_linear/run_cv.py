"""leave-one-month-out CV grid inside found (normal days). Prints OOF scores per config and per block.
Usage: py -3.13 run_cv.py [expiry]"""
import os, sys, json, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import cv as C

EXPIRY = len(sys.argv) > 1 and sys.argv[1] == "expiry"
T = C.load("found", expiry=EXPIRY)
DAYS = sorted(T.day.unique())
MONTHS = sorted(T.month.unique())
print("days", len(DAYS), "months", MONTHS, "rows", len(T))
FEATS = C.BASE + C.DER


def oof(model="ridge", alpha=50.0, cmin=0.02, allow=1, q=0.05, blocks=None, feats=FEATS, target="ret"):
    blocks = blocks or list(C.BLOCKS)
    pce = np.full(len(T), np.nan); pse = np.full(len(T), np.nan)
    thr_by_month = {}
    kept = {}
    for m in MONTHS:
        thr = {}
        for b in blocks:
            a, z = C.BLOCKS[b]
            inb = (T.minute >= a) & (T.minute <= z)
            tr = T[inb & (T.month != m)]; te = T[inb & (T.month == m)]
            if not len(te):
                continue
            X, y, side, meta = C.stack(tr, feats)
            if target != "ret":
                y = np.r_[tr[target].to_numpy(), -tr[target].to_numpy()]
            keep = C.stable(X, y, meta.month.to_numpy(), cmin=cmin, allow=allow)
            kept[(m, b)] = [feats[j] for j in keep]
            if not keep:
                continue
            mdl = (C.Ridge(alpha) if model == "ridge" else C.Logit(alpha)).fit(X[:, keep], y)
            ptr = mdl.predict(X[:, keep])
            thr[b] = float(np.quantile(ptr[np.isfinite(ptr)], 1 - q))
            Xe, _, _, _ = C.stack(te, feats)
            pe = mdl.predict(Xe[:, keep])
            n = len(te)
            pce[te.index] = pe[:n]; pse[te.index] = pe[n:]
        thr_by_month[m] = thr
    # simulate month by month with that month's thresholds
    trs = []
    for m in MONTHS:
        k = (T.month == m).to_numpy()
        trs.append(C.simulate(T[k], pce[k], pse[k], thr_by_month[m]))
    tr = pd.concat(trs, ignore_index=True)
    return tr, kept


def show(name, tr):
    s = C.score(tr, DAYS)
    pm = {m: C.score(tr[tr.day.str[:7] == m], [d for d in DAYS if d[:7] == m])["day_sum"] if len(tr) else 0 for m in MONTHS}
    print(f"{name:55s} {json.dumps(s)}  months {list(pm.values())}", flush=True)
    return s


if __name__ == "__main__":
    t0 = time.time()
    res = []
    # baseline: always in the market at every free minute (all blocks)
    tr = C.simulate(T, np.where(T.CE_ret.notna(), 1.0, np.nan), np.zeros(len(T)), {b: 0.5 for b in C.BLOCKS})
    show("base: always CE when flat", tr)
    tr = C.simulate(T, np.zeros(len(T)), np.where(T.PE_ret.notna(), 1.0, np.nan), {b: 0.5 for b in C.BLOCKS})
    show("base: always PE when flat", tr)
    for b in C.BLOCKS:
        for q in (0.05, 0.15):
            tr, kept = oof(blocks=[b], q=q)
            s = show(f"ridge a50 c.02 {b} q{q}", tr)
            res.append(dict(cfg=f"ridge {b} q{q}", **s))
    for model, alpha in (("ridge", 50.0), ("ridge", 2000.0), ("logit", 1.0)):
        for cmin in (0.01, 0.03):
            for q in (0.03, 0.08, 0.2):
                tr, kept = oof(model=model, alpha=alpha, cmin=cmin, q=q)
                s = show(f"{model} a{alpha} c{cmin} all-blocks q{q}", tr)
                res.append(dict(cfg=f"{model} a{alpha} c{cmin} q{q}", **s))
    for tgt in ("fw30", "fw15", "fw60"):
        for q in (0.05, 0.15):
            tr, kept = oof(target=tgt, q=q)
            s = show(f"ridge target {tgt} all-blocks q{q}", tr)
            res.append(dict(cfg=f"ridge {tgt} q{q}", **s))
    tr, kept = oof(q=0.08)
    from collections import Counter
    cnt = Counter(f for v in kept.values() for f in v)
    print("features kept (month,block folds):", cnt.most_common(40))
    pd.DataFrame(res).to_csv(os.path.join(C.HERE, f"cv_grid{'_exp' if EXPIRY else ''}.csv"), index=False)
    print("elapsed", round(time.time() - t0, 1))
