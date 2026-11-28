"""failed_brk: score a variant from the cached standalone trades exactly as arena.run_day would (one position at a
time, sorted by decision row, skip rows < free, free = exit + cool), then arena.stats / arena.pool for the rows, and
arena.record for the multiple-testing log. A trade's result depends only on its own entry row, side and exits, so the
cache reproduces run_day; finalists are re-run through arena.evaluate as the check."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

THEME = "failed_brk"
_C = None


def champ():
    global _C
    if _C is None:
        _C = arena.champion_trades()
    return _C


def split_days(split):
    days = arena.sessions(split)
    out = {}
    for typ in ("normal", "expiry"):
        out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return out


def sequence(E, exn, exe=None, cool=60):
    """E: filtered events; exn / exe: exit config names on normal / expiry days. Returns the trades."""
    exe = exe or exn
    out = []
    for d, g in E.groupby("day"):
        dte0 = bool(g.dte0.iloc[0])
        nm0 = exe if dte0 else exn
        t1 = 325 * 60 if dte0 else 345 * 60
        g = g.drop_duplicates(["k", "side"]).sort_values("k", kind="stable")
        free = 60
        for r in g.itertuples():
            nm = (r.exe if dte0 else r.exn) if "exn" in g.columns else nm0
            ret = getattr(r, f"ret_{nm}")
            if r.k < free or r.k > t1 or ret != ret:
                continue
            io = int(getattr(r, f"io_{nm}"))
            out.append(dict(day=d, i_in=int(r.k) + 1, i_out=io, ret=float(ret), side=r.side, tag=r.fam, why=getattr(r, f"why_{nm}"),
                            minute=int(r.k) // 60, dte=int(r.dte)))
            free = io + cool
    return pd.DataFrame(out)


def rows(T, split, name):
    SD = split_days(split); C = champ(); R = []
    for typ in ("normal", "expiry"):
        dd = SD[typ]
        Tt = T[T.day.isin(dd)] if len(T) else T
        r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        R.append(r)
    return pd.DataFrame(R)


def halves(T, split="found"):
    """day_sum of the idea alone in the two halves of the split and per month (normal + expiry), a stability read."""
    if not len(T):
        return {}
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1))
    days = sorted(set(split_days(split)["normal"]) | set(split_days(split)["expiry"]))
    dd = dd.reindex(days).fillna(0.0)
    h = len(days) // 2
    mo = dd.groupby([x[:7] for x in dd.index]).sum().round(0)
    return dict(h1=round(dd.iloc[:h].sum(), 1), h2=round(dd.iloc[h:].sum(), 1), months=mo.to_dict())


def score(E, name, exn, exe=None, split="found", note="", record=True, days=("normal", "expiry")):
    T = sequence(E, exn, exe)
    if len(T):
        T = T[T.day.isin(sum((split_days(split)[t] for t in days), []))]
    R = rows(T, split, name)
    if record:
        arena.record(THEME, name, R, note=note)
    return R, T
