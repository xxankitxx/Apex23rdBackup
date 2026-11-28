"""ctl: is an idea's entry better than a random minute of the same sessions? (uses the grid of s03)

For every trade of the idea, a control trade is drawn on the SAME session, in the idea's own entry hours, from the grid
(the plain ladder bought at second 30 of a minute):
  "dir"   the control buys the direction of the day so far (call if the price is above the open, put if below)
  "side"  the control buys the same side as the idea's trade (this hands the control the idea's knowledge of the side)
  "blind" the control buys a random side
p = the share of 4,000 control draws whose sum of trade % is at least the idea's. A small p says the EVENT adds
something over "be in the market with the day at some point of these sessions".
(s05 ran a slower first version of this file that drew without replacement; the numbers agree to the first decimal
of z.)"""
import numpy as np

import runlib as R

_G = {}


def grid():
    if "G" not in _G:
        _G["G"] = R.load("out_s03_grid.pkl")["G"]
    return _G["G"]


def control(by_day, t0, t1, t1x=None, mode="dir", n=4000, seed=7, idle_only=False):
    G = grid()
    rng = np.random.default_rng(seed)
    obs = sum(t["ret"] for d in by_day for t in by_day[d])
    sums = np.zeros(n)
    k_all = 0
    for day in sorted(by_day):
        trs = by_day[day]
        if not trs:
            continue
        g = G[day]
        hi = (t1x if (g["dte0"] and t1x is not None) else t1)
        m = (g["rows"] >= t0) & (g["rows"] <= hi)
        if idle_only:
            m &= ~g["busy"]
        d = np.where(g["mv_open"] > 0, 0, 1)
        k = len(trs)
        k_all += k
        sides = np.array([0 if t["side"] == "CE" else 1 for t in trs])
        idx = np.flatnonzero(m)
        pick = idx[rng.integers(0, len(idx), size=(n, k))]            # with replacement (k is small against the pool)
        if mode == "dir":
            c = d[pick]
        elif mode == "side":
            c = np.broadcast_to(sides, (n, k))
        else:
            c = rng.integers(0, 2, size=(n, k))
        sums += np.nansum(g["ret"][pick, c], axis=1)
    return dict(obs=obs, n=k_all, ctl_mean=float(sums.mean()), ctl_sd=float(sums.std()), p=float((sums >= obs - 1e-9).mean()),
                z=float((obs - sums.mean()) / sums.std()) if sums.std() > 0 else float("nan"))


def show(name, by_day, t0, t1, t1x=None, modes=("dir", "side", "blind")):
    out = {}
    for mode in modes:
        out[mode] = control(by_day, t0, t1, t1x, mode)
    k = modes[0]
    print(f"{name:<12} {out[k]['n']:3d} trades, sum {out[k]['obs']:+7.1f} | " + " | ".join(
        f"{m}: control {out[m]['ctl_mean']:+6.1f} +/- {out[m]['ctl_sd']:5.1f}, z {out[m]['z']:+.2f}, p {out[m]['p']:.3f}" for m in out), flush=True)
    return out
