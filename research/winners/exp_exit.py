"""3 Dec (owner: "ok go ahead"), idea 4: expiry-day exits on the earlier year's REAL option seconds.

The live leader (ts_c20_9y) differs from c20_9y on expiry days by a take-profit at +60 %, chosen on the recorded
days only. Here the 659 expiry breakout entries of the 48 earlier expiry days (data/research/hist1s/expiry_real,
each trade priced on its own contract's broker seconds, cached: NO broker call is made) are re-walked under exits
written before any result. The entries are the recorded ones (a different exit would also move later entries; the
cache holds only these windows, 15 minutes each, the expiry-day hold).

    py -3.13 research/winners/exp_exit.py            -> out/exp_exit.txt"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = r"D:\ApexOptions"
W = os.path.join(ROOT, "data", "research", "14nov", "work")
sys.path.insert(0, ROOT); sys.path.insert(0, W)
import warnings; warnings.filterwarnings("ignore")
from apex import fastlab as FL                                             # noqa: E402
import lab1s, hist1s                                                       # noqa: E402
import s31_expiry_real as S                                                # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
N = FL.N
PEX0 = dict(FL.PEX)
VAR = {                                                 # name: (changes to the day's P, changes to the profit floor)
    "as recorded (c20_9y on expiry day)": ({}, {}),
    "take profit +40 %": (dict(tp=0.40), {}),
    "take profit +60 % (the live leader)": (dict(tp=0.60), {}),
    "take profit +100 %": (dict(tp=1.00), {}),
    "floor keeps 70 % from +40 % (was +60 %)": ({}, dict(GB_ARM=0.40)),
    "floor keeps 85 % from +60 %": ({}, dict(GB_KEEP=0.85)),
    "break-even floor from +8 % (was +15 %)": ({}, dict(BE_ARM=0.08)),
    "no premium trail (forward trail only)": (dict(ptrail=False), {}),
    "stop 10 % (was 15 %)": (dict(sl=0.10), {}),
    "stop 20 %": (dict(sl=0.20), {}),
    "forward trail 15 points (was 25)": (dict(trail=15.0), {}),
    "forward trail 40 points": (dict(trail=40.0), {}),
}


def window(day, expiry, side, K, i):
    i1 = int(min(i + 899, N - 1))
    p = os.path.join(hist1s.OUT, "opt", f"{expiry}_{'call' if side == 'CE' else 'put'}_{int(K)}_{day}_{int(i)}_{i1}.parquet")
    if not os.path.exists(p):
        return None
    return hist1s.grid_window(pd.read_parquet(p), day, int(i), i1)


def rewalk(D, i, side, K, px, P):
    c = 0 if side == "CE" else 1
    opt = np.full((N, 1, 2, 2), np.nan, np.float32)
    opt[:, 0, c, 0] = px * (1 - S.HALF); opt[:, 0, c, 1] = px * (1 + S.HALF)
    a = i + 1
    if not np.isfinite(opt[a, 0, c, 1]):
        nx = np.flatnonzero(np.isfinite(px[a:a + 30]))
        if not len(nx):
            return None
        opt[a:a + nx[0], 0, c, :] = opt[a + nx[0], 0, c, :]
    Dm = FL.Day(dict(D)); Dm["opt"] = opt; Dm["K"] = np.array([float(K)])
    return FL.exit_ladder(Dm, i, side, 0, P)


def same_side(tr):
    out, last = [], None
    for t in tr:
        if last is not None and last["ret"] <= 0 and last["side"] == t["side"]:
            continue
        out.append(t); last = t
    return out


def dpct(tr):
    return 100.0 * (float(np.prod([1 + t["ret"] / 100.0 for t in tr])) - 1.0) if tr else 0.0


def main():
    X = pd.read_parquet(os.path.join(ROOT, "data", "research", "hist1s", "expiry_real.parquet")).sort_values(["day", "i_in"])
    res = {k: {} for k in VAR}
    miss = bad = 0
    for day, g in X.groupby("day"):
        D = lab1s.session(day)
        if D is None:
            continue
        for k in VAR:
            res[k][day] = []
        for r in g.itertuples():
            i = int(r.i_in) - 1
            px = window(day, D["expiry"], r.side, r.K, i)
            if px is None:
                miss += 1; continue
            for k, (dp, df) in VAR.items():
                FL.PEX.clear(); FL.PEX.update(PEX0, **df)
                t = rewalk(D, i, r.side, r.K, px, dict(D["P"], **dp))
                if t is None:
                    continue
                if k.startswith("as recorded") and abs(t["ret"] - float(r.ret)) > 0.05:
                    bad += 1
                res[k][day].append(t)
    FL.PEX.clear(); FL.PEX.update(PEX0)
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    days = sorted(res[next(iter(VAR))]); h = len(days) // 2
    P(f"{len(days)} earlier expiry days, {days[0]} to {days[-1]} (halves split at {days[h]}); {len(X)} recorded entries, "
      f"{miss} without a cached window, {bad} whose re-walk differs from the recorded result")
    P(f"{'exit':42s} trades losing  won   mean    day sum   1st half 2nd half  worst | same-side rule: trades losing  day sum   1st / 2nd")
    for k in VAR:
        def blk(f):
            per = {d: f(res[k][d]) for d in days}
            tr = [t for d in days for t in per[d]]
            ds = {d: dpct(per[d]) for d in days}
            return (len(tr), sum(t["ret"] <= 0 for t in tr), float(np.mean([t["ret"] for t in tr])), sum(ds.values()),
                    sum(ds[d] for d in days[:h]), sum(ds[d] for d in days[h:]), min(ds.values()))
        a = blk(lambda t: t); b = blk(same_side)
        P(f"{k:42s} {a[0]:5d} {a[1]:6d} {100 * (1 - a[1] / a[0]):3.0f}% {a[2]:+6.2f} {a[3]:+9.1f}  {a[4]:+8.1f} {a[5]:+8.1f} {a[6]:+6.1f} |"
          f" {b[0]:20d} {b[1]:6d} {b[3]:+8.1f}  {b[4]:+7.1f} / {b[5]:+7.1f}")
    open(os.path.join(OUT, "exp_exit.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
