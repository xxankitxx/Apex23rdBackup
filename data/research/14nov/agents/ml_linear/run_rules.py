"""leave-one-month-out CV of the small rule lists (per time-of-day block) inside found.
Usage: py -3.13 run_rules.py [expiry]"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import cv as C
from run_cv import T, DAYS, MONTHS, FEATS, show


def oof_rules(blocks=None, feats=FEATS, **kw):
    blocks = blocks or list(C.BLOCKS)
    pce = np.full(len(T), -np.inf); pse = np.full(len(T), -np.inf)
    learned = {}
    for m in MONTHS:
        for b in blocks:
            a, z = C.BLOCKS[b]
            inb = (T.minute >= a) & (T.minute <= z)
            tr = T[inb & (T.month != m)]; te = T[inb & (T.month == m)]
            if not len(te):
                continue
            X, y, side, meta = C.stack(tr, feats)
            rules = C.rule_fit(X, y, meta.month.to_numpy(), **kw)
            learned[(m, b)] = [dict(conds=[(feats[j], op, round(t, 3)) for j, op, t in r["conds"]], worst=round(r["worst"], 2),
                                    mean=round(r["mean"], 2), n=r["n"]) for r in rules]
            Xe, _, _, _ = C.stack(te, feats)
            pe = C.rule_predict(Xe, rules)
            n = len(te)
            pce[te.index] = pe[:n]; pse[te.index] = pe[n:]
    trs = []
    for m in MONTHS:
        k = (T.month == m).to_numpy()
        trs.append(C.simulate(T[k], pce[k], pse[k], {b: 0.0 for b in C.BLOCKS}))
    return pd.concat(trs, ignore_index=True), learned


if __name__ == "__main__":
    t0 = time.time()
    for kw in (dict(depth=1, n_rules=1), dict(depth=2, n_rules=1), dict(depth=2, n_rules=2), dict(depth=2, n_rules=3, ps=(0.7, 0.85, 0.95))):
        tr, learned = oof_rules(**kw)
        show(f"rules {kw}", tr)
        for b in C.BLOCKS:
            sub = tr[(tr.minute >= C.BLOCKS[b][0]) & (tr.minute <= C.BLOCKS[b][1])]
            show(f"   block {b}", sub)
    # the rules learned on the last fold, for reading
    for k, v in list(learned.items())[-4:]:
        print(k, v)
    print("elapsed", round(time.time() - t0, 1))
