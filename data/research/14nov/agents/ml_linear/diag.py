"""diagnostics on the found label table (normal days): in-sample vs out-of-fold, the fade rule through the same
simulation, and per-month correlations of the main features with the result (stability table)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import cv as C
import feats as FT

T = C.load("found")
DAYS = sorted(T.day.unique()); MONTHS = sorted(T.month.unique())
FEATS = C.BASE + C.DER


def show(name, tr):
    s = C.score(tr, DAYS)
    pm = [C.score(tr[tr.day.str[:7] == m], [d for d in DAYS if d[:7] == m])["day_sum"] if len(tr) else 0 for m in MONTHS]
    print(f"{name:50s} {json.dumps(s)} months {[float(x) for x in pm]}", flush=True)


# 1. in-sample (fit on all found, per block, q=0.08)
pce = np.full(len(T), np.nan); pse = np.full(len(T), np.nan); thr = {}
for b, (a, z) in C.BLOCKS.items():
    tb = T[(T.minute >= a) & (T.minute <= z)]
    X, y, side, meta = C.stack(tb, FEATS)
    keep = C.stable(X, y, meta.month.to_numpy(), cmin=0.02, allow=1)
    mdl = C.Ridge(50.0).fit(X[:, keep], y)
    p = mdl.predict(X[:, keep]); n = len(tb)
    pce[tb.index] = p[:n]; pse[tb.index] = p[n:]
    thr[b] = float(np.quantile(p, 0.92))
    print(b, "kept", [(FEATS[j], round(float(w), 2)) for j, w in zip(keep, mdl.w)])
show("IN-SAMPLE ridge q0.08", C.simulate(T, pce, pse, thr))

# 2. fade and momentum rules through the same simulation
for k, z in (("m15", 0.5), ("m30", 0.6), ("m60", 0.7), ("m15", 0.35), ("m30", 0.45)):
    v = T[k].to_numpy()
    show(f"fade {k} {z}", C.simulate(T, np.where(v <= -z, 1.0, -1.0), np.where(v >= z, 1.0, -1.0), {b: 0 for b in C.BLOCKS}))
    show(f"momo {k} {z}", C.simulate(T, np.where(v >= z, 1.0, -1.0), np.where(v <= -z, 1.0, -1.0), {b: 0 for b in C.BLOCKS}))

# 3. per-month correlation table, all blocks pooled and by block
X, y, side, meta = C.stack(T, FEATS)
rows = []
for j, f in enumerate(FEATS):
    r = dict(feat=f)
    for m in MONTHS:
        k = (meta.month.to_numpy() == m) & np.isfinite(X[:, j])
        r[m[5:]] = round(float(np.corrcoef(X[k, j], y[k])[0, 1]), 3)
    for b, (a, z) in C.BLOCKS.items():
        k = (meta.minute.to_numpy() >= a) & (meta.minute.to_numpy() <= z) & np.isfinite(X[:, j])
        r[b] = round(float(np.corrcoef(X[k, j], y[k])[0, 1]), 3)
    rows.append(r)
R = pd.DataFrame(rows)
with pd.option_context("display.width", 250):
    print(R.to_string(index=False))
# 4. base rates per month and block (mean ladder result of a random entry, CE and PE)
print(T.groupby("month")[["CE_ret", "PE_ret"]].mean().round(2).T.to_string())
T["blk"] = pd.cut(T.minute, [0, 44, 134, 254, 400], labels=list(C.BLOCKS))
print(T.groupby("blk")[["CE_ret", "PE_ret"]].mean().round(2).T.to_string())
