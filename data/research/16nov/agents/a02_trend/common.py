"""common helpers for agent a02_trend."""
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 60)

ITEMS = ["er_day", "er60", "er30", "dir60", "regime", "regime_with", "regime_ext_pct", "regime_broke", "hmm_state", "hmm_p",
         "hmm_drift", "chop30", "chop60", "reversals60", "ma_stack", "ma20_slope", "vwap_ext", "vwap_z", "vwap_side_with",
         "vwap_cross_n", "pos_in_range", "pos_dir", "give", "new_highs", "new_lows", "day_move_share", "hh_hl5", "with_share30",
         "rsi14_1m", "z20", "imp_depth", "imp_with", "imp_age_min"]
CAT = {"regime", "regime_with", "regime_broke", "hmm_state", "vwap_side_with", "imp_with", "hh_hl5"}
LIVE = lab.LIVE_POOL
HERE = os.path.dirname(os.path.abspath(__file__))


def num(s):
    """a photograph column as float (booleans -> 1/0, text that is not a number -> NaN)."""
    if s.dtype == bool:
        return s.astype(float)
    dt = str(s.dtype).lower()
    if dt in ("object", "str") or "string" in dt or "bool" in dt:
        def f(v):
            if v is None or v is pd.NA:
                return np.nan
            if isinstance(v, (bool, np.bool_)):
                return 1.0 if v else 0.0
            if isinstance(v, str):
                return 1.0 if v == "True" else 0.0 if v == "False" else v
            return v
        m = pd.Series([f(v) for v in s.astype(object).tolist()], index=s.index)
        return pd.to_numeric(m, errors="coerce")
    return pd.to_numeric(s, errors="coerce")


def load():
    df = lab.trades()
    return df


def book(df, b):
    return df[df.book == b].copy()


def stats(g):
    n = len(g)
    if not n:
        return dict(n=0, w=0, l=0, sum=0.0, mean=np.nan, days=0)
    return dict(n=n, w=int((g.ret_pct > 0).sum()), l=int((g.ret_pct <= 0).sum()), sum=round(float(g.ret_pct.sum()), 1),
                mean=round(float(g.ret_pct.mean()), 2), days=int(g.day.nunique()))


def W(t):
    return t.get("weather_trig") or {}
