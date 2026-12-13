"""Shared helpers for the writer-angle scripts: day split, day-clustered bootstrap, sign test."""
import os
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
DISC_END = "2026-11-20"
BAD_DAYS = ("2026-10-23", "2026-11-13", "2026-12-03")          # feed-gap days (DATA.md); kept, but gap minutes masked


def state():
    return pd.read_parquet(os.path.join(HERE, "state.parquet")).reset_index(drop=True)


def split(df, which):
    """which: 'disc' | 'held' | 'all'"""
    if which == "disc":
        return df[df.day <= DISC_END]
    if which == "held":
        return df[df.day > DISC_END]
    return df


def day_stat(per_day):
    """per_day: Series indexed by day (one number a day). Returns n, mean, bootstrap 90% CI over days, days>0, sign-test p."""
    v = per_day.dropna().values
    n = len(v)
    if n == 0:
        return dict(n=0, mean=np.nan, lo=np.nan, hi=np.nan, pos=0, p_sign=np.nan)
    rng = np.random.default_rng(7)
    bs = rng.choice(v, (4000, n), replace=True).mean(1)
    pos = int((v > 0).sum()); nz = int((v != 0).sum())
    p = stats.binomtest(pos, nz, 0.5).pvalue if nz else np.nan
    return dict(n=n, mean=v.mean(), lo=np.quantile(bs, 0.05), hi=np.quantile(bs, 0.95), pos=pos, p_sign=p)


def fmt(d, unit=""):
    return f"n={d['n']:>2} days  mean {d['mean']:+8.2f}{unit}  90% [{d['lo']:+7.2f}, {d['hi']:+7.2f}]  days>0 {d['pos']}/{d['n']}  sign p={d['p_sign']:.2f}"
