"""variant generators for the iv_dynamics grid (all read M rows <= the decision second only)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import numpy as np, lab1s, ivconf

B5 = (-0.0086, -0.00425)       # found fit, normal days: o_iv5 ~ B0 + B1 * f_mom5


def skewconf(ZT=0.35, S=0.15, need_iv=None, COOL=30, days=("normal",)):
    """continuation confirmed by the skew: up-move with put-minus-call skew FALLING over 15 min (calls bid), down-move with it RISING."""
    def signals(ctx):
        M = ctx.get("M"); em = (ctx.get("meta") or {}).get("em"); D = ctx["D"]
        typ = "expiry" if D["dte0"] else "normal"
        if M is None or not em or typ not in days:
            return []
        z = M.f_mom30.to_numpy(float) / float(em)
        sk = M.o_skew.to_numpy(float); sk15 = sk - np.r_[np.full(15, np.nan), sk[:-15]]
        ivx = M.o_iv15.to_numpy(float) - (ivconf.B0 + ivconf.B1 * M.f_mom15.to_numpy(float))
        mn = M.minute.to_numpy(int); ii = M.i.to_numpy(int)
        out = []; last = -10 ** 6
        for k in range(len(M)):
            if mn[k] < 20 or mn[k] > 330 or mn[k] - last < COOL or not (np.isfinite(z[k]) and np.isfinite(sk15[k])) or abs(z[k]) < ZT:
                continue
            conf = -np.sign(z[k]) * sk15[k]
            if conf < S:
                continue
            if need_iv is not None and not (np.isfinite(ivx[k]) and ivx[k] >= need_iv):
                continue
            out.append((int(ii[k]), "CE" if z[k] > 0 else "PE", "skconf")); last = mn[k]
        return out
    return signals


def fade_iv(Wmin=20, z=0.6, iv_rule=None, A=0.0):
    """the four-year fade family (lab1s.sig_fade) with an optional IV condition at the fade minute:
    iv_rule='calm' keeps fades whose IV did NOT confirm the move (ivx15 < A); 'hot' keeps the confirmed ones."""
    def signals(ctx):
        D = ctx["D"]
        if D["dte0"]:
            return []
        S = lab1s.sig_fade(D, Wmin, z)
        if iv_rule is None:
            return S
        M = ctx.get("M")
        if M is None:
            return []
        ivx = (M.o_iv15 - (ivconf.B0 + ivconf.B1 * M.f_mom15)).to_numpy(float)
        pos = {int(i): k for k, i in enumerate(M.i.to_numpy(int))}
        out = []
        for s in S:
            k = pos.get(int(s[0]))
            if k is None or not np.isfinite(ivx[k]):
                continue
            if (iv_rule == "calm" and ivx[k] < A) or (iv_rule == "hot" and ivx[k] >= A):
                out.append(s)
        return out
    return signals


def exp_notrich(ZT=0.30, COOL=30):
    """expiry days: continuation when ATM IV is not above its day median (o_iv_rich <= 0)."""
    def signals(ctx):
        M = ctx.get("M"); em = (ctx.get("meta") or {}).get("em"); D = ctx["D"]
        if M is None or not em or not D["dte0"]:
            return []
        z = M.f_mom30.to_numpy(float) / float(em); r = M.o_iv_rich.to_numpy(float)
        mn = M.minute.to_numpy(int); ii = M.i.to_numpy(int)
        out = []; last = -10 ** 6
        for k in range(len(M)):
            if mn[k] < 20 or mn[k] > 320 or mn[k] - last < COOL or not (np.isfinite(z[k]) and np.isfinite(r[k])) or abs(z[k]) < ZT or r[k] > 0:
                continue
            out.append((int(ii[k]), "CE" if z[k] > 0 else "PE", "expnr")); last = mn[k]
        return out
    return signals
