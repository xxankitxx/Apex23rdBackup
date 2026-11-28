"""greeks_select: entry families timed by option greeks (14 Nov 2026, the 30-agent search, docs/60).

The idea in one line: an option buyer pays theta (and the intraday IV drift) every minute and earns delta x the move
(plus gamma). Buy only when the move the market is expected to give over the holding horizon H, times delta, beats
theta over H plus the spread by a margin; express every threshold in OPTION terms (percent of premium) rather than
in index points, so the same rule asks for a smaller stretch when the option is cheap per point of move (near expiry)
and a larger one when it is dear (far from expiry), and charges the real theta at that minute (real ATM IV from the
broker chain when the session has it, the day's model IV otherwise).

Every decision is taken at a minute's last second i = 60*m + 59 and reads rows <= i only:
  fs[i], fs[i - W]          the smoothed forward now and W s ago (the stretch mv = fs[i] - fs[i-W])
  D["T"][i], D["iv"]        time to expiry and the day's model IV (known before the open)
  M.o_iv at rows M.i <= i   the real ATM IV of the chain at the last completed minute (when M exists)
  rv15                      realised 1-sigma move per minute from 15-s changes of the forward over the last 15 min

Expected gain of the option bought now, as a fraction of its premium P (Taylor expansion of the option price):
  EG = (delta * beta * |mv|  +  0.5 * gamma * s_min^2 * H  -  |theta_min| * H) / P  -  2 * HALF
where beta is the fraction of the stretch the rule expects back (fade) or forward (momentum) within H minutes and
s_min the realised per-minute move. A signal fires on the first minute EG >= g (edge-triggered; re-arms when EG
falls back under g, at most one per side per `gap` s).
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import numpy as np
from apex import fastlab as FL
N = FL.N
HALF = 0.0011
_C = {}


def _base(ctx):
    """per-session arrays at the decision seconds, cached for this process (one session at a time)."""
    day = ctx["day"]
    if day in _C:
        return _C[day]
    _C.clear()
    D, M = ctx["D"], ctx["M"]
    fs = D["fs"]; fw = FL._ffill0(D["fwd"])
    mins = np.arange(5, 345); rows = mins * 60 + 59
    # realised per-minute move from 15-s changes over the last 900 s (rows <= i)
    d15 = np.full(N, np.nan); d15[15:] = fw[15:] - fw[:-15]
    q = np.where(np.isfinite(d15), d15 * d15, 0.0)
    cs = np.cumsum(q)
    s_min = np.full(len(rows), np.nan)
    for k, i in enumerate(rows):
        a = max(15, i - 900)
        idx = np.arange(i, a - 1, -15)
        if len(idx) >= 4:
            s_min[k] = np.sqrt(q[idx].mean() * 4.0)          # 4 fifteen-second steps per minute
    iv_real = np.full(len(rows), np.nan)
    if M is not None and "o_iv" in M:
        mi = M["i"].to_numpy(); ov = M["o_iv"].to_numpy(dtype=float) / 100.0
        for k, i in enumerate(rows):
            j = np.searchsorted(mi, i, side="right") - 1      # the last minute row with M.i <= i
            if j >= 0 and np.isfinite(ov[j]) and ov[j] > 0.03:
                iv_real[k] = ov[j]
    b = dict(rows=rows, mins=mins, fs=fs[rows], s_min=s_min, iv_real=iv_real, T=D["T"][rows], fwd=fw[rows],
             ivm=float(D["iv"]), dte0=bool(D["dte0"]), em=ctx["meta"].get("em"))
    _C[day] = b
    return b


def strike_greeks(F, T, ivm, sig, call, dt):
    """the strike arena.pick_strike would pick (delta on the model IV) and that strike's greeks on sig."""
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-6, 7)).astype(float)
    dl, _, _ = FL.greeks(F, Ks, T, ivm, call)
    ad = np.abs(dl); ok = ad >= 0.52
    if not ok.any():
        return None
    K = float(Ks[int(np.argmin(np.where(ok, np.abs(ad - max(dt, 0.52)), 9.0)))])
    d, g, th = FL.greeks(F, K, T, sig, call)
    P = float(FL.b76(F, K, T, sig, call))
    return K, float(abs(d)), float(g), float(abs(th)), P


def dt_regime(b, k, dt, rule):
    """delta target by regime: 'fix' = dt; 'theta' = deeper in the money when theta per minute is a large share of
    the premium (expiry day / late in the week), at the money when theta is cheap."""
    if rule == "fix":
        return dt
    Tm = b["T"][k] * 365 * 1440
    thp = 1.0 / (2.0 * Tm)                      # ATM theta, fraction of premium per minute
    if rule == "theta":
        return 0.52 if thp < 0.0004 else (0.62 if thp < 0.0015 else 0.72)
    return dt


def make(mode="fade", W=20, beta=0.25, g=0.10, H=30, gap=None, use_real=True, gamma=True, dt=0.52, dtrule="fix",
         t_from=0, t_to=345, days="both", exits=None, side_min_z=None):
    """mode: 'fade' (against the W-min stretch) or 'mom' (with it)."""
    gap = gap if gap is not None else W * 60
    Wm = int(W)

    def signals(ctx):
        D = ctx["D"]
        if days == "normal" and D["dte0"]:
            return []
        if days == "expiry" and not D["dte0"]:
            return []
        b = _base(ctx)
        rows = b["rows"]; fsr = b["fs"]
        out = []; last = {"CE": -10 ** 9, "PE": -10 ** 9}; armed = {"CE": True, "PE": True}
        for k in range(Wm, len(rows)):
            m = b["mins"][k]
            if m < t_from or m >= t_to:
                continue
            a, c = fsr[k], fsr[k - Wm]
            if not (a == a and c == c):
                continue
            mv = a - c
            if mv == 0:
                continue
            if side_min_z is not None and b["em"] and abs(mv) < side_min_z * b["em"]:
                for s in armed:
                    armed[s] = True
                continue
            up = mv > 0
            side = ("PE" if up else "CE") if mode == "fade" else ("CE" if up else "PE")
            other = "CE" if side == "PE" else "PE"
            armed[other] = True
            sig = b["iv_real"][k] if (use_real and b["iv_real"][k] == b["iv_real"][k]) else b["ivm"]
            dtk = dt_regime(b, k, dt, dtrule)
            r = strike_greeks(b["fwd"][k], b["T"][k], b["ivm"], sig, side == "CE", dtk)
            if r is None:
                continue
            K, dl, gm, th, P = r
            if not P > 0:
                continue
            sm = b["s_min"][k] if b["s_min"][k] == b["s_min"][k] else 0.0
            eg = (dl * beta * abs(mv) + (0.5 * gm * sm * sm * H if gamma else 0.0) - th * H) / P - 2 * HALF
            i = int(rows[k])
            if eg >= g:
                if armed[side] and i - last[side] >= gap:
                    ex = dict(exits or {}); ex["dt"] = dtk
                    out.append((i, side, f"gk_{mode}", ex))
                    last[side] = i; armed[side] = False
            else:
                armed[side] = True
        return out

    return signals
