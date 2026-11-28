"""meanrev library: Ornstein-Uhlenbeck / Bollinger mean-reversion entries for the arena (every input causal: rows <= i).

  x      = the smoothed forward D["fs"] (forward-filled)
  m      = EMA(x, tau)                         the reversion level (an OU process' running mean)
  d      = x - m                               the deviation
  s_d    = sqrt(var_1s * tau / 2)              the deviation's expected standard deviation if x were a random walk
           (var_1s = realised variance per second from overlapping 30-s returns over the trailing 30 minutes)
  z      = d / s_d                             the Bollinger / OU z-score on realised vol

Entries (bets AGAINST the stretch):
  "re"  Bollinger re-entry: |z| reached z0 within the last tau seconds and now crosses back inside z1 = f * z0
        (the stretch has turned; fading AT the crossing loses because the move keeps going, m01).
  "ex"  exhaustion: |z| >= z0 and the 60-s velocity has turned against the stretch (first derivative through zero).
Exits: a clock of `hold` seconds (the reversion half-life scale), optional premium target tp = k * |d| * |delta| /
premium (reversion to the mean, translated through the option's delta), the account's 15 % stop.
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np, pandas as pd
from scipy.signal import lfilter
from apex import fastlab as FL

N = FL.N


def ema(x, tau):
    a = 1.0 / tau
    y, _ = lfilter([a], [1, -(1 - a)], x, zi=[(1 - a) * x[0]])
    return y


def series(D, tau, L=30, W=1800):
    fs = pd.Series(D["fs"]).ffill().to_numpy()
    ok = np.isfinite(fs)
    if ok.sum() < 3000:
        return None
    f0 = np.flatnonzero(ok)[0]
    x = fs.copy(); x[:f0] = fs[f0]                      # before the first quote: nothing is known, masked below
    r = np.full(N, np.nan); r[L:] = x[L:] - x[:-L]
    v1 = pd.Series(r * r).rolling(W, min_periods=W // 3).mean().to_numpy() / L
    d = x - ema(x, tau)
    z = d / np.sqrt(v1 * tau / 2.0)
    z[: f0 + max(900, tau)] = np.nan
    vel = np.full(N, np.nan); vel[60:] = x[60:] - x[:-60]
    return dict(x=x, d=d, z=z, vel=vel)


def raw(D, kind, tau, z0, f=0.5):
    """[(i, sg, |d_i|)] with sg = +1 a call (bet up), -1 a put; at most one per side per tau seconds."""
    S = series(D, tau)
    if S is None:
        return []
    z, vel, d = S["z"], S["vel"], S["d"]
    out = []
    with np.errstate(invalid="ignore"):
        if kind == "re":
            zmax = pd.Series(z).rolling(tau, min_periods=10).max().to_numpy()
            zmin = pd.Series(z).rolling(tau, min_periods=10).min().to_numpy()
            z1 = f * z0
            pairs = ((-1, (zmax >= z0) & (z < z1), z < z1), (1, (zmin <= -z0) & (z > -z1), z > -z1))
            for sg, m, inside in pairs:
                m = m & np.r_[False, ~inside[:-1]]
                out += [(int(i), sg) for i in np.flatnonzero(m)]
        elif kind == "ex":
            for sg, m in ((-1, (z >= z0) & (vel <= 0)), (1, (z <= -z0) & (vel >= 0))):
                m = m & np.r_[False, ~m[:-1]]
                out += [(int(i), sg) for i in np.flatnonzero(m)]
    res = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for i, sg in sorted(out):
        if i - last[sg] >= tau:
            last[sg] = i
            res.append((i, sg, abs(float(d[i]))))
    return res


def tp_for(D, i, side, dev, k, dt=0.52, lo=0.04, hi=0.30):
    """the premium gain of a reversion of k * dev points: k * dev * |delta| / premium, at the model IV (known at i)."""
    import arena
    K = arena.pick_strike(D, i, side, dt)
    if K is None:
        return None
    F = D["fwd"][i]
    call = side == "CE"
    px = float(FL.b76(F, K, D["T"][i], D["iv"], call))
    dl, _, _ = FL.greeks(F, np.array([K]), D["T"][i], D["iv"], call)
    if not (px > 0):
        return None
    return float(np.clip(k * dev * abs(float(dl[0])) / px, lo, hi))


def make(P):
    """P: dict(kind, tau, z0, f, t0, t1, hold, tp_k, sl, stall, exp=dict(...) or None for no expiry trades,
    norm=True). Returns signals(ctx)."""
    def signals(ctx):
        D = ctx["D"]
        if D["dte0"]:
            Q = P.get("exp")
            if not Q:
                return []
            Q = dict(P, **Q)
        else:
            if not P.get("norm", True):
                return []
            Q = P
        kinds = Q["kind"] if isinstance(Q["kind"], (list, tuple)) else [Q["kind"]]
        sig = []
        for kd in kinds:
            if kd == "re":
                sig += [(i, sg, dv, "re") for i, sg, dv in raw(D, "re", Q["tau"], Q["z0"], Q.get("f", 0.5))]
            elif kd == "ex":
                sig += [(i, sg, dv, "ex") for i, sg, dv in raw(D, "ex", Q.get("tau_ex", Q["tau"]), Q.get("z0_ex", Q["z0"]))]
        out = []
        for i, sg, dv, tag in sorted(sig):
            if i < Q.get("t0", 900) or i > Q.get("t1", 345 * 60):
                continue
            side = "CE" if sg > 0 else "PE"
            ex = dict(hold=Q.get("hold", 900), cool=Q.get("cool", 60))
            for k in ("sl", "trail", "floor", "ptrail", "dt"):
                if k in Q:
                    ex[k] = Q[k]
            if Q.get("tp_k"):
                tp = tp_for(D, i, side, dv, Q["tp_k"], ex.get("dt", 0.52))
                if tp:
                    ex["tp"] = tp
            elif Q.get("tp"):
                ex["tp"] = Q["tp"]
            if Q.get("stall"):
                ex["stall"] = Q["stall"]
            out.append((i, side, f"mr_{tag}", ex))
        return out
    return signals
