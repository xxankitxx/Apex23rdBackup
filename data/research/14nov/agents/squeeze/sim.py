"""replay arena.run_day's account logic on the event table (one position at a time, the idea's cooldown, a signal
with no priced contract or outside the trading window is skipped and does not block), then score it exactly as
arena.evaluate does (arena.stats, arena.pool with the cached champion)."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = r"D:\ApexOptions\data\research\14nov\agents\squeeze"
THEME = "squeeze"
_C = None


def champ():
    global _C
    if _C is None:
        _C = arena.champion_trades()
    return _C


def daylists(split):
    days = arena.sessions(split)
    res = {}
    for typ in ("normal", "expiry"):
        res[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return res


def replay(E, ex, cool=60):
    """E: event rows (already filtered). Returns the trades as arena would produce them."""
    rc, oc = f"ret_{ex}", f"out_{ex}"
    if rc not in E or not len(E):
        return pd.DataFrame(columns=["day", "i_in", "i_out", "ret", "side", "tag"])
    x = E.drop_duplicates(["day", "i", "side"]).sort_values(["day", "i"])
    out = []
    cur, free = None, 60
    for r in x.itertuples(index=False):
        d = r.day
        if d != cur:
            cur, free = d, 60
        if r.i < free:
            continue
        ret = getattr(r, rc); io = getattr(r, oc)
        if ret != ret:
            continue
        out.append(dict(day=d, i_in=int(r.i) + 1, i_out=int(io), ret=float(ret), side=r.side, tag=r.kind, m=int(r.m)))
        free = int(io) + cool
    return pd.DataFrame(out)


def rows(name, split, T, typs=("normal",)):
    DL = daylists(split)
    C = champ()
    res = []
    for typ in typs:
        dd = DL[typ]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        # stability inside the split: the first and second half of its sessions
        if len(Tt):
            h = len(dd) // 2
            a, b = dd[:h], dd[h:]
            r["h1"] = arena.stats(Tt, a).get("day_sum", 0.0); r["h2"] = arena.stats(Tt, b).get("day_sum", 0.0)
        res.append(r)
    return pd.DataFrame(res)


def score(E, mask, ex, name, split="found", typs=("normal",), record=True, note="", cool=60):
    T = replay(E[np.asarray(mask, bool)], ex, cool)
    R = rows(name, split, T, typs)
    if record:
        arena.record(THEME, name, R, note or f"table replay, exit {ex}")
    return R, T


def show(R):
    cols = [c for c in ("idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2",
                        "champ_day_sum", "pooled_day_sum", "pooled_gain") if c in R]
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(R[cols].to_string(index=False, header=True))
