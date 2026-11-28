"""r2_iv_clock_greeks new family: the IV-TAILWIND FADE.

Normal days: at each minute's last second i = 60*m + 59 (m >= 20), buy AGAINST the 20-minute move of the smoothed
forward when it is at least Z one-sigma day moves (meta em) AND the option is cheap on the IV clock: the real ATM IV
of that minute sits at or below its same-minute norm (residual r <= R, r = ln IV(m) - ln IV(minutes 5..9) - the FOUND
clock for that dte and minute) AND the clock does not expect IV to fall more than 3 % over the next 30 minutes
(drift30 >= -0.03). One signal per side per 20 minutes. Exit: the champion's ladder (or the clock-dt strike rule).
Expiry days (EXP=True): the same with the expiry ladder, after 11:00, puts only (fading rallies), drift15 >= 0.
Reads rows <= i only (the stretch at i, IVs from minute closes <= m, the clock frozen from found)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import numpy as np
import wrap


def make(Z=0.35, R=0.0, DR=-0.03, H=30, norm=True, exp=False, ZE=0.35, use_iv=True, cdt=False):
    def signals(ctx):
        D = ctx["D"]; em = ctx["meta"].get("em")
        if not em:
            return []
        isexp = bool(D["dte0"])
        if (isexp and not exp) or (not isexp and not norm):
            return []
        fs = D["fs"]; W = 1200
        out = []; last = {"CE": -10 ** 9, "PE": -10 ** 9}
        for m in range(20, 345):
            i = 60 * m + 59
            if isexp and m < 105:
                continue
            a, b = fs[i], fs[i - W]
            if not (a == a and b == b):
                continue
            z = (a - b) / em
            zt = ZE if isexp else Z
            side = "PE" if z >= zt else ("CE" if z <= -zt else None)
            if side is None or (isexp and side != "PE"):
                continue
            if i - last[side] < W:
                continue
            ex = {}
            if use_iv:
                f = wrap.feats(ctx, i, 15 if isexp else H)
                if isexp:
                    if not (f["drift"] >= 0.0):
                        continue
                else:
                    if not (np.isfinite(f["r"]) and f["r"] <= R and f["drift"] >= DR):
                        continue
            out.append((i, side, "ivfade_e" if isexp else "ivfade", ex)); last[side] = i
        return out
    return signals


signals = make()
