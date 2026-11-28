"""r2_iv_clock_greeks step 2 (FOUND only unless told): for every decision minute, side and target delta, the harness's
own trade (arena's pricing: real IV per contract; arena's Dm construction; FL.exit_ladder with the day type's default
ladder) and its delta / gamma / theta / vega / spread parts. LABELS for research only; no rule reads them.
Also the per-minute real ATM IV (ivlib.atm_iv_minutes) and entry greeks on the contract's real IV.
Usage: py -3.13 build_labels.py found"""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import numpy as np, pandas as pd
import arena, ivlib
from apex import fastlab as FL

N = FL.N
DTS = (0.52, 0.65, 0.80)


def day_rows(day):
    ctx = arena.context(day)
    if ctx is None or not arena.has_wx(day):
        return None, None
    D = ctx["D"]
    base = arena.EXP if D["dte0"] else arena.NORM
    atm = ivlib.atm_iv_minutes(ctx)
    fw = FL._ffill0(D["fwd"]); fs = D["fs"]
    A = pd.DataFrame(dict(day=day, m=np.arange(375), iv_atm=atm, F=fw[np.minimum(np.arange(375) * 60 + 59, N - 1)],
                          T=D["T"][np.minimum(np.arange(375) * 60 + 59, N - 1)], dte=int(D["dte"]), ivm=float(D["iv"]),
                          em=ctx["meta"].get("em")))
    dm = {}
    rows = []
    for m in range(5, 345, 2):
        i = 60 * m + 59
        if i < base["t0"] or i > base["t1"]:
            continue
        for side in ("CE", "PE"):
            seen = {}
            for dt in DTS:
                K = arena.pick_strike(D, i, side, dt)
                if K is None:
                    continue
                if K not in seen:
                    key = (K, side)
                    if key not in dm:
                        px = arena.realiv_series(D, K, side)
                        if px is None:
                            dm[key] = None
                        else:
                            o = np.full((N, 1, 2, 2), np.nan, np.float32)
                            c = 0 if side == "CE" else 1
                            o[:, 0, c, 0] = px * (1 - arena.HALF); o[:, 0, c, 1] = px * (1 + arena.HALF)
                            Dm = FL.Day(dict(D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                            dm[key] = Dm
                    if dm[key] is None:
                        seen[K] = None
                        continue
                    t = FL.exit_ladder(dm[key], i, side, 0, dict(base))
                    if t is None:
                        seen[K] = None
                        continue
                    p = ivlib.decompose(D, t)
                    iv = ivlib.real_iv(D, K, side)
                    s0 = iv[i]
                    d0, g0, th0 = FL.greeks(fw[i], K, D["T"][i], s0, side == "CE")
                    sq = s0 * np.sqrt(D["T"][i]); d1 = (np.log(fw[i] / K) + 0.5 * sq * sq) / sq
                    vg = fw[i] * np.exp(-0.5 * d1 * d1) / np.sqrt(2 * np.pi) * np.sqrt(D["T"][i])
                    P0 = float(FL.b76(fw[i], K, D["T"][i], s0, side == "CE"))
                    seen[K] = dict(K=K, ret=t["ret"], why=t["why"], hold=t["hold_s"], peak=t["peak"], sig=s0, P=P0,
                                   delta=float(abs(d0)), gamma=float(g0), theta=float(abs(th0)), vega=float(vg), **p)
                r = seen[K]
                if r is None:
                    continue
                rows.append(dict(day=day, m=m, i=i, side=side, dt=dt, dte=int(D["dte"]), **r))
    return pd.DataFrame(rows), A


def main(split):
    days = arena.sessions(split)
    t0 = time.time(); L = []; AA = []
    for n, d in enumerate(days):
        x, A = day_rows(d)
        if x is not None and len(x):
            L.append(x); AA.append(A)
        if n % 10 == 0:
            print(split, n, d, round(time.time() - t0), flush=True)
    out = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"
    pd.concat(L, ignore_index=True).to_parquet(os.path.join(out, f"lab_{split}.parquet"))
    pd.concat(AA, ignore_index=True).to_parquet(os.path.join(out, f"atm_{split}.parquet"))
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
