"""r2_expiry_book library: expiry-day streams and the writer-flow exit (expiry sessions only; normal days: no signal).

Streams (each returns arena signals (i, side, tag, exits)):
  gk(dt)            greeks_select late deep-ITM momentum (gk.make mom, W 20, g 0.30) at delta target dt
  fb()              failed_brk SLOW failure of the 15-minute opening range (fb_books.OR15_X), champion's expiry ladder
  hmm(W, z, hi, sides)  regime_lib busy-state FOLLOW of a W-minute z*em stretch (P(busy) >= hi), no fade leg
  champ()           the champion's expiry breakout (lab1s.sig_exp)
Writer-flow exit (oi_exit): a trade that is LOSING on the forward at a minute end (sg * (fs[j] - fs[i]) < 0) leaves
at that minute end when the 15-minute change of the chain's put-call OI ratio has turned against it by q
(CE: dpcr15 <= -q; PE: dpcr15 >= +q). Implemented as the trade's time stop (hold = j - (i + 1)), so it is decided at
second j from bars closed by j (oi_lib.feats) and the forward up to j. No chain that day: no change."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AG = os.path.dirname(HERE)
for p in (r"D:\ApexOptions", r"D:\ApexOptions\data\research\14nov\work", os.path.join(AG, "failed_brk"),
          os.path.join(AG, "greeks_select"), os.path.join(AG, "regime"), os.path.join(AG, "oi_flow")):
    if p not in sys.path:
        sys.path.insert(0, p)
import numpy as np

EXP_HOLD = 900
_OI = {}


def oi_feats(ctx):
    d = ctx["day"]
    if d not in _OI:
        while len(_OI) >= 3:
            _OI.pop(next(iter(_OI)))
        import oi_lib
        try:
            _OI[d] = oi_lib.feats(ctx)
        except Exception:
            _OI[d] = None
    return _OI[d]


def oi_hold(i, side, O, fs, q, H, losing=True, col="dpcr15"):
    if O is None or not q:
        return H
    sg = 1.0 if side == "CE" else -1.0
    rows = O.i.to_numpy(); dp = O[col].to_numpy()
    with np.errstate(invalid="ignore"):
        m = (rows > i + 1) & (rows <= i + 1 + H) & (sg * dp <= -q)
        if losing:
            m &= sg * (fs[rows] - fs[i]) < 0
    w = np.flatnonzero(m)
    return H if not len(w) else int(rows[w[0]] - (i + 1))


def apply_exits(ctx, sigs, q=0.0, hold=None, sides=("CE", "PE"), losing=True, col="dpcr15"):
    O = oi_feats(ctx) if q else None
    fs = np.asarray(ctx["D"]["fs"], float)
    out = []
    for s in sigs:
        i, side, tag = int(s[0]), s[1], s[2]
        if side not in sides:
            continue
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        H = hold or ex.get("hold", EXP_HOLD)
        ex["hold"] = oi_hold(i, side, O, fs, q, H, losing, col) if q else H
        out.append((i, side, tag, ex))
    return out


_G = {}


def gk(dt=0.80):
    if ("gk", dt) not in _G:
        import gk as GK
        _G[("gk", dt)] = GK.make(mode="mom", W=20, g=0.30, dt=dt, days="expiry")
    return _G[("gk", dt)]


def fb():
    if "fb" not in _G:
        import fb_books
        _G["fb"] = fb_books.union(fb_books.OR15_X)
    return _G["fb"]


def hmm(W=10, z=0.2, hi=0.7):
    k = ("hmm", W, z, hi)
    if k not in _G:
        import regime_lib
        _G[k] = regime_lib.make([(W, z, -1.0, hi, ("expiry",))])
    return _G[k]


def champ(ctx):
    import lab1s
    return list(lab1s.sig_exp(ctx["D"], ctx["X"]))


def book(parts):
    """parts: [(stream_fn(ctx) -> sigs, exit kwargs)]; the union in part order (earlier part first on a tie)."""
    def signals(ctx):
        if not ctx["D"]["dte0"]:
            return []
        out = []
        for n, (fn, kw) in enumerate(parts):
            for s in apply_exits(ctx, fn(ctx) or [], **kw):
                out.append((n, s))
        out.sort(key=lambda x: (x[1][0], x[0]))
        return [s for _, s in out]
    return signals
