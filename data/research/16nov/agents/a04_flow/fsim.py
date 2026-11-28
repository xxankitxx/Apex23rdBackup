"""A small copy of apex/conductor/account_sim.simulate_day (as it stood on 16 Nov 16:48, with the account's
|delta| rule; no tier-2 take-over, which lab.account does not use either) for fast repeated runs (first trigger wins, one position at
a time, all-in in whole lots on Rs 1,00,000 fresh every day, same-second ties by pool order). check() compares it
with lab.account on the live pool; s09 showed it agrees to the last digit, with and without a veto.
"""
import numpy as np

import flowlib as F
from flowlib import lab
from apex import config
from apex.engine import conductor as cond

LOT, CAP0 = int(config.LOT_SIZE), float(config.START_CAPITAL)
DAYS = lab.DISCOVERY


class Pool:
    def __init__(self, members=None):
        B = lab.books_by_day()
        self.members = list(members or F.LIVE)
        self.P = []
        for di, day in enumerate(DAYS):
            lst = []
            for pi, b in enumerate(self.members):
                for t in (B[day].get(b) or {}).get("trades") or []:
                    if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                        continue
                    trig = float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"])
                    lst.append({"day": di, "trig": trig, "prio": pi, "book": b, "t_out": float(t["t_out"]), "entry": float(t["entry"]),
                                "exit": float(t["exit"]), "ret": float(t.get("ret_pct") or 0.0), "t": t})
            lst.sort(key=lambda x: (x["trig"], x["prio"]))
            self.P.extend(lst)
        self.n = len(self.P)
        self.day_of = np.array([p["day"] for p in self.P])
        self.idx_day = [np.where(self.day_of == d)[0] for d in range(len(DAYS))]
        self.rows = [(DAYS[p["day"]], p["book"], p["t"]) for p in self.P]
        # 16 Nov, 16:48: the engine's simulator now refuses |delta| under config.CONDUCTOR_MIN_DELTA at the account
        self.dblock = np.array([cond.delta_block(p["t"].get("weather_trig"), p["t"]) is not None for p in self.P], bool)
        self.base = self.sim(np.zeros(self.n, bool))

    def sim(self, blocked, detail=False):
        out = np.zeros(len(DAYS))
        taken = []
        for d, ix in enumerate(self.idx_day):
            cap, held = CAP0, None
            for i in ix:
                p = self.P[i]
                if held is not None:
                    if p["trig"] <= held[0]:
                        continue
                    if p["trig"] < held[1] or (p["trig"] == held[1] and p["book"] == held[2]):
                        continue
                    held = None
                if blocked[i] or self.dblock[i]:
                    continue
                lots = int(cap // (p["entry"] * LOT))
                if lots < 1:
                    continue
                pnl = round((p["exit"] - p["entry"]) * lots * LOT, 2)
                cap = round(cap + pnl, 2)
                held = (p["trig"], p["t_out"], p["book"])
                taken.append((i, pnl))
            out[d] = round(100.0 * (cap / CAP0 - 1.0), 3)
        return (out, taken) if detail else out

    def mask(self, block):
        return F.mask(block, self.rows)

    def check(self):
        ref = lab.account(members=self.members)
        return max(abs(self.base[d] - ref[day]["ret_day_pct"]) for d, day in enumerate(DAYS))

    def line(self, blocked, tag=""):
        res, taken = self.sim(blocked, detail=True)
        diff = res - self.base
        w = sum(1 for _, p in taken if p > 0)
        l = sum(1 for _, p in taken if p < 0)
        return (f"{tag}: account {res.sum():+.1f} ({diff.sum():+.1f} vs live), w/o best day {res.sum() - res.max():+.1f}, days up {int((res > 0).sum())}/13, "
                f"trades {len(taken)} (W {w}, L {l}), better {int((diff > 1e-9).sum())} worse {int((diff < -1e-9).sum())} same {int((np.abs(diff) <= 1e-9).sum())}, "
                f"first 7 sessions {diff[:7].sum():+.1f}, last 6 {diff[7:].sum():+.1f}"), res, diff
