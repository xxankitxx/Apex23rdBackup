"""helpers for the trend-day exploration on the FOUND label table (approximate account emulation; official numbers
come from arena.evaluate)."""
import numpy as np, pandas as pd
L = pd.read_parquet(r'D:\ApexOptions\data\research\14nov\agents\trend_day\labels_found.parquet')


def derive(L):
    L = L.copy()
    rg = (L.hi - L.lo).clip(lower=1.0)
    L["R"] = (L.hi - L.lo) / L.em
    L["disp"] = (L.f - L.op) / L.em
    L["pos"] = (L.f - L.lo) / rg
    L["one"] = (L.f - L.op) / rg
    L["vw"] = L.f_vwap_d / L.em
    L["tw"] = (L.f - L.twap) / L.em
    L["sg"] = np.sign(L.disp)
    g = L.groupby("day")
    vs = np.sign(L.f_vwap_d.fillna(L.f - L.twap))
    L["vs"] = vs
    L["vabove60"] = vs.groupby(L.day).transform(lambda s: s.rolling(60, min_periods=20).mean())
    L["hwb30"] = L.hw_brd15.groupby(L.day).transform(lambda s: s.rolling(30, min_periods=10).mean())
    L["hwm30"] = L.hw_mv15.groupby(L.day).transform(lambda s: s.rolling(30, min_periods=10).mean())
    return L


def account(L, side, lad="L0", cool=60, mask=None):
    """side: Series of 'CE'/'PE'/None per row. one position at a time per day, busy until the L0 exit."""
    rows = L if mask is None else L[mask]
    sd = side if mask is None else side[mask]
    res = []
    for day, d in rows.groupby("day", sort=False):
        free = -1
        for idx, r in d.iterrows():
            s = sd.at[idx]
            if s is None or s != s or r.i < free:
                continue
            ret = r[f"{s}_{lad}"]; out = r[f"{s}_out"]
            if ret != ret:
                continue
            res.append((day, r.m, s, ret)); free = out + cool
    return pd.DataFrame(res, columns=["day", "m", "side", "ret"])


def score(T, days):
    if not len(T):
        return dict(trades=0)
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
    return dict(trades=len(T), per_day=round(len(T) / len(days), 2), win=round(100 * (T.ret > 0).mean(), 1), per_trade=round(T.ret.mean(), 2),
                day_sum=round(dd.sum(), 1), t=round(dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))), 2) if dd.std() > 0 else 0)
