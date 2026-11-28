"""ensemble step 2: the scheduler search on the FOUND bank only.

A schedule, per day type, is an ordered list of units (family, exit variant, time window[, regime gate]); the order
is the priority when two signals fall on the same second. The account replays exactly as arena.run_day: signals in
time order (ties by priority), a signal is skipped while a position is open or cooling (i < free), free = exit + 60 s;
each day compounds from fresh capital; day_sum = the sum of the daily % results over every session of that type.

Selection: greedy forward. Each step adds the unit that most raises found day_sum, but only if it raises day_sum in
BOTH halves of found (7 May-28 Jul, 29 Jul-16 Oct) by a margin; stops when nothing does. Every candidate looked at is
counted (multiple testing)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd

WINS = {"all": (0, 400), "am": (0, 135), "pm": (135, 400), "open": (0, 75), "mid": (75, 255), "late": (255, 400)}
COOL = 60
MIDDAY = "2026-07-29"


class Bank:
    def __init__(self, B, days_by_typ):
        B = B.sort_values(["day", "i"]).reset_index(drop=True)
        self.B = B
        self.days = days_by_typ
        self.fams = sorted(B.fam.unique()); self.exits = sorted(B.exit.unique())
        self.fid = B.fam.map({f: k for k, f in enumerate(self.fams)}).to_numpy()
        self.xid = B.exit.map({f: k for k, f in enumerate(self.exits)}).to_numpy()
        self.minute = (B.i.to_numpy() // 60)
        self.i = B.i.to_numpy(); self.i_out = B.i_out.to_numpy(); self.ret = B.ret.to_numpy()
        self.dayv = B.day.to_numpy(); self.typ = B.typ.to_numpy()
        self.er = B.er3600.to_numpy(); self.drng = B.drng.to_numpy(); self.rvr = B.rvr.to_numpy()

    def mask(self, u):
        f, x, w = u[0], u[1], u[2]
        lo, hi = WINS[w]
        m = (self.fid == self.fams.index(f)) & (self.xid == self.exits.index(x)) & (self.minute >= lo) & (self.minute < hi)
        if len(u) > 3 and u[3]:
            g = u[3]
            if g == "trend":
                m &= np.nan_to_num(self.er, nan=0) >= 0.30
            elif g == "chop":
                m &= np.nan_to_num(self.er, nan=1) < 0.30
            elif g == "quiet":
                m &= np.nan_to_num(self.drng, nan=9) < 0.9
            elif g == "wide":
                m &= np.nan_to_num(self.drng, nan=0) >= 0.9
        return m

    def run(self, units, typ):
        """-> (per-day % series over every day of typ, taken-trade rets, taken-trade rows)"""
        prio = np.full(len(self.B), 10 ** 6)
        tm = self.typ == typ
        for k, u in enumerate(units):
            m = self.mask(u) & tm & (prio > k)
            prio[m] = k
        sel = np.flatnonzero(prio < 10 ** 6)
        days = self.days[typ]
        dd = dict.fromkeys(days, 0.0)
        taken = []
        if len(sel):
            o = sel[np.lexsort((prio[sel], self.i[sel], self.dayv[sel]))]
            cur = None; free = -1; acc = 1.0
            for r in o:
                d = self.dayv[r]
                if d != cur:
                    if cur is not None:
                        dd[cur] = 100 * (acc - 1)
                    cur = d; free = 60; acc = 1.0
                if self.i[r] < free:
                    continue
                acc *= 1 + self.ret[r] / 100.0
                free = self.i_out[r] + COOL
                taken.append(r)
            dd[cur] = 100 * (acc - 1)
        return pd.Series(dd).reindex(days).fillna(0.0), np.array(taken, int)

    def score(self, units, typ):
        s, tk = self.run(units, typ)
        h1 = s[s.index < MIDDAY].sum(); h2 = s[s.index >= MIDDAY].sum()
        sd = s.std(ddof=1)
        r = self.ret[tk] if len(tk) else np.array([])
        return dict(day_sum=round(s.sum(), 1), h1=round(h1, 1), h2=round(h2, 1), t=round(s.mean() / (sd / np.sqrt(len(s))), 2) if sd > 0 else 0,
                    trades=len(tk), per_day=round(len(tk) / len(s), 2), per_trade=round(r.mean(), 2) if len(r) else 0,
                    winners=round(100 * (r > 0).mean(), 1) if len(r) else 0, days_up=int((s > 0).sum()), n=len(s))


def greedy(bank, typ, cands, start=(), margin=5.0, max_units=10, log=None):
    units = list(start)
    base = bank.score(units, typ)
    tried = 0
    while len(units) < max_units:
        best = None
        for u in cands:
            if u in units:
                continue
            tried += 1
            sc = bank.score(units + [u], typ)
            if sc["h1"] >= base["h1"] + margin and sc["h2"] >= base["h2"] + margin:
                if best is None or sc["day_sum"] > best[1]["day_sum"]:
                    best = (u, sc)
        if best is None:
            break
        units.append(best[0]); base = best[1]
        if log is not None:
            log.append(dict(typ=typ, add=list(best[0]), **base))
        print(f"  + {best[0]} -> {base}", flush=True)
    return units, base, tried
