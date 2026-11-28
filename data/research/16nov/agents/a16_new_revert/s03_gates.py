"""s03: is there a "range day so far" state, known at the signal, in which the reversal signals pay?

For every event of s02 (and for a generic fade on the blind grid: against the last 20-minute move when it is at least
0.15 day-sigmas) five yes/no gates are read from rows <= i only:
  G1 quiet60   no new day high or low in the last 60 minutes (the range is established)
  G2 er15      efficiency since the open on 15-minute marks below 0.30
  G3 near_open the forward is within 0.5 day-sigmas of the day's first price
  G4 to_open   the trade points back toward the day's first price
  G5 er60w     efficiency of the last 60 minutes on 1-minute marks below 0.15
Table: n / days / mean first-touch % (stop -13, target +20, 40 min) with the gate ON and OFF. Exploratory: 5 gates x 9
event sets = 45 cells on 8 days; a cell is evidence only if it holds across ideas and days.
"""
import math
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
from apex import fastlab as FL  # noqa: E402

GATES = ("quiet60", "er15", "near_open", "to_open", "er60w")


def day_sigma(D, row=1800):
    fs = D["fs"]
    K = D["K"].astype(float)
    for r in range(row, row + 600, 10):
        F = fs[r]
        j = int(np.argmin(np.abs(K - F)))
        c = 0.5 * (D["opt"][r, j, 0, 0] + D["opt"][r, j, 0, 1])
        p = 0.5 * (D["opt"][r, j, 1, 0] + D["opt"][r, j, 1, 1])
        if np.isfinite(c) and np.isfinite(p):
            iv = float(c + p) / (0.7979 * F * math.sqrt(D["T"][r]))
            return F * iv / math.sqrt(252.0)
    return None


class State:
    def __init__(self, D):
        fs = FL._ffill0(D["fs"])
        self.fs = fs
        ok = np.isfinite(fs)
        self.f0 = fs[ok][0]
        self.sig = day_sigma(D)
        f = np.where(ok, fs, self.f0)
        hi, lo = np.maximum.accumulate(f), np.minimum.accumulate(f)
        new = (np.diff(hi, prepend=hi[0]) > 0) | (np.diff(lo, prepend=lo[0]) < 0)
        self.last_new = np.maximum.accumulate(np.where(new, np.arange(len(f)), 0))
        self.hi, self.lo = hi, lo

    def at(self, i, side):
        fs, f0, sig = self.fs, self.f0, self.sig
        sg = 1.0 if side == "CE" else -1.0
        m15 = [fs[r] for r in range(i, -1, -900)] + [f0]
        p15 = sum(abs(a - b) for a, b in zip(m15[:-1], m15[1:]))
        m1 = fs[i - 3600:i + 1:60]
        p1 = float(np.abs(np.diff(m1)).sum())
        disp = (fs[i] - f0) / sig
        return {"quiet60": (i - self.last_new[i]) >= 3600,
                "er15": (abs(fs[i] - f0) / p15 if p15 > 0 else 0.0) < 0.30,
                "near_open": abs(disp) < 0.5,
                "to_open": sg * disp < 0,
                "er60w": (abs(m1[-1] - m1[0]) / p1 if p1 > 0 else 0.0) < 0.15,
                "disp": disp, "age_ext_min": (i - self.last_new[i]) / 60.0, "rng_sig": (self.hi[i] - self.lo[i]) / sig}


def main():
    days = R.days(normal_only=True)
    S = {d: State(FL.load_day(d)) for d in days}
    print("day sigma (points):", {d[5:]: round(S[d].sig) for d in days})
    G = pickle.load(open(os.path.join(R.HERE, "out_s02_grid.pkl"), "rb"))
    sets = {}
    for w in "ABCD":
        E = pickle.load(open(os.path.join(R.HERE, f"out_s02_{w}.pkl"), "rb"))
        for n in E:
            sets[n] = [x for d in days for x in E[n][d]]
    # the generic fade on the blind grid: against the last 20-minute move of at least 0.15 sigma
    fade = []
    for d in days:
        st = S[d]
        for x in G[d]:
            i = x["i"]
            mv = st.fs[i] - st.fs[i - 1200]
            if abs(mv) >= 0.15 * st.sig and ((mv > 0) == (x["side"] == "PE")):
                fade.append(dict(x, day=d))
    sets["GRID_fade20"] = fade
    for x in sets["GRID_fade20"]:
        pass
    use = ["A0_base", "A5_maxx60", "B0_base", "B3_noER", "C0_base", "C2_wide", "D0_base", "D3_vw5", "GRID_fade20"]
    rows = []
    for n in use:
        ev = sets[n]
        for x in ev:
            x.update(S[x["day"]].at(x["i"], x["side"]))
        allm = np.mean([x["ft"] for x in ev]) if ev else float("nan")
        print(f"\n{n}: n {len(ev)}, days {len({x['day'] for x in ev})}, mean ft {allm:+.2f}, opt30 {np.mean([x['opt30'] for x in ev]):+.2f}, pts30 {np.mean([x['pts30'] for x in ev]):+.1f}")
        for g in GATES:
            on = [x for x in ev if x[g]]
            off = [x for x in ev if not x[g]]

            def cell(v):
                if not v:
                    return "n   0"
                byd = {}
                for x in v:
                    byd.setdefault(x["day"], []).append(x["ft"])
                dm = [np.mean(q) for q in byd.values()]          # day-clustered: the mean of day means
                return (f"n {len(v):4d} days {len(byd)} ft {np.mean([x['ft'] for x in v]):+6.2f} day-mean {np.mean(dm):+6.2f} "
                        f"days+ {sum(q > 0 for q in dm)}/{len(dm)} pts30 {np.mean([x['pts30'] for x in v]):+6.1f}")
            print(f"   {g:10s} ON  {cell(on)}   | OFF {cell(off)}")
            rows.append((n, g, len(on), len(off)))
    pickle.dump({n: sets[n] for n in use}, open(os.path.join(R.HERE, "out_s03_events.pkl"), "wb"))


if __name__ == "__main__":
    main()
