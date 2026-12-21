"""16 Dec: does the mem_brk BOOK (apex/engine/council/mem_brk.py + the nightly fall_levels.json) take, on the recorded
days, the trades the study counted? Each day's per-second option file is fed to the real Strategy class through a
LiveDay; bought at the ask one second after its BUY, the strategy's own SELL filled at that second's bid.
Compared with research/setups16dec/out/tape_s1_close.parquet (fresh, top crossed, first 5 minutes, 5x volume).
Reads research files only; writes nothing under data/.   py -3.13 research/setups16dec/book_check.py <levels.json>"""
import os, sys, json, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "conductor"))
from apex.engine.council import LiveDay, mem_brk as MB
import fall_levels as FLV
SRC = FLV.SRC; LV = sys.argv[1]; NS = 22500
T = pd.read_parquet(os.path.join(ROOT, "research", "setups16dec", "out", "tape_s1_close.parquet"))
T = T[(T.k == 1.0) & (T.age == 1) & (T.s < 300) & (T.vol_x >= 5)]
class S(MB.Strategy): PATH = LV
days = sorted(f[4:14] for f in os.listdir(SRC) if f.startswith("opt_")); rows = []
for d in days:
    z = np.load(os.path.join(SRC, f"opt_{d}.npz"), allow_pickle=True); K = z["K"].astype(float); exp = str(z["expiry"])
    ltp = FLV._ff(z["ltp"][:NS].astype(float)); bid = FLV._ff(z["bid"][:NS].astype(float)); ask = FLV._ff(z["ask"][:NS].astype(float)); ttq = FLV._ff(z["ttq"][:NS].astype(float))
    C, P = ltp[:, :, 0], ltp[:, :, 1]; df = np.abs(C - P); ok = np.isfinite(df).any(axis=1); F = np.full(NS, np.nan)
    j = np.argmin(np.where(np.isfinite(df), df, np.inf)[ok], axis=1); r = np.where(ok)[0]; F[r] = K[j] + C[r, j] - P[r, j]; F = pd.Series(F).ffill().bfill().values
    D = LiveDay(d, exp); n = 0
    for jj, k in enumerate(K):
        for r_, rr in ((0, "CE"), (1, "PE")):
            if n >= D.ltp.shape[1]: break
            D.col[(int(k), rr)] = n
            D.ltp[:NS, n], D.bid[:NS, n], D.ask[:NS, n], D.ttq[:NS, n] = ltp[:, jj, r_], bid[:, jj, r_], ask[:, jj, r_], ttq[:, jj, r_]
            D.delta[:NS, n] = np.clip(0.5 + ((F - k) if r_ == 0 else (k - F)) / 1000.0, 0.02, 0.98) * (1 if r_ == 0 else -1); n += 1
    s = S(); pos = None; tr = None
    for i in range(NS):
        a = s.on_second(i, D, pos)
        if a and a[0] == "BUY" and pos is None:
            jn = D.col[(a[1], a[2])]; e = next((float(D.ask[x, jn]) for x in range(i + 1, i + 6) if np.isfinite(D.ask[x, jn])), None)
            if e is None: continue
            pos = {"j": jn, "entry": e, "i_in": i + 1, "peak_bid": e, "st": {}}; tr = dict(day=d, i=i, strike=a[1], rr=a[2], entry=e, why=a[3])
        elif pos is not None:
            b = float(D.bid[i, pos["j"]])
            if b == b: pos["peak_bid"] = max(pos["peak_bid"], b)
            if a and a[0] == "SELL":
                tr.update(ret=round(100 * (b / pos["entry"] - 1), 2), mins=round((i - pos["i_in"]) / 60, 1), out=a[1].split(":")[0].replace("MEMORY BREAK ", "")); pos = None
    if tr and "ret" not in tr: tr.update(ret=round(100 * (float(D.bid[NS - 1, pos["j"]]) / pos["entry"] - 1), 2), mins=None, out="end")
    t = T[T.day == d]; same = t[(t.strike == (tr or {}).get("strike")) & (t.right == (tr or {}).get("rr"))]
    if tr or len(t):
        rows.append(dict(day=d, book=(f"{tr['rr']} {tr['strike']} at {tr['i']//60}:{tr['i']%60:02d} in {tr['entry']:.1f} -> {tr['ret']:+.1f}% ({tr['out']}, {tr['mins']} min)" if tr else "no trade: " + str((s.log or [(0, 0, 0, s.why)])[-1][3])),
                         study=f"{len(t)} contracts {'/'.join(sorted(t.right.unique()))}" if len(t) else "none", study_same=(f"{same.X1.iloc[0]:+.1f}%" if len(same) else "-"), ret=(tr or {}).get("ret")))
R = pd.DataFrame(rows); pd.set_option("display.width", 250, "display.max_colwidth", 90); print(R.drop(columns="ret").to_string(index=False))
x = R.ret.dropna(); print(f"\nbook: {len(x)} trades on {len(days)} recorded days | lost {(x <= 0).sum()} won {(x > 0).sum()} | sum {x.sum():+.1f} % | average {x.mean():+.2f} % | compounded all-in x{np.prod(1 + x / 100):.3f}")
