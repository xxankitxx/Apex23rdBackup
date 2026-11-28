"""r2_iv_clock_greeks: IV-clock and greeks wrappers around any generator.

Every input is known at the decision second i:
  F = D["fwd"][i], T = D["T"][i]; each contract's REAL IV at the last completed minute end <= i (ivlib.real_iv at
  60*m + 59 with m = (i - 59) // 60); the real ATM IV of minutes <= m and its residual against the FOUND-frozen IV
  clock (clock_found.json); the realised per-minute variance of the forward over the last 30 minutes (15-s changes).

feats(ctx, i)        dict: m, r (ATM IV residual vs the clock), drift_H (expected d ln IV over the next H minutes =
                     clock(m+H) - clock(m) - kappa_H * r), v (realised variance per minute, points^2)
strike_by_greeks(ctx, i, side, H, rule)
                     among the harness's candidate strikes (model |delta| >= 0.52, floor(F/50)*50 + 50*(-6..6)) with
                     minute history, the one with the best expected carry over H minutes per the rule:
                     carry(K) = 0.5*gamma*v*H - theta*H + vega*sigma*drift_H        (forward points)
                     'cpd'  : maximise carry / |delta|   (lowest theta-and-vega cost per unit delta)
                     'cfr'  : maximise carry / premium   (lowest bleed as a share of what is staked)
                     returns (K, dt) where dt = K's model |delta| so arena.pick_strike(D, i, side, dt) returns K.
with_dt(gen, H, rule, days)   the generator with every signal's dt set by strike_by_greeks.
"""
import sys, json, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import numpy as np
from apex import fastlab as FL
import ivlib

N = FL.N
_F = {}


def _day(ctx):
    day = ctx["day"]
    if day in _F:
        return _F[day]
    while len(_F) >= 4:
        _F.pop(next(iter(_F)))
    D = ctx["D"]
    fw = FL._ffill0(D["fwd"])
    d15 = np.zeros(N); d15[15:] = fw[15:] - fw[:-15]
    q = np.where(np.isfinite(d15), d15 * d15, 0.0)
    cs = np.cumsum(q)
    atm = ivlib.atm_iv_minutes(ctx)
    la = np.log(atm)
    ref = np.nanmean(la[5:10]) if np.isfinite(la[5:10]).any() else np.nan
    b = dict(fw=fw, cs=cs, la=la, ref=ref, dte=int(D["dte"]))
    _F[day] = b
    return b


def feats(ctx, i, H=30):
    b = _day(ctx)
    m = (int(i) - 59) // 60
    cl = ivlib.clock()
    g = str(min(b["dte"], 4))
    c = cl["c"][g]
    r = np.nan
    if m >= 9 and np.isfinite(b["ref"]):
        # last finite ATM IV at minute <= m
        k = m
        while k >= 9 and not np.isfinite(b["la"][k]):
            k -= 1
        if k >= 9:
            r = b["la"][k] - b["ref"] - c[k]
    Hk = "15" if H <= 22 else ("30" if H <= 45 else "60")
    kap = cl["kappa"][g][Hk] * (H / float(Hk))
    m1 = min(374, m + int(H))
    drift = (c[m1] - c[max(m, 0)]) - (kap * r if np.isfinite(r) else 0.0)
    a = max(15, int(i) - 1800)
    # cs sums a squared 15-s change EVERY second (overlapping), so its mean per second is 15 x the per-second
    # variance; the per-minute variance is therefore 60 / 15 = 4 x that mean
    v = 4.0 * (b["cs"][int(i)] - b["cs"][a]) / max(1.0, float(int(i) - a))
    return dict(m=m, r=r, drift=drift, v=v)


def strike_by_greeks(ctx, i, side, H=30, rule="cpd", drift_mult=1.0, use_gamma=True, dmax=0.85):
    D = ctx["D"]
    b = _day(ctx)
    F = b["fw"][int(i)]; T = D["T"][int(i)]
    if not (np.isfinite(F) and T > 0):
        return None
    call = side == "CE"
    f = feats(ctx, i, H)
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-6, 7)).astype(float)
    dl_m, _, _ = FL.greeks(F, Ks, T, D["iv"], call)
    ad_m = np.abs(dl_m)
    m = (int(i) - 59) // 60
    j = 60 * m + 59
    best = None
    for K, adm in zip(Ks, ad_m):
        if adm < 0.52 or adm > dmax:
            continue
        iv = ivlib.real_iv(D, K, side)
        if iv is None or j < 0:
            continue
        s = float(iv[j])
        d, g, th = FL.greeks(F, K, T, s, call)
        sq = s * np.sqrt(T); d1 = (np.log(F / K) + 0.5 * sq * sq) / sq
        vg = F * np.exp(-0.5 * d1 * d1) / np.sqrt(2 * np.pi) * np.sqrt(T)
        P = float(FL.b76(F, K, T, s, call))
        if not P > 0:
            continue
        carry = (0.5 * float(g) * f["v"] * H if use_gamma else 0.0) - abs(float(th)) * H + vg * s * f["drift"] * drift_mult
        sc = carry / abs(float(d)) if rule == "cpd" else carry / P
        if best is None or sc > best[0]:
            best = (sc, K, float(adm))
    if best is None:
        return None
    return best[1], best[2]


def with_dt(gen, H=30, rule="cpd", days=("normal", "expiry"), Hexp=None, **kw):
    def signals(ctx):
        D = ctx["D"]
        typ = "expiry" if D["dte0"] else "normal"
        out = []
        for s in gen(ctx) or []:
            s = tuple(s)
            ex = dict(s[3]) if len(s) > 3 and s[3] else {}
            if typ in days:
                h = (Hexp or H) if typ == "expiry" else H
                r = strike_by_greeks(ctx, s[0], s[1], h, rule, **kw)
                if r is not None:
                    ex["dt"] = max(0.52, r[1])
            out.append((s[0], s[1], s[2], ex))
        return out
    return signals


def with_veto(gen, thr=-0.03, H=30, days=("normal",)):
    """drop a signal when the IV clock expects ATM IV to fall more than |thr| (log) over the next H minutes."""
    def signals(ctx):
        D = ctx["D"]
        typ = "expiry" if D["dte0"] else "normal"
        out = []
        for s in gen(ctx) or []:
            if typ in days and feats(ctx, s[0], H)["drift"] < thr:
                continue
            out.append(s)
        return out
    return signals


def with_clock_dt(gen, thr=-0.03, H=30, deep=0.80, days=("normal",)):
    """keep every signal; buy the deep strike (dt = deep) when the IV clock expects a fall of more than |thr| over H."""
    def signals(ctx):
        D = ctx["D"]
        typ = "expiry" if D["dte0"] else "normal"
        out = []
        for s in gen(ctx) or []:
            s = tuple(s)
            ex = dict(s[3]) if len(s) > 3 and s[3] else {}
            if typ in days and feats(ctx, s[0], H)["drift"] < thr:
                ex["dt"] = max(deep, ex.get("dt", 0.52))
            out.append((s[0], s[1], s[2], ex))
        return out
    return signals
