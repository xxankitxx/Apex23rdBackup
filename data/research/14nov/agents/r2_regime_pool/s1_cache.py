"""S1: every candidate entry of every family on one split, each priced and exited by arena.run_day ALONE (a trade's
result depends only on its own entry second, side and exits, never on the other trades), plus the HMM P(busy) at the
decision second and the day gauges known by 10:15. The switch rules are then simulated exactly as run_day would take
them (sorted by second, one position at a time, the trade's own cool). Prices cached per (day, strike, side, mode)."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s, rp_lib as L

split = sys.argv[1] if len(sys.argv) > 1 else "found"
HERE = os.path.dirname(os.path.abspath(__file__))
orig = arena._price; PC = {}


def cached(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in PC:
        PC[key] = orig(D, K, side, mode)
    return PC[key]


arena._price = cached
rows = []; drows = []; t0 = time.time()
days = arena.sessions(split)
for n, d in enumerate(days):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if d not in lab1s.meta() or (typ == "expiry" and not arena.has_wx(d)):
        continue
    if not (d in arena.REC or os.path.exists(arena._fut_path(d))):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    PC.clear()
    D, X, me = ctx["D"], ctx["X"], ctx["meta"]
    c, pb = L.state(ctx)
    em = me.get("em") or np.nan
    fs = D["fs"]; f0 = fs[np.isfinite(fs)][0] if np.isfinite(fs).any() else np.nan
    g = dict(day=d, typ=typ, dte=int(D["dte"]), em=em, gap_em=(me["gap"] / em) if me.get("gap") is not None else np.nan,
             drive_em=(fs[3599] - f0) / em, er3600=float(X["er3600"][3599]) if "er3600" in X else np.nan,
             prng_em=((me["ph"] - me["pl"]) / em) if me.get("ph") else np.nan, pb1015=float(pb[59]) if pb is not None else np.nan,
             rv1h=(np.nanstd(np.diff(c[:61])) / (em / np.sqrt(375))) if pb is not None else np.nan)
    drows.append(g)
    for (i, side, tag, ex, fam) in L.candidates(ctx):
        T = arena.run_day(ctx, [(i, side, tag, ex)] if ex else [(i, side, tag)])
        base = arena.EXP if D["dte0"] else arena.NORM
        r = dict(day=d, typ=typ, fam=fam, i=i, side=side, ex=json.dumps(ex), pb=L.pb_at(pb, i) if pb is not None else np.nan,
                 cool=int(ex.get("cool", base["cool"])))
        if T:
            t = T[0]
            r.update(i_in=t["i_in"], i_out=t["i_out"], ret=t["ret"], why=t["why"], K=t["K"], price=t["price"], ok=True)
        else:
            r.update(ok=False)
        rows.append(r)
    if n % 10 == 0:
        print(n, d, typ, len(rows), f"{time.time() - t0:.0f}s", flush=True)
pd.DataFrame(rows).to_parquet(os.path.join(HERE, f"cand_{split}.parquet"))
pd.DataFrame(drows).to_parquet(os.path.join(HERE, f"days_{split}.parquet"))
print("done", len(rows), f"{time.time() - t0:.0f}s")
