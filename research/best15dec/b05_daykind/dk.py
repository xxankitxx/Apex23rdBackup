"""b05 day-kind readings. Everything from the future's tape up to the asking second, plus the calendar and alpha's own shadow day results."""
import sys, os, time, json
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK, numpy as np
K = AK.K; fam = AK.fam
ALLD = list(K.DAYS) + list(AK.NEW)
EXP = ("2026-10-27", "2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23", "2026-12-01", "2026-12-08", "2026-12-15")
_F = {}


def F(day):
    if day not in _F:
        f = AK.tape(day); a = np.array(f["fmid"], float)
        ok = np.isfinite(a); idx = np.where(ok, np.arange(len(a)), 0); np.maximum.accumulate(idx, out=idx); b = a[idx]
        first = int(np.argmax(ok)); b[:first] = a[first]          # before the first print: the first print (only seconds 0-2)
        _F[day] = (b, float(f["t_open"]))
    return _F[day]


def prev(day, n=1):
    i = ALLD.index(day); return ALLD[max(0, i - n):i]


_S = {}


def static(day):
    """known before the open: gap, yesterday, calendar."""
    if day in _S: return _S[day]
    a, t0 = F(day); o = float(a[0]); p = prev(day); s = {"open": o}
    if p:
        b, _ = F(p[-1]); s["gap"] = 100.0 * (o / float(b[-1]) - 1.0); s["ydir"] = 100.0 * (float(b[-1]) / float(b[0]) - 1.0)
        s["yrng"] = 100.0 * (float(b.max()) - float(b.min())) / float(b[0])
    else:
        s["gap"] = np.nan; s["ydir"] = np.nan; s["yrng"] = np.nan
    p5 = prev(day, 5); s["n5"] = len(p5)
    s["rng5"] = float(np.mean([100.0 * (F(d)[0].max() - F(d)[0].min()) / F(d)[0][0] for d in p5])) if p5 else np.nan
    s["dow"] = time.strptime(day, "%Y-%m-%d").tm_wday
    nx = [e for e in EXP if e >= day]; 
    import datetime as dt
    s["dte"] = (dt.date.fromisoformat(nx[0]) - dt.date.fromisoformat(day)).days if nx else 9
    # trading days to expiry among taped days is unknowable live for the future; calendar days used
    s["exp"] = day in EXP; s["after_exp"] = bool(p and p[-1] in EXP)
    _S[day] = s; return s


def at(day, when):
    """readings known at the moment `when` (epoch seconds)."""
    a, t0 = F(day); i = int(min(max(float(when) - t0, 0), len(a) - 1)); o = float(a[0]); x = a[:i + 1]; s = dict(static(day)); s["sec"] = i
    s["now"] = 100.0 * (float(x[-1]) / o - 1.0)
    for m in (15, 30, 45, 60):
        s["m%d" % m] = 100.0 * (float(a[m * 60]) / o - 1.0) if i >= m * 60 else np.nan
    hi, lo = float(x.max()), float(x.min()); s["rng"] = 100.0 * (hi - lo) / o; s["pos"] = (float(x[-1]) - lo) / (hi - lo) if hi > lo else 0.5
    if i >= 3600:
        h1, l1 = float(a[:3601].max()), float(a[:3601].min()); y = a[3601:i + 1]
        up = bool(len(y) and y.max() > h1); dn = bool(len(y) and y.min() < l1)
        s["h1"] = "none" if not (up or dn) else ("both" if up and dn else ("up" if up else "dn"))
        s["h1now"] = 1 if x[-1] > h1 else (-1 if x[-1] < l1 else 0); s["h1rng"] = 100.0 * (h1 - l1) / o
    else:
        s["h1"] = "early"; s["h1now"] = 0; s["h1rng"] = np.nan
    band = o * 0.0002; z = np.where(x > o + band, 1, np.where(x < o - band, -1, 0)); z = z[z != 0]
    s["cross"] = int((z[1:] != z[:-1]).sum()) if len(z) > 1 else 0
    s["rngrel"] = s["rng"] / s["rng5"] if s["rng5"] == s["rng5"] and s["rng5"] > 0 else np.nan
    return s


_Y = {}


def shadow():
    """alpha's own day results (a shadow account that can be kept live): day -> (day_pct, trades, lost)."""
    if not _Y:
        A = AK.alpha()
        for r in A["sc"]["day_by_day"]: _Y[r["day"]] = r
    return _Y


def sgn(side): return 1.0 if side == "CE" else -1.0


_C = {}


def clock(day, mins):
    """the kind of day as read at a fixed clock time, `mins` minutes after the open (a snapshot; None before that time is asked by the caller)."""
    k = (day, mins)
    if k not in _C: _C[k] = at(day, F(day)[1] + mins * 60)
    return _C[k]


def yres(day):
    """yesterday's shadow-alpha result: (day_pct, lost, trades) or None on the first day."""
    p = prev(day); Y = shadow()
    if not p or p[-1] not in Y: return None
    r = Y[p[-1]]; return (r["day_pct"], r["lost"], r["trades"])
