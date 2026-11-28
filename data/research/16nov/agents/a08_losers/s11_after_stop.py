"""s11: was the -15 % premium stop too TIGHT? For every trade of c20_9y and of the live account closed by SL, the
per-second bid AFTER the engine's exit (paths.pkl keeps 30 minutes of tail), and a counterfactual with a wider stop
(-20, -25, -30 %): hold on until the wider stop, the forward trail (25 pts expiry / 40 pts normal, from the best
smoothed forward since entry) or the clock (15 min expiry / 90 min normal, capped by the 30-minute tail).
Approximate: the engine's profit floors are left out, the forward is smoothed from the entry second only."""
import os
import pickle
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 300)
HERE = os.path.dirname(os.path.abspath(__file__))
PATHS = pickle.load(open(os.path.join(HERE, "paths.pkl"), "rb"))


def ema(x, tau=5.0):
    out = np.empty(len(x)); prev = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v):
            prev = v if not np.isfinite(prev) else prev + (v - prev) / tau
        out[i] = prev
    return out


def wider(p, X, side):
    """ret % with a stop at -X instead of -15 %, from the engine's exit second on."""
    e, n = p["entry"], p["n_held"]
    b = np.asarray(p["bid"], float)
    fs = ema(np.asarray(p["fwd"], float))
    trail = 25.0 if p["expiry_day"] else 40.0
    clock = 900 if p["expiry_day"] else 5400
    ce = side == "CE"
    best = fs[0]
    last = len(b) - 2
    for i in range(1, last + 1):
        if np.isfinite(fs[i]):
            best = max(best, fs[i]) if ce else min(best, fs[i])
        if i < n:
            continue
        why = None
        if np.isfinite(b[i]) and b[i] <= e * (1 - X):
            why = "SL"
        elif np.isfinite(fs[i]) and ((best - fs[i]) if ce else (fs[i] - best)) >= trail:
            why = "TRAIL"
        elif i >= clock:
            why = "TIME"
        elif i == last:
            why = "TAIL_END"
        if why:
            q = b[i + 1] if np.isfinite(b[i + 1]) else b[i]
            return 100.0 * (q / e - 1.0), why, i
    return p["ret_pct"], "NONE", n


base = lab.account()
acc_keys = [(t["src"], day, t["key"], int(round(t["t_in"]))) for day, r in base.items() for t in r["trades"]]
for title, keys in (("c20_9y", [k for k in PATHS if k[0] == "c20_9y"]), ("the live account", [k for k in acc_keys if k in PATHS])):
    rows = []
    for k in keys:
        p = PATHS[k]
        if "SL" not in p["reason"]:
            continue
        n = p["n_held"]
        b = np.asarray(p["bid"], float)
        side = k[2].split("|")[4]
        clock = 900 if p["expiry_day"] else 5400
        end = min(len(b) - 1, max(n + 1, clock))
        seg = b[n:end + 1]
        seg10 = b[n:min(len(b), n + 600)]
        f = np.asarray(p["fwd"], float)
        adv = (f[0] - f[min(n, len(f) - 1)]) * (1 if side == "CE" else -1)
        r = {"day": k[1], "book": k[0], "side": side, "entry": p["entry"], "held_s": n, "ret": round(p["ret_pct"], 1), "fwd_pts_against_at_stop": round(float(adv), 1),
             "max_next10min": round(100 * (np.nanmax(seg10) / p["entry"] - 1), 1) if np.isfinite(seg10).any() else None,
             "min_next10min": round(100 * (np.nanmin(seg10) / p["entry"] - 1), 1) if np.isfinite(seg10).any() else None,
             "back_above_entry_10min": bool(np.nanmax(seg10) >= p["entry"]) if np.isfinite(seg10).any() else None}
        for X in (0.20, 0.25, 0.30):
            ret, why, i = wider(p, X, side)
            r[f"stop{int(X * 100)}"] = round(ret, 1)
            r[f"why{int(X * 100)}"] = why
        rows.append(r)
    R = pd.DataFrame(rows).sort_values(["day", "held_s"])
    print(f"\n=== {title}: {len(R)} trades closed by the -15 % stop (12 sessions with a path) ===")
    print(R.to_string(index=False))
    print(f"sum as traded {R.ret.sum():+.1f} %;  with a stop at -20 %: {R.stop20.sum():+.1f};  -25 %: {R.stop25.sum():+.1f};  -30 %: {R.stop30.sum():+.1f}")
    for X in (20, 25, 30):
        d = R[f"stop{X}"] - R.ret
        print(f"  stop -{X} %: better on {int((d > 0.05).sum())} trades, worse on {int((d < -0.05).sum())}, net {d.sum():+.1f} %; "
              f"exits: {R[f'why{X}'].value_counts().to_dict()}; days better {int((d.groupby(R.day).sum() > 0.05).sum())}, worse {int((d.groupby(R.day).sum() < -0.05).sum())}")
    print(f"  back above the entry price within 10 minutes of the stop: {int(R.back_above_entry_10min.sum())} of {len(R)};  "
          f"median forward points against at the stop: {R.fwd_pts_against_at_stop.median():.1f};  stopped inside 2 minutes: {int((R.held_s <= 120).sum())}")
