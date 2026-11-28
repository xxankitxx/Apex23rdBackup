"""exact offline replay of a MINUTE-END generator with the default exit ladder, from the label table.

The labels were priced and exited exactly as arena.run_day does (same pick_strike target delta, same real-IV / model
price, same fastlab.exit_ladder, same base ladder), so for a generator that fires only at minute ends with default
exits, run_day's one-position-at-a-time walk is: take the first signal at or after `free`, i_in = i + 1,
i_out = i + 1 + hold_s, free = i_out + cool (60). Scoring uses arena.stats and arena.pool on the same day lists as
arena.evaluate; every variant is logged with arena.record."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "volnorm_mom"
_DD = {}


def day_lists(split):
    if split not in _DD:
        days = arena.sessions(split)
        out = {}
        for typ in ("normal", "expiry"):
            out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                        and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        _DD[split] = out
    return _DD[split]


def walk(A, s, cool=60):
    """A: label rows (sorted by day, i); s: +1 CE / -1 PE / 0 per row. Returns the trades."""
    A = A.assign(sg_=np.asarray(s))
    A = A[A.sg_ != 0]
    out = []
    for day, g in A.groupby("day", sort=True):
        free = -1
        for r in g.itertuples(index=False):
            if r.i < free:
                continue
            side = "CE" if r.sg_ > 0 else "PE"
            ret = getattr(r, f"{side}_A"); h = getattr(r, f"{side}_A_h")
            if not (ret == ret and h == h):
                continue
            i_out = r.i + 1 + int(h)
            out.append(dict(day=day, i=r.i, i_in=r.i + 1, i_out=i_out, side=side, ret=float(ret), minute=r.minute, dte=r.dte))
            free = i_out + cool
    return pd.DataFrame(out, columns=["day", "i", "i_in", "i_out", "side", "ret", "minute", "dte"])


def score(T, name, split="found", types=("normal", "expiry"), C=None):
    C = arena.champion_trades() if C is None else C
    rows = []
    DL = day_lists(split)
    for typ in types:
        dd = DL[typ]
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


COLS = ["idea", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "days_down", "worst_day",
        "champ_day_sum", "pooled_gain", "pooled_winners", "champ_winners"]


def run(A, s, name, note="", rec=True, split="found", types=("normal", "expiry")):
    T = walk(A, s)
    R = score(T, name, split, types)
    if rec:
        arena.record(THEME, name, R, "offline exact minute-end replay from labels_found; " + note)
    return R, T
