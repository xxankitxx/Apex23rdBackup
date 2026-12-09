"""5 Dec: the 5-day AVWAP lead (avwap.py) on REAL option one-minute bars: the leader's pattern on every non-expiry
session with real bars before the recorded window (the pub6 bench: same signals, real prices against the model option).
Bands fixed from the four-year table before this was run: 0-10, 0-20, 0-40 points beside the supportive AVWAP
(call above the AVWAP from the 5-day low, put below the AVWAP from the 5-day high), more than 40 beyond it, wrong side.
    py -3.13 research/tapes3dec/avwap_real.py"""
import os, sys
ROOT = r"D:\ApexOptions"
for p in (ROOT, os.path.join(ROOT, "research", "published"), os.path.join(ROOT, "research", "tapes3dec"), os.path.join(ROOT, "data", "research", "14nov", "work")):
    sys.path.insert(0, p)
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import h4, lab1, pub1 as P1, avwap as A

ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
tape = A.Tape([(D["day"], D["h"].astype(float), D["l"].astype(float), D["c"].astype(float), D["v"].astype(float)) for D in h4.load()])
O = pd.read_parquet(os.path.join(P1.W, "h1", "opt.parquet"), columns=["day"]); optdays = set(O.day); del O
C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
pat = {d: [(int(r.b_in) - 1, r.side, "pat") for r in g.itertuples()] for d, g in C.groupby("day")}
ot = lab1._tab("opt"); groups = {d: g for d, g in ot.groupby("day")}
T = {"real": [], "model": []}
for D in ALL:
    d = D["day"]
    if D["dte0"] or d not in optdays or d not in pat:
        continue
    lab1._C["opt"] = groups[d]
    Dr = lab1.load_day(d, exp=D["expiry"], dte=D["dte"], vix=D["vix"], with_opt=True)
    if Dr["opt"] is None:
        continue
    for k, tr in (("real", lab1.run(Dr, pat[d], model=False)), ("model", lab1.run(D, pat[d], model=True))):
        T[k] += [dict(day=d, b=int(t["b_in"]), side=t["side"], ret=float(t["ret"])) for t in tr]
lab1._C["opt"] = ot
L = []
for k in ("real", "model"):
    X = A.tag(T[k], tape); X.to_parquet(os.path.join(A.OUT, f"avwap_{k}bars.parquet"))
    ds = sorted(X.day.unique()); m = ds[len(ds) // 2]
    L.append(f"THE LEADER'S PATTERN, {'REAL option bars' if k == 'real' else 'model option, same sessions'}: {len(ds)} normal sessions {ds[0]} to {ds[-1]} (halves split at {m})")
    L.append(f"{'entry against the 5-day AVWAP':34s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'per trade':>9s} {'day sum':>9s} {'1st half':>9s} {'2nd half':>9s} {'lost 1st':>8s} {'lost 2nd':>8s}")
    for name, f in (("all trades", lambda x: x.ret == x.ret), ("within 10 points beside it", lambda x: (x.gap_s >= 0) & (x.gap_s <= 10)),
                    ("within 20 points", lambda x: (x.gap_s >= 0) & (x.gap_s <= 20)), ("within 40 points", lambda x: (x.gap_s >= 0) & (x.gap_s <= 40)),
                    ("more than 40 points beyond it", lambda x: x.gap_s > 40), ("on the wrong side of it", lambda x: x.gap_s < 0),
                    ("day anchors: within 20 points", lambda x: (x.gap_d >= 0) & (x.gap_d <= 20))):
        x = X[f(X)]
        if not len(x):
            L.append(f"{name:34s} {0:6d}"); continue
        dp = x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
        a, b = x[x.day < m], x[x.day >= m]
        lo = lambda z: 100 * (z.ret <= 0).mean() if len(z) else float("nan")
        L.append(f"{name:34s} {len(x):6d} {int((x.ret <= 0).sum()):6d} {lo(x):4.0f}% {x.ret.mean():+8.2f}% {dp.sum():+9.1f} {dp[dp.index < m].sum():+9.1f} {dp[dp.index >= m].sum():+9.1f} {lo(a):7.0f}% {lo(b):7.0f}%")
    L.append("")
txt = "\n".join(L); print(txt)
open(os.path.join(A.OUT, "avwap_real.txt"), "w", encoding="utf-8").write(txt + "\n")
