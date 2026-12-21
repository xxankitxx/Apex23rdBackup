"""15 Dec 2026 (owner): the Greeks of the traded option in the seconds and minutes BEFORE every trade, 36 taped days.
Read-only. Builds feat.pkl: one row per paper trade of all 120 books (44,177), keyed (day, book, t_in).
Everything is read at the last second before the signal (trigger_t, else t_in), so nothing from after the signal is used.
Black-76 on the tape's forward (apex.fastlab): delta, gamma, theta (premium points per trading minute), vega (points per 1 vol point), IV."""
import os, pickle, sys, time
import numpy as np
os.environ.setdefault("APEX_PORT", "8991")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rule3_15dec"))
import r3kit as R
from apex import fastlab as FL
from scipy.special import ndtr
K = R.K
LAGS = (10, 30, 60, 300, 900)


def ffill(a):
    ok = np.isfinite(a) & (a > 0); idx = np.where(ok, np.arange(len(a)), 0); np.maximum.accumulate(idx, out=idx); b = a[idx].copy()
    if ok.any():
        b[: int(np.argmax(ok))] = np.nan
    else:
        b[:] = np.nan
    return b


_c = {}


def series(day, strike, rr):
    k = (day, float(strike), rr)
    if k in _c:
        return _c[k]
    D = R.fl(day); Ks = D["K"].astype(float); j = int(np.argmin(np.abs(Ks - float(strike)))); out = None
    if abs(Ks[j] - float(strike)) <= 0.5:
        c = 0 if rr == "CE" else 1; call = c == 0
        bid = ffill(D["opt"][:, j, c, 0].astype(float)); ask = ffill(D["opt"][:, j, c, 1].astype(float)); mid = 0.5 * (bid + ask)
        F = ffill(D["fwd"].astype(float)); T = D["T"]
        with np.errstate(all="ignore"):
            iv = ffill(FL.iv_of(F, Ks[j], T, mid, call))
            sq = iv * np.sqrt(T); d1 = (np.log(F / Ks[j]) + 0.5 * sq * sq) / sq; pdf = np.exp(-0.5 * d1 * d1) / np.sqrt(2 * np.pi)
            delta = np.abs(np.where(call, ndtr(d1), ndtr(d1) - 1.0)); gamma = pdf / (F * sq)
            theta = -F * pdf * iv / (2 * np.sqrt(T)) / FL.TRADING_MIN_YEAR; vega = F * pdf * np.sqrt(T) / 100.0
            # the other option at the same strike: its IV (call IV minus put IV shows which side is being paid up)
            om = 0.5 * (ffill(D["opt"][:, j, 1 - c, 0].astype(float)) + ffill(D["opt"][:, j, 1 - c, 1].astype(float)))
            oiv = ffill(FL.iv_of(F, Ks[j], T, om, not call))
        out = dict(mid=mid, spread=(ask - bid), F=F, iv=iv, delta=delta, gamma=gamma, theta=theta, vega=vega, oiv=oiv, dte=T * 365.0)
    _c[k] = out
    return out


def features(day, t):
    S = series(day, t["strike"], t["rr"])
    if S is None:
        return None
    D = R.fl(day); trig = float(t.get("trigger_t") or t["t_in"]); i = int(round(trig - D["t_open"])) - 1
    if i < 5 or i >= FL.N or not np.isfinite(S["iv"][i]) or not np.isfinite(S["mid"][i]):
        return None
    sgn = 1.0 if t["rr"] == "CE" else -1.0; p = S["mid"][i]; f = {}
    f["delta"] = S["delta"][i]; f["gamma"] = S["gamma"][i]; f["theta"] = S["theta"][i]; f["vega"] = S["vega"][i]; f["iv"] = 100 * S["iv"][i]
    f["premium"] = p; f["spread_pct"] = 100 * S["spread"][i] / p; f["dte"] = S["dte"][i]
    f["theta_pct_min"] = 100 * S["theta"][i] / p                       # % of premium lost per minute if nothing moves
    f["gamma_pct"] = 100 * S["gamma"][i] * S["F"][i] * 0.001 / max(S["delta"][i], 1e-6)   # % change in delta for a 0.1 % index move
    f["breakeven_pts_min"] = -S["theta"][i] / max(S["delta"][i], 1e-6)  # index points a minute needed just to stand still
    f["skew_iv"] = 100 * (S["iv"][i] - S["oiv"][i])                    # this option's IV minus the other side's at the strike
    for L in LAGS:
        a = max(i - L, 0)
        if not (np.isfinite(S["iv"][a]) and np.isfinite(S["mid"][a]) and np.isfinite(S["F"][a])):
            for nm in ("d_iv", "d_delta", "d_gamma_pct", "d_theta_pct", "d_prem_pct", "d_fut", "iv_push_pct", "d_skew"):
                f[f"{nm}_{L}"] = np.nan
            continue
        f[f"d_iv_{L}"] = 100 * (S["iv"][i] - S["iv"][a])               # vol points
        f[f"d_delta_{L}"] = S["delta"][i] - S["delta"][a]
        f[f"d_gamma_pct_{L}"] = 100 * (S["gamma"][i] / S["gamma"][a] - 1)
        f[f"d_theta_pct_{L}"] = 100 * (S["theta"][i] / S["theta"][a] - 1)
        f[f"d_prem_pct_{L}"] = 100 * (p / S["mid"][a] - 1)
        df = (S["F"][i] - S["F"][a]) * sgn; f[f"d_fut_{L}"] = df         # index points in the trade's direction
        f[f"iv_push_pct_{L}"] = 100 * ((p - S["mid"][a]) - S["delta"][a] * df) / S["mid"][a]   # premium move the index does not explain
        f[f"d_skew_{L}"] = 100 * ((S["iv"][i] - S["oiv"][i]) - (S["iv"][a] - S["oiv"][a]))
    return f


def main():
    t0 = time.time(); rows = {}; miss = 0
    for day in K.DAYS:
        for t in K.trades(day):
            f = features(day, t)
            if f is None:
                miss += 1; continue
            f.update(ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), book=t["book"], day=day, side=t["rr"], t_in=float(t["t_in"]),
                     tod=((float(t["t_in"]) + 19800) % 86400) / 3600.0, hold_min=(float(t["t_out"]) - float(t["t_in"])) / 60.0)
            rows[(day, t["book"], round(float(t["t_in"])))] = f
        _c.clear()
    pickle.dump(rows, open(os.path.join(HERE, "feat.pkl"), "wb"))
    print(len(rows), "trades with Greeks,", miss, "without;", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
