"""Score several generator functions on one split in ONE pass over the sessions (each session's context is loaded once),
using the harness's own trade engine (arena.run_day), its stats and its pooling, rows shaped exactly as
arena.evaluate's. Every variant is logged with arena.record (the multiple-testing count)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s


def score(variants, split="found", day_types=("normal", "expiry"), theme="dte", note="", record=True, save_dir=None):
    days = arena.sessions(split)
    C = arena.champion_trades()
    T = {k: [] for k in variants}
    for d in days:
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for k, g in variants.items():
            sig = g(ctx) or []
            T[k] += arena.run_day(ctx, sig)
    out = {}
    for k in variants:
        Tk = pd.DataFrame(T[k])
        rows = []
        for typ in day_types:
            dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                  and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
            Tt = Tk[Tk.day.isin(dd)] if len(Tk) else Tk
            r = dict(idea=k, split=split, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                     pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                     pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            rows.append(r)
        R = pd.DataFrame(rows)
        if record:
            arena.record(theme, k, R, note)
        if save_dir and len(Tk):
            os.makedirs(save_dir, exist_ok=True)
            Tk.to_parquet(os.path.join(save_dir, f"{k}_{split}.parquet"))
        out[k] = (R, Tk)
    return out
