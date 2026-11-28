"""gridlib: load the blind-buy grid (s01) and add the option-side gate variables. All of them causal (known at row i)."""
import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TMY = 365.0 * 375.0          # trading minutes in the engine's theta year


def load():
    fs = sorted(glob.glob(os.path.join(HERE, "grid_2026-*.parquet")))
    df = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    sg = df["sg"]
    for L in (60, 180, 300, 600, 900, 1200, 1800, 3600):
        df[f"m{L}"] = df[f"mom{L}"] * sg                 # the index move over L s IN THE TRADE'S DIRECTION
    for W in (300, 600, 900, 1200, 1800, 3600):
        df[f"b{W}"] = df[f"brk{W}"] * sg                 # > 0: the forward is beyond its W-s range in the trade's direction
    d, g, th = df["o_delta"], df["o_gamma"], df["o_theta"]
    for H, tgt in ((10, 0.10), (10, 0.05), (15, 0.10), (5, 0.05)):
        need = tgt * df["ask"] + (df["ask"] - df["bid"]) + H * th     # premium points the mid must gain: target + spread + theta
        df[f"req{H}_{int(tgt * 100)}"] = (-d + np.sqrt(d * d + 2.0 * g * need)) / g
    df["req"] = df["req10_10"]                           # index points needed for +10 % at the bid after 10 minutes of theta
    df["req_ratio"] = df["m600"] / df["req"]             # delivered (net, signed, last 10 min) / required
    df["req_ratio_rng"] = df["rng600"] / df["req"]       # delivered as the 10-minute range / required
    for W in (600, 900, 1800):
        df[f"rent{W}"] = 0.5 * g * df[f"rvm{W}"] / th    # realised / implied variance on the trading clock (gamma rent)
        df[f"rv_ann{W}"] = 100.0 * np.sqrt(df[f"rvm{W}"] * TMY) / df["F"]   # realised vol, annualised on the theta clock, vol pts
        df[f"iv_rv{W}"] = df["o_iv"] / df[f"rv_ann{W}"]
    df["theta10_pct"] = 100.0 * 10.0 * th / df["ask"]    # % of the premium that 10 minutes of theta costs
    df["gam25"] = g * 25.0                               # delta gained on a 25-point move
    df["gearing"] = d * df["F"] / df["ask"]
    df["win"] = (df["ret"] > 0).astype(float)
    return df


def ev(df, mask=None, col="ret"):
    """event-study line for the rows in mask: n, sessions, mean, winners, and the session-clustered view."""
    g = df if mask is None else df[mask]
    g = g[np.isfinite(g[col])]
    if not len(g):
        return dict(n=0, days=0, mean=np.nan, win=np.nan, dmean=np.nan, t=np.nan, dpos=0, wo_best=np.nan)
    dm = g.groupby("day")[col].mean()
    t = float(dm.mean() / (dm.std(ddof=1) / np.sqrt(len(dm)))) if len(dm) > 2 and dm.std(ddof=1) > 0 else np.nan
    return dict(n=len(g), days=len(dm), mean=float(g[col].mean()), win=float((g[col] > 0).mean()), dmean=float(dm.mean()), t=t,
                dpos=int((dm > 0).sum()), wo_best=float((dm.sum() - dm.max()) / max(len(dm) - 1, 1)))


def line(name, e):
    return (f"{name:<46s} n {e['n']:5d} days {e['days']:2d}  mean {e['mean']:+6.2f}  win {100 * e['win']:4.0f} %  "
            f"day-mean {e['dmean']:+6.2f} (t {e['t']:+5.2f}, {e['dpos']}/{e['days']} up, w/o best {e['wo_best']:+6.2f})")


def paired(df, m_on, m_off, col="ret"):
    """gate ON minus gate OFF inside the same sessions: mean of the per-session differences, t over sessions, sessions > 0."""
    a = df[m_on & np.isfinite(df[col])].groupby("day")[col].mean()
    b = df[m_off & np.isfinite(df[col])].groupby("day")[col].mean()
    d = (a - b).dropna()
    if len(d) < 3:
        return dict(days=len(d), diff=np.nan, t=np.nan, pos=0)
    return dict(days=len(d), diff=float(d.mean()), t=float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), pos=int((d > 0).sum()))
