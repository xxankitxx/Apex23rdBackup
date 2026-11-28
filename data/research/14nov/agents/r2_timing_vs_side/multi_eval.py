"""arena.evaluate for SEVERAL generators in one pass over the sessions (each session's context loaded once).
Mirrors arena.evaluate line for line (same session lists, arena.run_day pricing, arena.stats, arena.pool with the
cached champion first on a tie); only the loop order differs. Used because every context load costs seconds on a
shared machine."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s


def multi_evaluate(gens, splits=("found",), day_types=("normal", "expiry"), save_dir=None, log=print):
    G = {k: (arena.load_gen(v) if isinstance(v, str) else v) for k, v in gens.items()}
    C = arena.champion_trades()
    out = {k: [] for k in G}
    for sp in splits:
        days = arena.sessions(sp)
        Ts = {k: [] for k in G}
        for n, d in enumerate(days):                         # == arena.trades(g, days, day_types=day_types)
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
                continue
            ctx = arena.context(d)
            if ctx is None:
                continue
            for k, g in G.items():
                sig = g(ctx) or []
                Ts[k] += arena.run_day(ctx, sig)
            if n % 20 == 0 and log:
                log(f"  {sp} {n}/{len(days)} {d}")
        for k in G:
            T = pd.DataFrame(Ts[k])
            if len(T):
                T["split"] = sp
                if save_dir:
                    os.makedirs(save_dir, exist_ok=True)
                    T.to_parquet(os.path.join(save_dir, f"{k}_{sp}.parquet"))
            for typ in day_types:
                dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                      and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
                Tt = T[T.day.isin(dd)] if len(T) else T
                r = dict(idea=k, split=sp, days=typ, **arena.stats(Tt, dd))
                Ct = C[C.day.isin(dd)]
                both = arena.pool(Ct, Tt) if len(Tt) else Ct
                sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
                r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                         pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                         pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
                out[k].append(r)
    return {k: pd.DataFrame(v) for k, v in out.items()}
