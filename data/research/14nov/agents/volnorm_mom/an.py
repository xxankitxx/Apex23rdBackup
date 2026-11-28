"""analysis helpers on the found label table (research only; the labels look forward, the features do not)."""
import os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
YEAR_S = 365.0 * 86400.0
LS = (60, 150, 300, 600, 900, 1200, 1800, 3600)


def load(split="found"):
    A = pd.read_parquet(os.path.join(HERE, f"labels_{split}.parquet"))
    for L in LS:
        A[f"zI{L}"] = A[f"mom{L}"] / (A.em15 * np.sqrt(L / 900.0))                 # implied (daily model IV)
        A[f"zR{L}"] = A[f"mom{L}"] / (A.rv1800 * np.sqrt(L))                         # realised, last 30 min
        A[f"zD{L}"] = A[f"mom{L}"] / (A.em * np.sqrt(L / 22500.0))                   # day-sigma em scaled to L
        if "o_iv" in A:
            A[f"zO{L}"] = A[f"mom{L}"] / (A.fs * A.o_iv / 100.0 * np.sqrt(L / YEAR_S))
    A["rviv"] = A.rv1800 * np.sqrt(900.0) / A.em15                                  # realised 15-min move / implied
    A["rvr"] = A.rv900 / A.rv3600                                                    # vol expansion
    A["agree"] = sum(np.sign(A[f"mom{L}"].fillna(0)) for L in (300, 900, 1800, 3600))
    A["tod"] = pd.cut(A.minute, [0, 30, 60, 120, 180, 240, 300, 330, 376], right=False,
                      labels=["0915", "0945", "1015", "1115", "1215", "1315", "1415", "1445"])
    A["fo"] = (A.fs - A.open) / A.em                                                # move from open, day-sigmas
    A["typ"] = np.where(A.dte0, "expiry", "normal")
    return A


def dir_ret(A, sgn, ex="A"):
    """the result of buying in direction sgn (+1 CE, -1 PE, 0 nothing)."""
    return np.where(sgn > 0, A[f"CE_{ex}"], np.where(sgn < 0, A[f"PE_{ex}"], np.nan))


def cl(A, y, by=None):
    """mean, winners and a day-clustered t (each day's mean is one observation)."""
    d = A.assign(_y=y).dropna(subset=["_y"])
    keys = ([by] if isinstance(by, str) else list(by)) if by is not None else []

    def f(g):
        dm = g.groupby("day")._y.mean()
        t = dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm))) if len(dm) > 2 and dm.std(ddof=1) > 0 else np.nan
        return pd.Series(dict(n=len(g), days=g.day.nunique(), mean=g._y.mean(), win=100 * (g._y > 0).mean(), t_day=t))
    if not keys:
        return f(d)
    return d.groupby(keys, observed=True).apply(f)
