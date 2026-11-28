"""scalp simlib: run MANY variants over the found split in ONE pass using the harness itself (arena.run_day,
arena.pick_strike, fastlab.exit_ladder, arena's real-IV pricing). The only change: arena._price is memoised per
(day, strike, side, mode) so a contract is priced once a day instead of once per variant. Stats and pooled numbers
are computed exactly as arena.evaluate does, and every variant is logged with arena.record."""
import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

_orig_price = arena._price
_MEMO = {}


def _price(D, K, side, mode):
    k = (D["day"], float(K), side, mode)
    if k not in _MEMO:
        _MEMO[k] = _orig_price(D, K, side, mode)
    return _MEMO[k]


arena._price = _price


def day_lists(split):
    days = arena.sessions(split)
    out = {}
    for typ in ("normal", "expiry"):
        out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return out


def run_many(variants, split="found", day_types=("normal", "expiry"), log_every=20):
    """variants: dict name -> f(ctx, cache) returning sigs. Returns dict name -> trades DataFrame."""
    dl = day_lists(split)
    days = sorted(set(dl["normal"] if "normal" in day_types else []) | set(dl["expiry"] if "expiry" in day_types else []))
    out = {v: [] for v in variants}
    t0 = time.time()
    for n, d in enumerate(days):
        ctx = arena.context(d)
        if ctx is None:
            continue
        _MEMO.clear()
        cache = {}
        for v, f in variants.items():
            try:
                sigs = f(ctx, cache) or []
            except Exception as e:
                print("ERR", v, d, repr(e)); sigs = []
            if sigs:
                T = arena.run_day(ctx, sigs)
                out[v].extend(T)
        if n % log_every == 0:
            print(f"  {n}/{len(days)} {d} {time.time() - t0:.0f}s", flush=True)
    return {v: pd.DataFrame(t) for v, t in out.items()}


def score(name, T, split="found", day_types=("normal", "expiry")):
    """the same rows arena.evaluate builds."""
    C = arena.champion_trades()
    dl = day_lists(split)
    rows = []
    for typ in day_types:
        dd = dl[typ]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
    return pd.DataFrame(rows)
