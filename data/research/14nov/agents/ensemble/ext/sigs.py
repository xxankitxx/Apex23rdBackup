"""VWAP entry families (all causal: the signal at row i reads rows <= i only).

  fade   : the future is z units from its session VWAP -> buy toward VWAP (PE above, CE below); optional "turn"
           confirmation (the 60-s velocity has already turned back toward VWAP by c points) and a regime gate
           (the 20-minute path efficiency er1200 below a cap: a choppy tape, not a trending one).
  hold   : a trend side of VWAP (the future above VWAP for q of the last L s and VWAP rising) -> a pullback to within
           b day-sigmas of VWAP that does not break it by more than b2 -> buy the bounce of rs points (continuation).
  reclaim: the future was at least d units on one side of VWAP within the last L s and now crosses to the other
           side by buf points with the 5-minute move behind it (a trend change / failed break).
  away   : continuation away from VWAP: z units from VWAP, VWAP sloping the same way, a new 30-minute extreme.
Units: "em" (the day's one-sigma move), "sd" (the volume-weighted standard deviation around VWAP, the VWAP band),
"rv" (the one-hour realised move so far)."""
import numpy as np, pandas as pd
import vwap_lib as VL

N = VL.N


def _unit(ctx, V, unit):
    if unit == "em":
        em = ctx["meta"]["em"]
        return np.full(N, float(em) if em else np.nan)
    if unit == "sd":
        return np.maximum(V["sd"], 5.0)
    if unit == "rv":
        return np.maximum(V["rv"], 5.0)
    raise ValueError(unit)


def fade(ctx, V, unit="em", z=0.5, turn=None, er=None, t0=1800, t1=20700, gap=1800, ex=None, tag="vfade", emin=None, anchor="session"):
    D, X = ctx["D"], ctx["X"]
    fs = np.asarray(D["fs"], float)
    if anchor == "roll":
        dist = fs - V["rvw"]
        u = np.maximum(V["rsd"], 5.0)
    else:
        dist = fs - V["vw"]
        u = _unit(ctx, V, unit)
    if emin is not None:
        em = ctx["meta"]["em"]
        u = np.maximum(u, emin * float(em) / z) if em else u
    with np.errstate(invalid="ignore"):
        lo = dist <= -z * u          # far below VWAP -> buy CE
        hi = dist >= z * u           # far above VWAP -> buy PE
        if turn is not None:
            m = X["mom60"]
            lo &= m >= turn
            hi &= m <= -turn
        if er is not None:
            e = X["er1200"]
            lo &= e <= er
            hi &= e <= er
    s = VL.edges(lo, hi, gap, tag, t0, t1)
    return [(i, sd, tg, ex) for i, sd, tg in s] if ex else s


def hold(ctx, V, L=2700, q=0.9, slope=0.0, b=0.06, b2=0.03, rs=8.0, amax=900, t0=2700, t1=20700, gap=1800, ex=None, tag="vhold"):
    D = ctx["D"]
    em = ctx["meta"]["em"]
    if not em:
        return []
    fs = np.asarray(D["fs"], float); vw = V["vw"]
    dist = fs - vw
    above = pd.Series((dist > 0).astype(float)).rolling(L, min_periods=L // 2).mean().to_numpy()
    below = pd.Series((dist < 0).astype(float)).rolling(L, min_periods=L // 2).mean().to_numpy()
    vsl = FLlag(vw, 1800)
    out = []; arm = None; last = {"CE": -10 ** 9, "PE": -10 ** 9}
    B, B2 = b * em, b2 * em
    for i in range(t0, min(t1, N)):
        f = fs[i]; d = dist[i]
        if f != f or d != d:
            continue
        if arm is None:
            if above[i] >= q and vsl[i] > slope and -B2 <= d <= B and i - last["CE"] >= gap:
                arm = ["CE", f, i]
            elif below[i] >= q and vsl[i] < -slope and -B <= d <= B2 and i - last["PE"] >= gap:
                arm = ["PE", f, i]
            continue
        side, ext, ta = arm
        if i - ta > amax:
            arm = None; continue
        if side == "CE":
            if d < -B2:
                arm = None; continue
            ext = min(ext, f); arm[1] = ext
            if f - ext >= rs:
                out.append((i, "CE", tag, ex) if ex else (i, "CE", tag)); last["CE"] = i; arm = None
        else:
            if d > B2:
                arm = None; continue
            ext = max(ext, f); arm[1] = ext
            if ext - f >= rs:
                out.append((i, "PE", tag, ex) if ex else (i, "PE", tag)); last["PE"] = i; arm = None
    return out


def FLlag(x, L):
    o = np.full(len(x), np.nan)
    o[L:] = x[L:] - x[:-L]
    return o


def reclaim(ctx, V, unit="em", d=0.25, L=1800, buf=3.0, m=10.0, t0=1800, t1=20700, gap=1800, ex=None, tag="vrecl"):
    D, X = ctx["D"], ctx["X"]
    fs = np.asarray(D["fs"], float)
    dist = fs - V["vw"]
    u = _unit(ctx, V, unit)
    s = pd.Series(dist).shift(1)
    mn = s.rolling(L, min_periods=60).min().to_numpy(); mx = s.rolling(L, min_periods=60).max().to_numpy()
    mom = X["mom300"]
    with np.errstate(invalid="ignore"):
        up = (mn <= -d * u) & (dist >= buf) & (mom >= m)
        dn = (mx >= d * u) & (dist <= -buf) & (mom <= -m)
    s_ = VL.edges(up, dn, gap, tag, t0, t1)
    return [(i, sd, tg, ex) for i, sd, tg in s_] if ex else s_


def away(ctx, V, unit="em", z=0.3, W=1800, t0=1800, t1=20700, gap=1800, ex=None, tag="vaway"):
    D, X = ctx["D"], ctx["X"]
    fs = np.asarray(D["fs"], float)
    dist = fs - V["vw"]
    u = _unit(ctx, V, unit)
    vsl = FLlag(V["vw"], 1800)
    with np.errstate(invalid="ignore"):
        up = (dist >= z * u) & (vsl > 0) & (fs > X[f"hi{W}"])
        dn = (dist <= -z * u) & (vsl < 0) & (fs < X[f"lo{W}"])
    s_ = VL.edges(up, dn, gap, tag, t0, t1)
    return [(i, sd, tg, ex) for i, sd, tg in s_] if ex else s_
