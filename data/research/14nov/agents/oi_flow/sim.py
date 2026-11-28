"""fast tuning on the found table: replays arena.run_day's one-position-at-a-time rule on the per-minute labels
(the labels ARE arena's own pricing and default ladder, so a minute-resolution rule with default exits scores the same
as arena.evaluate would; checked against arena.evaluate on the finalists). Found split only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

_T = None
_C = None


def table(split="found"):
    global _T
    if _T is None:
        T = pd.read_parquet(os.path.join(HERE, f"tab_{split}.parquet"))
        T["em"] = T.em.astype(float)
        _T = T.sort_values(["day", "minute"]).reset_index(drop=True)
    return _T


def daylist(split, typ):
    days = arena.sessions(split)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def run(T, ce, pe, cool=60, first="CE"):
    """ce, pe: boolean arrays over T's rows. Returns trades like arena.run_day."""
    out = []
    ce = np.asarray(ce, bool); pe = np.asarray(pe, bool)
    idx = np.flatnonzero(ce | pe)
    if not len(idx):
        return pd.DataFrame(columns=["day", "i_in", "i_out", "side", "ret", "minute", "tag"])
    days = T.day.to_numpy(); i = T.i.to_numpy(); exp = T.exp.to_numpy()
    yc, yp = T.y_CE.to_numpy(), T.y_PE.to_numpy(); hc, hp = T.h_CE.to_numpy(), T.h_PE.to_numpy()
    cur = None; free = 60
    for r in idx:
        if days[r] != cur:
            cur = days[r]; free = 60
        sides = ("CE", "PE") if first == "CE" else ("PE", "CE")
        for s in sides:
            if (s == "CE" and not ce[r]) or (s == "PE" and not pe[r]):
                continue
            if i[r] < free:
                continue
            y, h = (yc[r], hc[r]) if s == "CE" else (yp[r], hp[r])
            if not np.isfinite(y):
                continue
            a = i[r] + 1
            out.append(dict(day=cur, i_in=a, i_out=a + int(h), side=s, ret=float(y), minute=i[r] // 60, tag="x"))
            free = a + int(h) + cool
    return pd.DataFrame(out)


def champ():
    global _C
    if _C is None:
        _C = arena.champion_trades()
    return _C


def score(Tr, split="found", show=True, name=""):
    rows = []
    C = champ()
    for typ in ("normal", "expiry"):
        dd = daylist(split, typ)
        Tt = Tr[Tr.day.isin(dd)] if len(Tr) else Tr
        s = arena.stats(Tt, dd)
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        s.update(champ=sc.get("day_sum", 0), pooled=sb.get("day_sum", 0), gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), typ=typ)
        rows.append(s)
        hA = [d for d in dd if d < "2026-08-01"]; hB = [d for d in dd if d >= "2026-08-01"]
        sA = arena.stats(Tt, hA); sB = arena.stats(Tt, hB)
        s.update(sumA=sA.get("day_sum", 0), sumB=sB.get("day_sum", 0))
        if show:
            print(f"{name:34s} {typ:6s} n {s.get('trades',0):4d} /d {s.get('per_day',0):5.2f} win {s.get('winners',0):5.1f} "
                  f"pt {s.get('per_trade',0):+6.2f} sum {s.get('day_sum',0):+7.1f} t {s.get('t',0):+5.2f} "
                  f"up {s.get('days_up',0)}/{s.get('days_down',0)} A {s['sumA']:+7.1f} B {s['sumB']:+7.1f} gain {s['gain']:+7.1f}")
    return rows
