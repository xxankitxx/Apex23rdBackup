"""r2_xfade_two_sided generators: the day-extreme break, followed or faded by what the option market says.

EVENT (as squeeze/gen_xfade.py): every trailing box of W = 5, 10, 20, 30 minutes of the smoothed forward (width <=
1.6 x the day's one-sigma move scaled to W) frozen the second the forward first pokes out of it; the break is the first
second the forward then clears the frozen edge by 2 points (within 300 s). Kept when the break is ALSO a new high (low)
of the day so far (xday) - or, with TOP10, when it sits in the top (bottom) 10 % of the day's range so far.

IV RESIDUAL at the break second i, from the last CLOSED minute of the captured option chain (M row with M.i <= i):
    z5 = (o_iv5 - (B0 + B1 * f_mom5)) / SD
the 5-minute change of the ATM-straddle IV beyond what the 5-minute move of the future normally does to it (B0, B1, SD:
one least-squares fit on the found half's normal-day minute rows, ivfit_found.json; the spot-vol norm). z5 >= A means
the market is paying up for convexity as the extreme breaks.

DECISION: z5 >= A -> FOLLOW the break (buy its side, the champion's trend ladder);
          otherwise -> FADE it (buy the other side, the xfade ladder sl 10 %, trail 25, hold 20 min, or the reversion
          ladder tp 20 %, sl 25 %, hold 45 min, no trail, no floor).
GAUGE (optional): trend day = er3600 >= ER and day range so far >= RT x em -> follow as well (a switch, not a veto).
M missing -> the fade (the price-only base). Normal days only unless EXPIRY=True. Rows <= i only."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import xlib as XL
import sqlib as S

_FIT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ivfit_found.json")))


def make(A=0.5, ZC="z5", FOL=None, FAD="XE", TOP10=False, ER=None, RT=None, EXPIRY=False, FOLLOW=True, FADE=True):
    fad = {"XE": XL.XE, "RV": XL.RV}[FAD]
    col, mom = ("o_iv5", "f_mom5") if ZC == "z5" else ("o_iv15", "f_mom15")
    B0, B1, SD = _FIT[col]

    def signals(ctx):
        D, X, M, meta = ctx["D"], ctx["X"], ctx["M"], ctx["meta"]
        if (D["dte0"] and not EXPIRY) or not meta.get("em"):
            return []
        em = float(meta["em"]); fs = D["fs"]
        out = []
        for k, e in enumerate(XL.events(ctx)):
            if not (e["xday"] or (TOP10 and e["top10"])):
                continue
            i = e["i"]
            z = np.nan
            r = S.m_row(M, i)
            if r is not None:
                z = (float(M[col].iloc[r]) - (B0 + B1 * float(M[mom].iloc[r]))) / SD
            fol = bool(z >= A)
            if ER is not None:
                seg = fs[:i + 1]
                R = (np.nanmax(seg) - np.nanmin(seg)) / em
                fol = fol or bool(X["er3600"][i] >= ER and R >= RT)
            if fol and FOLLOW:
                out.append((i, e["bside"], "xfol", dict(FOL) if FOL else None))
            elif (not fol) and FADE:
                out.append((i, XL.opp(e["bside"]), "xfad", dict(fad)))
        return [s if s[3] else s[:3] for s in out]
    return signals
