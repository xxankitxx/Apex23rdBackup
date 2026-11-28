"""arena.evaluate for several generators in ONE pass over the sessions (each session's context is built once and every
generator is run on it through arena.run_day), so a handful of variants costs about one evaluate. The rows are built
exactly as arena.evaluate builds them (arena.stats, arena.pool, the same day lists) and every variant is logged with
arena.record."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "volnorm_mom"


def evaluate_many(gens, splits=("found",), day_types=("normal", "expiry"), pooled=True, note="", record=True, save_dir=None):
    """gens: {name: signals function or path}. Returns {name: R} (R as arena.evaluate returns it)."""
    G = {k: (arena.load_gen(v) if isinstance(v, str) else v) for k, v in gens.items()}
    C = arena.champion_trades() if pooled else None
    res = {k: [] for k in G}
    allT = {k: [] for k in G}
    t0 = time.time()
    for sp in splits:
        days = arena.sessions(sp)
        TT = {k: [] for k in G}
        for n, d in enumerate(days):
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
                continue
            ctx = arena.context(d)
            if ctx is None:
                continue
            for k, g in G.items():
                try:
                    sig = g(ctx) or []
                except Exception as e:
                    raise RuntimeError(f"{k} failed on {d}: {type(e).__name__}: {e}")
                TT[k] += arena.run_day(ctx, sig)
            if n % 20 == 0:
                print(sp, n, d, round(time.time() - t0, 1), flush=True)
        for k in G:
            T = pd.DataFrame(TT[k])
            if len(T):
                T["split"] = sp
                allT[k].append(T)
            for typ in day_types:
                dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                      and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
                Tt = T[T.day.isin(dd)] if len(T) else T
                r = dict(idea=k, split=sp, days=typ, **arena.stats(Tt, dd))
                if pooled and C is not None:
                    Ct = C[C.day.isin(dd)]
                    both = arena.pool(Ct, Tt) if len(Tt) else Ct
                    sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
                    r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                             pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                             pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
                res[k].append(r)
    out = {}
    for k in G:
        R = pd.DataFrame(res[k])
        out[k] = R
        if record:
            arena.record(THEME, k, R, note)
        if save_dir and allT[k]:
            os.makedirs(save_dir, exist_ok=True)
            pd.concat(allT[k], ignore_index=True).to_parquet(os.path.join(save_dir, f"trades_{k}.parquet"))
    print("secs", round(time.time() - t0, 1))
    return out
