"""slim: a cached, slim copy of fastlab's LiveDay for the discovery sessions (my folder only).

apex.fastlab.live_day takes about two minutes a session on the busy machine (it solves an implied volatility for 70
contracts every second). This module builds it ONCE per session with the fastlab code unchanged, keeps only the fields
a strategy and fastlab.play read (the existing option columns, float32) in cache/<day>.npz, and hands back a LiveDay
with exactly those values. Sealed sessions are refused.

    py -3.13 -B slim.py 2026-10-19        build one session's cache
    D, L = slim.load("2026-10-19")        D = {"day", "black", "vwap", "lag"} (what fastlab.play reads + the VWAP), L = LiveDay
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

CACHE = os.path.join(HERE, "cache")
F2 = ("bid", "ask", "age", "iv", "delta", "gamma", "theta")


def build(day):
    if day in lab.SEALED or day not in lab.DISCOVERY:
        raise ValueError(f"{day} is sealed or not a discovery session")
    from apex import fastlab as FL
    os.makedirs(CACHE, exist_ok=True)
    t0 = time.time()
    D = FL.load_day(day)
    L = FL.live_day(D)
    n = len(L.K)
    out = dict(day=np.array(day), expiry=np.array(D["expiry"]), K=L.K, rr=L.rr, fwd=L.fwd, spot=L.spot, fut=L.fut,
               bnf=L.bnf, fin=L.fin, hwl=L.hwl, hww=L.hww, black=D["black"], lag=D["lag"], fvol=D["fvol"], fmid=D["fmid"])
    for f in F2:
        out[f] = getattr(L, f)[:, :n].astype(np.float32)
    p = os.path.join(CACHE, day + ".npz")
    np.savez_compressed(p + ".tmp.npz", **out)
    os.replace(p + ".tmp.npz", p)
    print(f"{day}: built in {time.time() - t0:.0f}s, {os.path.getsize(p) / 1e6:.1f} MB, {n} columns", flush=True)


class SlimDay:
    """the fields of apex.engine.council.LiveDay that a strategy reads, every row filled (strategies read rows <= i)."""

    def i_at(self, hh, mm, ss=0):
        return int(min(max((hh * 3600 + mm * 60 + ss) - (9 * 3600 + 15 * 60), 0), len(self.T) - 1))

    def atm(self, i, ref=None):
        r = ref if ref is not None else (self.fwd[i] if np.isfinite(self.fwd[i]) else self.spot[i])
        if not len(self.K) or not np.isfinite(r):
            return float("nan")
        ks = self._ks
        return float(ks[np.argmin(np.abs(ks - r))])


def load(day):
    if day in lab.SEALED or day not in lab.DISCOVERY:
        raise ValueError(f"{day} is sealed or not a discovery session")
    from datetime import datetime

    from apex import config
    z = np.load(os.path.join(CACHE, day + ".npz"), allow_pickle=False)
    L = SlimDay()
    L.day, L.expiry = str(z["day"]), str(z["expiry"])
    L.dte0 = L.day == L.expiry
    y, m, d = (int(x) for x in day.split("-"))
    L.t_open = datetime(y, m, d, 9, 15, 0, tzinfo=config.IST).timestamp()
    N = len(z["fwd"])
    L.T = L.t_open + np.arange(N, dtype=float)
    L.hm = 555.0 + np.arange(N, dtype=float) / 60.0
    for f in ("fwd", "spot", "fut", "bnf", "fin"):
        setattr(L, f, z[f].astype(float))
    L.hwl, L.hww = z["hwl"], z["hww"]
    L.K, L.rr = z["K"], z["rr"]
    L._ks = np.unique(L.K)
    L.col = {(int(k), str(r)): j for j, (k, r) in enumerate(zip(L.K, L.rr))}
    for f in F2:
        setattr(L, f, z[f])
    L.i = -1
    # the session VWAP of the future, causal (row i uses volume and prices up to row i), as fastlab.features builds it
    from apex import fastlab as FL
    fm = FL._ffill0(z["fmid"].astype(float))
    dv = np.clip(np.diff(FL._ffill0(z["fvol"].astype(float)), prepend=np.nan), 0, None)
    dv = np.where(np.isfinite(dv), dv, 0.0)
    cv = np.cumsum(dv)
    with np.errstate(all="ignore"):
        vwap = np.cumsum(np.where(np.isfinite(fm), fm, 0.0) * dv) / np.where(cv > 0, cv, np.nan)
    D = {"day": L.day, "black": z["black"], "lag": z["lag"].astype(float), "vwap": vwap, "fmid": fm, "dte0": L.dte0}
    return D, L


def days():
    return [d for d in lab.fast_days() if os.path.exists(os.path.join(CACHE, d + ".npz"))]


if __name__ == "__main__":
    for d in sys.argv[1:]:
        build(d)
