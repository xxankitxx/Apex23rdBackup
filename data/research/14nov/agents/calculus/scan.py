"""calculus scanner: many variants in ONE pass over the found split (each session loaded once), scored with the
arena's own run_day / stats / pool exactly as arena.evaluate does, and every variant recorded with arena.record.
Option prices are memoised per (session, strike, side) so variants that buy the same contract share the work."""
import os, sys, time, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import arena, lab1s
import calc

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "calculus"
_PM = {}
_orig_price = arena._price


def _memo_price(D, K, side, mode):
    key = (D["day"], K, side, mode)
    if key not in _PM:
        _PM[key] = _orig_price(D, K, side, mode)
    return _PM[key]


arena._price = _memo_price


def day_list(split, typ):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def build_R(name, T, split="found", day_types=("normal", "expiry")):
    C = arena.champion_trades()
    rows = []
    for typ in day_types:
        dd = day_list(split, typ)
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


def attach(sigs, ex):
    if not ex:
        return sigs
    return [(s[0], s[1], s[2], dict(ex)) for s in sigs]


def run(variants, split="found", day_types=("normal", "expiry"), note="", tag="scan", record=True, save=True):
    """variants: {name: (fn(ctx, F) -> [(i, side, tag)], exits_normal or None, exits_expiry or None)}"""
    t_start = time.time()
    days = arena.sessions(split)
    out = {k: [] for k in variants}
    n = 0
    for d in days:
        typ = "expiry" if arena.is_expiry(d) else "normal"
        if typ not in day_types or (typ == "expiry" and not arena.has_wx(d)):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        _PM.clear()
        F = calc.features(ctx)
        for k, (fn, exn, exe) in variants.items():
            sig = fn(ctx, F) or []
            ex = exe if ctx["D"]["dte0"] else exn
            out[k] += arena.run_day(ctx, attach(sig, ex))
        n += 1
        if n % 20 == 0:
            print(f"  {n} sessions, {time.time() - t_start:.0f}s", flush=True)
    res = {}
    for k in variants:
        T = pd.DataFrame(out[k])
        R = build_R(k, T, split, day_types)
        if record:
            arena.record(THEME, k, R, note)
        if save and len(T):
            os.makedirs(os.path.join(HERE, "trades"), exist_ok=True)
            T.to_parquet(os.path.join(HERE, "trades", f"{tag}__{k}.parquet"))
        res[k] = (R, T)
    print(f"done {len(variants)} variants x {n} sessions in {time.time() - t_start:.0f}s", flush=True)
    return res


def summary(res, file=None):
    lines = []
    hdr = f"{'variant':44s} {'typ':6s} {'trd':>4s} {'/d':>5s} {'win%':>5s} {'per_tr':>7s} {'daysum':>7s} {'t':>5s} {'up':>3s} {'pool_gain':>9s}"
    lines.append(hdr)
    def z(v):
        return 0 if v is None or v != v else v
    for k, (R, T) in res.items():
        for r in R.itertuples():
            r = type("r", (), {c: z(getattr(r, c, 0)) for c in ("days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "pooled_gain")})
            lines.append(f"{k:44s} {str(r.days):6s} {int(getattr(r, 'trades', 0) or 0):4d} {getattr(r, 'per_day', np.nan) or 0:5.2f} "
                         f"{getattr(r, 'winners', np.nan) or 0:5.1f} {getattr(r, 'per_trade', np.nan) or 0:7.2f} {getattr(r, 'day_sum', np.nan) or 0:7.1f} "
                         f"{getattr(r, 't', np.nan) or 0:5.2f} {int(getattr(r, 'days_up', 0) or 0):3d} {r.pooled_gain:9.1f}")
    s = "\n".join(lines)
    print(s)
    if file:
        open(file, "a", encoding="utf-8").write(s + "\n\n")
    return s


def tod_table(T, edges_min=(0, 45, 105, 195, 255, 345)):
    """result by entry time bucket (minutes after 09:15)."""
    if T is None or not len(T):
        return None
    b = pd.cut(T.minute, list(edges_min) + [400], right=False)
    return T.groupby(b, observed=True).ret.agg(["count", "mean", "sum", lambda r: (r > 0).mean() * 100]).round(2)
