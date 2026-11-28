"""Pass 1 (FOUND split only): per session and per minute decision second i = 60m+59, causal features and the
option result of buying CE / PE at i under a few exit ladders, priced exactly as arena.run_day prices (real-IV).
Used only to explore the trend-day / range-day idea on the tuning half; official numbers come from arena.evaluate."""
import sys, time
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, r'D:\ApexOptions')
import numpy as np, pandas as pd
import arena
from apex import fastlab as FL

OUT = r'D:\ApexOptions\data\research\14nov\agents\trend_day\labels_found.parquet'
MC = ["f_vwap_d", "hw_brd15", "hw_mv15", "hw_brd5", "hw_mv5", "sis_ban15", "sis_fin15", "f_er20", "o_pcr", "o_skew", "o_iv5", "o_iv15",
      "o_oi_call15", "o_oi_put15", "o_vol_pace", "hw_bank_x15"]


def ladders(base):
    if base is arena.EXP:
        return {"L0": base, "L1": dict(base, hold=1800), "L2": dict(base, trail=40.0, hold=3600)}
    return {"L0": base, "L1": dict(base, trail=25.0, hold=1800), "L2": dict(base, trail=60.0, hold=10800), "L3": dict(base, tp=0.30, hold=2700)}


rows = []
t0 = time.time()
days = arena.sessions("found")
for n, day in enumerate(days):
    ctx = arena.context(day)
    if ctx is None:
        continue
    D, X, M, meta = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
    exp = bool(D["dte0"])
    if exp and not arena.has_wx(day):
        continue
    base = arena.EXP if exp else arena.NORM
    LD = ladders(base)
    fs = D["fs"]
    ff = pd.Series(fs).ffill().to_numpy()
    valid = np.isfinite(ff)
    first = int(np.argmax(valid))
    op = ff[first]
    hi = np.fmax.accumulate(np.where(valid, ff, -np.inf)); lo = np.fmin.accumulate(np.where(valid, ff, np.inf))
    cs = np.cumsum(np.where(valid, ff, 0.0)); cn = np.cumsum(valid)
    twap = cs / np.maximum(cn, 1)
    em = float(meta["em"] or np.nan)
    Mi = None
    if M is not None:
        Mi = M.set_index("i")
    cache = {}
    for m in range(5, 345):
        i = 60 * m + 59
        if i < base["t0"] or i > base["t1"] or not valid[i]:
            continue
        r = dict(day=day, m=m, i=i, exp=exp, dte=int(D["dte"]), em=em, f=ff[i], op=op, hi=hi[i], lo=lo[i], twap=twap[i],
                 pc=meta["pc"], gap=meta["gap"], em15=X["em15"][i])
        for k in ("mom300", "mom600", "mom1200", "mom1800", "mom3600", "er300", "er1200", "er3600", "hi1200", "lo1200", "hi3600", "lo3600",
                  "rng1200", "rng3600"):
            r[k] = X[k][i]
        if Mi is not None and i in Mi.index:
            for c in MC:
                r[c] = Mi.at[i, c]
        for side in ("CE", "PE"):
            for ln, P in LD.items():
                r[f"{side}_{ln}"] = np.nan
            K = arena.pick_strike(D, i, side, base["dt"])
            if K is None:
                continue
            key = (K, side)
            if key not in cache:
                px = arena.realiv_series(D, K, side)
                if px is None:
                    cache[key] = None
                else:
                    o = np.full((arena.N, 1, 2, 2), np.nan, np.float32)
                    c = 0 if side == "CE" else 1
                    o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                    Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                    cache[key] = Dm
            Dm = cache[key]
            if Dm is None:
                continue
            for ln, P in LD.items():
                t = FL.exit_ladder(Dm, i, side, 0, P)
                if t is not None:
                    r[f"{side}_{ln}"] = t["ret"]
                    if ln == "L0":
                        r[f"{side}_out"] = t["i_out"]
        rows.append(r)
    if n % 10 == 0:
        print(n, day, round(time.time() - t0, 1), len(cache), flush=True)
pd.DataFrame(rows).to_parquet(OUT)
print("done", len(rows), round(time.time() - t0, 1))
