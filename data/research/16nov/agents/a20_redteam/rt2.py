"""rt2: the whole single-item veto search space on the live pool, vectorised, so that the SAME search can be repeated
on shuffled photographs (the pure-chance world).

Space: every photograph item (not engine health) x every threshold x both directions (or every value of a yes/no or
text item) that blocks between 8 and 30 of c20_9y's 88 trades. A veto refuses the trigger for every pool book.
"""
import numpy as np
import pandas as pd

import rt

BAR_WIN_SHARE = 1.0 / 3.0 + 0.01      # "blocked winners are no more than about a third of the blocked"


class Space:
    def __init__(self, kmin=8, kmax=30, drop_health=True, cols=None):
        self.df = df = rt.load()
        self.arr = rt.day_arrays(df)
        self.days = sorted(df.day.unique())
        # trigger events; an event's photograph is that of its first pool book (c20_9y when it fired)
        first = df.drop_duplicates("eid", keep="first")
        self.ev = first.reset_index(drop=True)                       # one row per event, in (day, time) order
        self.ev_index = {e: i for i, e in enumerate(self.ev.eid)}
        self.ev_of_row = df.eid.map(self.ev_index).to_numpy()
        self.ev_is9y = (self.ev.book == "c20_9y").to_numpy()
        y = df[df.book == "c20_9y"]
        self.y = y.reset_index(drop=True)
        self.ev_of_9y = y.eid.map(self.ev_index).to_numpy()
        self.y_ret = self.y.ret_pct.to_numpy(float)
        self.y_win = (self.y_ret > 0)
        self.y_day = self.y.day.to_numpy()
        conds = rt.candidate_conditions(self.y, kmin, kmax, cols)
        if drop_health:
            conds = [c for c in conds if not rt.is_health(c[0])]
        self.conds = [(c, op, v) for c, op, v, _m in conds]
        self.M9 = np.array([m for _c, _o, _v, m in conds], dtype=bool)                     # n_cond x 88 (own rows)
        # the same conditions on every pool row (own photograph) and on every event (the event's photograph)
        self.Mrow = np.zeros((len(conds), len(df)), dtype=bool)
        self.Mev = np.zeros((len(conds), len(self.ev)), dtype=bool)
        cache = {}
        for j, (c, op, v) in enumerate(self.conds):
            if c not in cache:
                cache[c] = (self._vals(df[c]), self._vals(self.ev[c]))
            a, b = cache[c]
            self.Mrow[j] = self._cmp(a, op, v)
            self.Mev[j] = self._cmp(b, op, v)
        self.base = rt.sim(self.arr)
        self.base_vec = np.array([self.base[d] for d in self.days])
        # day blocks of c20_9y's trades, for the analytic within-day shuffle statistic
        self.yidx = [np.flatnonzero(self.y_day == d) for d in self.days]
        self.mu = np.array([self.y_ret[ix].mean() if len(ix) else 0.0 for ix in self.yidx])
        self.s2 = np.array([self.y_ret[ix].var(ddof=1) if len(ix) > 1 else 0.0 for ix in self.yidx])
        self.nd = np.array([len(ix) for ix in self.yidx])

    @staticmethod
    def _vals(s):
        kind = str(s.dtype)
        if kind in ("bool", "boolean"):
            return s.astype("float64").to_numpy(dtype=float, na_value=np.nan)
        if s.dtype.kind in "fiu":
            return s.to_numpy(dtype=float)
        return s.astype("object").to_numpy()

    @staticmethod
    def _cmp(a, op, v):
        if op == "==":
            if a.dtype == object:
                return np.array([x == v for x in a], dtype=bool)
            return a == float(v)
        with np.errstate(invalid="ignore"):
            return (a < v) if op == "<" else (a > v)

    # ── the account for many block patterns at once ──────────────────────────────────────────────────────────────
    def sim_many(self, blocked_rows):
        """blocked_rows: n x len(df) booleans -> n x n_days day results (%). The walk of account_sim.simulate_day."""
        n = blocked_rows.shape[0]
        out = np.zeros((n, len(self.days)))
        bidx = {b: i for i, b in enumerate(rt.lab.LIVE_POOL)}
        for di, day in enumerate(self.days):
            trig, book, entry, exit_, t_out, dok, rows = self.arr[day]
            cap = np.full(n, rt.CAP0)
            held = np.zeros(n, bool)
            h_trig = np.zeros(n); h_out = np.zeros(n); h_book = np.full(n, -1)
            for i in range(len(trig)):
                tg, b = trig[i], bidx[book[i]]
                if held.any():
                    lost = held & (tg <= h_trig)
                    occ = held & ~lost & ((tg < h_out) | ((tg == h_out) & (h_book == b)))
                    held = lost | occ
                if not dok[i]:
                    continue
                take = ~held & ~blocked_rows[:, rows[i]]
                if not take.any():
                    continue
                px = entry[i]
                lots = np.floor(cap / (px * rt.LOT))
                take &= lots >= 1
                pnl = np.round((exit_[i] - px) * lots * rt.LOT, 2)
                cap = np.where(take, np.round(cap + pnl, 2), cap)
                h_trig[take] = tg; h_out[take] = t_out[i]; h_book[take] = b
                held |= take
            out[:, di] = np.round(100.0 * (cap / rt.CAP0 - 1.0), 3)
        return out

    # ── c20_9y's own trades: what a veto removes, and the within-day shuffle statistic ───────────────────────────
    def own_stats(self, M9):
        k = M9.sum(1)
        ssum = M9 @ self.y_ret
        wins = M9 @ self.y_win.astype(float)
        kd = np.stack([M9[:, ix].sum(1) for ix in self.yidx], axis=1)                     # n_cond x n_days
        ndays = (kd > 0).sum(1)
        mean0 = kd @ self.mu
        with np.errstate(divide="ignore", invalid="ignore"):
            fpc = np.where(self.nd > 0, 1.0 - kd / np.maximum(self.nd, 1), 0.0)
        var0 = (kd * fpc) @ self.s2
        z = np.where(var0 > 1e-12, (ssum - mean0) / np.sqrt(np.maximum(var0, 1e-12)), 0.0)   # negative = removes more loss than luck
        return {"k": k, "sum": ssum, "wins": wins, "ndays": ndays, "z": z}

    def account_stats(self, blocked_rows):
        D = self.sim_many(blocked_rows) - self.base_vec[None, :]
        return {"diff": D, "sum_diff": D.sum(1), "better": (D > 1e-9).sum(1), "worse": (D < -1e-9).sum(1)}

    def prefilter(self, own, acc):
        """every clause of the brief's veto bar except the shuffle p."""
        with np.errstate(divide="ignore", invalid="ignore"):
            wshare = own["wins"] / np.maximum(own["k"], 1)
        return ((own["k"] >= 8) & (own["ndays"] >= 4) & (own["sum"] < 0) & (wshare <= BAR_WIN_SHARE)
                & (acc["sum_diff"] > 0) & (acc["better"] > acc["worse"]))
