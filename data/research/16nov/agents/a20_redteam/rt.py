"""rt: the red team's shared tools.

* POOL   every trade of the five live pool books, one row each, joined to its photograph row in lab.trades()
* sim()  a fast copy of the engine's offline account (apex/conductor/account_sim.simulate_day) for the live pool
         with a yes/no block per pool trade; s06_verify.py checks it against lab.account() to the paisa
* veto_p()  lab.veto_test's shuffle test (the same NUMBER of trades blocked at random inside each day), vectorised
* candidate items and the random-veto generator
"""
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LOT, CAP0, MIN_DELTA = 65, 100000.0, 0.52
DAYS = list(lab.DISCOVERY)
# items the brief already tells every agent to ignore (engine health) + bookkeeping keys
HEALTH_PREFIX = ("w_eng_", "w_save_", "w_sync_", "w_lin_")
BOOKKEEPING = {"w_v", "w_v2_error", "w_v3_error", "w_v4_error", "w_v5_error", "w_v5_missing", "w_reconnects"}


def is_health(col):
    return col.startswith(HEALTH_PREFIX) or col in BOOKKEEPING


def load():
    """(df_pool, per-day arrays). df_pool: lab.trades() rows of the five pool books, with `eid` = the trigger event
    (day + trigger second), `prio` = the book's place in the pool."""
    cache = os.path.join(HERE, "cache_pool.pkl")
    if os.path.exists(cache):
        with open(cache, "rb") as fh:
            return pickle.load(fh)
    df = lab.trades()
    df = df[df.book.isin(lab.LIVE_POOL)].copy().reset_index(drop=True)
    df["prio"] = df.book.map({b: i for i, b in enumerate(lab.LIVE_POOL)})
    df["trig"] = df.trigger_t.where(df.trigger_t.notna(), df.t_in).astype(float)
    df = df.sort_values(["day", "trig", "prio"]).reset_index(drop=True)
    df["eid"] = df.day + "|" + df.trig.astype("int64").astype(str)
    df["delta_ok"] = True
    d = df.w_delta.where(df.w_delta.notna(), df.delta_in).abs()
    df.loc[d.notna() & (d < MIN_DELTA - 1e-9), "delta_ok"] = False
    with open(cache, "wb") as fh:
        pickle.dump(df, fh, protocol=4)
    return df


def day_arrays(df):
    """per day: python lists for the simulator, in (trigger, priority) order; `row` = index into df."""
    out = {}
    for day, g in df.groupby("day", sort=True):
        out[day] = (g.trig.tolist(), g.book.tolist(), g.entry.astype(float).tolist(), g["exit"].astype(float).tolist(),
                    g.t_out.astype(float).tolist(), g.delta_ok.tolist(), g.index.tolist())
    return out


def sim(arr, blocked=None, detail=False):
    """{day: day result %} for the live pool; blocked = boolean array over df rows (True = the trigger is refused).
    The same walk as account_sim.simulate_day: first eligible trigger takes the account, whole lots, all-in."""
    res = {}
    det = {}
    for day, (trig, book, entry, exit_, t_out, dok, rows) in arr.items():
        cap = CAP0
        h_trig = h_out = None
        h_book = None
        taken = []
        for i in range(len(trig)):
            tg = trig[i]
            if h_trig is not None:
                if tg <= h_trig:
                    continue
                if tg < h_out or (tg == h_out and book[i] == h_book):
                    continue
                h_trig = None
            if not dok[i]:
                continue
            if blocked is not None and blocked[rows[i]]:
                continue
            px = entry[i]
            lots = int(cap // (px * LOT))
            if lots < 1:
                continue
            pnl = round((exit_[i] - px) * lots * LOT, 2)
            cap = round(cap + pnl, 2)
            h_trig, h_out, h_book = tg, t_out[i], book[i]
            taken.append((rows[i], pnl))
        res[day] = round(100.0 * (cap / CAP0 - 1.0), 3)
        det[day] = taken
    return (res, det) if detail else res


def signflip_p(diff, n_perm=4000, rng=None, two_sided=True):
    """lab.compare's sign-flip p of the mean day difference (exact when the days that differ are 12 or fewer)."""
    d = np.asarray([x for x in diff if abs(x) > 1e-9], float)
    if not len(d):
        return 1.0
    obs = d.sum()
    if len(d) <= 12:
        signs = ((np.arange(2 ** len(d))[:, None] >> np.arange(len(d))) & 1) * 2 - 1
    else:
        rng = rng or np.random.default_rng(7)
        signs = rng.choice([-1, 1], size=(n_perm, len(d)))
    s = signs @ d
    if two_sided:
        return float((np.abs(s) >= abs(obs) - 1e-9).mean())
    return float((s >= obs - 1e-9).mean())


class Shuffler:
    """lab.veto_test's shuffle test on one book's own trades: block the same number of trades at random inside each
    day; p = share of shuffles whose blocked trades sum to no more than the observed blocked sum."""

    def __init__(self, days, ret, n_perm=5000, seed=7):
        rng = np.random.default_rng(seed)
        self.idx = {d: np.flatnonzero(days == d) for d in pd.unique(days)}
        self.ret = np.asarray(ret, float)
        self.rank = {d: np.argsort(rng.random((n_perm, len(ix))), axis=1).argsort(axis=1) for d, ix in self.idx.items()}
        self.n_perm = n_perm

    def p(self, mask):
        obs = float(self.ret[mask].sum())
        tot = np.zeros(self.n_perm)
        for d, ix in self.idx.items():
            k = int(mask[ix].sum())
            if k:
                tot += (self.rank[d] < k) @ self.ret[ix]
        return float((tot <= obs + 1e-12).mean())


def candidate_conditions(X, kmin=8, kmax=30, cols=None):
    """Every yes/no veto of the brief's kind on the trades in X (one book's rows): a numeric item below or above a
    threshold, a yes/no item being True or False, a text item being one value, that blocks between kmin and kmax
    trades (a missing value never blocks, as in lab.veto_test). Returns a list of (col, op, value, mask)."""
    out = []
    for c in (cols or [x for x in X.columns if x.startswith("w_")]):
        s = X[c]
        kind = str(s.dtype)
        if kind in ("bool", "boolean"):
            v = s.astype("float64")
            for val in (1.0, 0.0):
                m = (v == val).to_numpy(dtype=bool, na_value=False)
                if kmin <= m.sum() <= kmax:
                    out.append((c, "==", bool(val), m))
        elif s.dtype.kind in "fiu":
            v = s.to_numpy(dtype=float)
            u = np.unique(v[~np.isnan(v)])
            if len(u) < 2:
                continue
            for thr in u:
                m = v < thr
                k = int(m.sum())
                if kmin <= k <= kmax:
                    out.append((c, "<", float(thr), m))
                m = v > thr
                k = int(m.sum())
                if kmin <= k <= kmax:
                    out.append((c, ">", float(thr), m))
        else:
            v = s.astype("object")
            for val in pd.unique(v.dropna()):
                m = (v == val).to_numpy(dtype=bool, na_value=False)
                if kmin <= m.sum() <= kmax:
                    out.append((c, "==", str(val), m))
    return out


def apply_cond(df, col, op, val):
    """the same condition on any set of rows (missing never blocks)."""
    s = df[col]
    if op == "==":
        if str(s.dtype) in ("bool", "boolean"):
            return (s.astype("float64") == float(val)).to_numpy(dtype=bool, na_value=False)
        return (s.astype("object") == val).to_numpy(dtype=bool, na_value=False)
    v = s.to_numpy(dtype=float)
    return (v < val) if op == "<" else (v > val)
