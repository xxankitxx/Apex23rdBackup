"""Several generators scored in ONE pass over a split's sessions (each session's context loaded once), with exactly
arena.evaluate's day lists, stats and champion pooling, plus every trade's delta / gamma / theta / vega / spread parts
(ivlib.decompose) and the IV clock at its entry. Every generator scored here is logged with arena.record."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import numpy as np, pandas as pd
import arena, lab1s, ivlib

THEME = "r2_iv_clock_greeks"
HERE = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks"


def run(gens, splits=("found",), day_types=("normal", "expiry"), notes=None, tag="", rec=True):
    gens = {k: (arena.load_gen(v) if isinstance(v, str) else v) for k, v in gens.items()}
    C = arena.champion_trades()
    rows = {k: [] for k in gens}
    allT = {k: [] for k in gens}
    t0 = time.time()
    for sp in splits:
        days = arena.sessions(sp)
        TT = {k: [] for k in gens}
        for d in days:
            typ = "expiry" if arena.is_expiry(d) else "normal"
            if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
                continue
            ctx = arena.context(d)
            if ctx is None:
                continue
            D = ctx["D"]
            for k, g in gens.items():
                sig = g(ctx) or []
                for t in arena.run_day(ctx, sig):
                    t.update(ivlib.decompose(D, t))
                    TT[k].append(t)
        for k in gens:
            T = pd.DataFrame(TT[k])
            if len(T):
                T["split"] = sp
                allT[k].append(T)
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
                if len(Tt):
                    for p in ("p_delta", "p_gamma", "p_theta", "p_vega", "p_spread"):
                        r[p] = round(float(Tt[p].mean()), 2)
                rows[k].append(r)
        print(sp, "done", round(time.time() - t0), flush=True)
    out = {}
    for k in gens:
        R = pd.DataFrame(rows[k])
        if rec:
            arena.record(THEME, k, R, (notes or {}).get(k, ""))
        if allT[k]:
            pd.concat(allT[k], ignore_index=True).to_parquet(os.path.join(HERE, f"tr_{tag}{k}.parquet"))
        out[k] = R
    return out


def show(out):
    R = pd.concat(out.values(), ignore_index=True)
    arena.report(R)
    cols = [c for c in ("idea", "split", "days", "p_delta", "p_gamma", "p_theta", "p_vega", "p_spread") if c in R]
    with pd.option_context("display.width", 260):
        print(R[cols].to_string(index=False))
    return R
