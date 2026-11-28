"""one pass over a split's sessions, many variants, every variant recorded (arena.record)."""
import os, sys, time, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import numpy as np, pandas as pd
import arena, lab1s


def run(variants, split="found", theme="iv_dynamics", note=""):
    t0 = time.time()
    days = arena.sessions(split)
    C = arena.champion_trades()
    TT = {k: [] for k in variants}
    for d in days:
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ == "expiry" and not arena.has_wx(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for k, (g, types) in variants.items():
            if typ not in types:
                continue
            TT[k] += arena.run_day(ctx, g(ctx) or [])
    rows = []
    for k, (g, types) in variants.items():
        T = pd.DataFrame(TT[k])
        R = []
        for typ in types:
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(idea=k, split=split, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            R.append(r)
        R = pd.DataFrame(R)
        arena.record(theme, k, R, note)
        rows.append(R)
        if len(T):
            T.to_parquet(os.path.join(r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics", "trades_" + split + "_" + "".join(c if c.isalnum() else "_" for c in k)[:60] + ".parquet"))
    R = pd.concat(rows, ignore_index=True)
    print("secs", round(time.time() - t0))
    return R
