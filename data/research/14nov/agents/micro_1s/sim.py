"""micro_1s sim: exact arena scoring of MINUTE-GRID signals from the found label grid (one position at a time, the
idea's cooldown, a fresh account each day, day result = compounded trades). Also pools with the champion's cached
trades the way arena.pool does. Found split only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd

_T = None
_C = None


def grid():
    global _T
    if _T is None:
        T = pd.read_parquet(os.path.join(HERE, "grid_found.parquet"))
        T["nhl300"] = T.nh300 - T.nl300; T["nhl900"] = T.nh900 - T.nl900; T["bars"] = T.bars_up - T.bars_dn
        T["mon"] = T.day.str[:7]
        _T = T.reset_index(drop=True)
    return _T


def champ():
    global _C
    if _C is None:
        import arena
        _C = arena.champion_trades()
    return _C


def edges(T, m, gap):
    """first True minute of each stretch per day, at most one per gap seconds."""
    m = np.asarray(m, bool)
    prev = np.r_[False, m[:-1]] & (T.day.to_numpy() == np.r_[None, T.day.to_numpy()[:-1]])
    e = m & ~prev
    if gap <= 60:
        return e
    out = np.zeros(len(m), bool)
    last_day = None; last_i = -10 ** 9
    idx = np.flatnonzero(e)
    dd = T.day.to_numpy(); ii = T.i.to_numpy()
    for k in idx:
        if dd[k] != last_day:
            last_day = dd[k]; last_i = -10 ** 9
        if ii[k] - last_i >= gap:
            out[k] = True; last_i = ii[k]
    return out


def run(T, ce, pe, lad="def", gap=0, cool=60, level=False):
    """ce / pe boolean masks over T's rows; level=True emits every True minute (re-entry after an exit)."""
    ce = np.asarray(ce, bool) & np.isfinite(T[f"y_CE_{lad}"].to_numpy())
    pe = np.asarray(pe, bool) & np.isfinite(T[f"y_PE_{lad}"].to_numpy())
    if not level:
        ce = edges(T, ce, gap); pe = edges(T, pe, gap)
    a = T.loc[ce, ["day", "i"]].assign(side="CE", y=T.loc[ce, f"y_CE_{lad}"], x=T.loc[ce, f"x_CE_{lad}"])
    b = T.loc[pe, ["day", "i"]].assign(side="PE", y=T.loc[pe, f"y_PE_{lad}"], x=T.loc[pe, f"x_PE_{lad}"])
    S = pd.concat([a, b]).sort_values(["day", "i"])
    out = []
    for d, g in S.groupby("day"):
        free = 60
        for r in g.itertuples():
            if r.i < free:
                continue
            out.append((d, r.i, r.side, r.y, r.x, r.i + 1)); free = r.x + cool
    return pd.DataFrame(out, columns=["day", "i", "side", "ret", "i_out", "i_in"])


def stats(Tr, days):
    if Tr is None or not len(Tr):
        return dict(sessions=len(days), trades=0)
    Tr = Tr[Tr.day.isin(days)]
    dd = Tr.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
    sd = dd.std(ddof=1)
    half = len(days) // 2
    return dict(sessions=len(days), trades=len(Tr), per_day=round(len(Tr) / len(days), 2), winners=round(100 * (Tr.ret > 0).mean(), 1),
                per_trade=round(Tr.ret.mean(), 2), day_sum=round(dd.sum(), 1), t=round(dd.mean() / (sd / np.sqrt(len(dd))), 2) if sd > 0 else np.nan,
                days_up=int((dd > 0).sum()), worst_day=round(dd.min(), 1),
                h1=round(dd.iloc[:half].sum(), 1), h2=round(dd.iloc[half:].sum(), 1))


def pool(a, b):
    x = pd.concat([a.assign(_p=0), b.assign(_p=1)], ignore_index=True).sort_values(["day", "i_in", "_p"])
    out = []
    for day, d in x.groupby("day"):
        free = -1
        for r in d.itertuples():
            if r.i_in > free:
                out.append(dict(day=r.day, ret=r.ret, i_in=r.i_in, i_out=r.i_out)); free = r.i_out
    return pd.DataFrame(out)


def score(T, Tr, name="", show=True):
    rows = []
    C = champ()
    for typ, ex in (("normal", 0), ("expiry", 1)):
        days = sorted(T.loc[T.exp == ex, "day"].unique())
        s = stats(Tr, days)
        Ct = C[C.day.isin(days)][["day", "ret", "i_in", "i_out"]]
        Tt = Tr[Tr.day.isin(days)] if len(Tr) else Tr
        both = pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = stats(Ct, days), stats(both, days)
        s.update(champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(dict(idea=name, split="found", days=typ, **s))
    R = pd.DataFrame(rows)
    if show:
        cols = [c for c in ("idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "h1", "h2", "pooled_gain") if c in R]
        print(R[cols].to_string(index=False, header=show == "h"))
    return R
