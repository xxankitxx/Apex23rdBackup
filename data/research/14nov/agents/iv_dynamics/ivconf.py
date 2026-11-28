"""IV-confirmed continuation (theme iv_dynamics, 14 Nov 2026).

Idea: a stretched move that the option market CONFIRMS by bidding implied volatility beyond the usual spot-vol
relation is a driven move (dealers short gamma chase it, buyers pay up for convexity) and tends to continue; buy in
its direction. Read at each minute's decision second (60*m + 59) from the captured option chain (ctx["M"]).

  z    = f_mom30 / em                      the 30-min move of the future in day-sigmas (em = one-sigma day move)
  ivx  = o_iv15 - (B0 + B1 * f_mom15)      the 15-min change of ATM IV beyond what the 15-min move normally does
                                           to IV (B0, B1: one least-squares fit on the found half, normal days)
  buy CE when z >= ZT and ivx >= A ;  buy PE when z <= -ZT and ivx >= A ;  one signal per COOL minutes.
  VP (optional): also accept the move when the option volume near the money runs at >= VP x the day's pace
  (o_vol_pace) - "option demand" confirmation, IV bid OR volume surge.
Every input is known at the decision second (minute bars closed by then). M is None -> no trades.
"""
import numpy as np

B0, B1 = -0.025, -0.00426          # found-half fit, normal days: o_iv15 ~ B0 + B1 * f_mom15 (vol points, Nifty points)


def make(ZT=0.35, A=0.10, COOL=30, zcol="f_mom30", ivcol="o_iv15", momcol="f_mom15", days=("normal",), last_min=330,
         first_min=20, exits=None, exp_exits=None, mode="cont", fallback=False, VP=None):
    def signals(ctx):
        M = ctx.get("M"); em = (ctx.get("meta") or {}).get("em")
        D = ctx["D"]
        typ = "expiry" if D["dte0"] else "normal"
        if typ not in days:
            return []
        if M is None and fallback:              # the recorded window: arena has no M there, the minute history exists
            import mfeat
            M = mfeat.build(ctx)
        if M is None or not em:
            return []
        z = M[zcol].to_numpy(float) / float(em)
        ivx = M[ivcol].to_numpy(float) - (B0 + B1 * M[momcol].to_numpy(float))
        mn = M["minute"].to_numpy(int); ii = M["i"].to_numpy(int)
        vp = M["o_vol_pace"].to_numpy(float) if VP is not None else None
        ex = exp_exits if typ == "expiry" else exits
        out = []; last = -10 ** 6
        for k in range(len(M)):
            if not (np.isfinite(z[k]) and (np.isfinite(ivx[k]) or vp is not None)) or mn[k] < first_min or mn[k] > last_min or mn[k] - last < COOL:
                continue
            if abs(z[k]) < ZT:
                continue
            side = None
            conf = ivx[k] >= A or (vp is not None and np.isfinite(vp[k]) and vp[k] >= VP)
            if mode in ("cont", "both") and conf:
                side = "CE" if z[k] > 0 else "PE"
            elif mode in ("fade", "both") and ivx[k] <= -A:
                side = "PE" if z[k] > 0 else "CE"
            if side is None:
                continue
            out.append((int(ii[k]), side, "ivconf", ex) if ex else (int(ii[k]), side, "ivconf"))
            last = mn[k]
        return out
    return signals


signals = make()
