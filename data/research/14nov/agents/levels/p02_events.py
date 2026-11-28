"""levels 02: event study on the UNDERLYING (forward points, no option pricing), FOUND split only.
For each level (pdh pdl pdc open p5h p5l and the 100-point round numbers) and each approach direction:
  touch   the forward comes within tol of the level after being >= away below (above) it within the last W s
  REJ     after the touch, it falls r points off its high made since the touch, before poking pmax beyond the level
  FAIL    it poked >= pmax beyond, then came back c points inside the level within w s  (failed break)
  HOLD    it poked >= pmax beyond and stayed beyond the level for h s (break and hold)
REJ and FAIL trade AGAINST the approach (fade the level); HOLD trades WITH it. Outcomes in the trade direction."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd

FS = np.load(os.path.join(HERE, "cache_fs_found.npy")).astype(float)
INFO = json.load(open(os.path.join(HERE, "cache_info_found.json")))
N = FS.shape[1]
TOL, AWAY, W, R, PMAX, C, WW, H = 5.0, 30.0, 1800, 12.0, 12.0, 8.0, 900, 300
T0, T1 = 300, 345 * 60


def outcomes(S, e, sg):
    o = {}
    for h in (300, 900, 1800, 3600):
        j = min(e + h, N - 1)
        o[f"r{h}"] = sg * (S[j] - S[e])
    seg = sg * (S[e:min(e + 3600, N)] - S[e])
    o["mfe"] = float(np.nanmax(seg[:1800])); o["mae"] = float(np.nanmin(seg[:1800]))
    up = np.flatnonzero(seg >= 40); dn = np.flatnonzero(seg <= -35)
    a = up[0] if len(up) else 10 ** 9; b = dn[0] if len(dn) else 10 ** 9
    o["win"] = 1.0 if a < b else (0.0 if b < a else np.nan)
    return o


def episodes(S, L, from_below):
    """yield (kind, event_row, touch_row, ntouch) for one level and one approach side"""
    x = S if from_below else -S
    lv = L if from_below else -L
    near = x >= lv - TOL
    cross = np.flatnonzero(near[1:] & ~near[:-1]) + 1
    out = []; k = 0; busy = -1
    for t in cross:
        if t < busy or t < T0 or t > T1:
            continue
        lo = np.nanmin(x[max(0, t - W):t])
        if not (lo <= lv - AWAY):
            continue
        k += 1
        end = min(N, t + WW)
        seg = x[t:end]
        M = np.maximum.accumulate(seg)
        brk = np.flatnonzero(M >= lv + PMAX)
        b0 = brk[0] if len(brk) else len(seg)
        rej = np.flatnonzero((seg[:b0] <= M[:b0] - R) & (seg[:b0] < lv))
        if len(rej):
            out.append(("REJ", t + int(rej[0]), t, k)); busy = t + int(rej[0])
            continue
        if len(brk):
            sb = seg[b0:]
            fail = np.flatnonzero(sb <= lv - C)
            # hold: stayed above lv for H consecutive seconds since the break
            ab = sb > lv
            run = np.convolve(ab.astype(int), np.ones(H, int), "valid") if len(ab) >= H else np.array([])
            hold = np.flatnonzero(run == H)
            f0 = fail[0] if len(fail) else 10 ** 9
            h0 = (hold[0] + H - 1) if len(hold) else 10 ** 9
            if f0 < h0 and f0 < 10 ** 9:
                out.append(("FAIL", t + b0 + int(f0), t, k)); busy = t + b0 + int(f0)
            elif h0 < 10 ** 9:
                out.append(("HOLD", t + b0 + int(h0), t, k)); busy = t + b0 + int(h0)
            else:
                busy = end
        else:
            busy = end
    return out


rows = []
for di, inf in enumerate(INFO):
    S = FS[di]
    if not np.isfinite(S[T0:T1]).all():
        S = pd.Series(S).ffill().bfill().to_numpy()
    em = inf["em"]
    lv = {k: inf[k] for k in ("pdh", "pdl", "pdc", "open", "p5h", "p5l")}
    lo, hi = np.nanmin(S[T0:T1]), np.nanmax(S[T0:T1])
    # round numbers that could be reached today: from the open's 2-sigma band (known at the open)
    o = inf["open"]
    for R100 in np.arange(np.floor((o - 2 * em) / 100) * 100, np.ceil((o + 2 * em) / 100) * 100 + 1, 100):
        lv[f"r{int(R100)}"] = float(R100)
    for name, L in lv.items():
        for fb in (True, False):
            for kind, e, t, k in episodes(S, L, fb):
                if e > T1:
                    continue
                appr = 1.0 if fb else -1.0                       # direction of the approach
                sg = -appr if kind in ("REJ", "FAIL") else appr  # trade direction
                mv20 = appr * (S[e] - S[max(0, e - 1200)]); mv60 = appr * (S[e] - S[max(0, e - 3600)])
                dopen = appr * (S[e] - o)
                rows.append(dict(day=inf["day"], expd=inf["expd"], dte=inf["dte"], lvl="r100" if name[0] == "r" and name[1].isdigit() else name,
                                 kind=kind, side="CE" if sg > 0 else "PE", fb=fb, e=e, t=t, k=k, em=em,
                                 mv20=mv20 / em, mv60=mv60 / em, dopen=dopen / em, gap=(o - inf["pdc"]) / em, **outcomes(S, e, sg)))
E = pd.DataFrame(rows)
E.to_parquet(os.path.join(HERE, "events_found.parquet"))
print(len(E), "events on", E.day.nunique(), "sessions")
agg = dict(n=("r900", "size"), days=("day", "nunique"), r300=("r300", "mean"), r900=("r900", "mean"), r1800=("r1800", "mean"), r3600=("r3600", "mean"),
           mfe=("mfe", "mean"), mae=("mae", "mean"), win=("win", "mean"))
pd.set_option("display.width", 250)
for ex in (False, True):
    print("\n=== expiry" if ex else "\n=== normal")
    Z = E[E.expd == ex]
    print(Z.groupby(["kind", "lvl"]).agg(**agg).round(1).to_string())
    print(Z.groupby(["kind"]).agg(**agg).round(1).to_string())
