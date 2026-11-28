"""r2_orb_late_plus: late opening-range fades with more ranges, an old-extreme trigger, a second fade, reversion exits,
on both day types. Every trigger reads fs[:i+1] only at its decision second i (a minute's last second); exits are
fixed at the decision second from quantities known then (the range width / session range, the greeks at row i).

Entries (all FADES: an upside break buys a PE, a downside break buys a CE):
  orb(Nm)   the first minute-end close of the smoothed forward outside the 09:15 .. 09:15+Nm range, kept only when it
            comes at or after minute mmin (60 = 10:15), searched until minute Nm+195 (30 -> 12:59, 60 -> 13:29, as
            gen_orb_late.py). second='any': one more fade on the next FRESH crossing (a minute-end outside the range
            after a minute-end inside it), either side, if the first was kept; 'other': the first break of the other
            side only.
  xold(age) the first minute of a run of fresh session extremes (minute-end close beyond the session high / low as
            it stood at the previous minute-end) when the broken extreme is at least `age` minutes old, from minute
            k0 to k1. No range cap (the range cap was what overfit in round 1).
Exits ('kind'):
  champ   the champion's ladder for the day type (fastlab.NORM / fastlab.EXP)
  rev45 / rev60   reversion ladder: stop 25 %, no forward trail, no floor, 45 / 60-minute clock, target = R (0.6) x the
          stretch (range width, or session range for xold) turned into a premium fraction by delta-gamma at entry
  tp20    stop 25 %, no trail, no floor, 45-minute clock, fixed +20 % target
  e45     (expiry) fastlab.EXP with a 45-minute clock
  erev45  (expiry) reversion ladder as rev45 at the expiry strike choice (dt 0.65)
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\exits_fade")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import numpy as np
import arena
from xf import opt_at, tp_of, NO
import openlib

R_RETRACE = 0.60


def orb_events(fs, Nm, until_m=None, mmin=60, second=None):
    """[(i, dirn, width, tag)] for the Nm-minute opening range (see module doc)."""
    until_m = Nm + 195 if until_m is None else until_m
    r = Nm * 60
    seg = fs[:r]; seg = seg[np.isfinite(seg)]
    if len(seg) < r // 2:
        return []
    hi, lo = float(seg.max()), float(seg.min()); w = hi - lo
    out = []; first = None; prev_in = True
    for i in range(r + 59, until_m * 60, 60):
        f = fs[i]
        if f != f:
            continue
        d = 1 if f > hi else (-1 if f < lo else 0)
        if first is None:
            if d:
                first = (i, d)
                if i // 60 >= mmin:
                    out.append((i, d, w, f"orb{Nm}"))
                elif second is not None:
                    break                      # the second fade only follows a kept first fade
                if second is None:
                    break
        else:
            if second == "other" and d == -first[1]:
                out.append((i, d, w, f"orb{Nm}b")); break
            if second == "any" and d and prev_in:
                out.append((i, d, w, f"orb{Nm}b")); break
        prev_in = d == 0
    return out


def xold_events(fs, age_min=40, k0=60, k1=285):
    """[(i, dirn, session_range, tag)]: fresh session extreme after an extreme >= age_min minutes old."""
    H, L, th, tl = openlib.minute_ext(fs)
    out = []
    for k in range(5, min(k1, len(H))):
        i = 60 * k + 59
        f = fs[i]
        if f != f or not np.isfinite(H[k - 1]) or not np.isfinite(H[k - 2]):
            continue
        prev = fs[i - 60]
        for dirn, ref, ref2, tt in ((1, H[k - 1], H[k - 2], th[k - 1]), (-1, L[k - 1], L[k - 2], tl[k - 1])):
            hit = (f > ref) if dirn == 1 else (f < ref)
            if not hit:
                continue
            if prev == prev and ((prev > ref2) if dirn == 1 else (prev < ref2)):
                continue
            if k < k0 or (k - 1 - tt) < age_min:
                continue
            out.append((i, dirn, float(H[k - 1] - L[k - 1]), f"xo{age_min}"))
    return out


def exits(D, i, side, kind, z):
    """kind: champ | e45 | e60 | rev45 / rev60 / erev45 (optionally _r40 .. _r100 = retrace fraction) | tp20 (tp15, tp25 ...)"""
    if kind in (None, "champ"):
        return None
    if kind == "e45":
        return dict(hold=2700)
    if kind == "e60":
        return dict(hold=3600)
    if kind.startswith("rev") or kind.startswith("erev"):
        base, _, rr = kind.partition("_r")
        R = int(rr) / 100.0 if rr else R_RETRACE
        dt = arena.EXP["dt"] if D["dte0"] else arena.NORM["dt"]
        ex = dict(sl=0.25, trail=NO, floor=None, ptrail=False, hold=3600 if base.endswith("60") else 2700)
        o = opt_at(D, i, side, dt)
        if o and z and z > 0 and o["p"] > 0:
            ex["tp"] = tp_of(o, R * z)
        return ex
    if kind.startswith("tp"):
        return dict(sl=0.25, trail=NO, floor=None, ptrail=False, hold=2700, tp=int(kind[2:]) / 100.0)
    raise ValueError(kind)


def make(ranges=(30, 60), second=None, xold=None, mmin=60, k1=285, kn="champ", ke=None, until=None, eranges=None,
         exold=None):
    """a generator: normal days use (ranges, second, xold) with exit kind kn; expiry days use (eranges or ranges,
    exold) with exit kind ke, or nothing when ke is None."""
    def signals(ctx):
        D = ctx["D"]
        exp = bool(D["dte0"])
        if exp and ke is None:
            return []
        if not exp and kn is False:
            return []
        fs = D["fs"]
        ev = []
        for Nm in ((eranges if eranges is not None else ranges) if exp else ranges):
            mm = mmin.get(Nm, 60) if isinstance(mmin, dict) else mmin
            ev += orb_events(fs, Nm, None if until is None else until.get(Nm), mm, second)
        xa = (exold if exp else xold)
        if xa:
            ev += xold_events(fs, xa, 60 if isinstance(mmin, dict) else mmin, k1)
        ev.sort(key=lambda e: e[0])
        kind = ke if exp else kn
        out = []
        for (i, d, z, tag) in ev:
            side = "PE" if d == 1 else "CE"
            kd = kind.get("xo" if tag.startswith("xo") else "orb") if isinstance(kind, dict) else kind
            ex = exits(D, i, side, kd, z)
            out.append((i, side, tag, ex) if ex else (i, side, tag))
        return out
    return signals
