"""greeks_select sweep: many variants scored in ONE pass over a split's sessions (each session's context loaded once),
every trade priced and exited by arena.run_day, the rows built with arena.stats / arena.pool exactly as arena.evaluate
builds them (same code path; checked against arena.evaluate in check_equiv.py), every variant logged with
arena.record. Contract prices are memoised per (day, K, side, mode) inside this process only (identical numbers)."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\greeks_select")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "greeks_select"
OUT = r"D:\ApexOptions\data\research\14nov\agents\greeks_select"
_pc = {}
_orig = arena._price


def _cached(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _pc:
        _pc[k] = _orig(D, K, side, mode)
    return _pc[k]


arena._price = _cached


def rows_for(name, sp, T, days, C, day_types=("normal", "expiry")):
    rows = []
    for typ in day_types:
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split=sp, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
    return rows


def evaluate_many(variants, split="found", day_types=("normal", "expiry"), record=True, note="", save_trades=None):
    """variants: {name: signals(ctx)}. Returns {name: R DataFrame} (same columns as arena.evaluate)."""
    days = arena.sessions(split)
    C = arena.champion_trades()
    acc = {k: [] for k in variants}
    t0 = time.time()
    for n, d in enumerate(days):
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for k, g in variants.items():
            sig = g(ctx) or []
            acc[k] += arena.run_day(ctx, sig)
        _pc.clear()
        if n % 20 == 0:
            print(" ", split, n, d, round(time.time() - t0), flush=True)
    out = {}
    allT = []
    for k in variants:
        T = pd.DataFrame(acc[k])
        if len(T):
            T["split"] = split; T["variant"] = k
            allT.append(T)
        R = pd.DataFrame(rows_for(k, split, T, days, C, day_types))
        out[k] = R
        if record:
            arena.record(THEME, k, R, note)
    if save_trades and allT:
        pd.concat(allT, ignore_index=True).to_parquet(save_trades)
    return out


def show(out):
    R = pd.concat(out.values(), ignore_index=True)
    cols = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up",
            "worst_day", "champ_day_sum", "pooled_day_sum", "pooled_gain", "pooled_winners", "champ_winners"]
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_rows", 400):
        print(R[[c for c in cols if c in R]].to_string(index=False))
    return R
