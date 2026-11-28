"""common helpers for agent a06_vol (volatility state at the entry). Everything reads lab; nothing is written outside this folder."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ITEMS = ["vix", "vix_chg_open", "vix_chg5", "vix_chg15", "vix_chg30", "vix_day_pos", "vix_spot_same5", "strad_state", "strad_chg5",
         "strad_excess", "strad_expanding", "strad_now", "strad_vs_open_pct", "range_vs_strad", "day_move_vs_strad", "rv1", "rv5",
         "rv15_spot", "rv_ratio", "rv5_vs_norm", "range_now", "range_vs_norm", "range5", "range15", "range60", "squeeze", "atr1_15",
         "atm_iv_med", "atm_iv_day_pos", "e_iv_atm", "e_iv_rv", "iv_spot_corr15", "skew_atm", "skew_chg5", "term_atm", "term_chg5",
         "rr100", "fly100", "svi_res", "jump_z", "bp_sig", "cusum", "kv", "kvt"]
CATEG = ["vix_spot_same5", "strad_state", "strad_expanding", "cusum"]
NUMERIC = [i for i in ITEMS if i not in CATEG]
LO_Q = [0.10, 0.20, 0.25, 0.33, 0.50]
HI_Q = [0.50, 0.67, 0.75, 0.80, 0.90]
SIBLINGS = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]
TWINS = ["tp_c20_9y", "st15_c20_9y", "pgb_c20_9y", "pm_c20_9y", "fx_c20_9y", "fr_c20_9y"]


_SLIM = {}


def slim():
    """the slim trade table written by s00_cache.py (same rows as lab.trades(), fewer columns)."""
    import os
    if "df" not in _SLIM:
        _SLIM["df"] = pd.read_pickle(os.path.join(os.path.dirname(os.path.abspath(__file__)), "slim.pkl"))
    return _SLIM["df"]


def book(name="c20_9y"):
    df = slim()
    return df[df.book == name].sort_values(["day", "sod_in"]).reset_index(drop=True)


def conditions(c):
    """the scan family: (label, item, op, threshold) with a boolean mask (True = block) on the rows of c.
    Numeric: w < q for five low quantiles, w > q for five high quantiles (quantiles of c itself).
    Categorical: equals each value seen at least 5 times."""
    out = []
    for it in NUMERIC:
        s = c["w_" + it].astype(float)
        v = s.dropna()
        if len(v) < 20:
            continue
        for q in LO_Q:
            th = float(v.quantile(q))
            out.append((f"{it} < {th:.4g} (q{int(q * 100)})", it, "<", th, (s < th).fillna(False).to_numpy()))
        for q in HI_Q:
            th = float(v.quantile(q))
            out.append((f"{it} > {th:.4g} (q{int(q * 100)})", it, ">", th, (s > th).fillna(False).to_numpy()))
    for it in CATEG:
        s = c["w_" + it]
        for val, n in s.value_counts(dropna=True).items():
            if n >= 5:
                out.append((f"{it} == {val!r}", it, "==", val, (s == val).fillna(False).to_numpy().astype(bool)))
    return out


def day_stats(c):
    """per-day arrays for the within-day shuffle: index lists, n, mean, population variance of ret_pct."""
    out = []
    r = c.ret_pct.to_numpy()
    for d, g in c.groupby("day"):
        idx = g.index.to_numpy()
        out.append((d, idx, len(idx), r[idx].mean(), r[idx].var()))
    return out


def z_within_day(mask, c, ds=None):
    """z of the blocked sum against 'block the same number at random inside each day' (analytic mean and sd of a
    sample without replacement). Negative z = the veto removes more loss than a random one."""
    ds = ds or day_stats(c)
    r = c.ret_pct.to_numpy()
    obs = r[mask].sum()
    mu = var = 0.0
    for d, idx, n, m, v in ds:
        k = int(mask[idx].sum())
        if k == 0:
            continue
        mu += k * m
        if n > 1:
            var += k * v * (n - k) / (n - 1)
    return obs, mu, (obs - mu) / np.sqrt(var) if var > 0 else 0.0


def perm_returns(c, n_perm=5000, seed=7):
    """n_perm x n matrix: ret_pct shuffled inside each day."""
    rng = np.random.default_rng(seed)
    r = c.ret_pct.to_numpy()
    P = np.tile(r, (n_perm, 1))
    for d, g in c.groupby("day"):
        idx = g.index.to_numpy()
        if len(idx) < 2:
            continue
        for i in range(n_perm):
            P[i, idx] = r[rng.permutation(idx)]
    return P


def describe(mask, c):
    b = c[mask]
    return {"n": int(mask.sum()), "days": int(b.day.nunique()), "win": int((b.ret_pct > 0).sum()), "lose": int((b.ret_pct <= 0).sum()),
            "sum": round(float(b.ret_pct.sum()), 1), "mean": round(float(b.ret_pct.mean()), 2) if len(b) else None,
            "kept_sum": round(float(c[~mask].ret_pct.sum()), 1)}


def admit_block(cond):
    """admit for lab.account from a BLOCK condition cond(w) -> True to block. A missing item (None / KeyError) does NOT
    block (the trade is taken as today)."""
    def admit(trig, m, t, taken, books):
        w = t.get("weather_trig") or {}
        try:
            blk = bool(cond(w))
        except (KeyError, TypeError):
            blk = False
        return "vol veto" if blk else None
    return admit
