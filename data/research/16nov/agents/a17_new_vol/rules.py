"""rules: the yes/no entry states of the four charter ideas (a17_new_vol), written on the twin's per-second arrays.

Every function takes a twin.Ctx and returns {"CE": bool array, "PE": bool array}: True where ALL of the rule's
conditions hold for that side at that second. Rows <= i only. Names are used in the reports.

  sg = +1 for a call, -1 for a put
  net(L)    the smoothed forward's move over the last L seconds, in the trade's direction
  hi/lo(W)  the highest / lowest smoothed forward of the previous W seconds (the current second excluded)
  req       the index points the option to be bought needs to show +10 % at the bid after 10 minutes of theta
  rent(W)   0.5 x gamma x realised variance per trading minute (60-s changes over W s) / |theta per trading minute|:
            above 1 the last W seconds of movement paid more than the option's time decay cost (cheap option)
"""
import numpy as np

import twin as TW


def _sides(c, fn):
    return {"CE": fn(c, "CE", 1.0) & c.rows_ok, "PE": fn(c, "PE", -1.0) & c.rows_ok}


def net(c, L, sg):
    return c.f[f"mom{L}"] * sg


def brk(c, W, sg):
    """True where the smoothed forward is beyond the previous W-second range in the trade's direction."""
    return (c.f["fs"] > c.f[f"hi{W}"]) if sg > 0 else (c.f["fs"] < c.f[f"lo{W}"])


def rng_now(c, W):
    """the W-second range INCLUDING the current second."""
    fs = c.f["fs"]
    return np.maximum(c.f[f"hi{W}"], fs) - np.minimum(c.f[f"lo{W}"], fs)


def rent(c, side, W):
    o = c.o[side]
    return 0.5 * o["gamma"] * c.f[f"rvm{W}"] / o["theta"]


# ── idea 4: the required-move test as the gate of a simple momentum trigger ──────────────────────────────────────────
def rm_net(c, tgt=0.10, mins=10.0, k=1.0):
    """RM-net: the index moved, net, in the trade's direction over the last 10 minutes at least k x the required move."""
    return _sides(c, lambda c, s, sg: net(c, 600, sg) >= k * TW.req_move(c.o[s], tgt, mins))


def rm_brk(c, tgt=0.10, mins=10.0, k=1.0, W=600):
    """RM-break: a new W-second high / low AND the last 10 minutes' range (with this second) >= k x the required move."""
    return _sides(c, lambda c, s, sg: brk(c, W, sg) & (rng_now(c, 600) >= k * TW.req_move(c.o[s], tgt, mins)))


def rm_brk_net(c, tgt=0.10, mins=10.0, k=0.5, W=600):
    """RM-break-net: a new W-second high / low AND the net 10-minute move >= k x the required move."""
    return _sides(c, lambda c, s, sg: brk(c, W, sg) & (net(c, 600, sg) >= k * TW.req_move(c.o[s], tgt, mins)))


def plain_brk(c, W=600):
    """yardstick: the momentum trigger alone (a new W-second high / low), no option-side gate."""
    return _sides(c, lambda c, s, sg: brk(c, W, sg) & np.isfinite(c.o[s]["ask"]))


def plain_net(c, pts=25.0):
    """yardstick: a net 10-minute move of `pts` points, no option-side gate."""
    return _sides(c, lambda c, s, sg: (net(c, 600, sg) >= pts) & np.isfinite(c.o[s]["ask"]))


# ── idea 1: the option is cheap against delivered movement AND a direction signal ────────────────────────────────────
def ch_brk(c, W=900, thr=1.0, B=600):
    """CH-break: a new B-second high / low AND rent(W) >= thr."""
    return _sides(c, lambda c, s, sg: brk(c, B, sg) & (rent(c, s, W) >= thr))


def ch_net(c, W=900, thr=1.0, pts=15.0):
    """CH-net: a net 10-minute move of `pts` points in the direction AND rent(W) >= thr."""
    return _sides(c, lambda c, s, sg: (net(c, 600, sg) >= pts) & (rent(c, s, W) >= thr))


def ch_brk_ivlow(c, B=600):
    """CH-ivlow: a new B-second high / low AND the at-the-money IV at or below its median of the day so far."""
    return _sides(c, lambda c, s, sg: brk(c, B, sg) & (c.f["iv_rich"] <= 0) & np.isfinite(c.o[s]["ask"]))


# ── idea 2: the at-the-money straddle turning up after a long decay, in the direction of the index's break ───────────
def st_turn(c, up=2.0, W=1800, B=600, decay=None):
    """ST: the straddle (30-s mean) is `up` % above its low of the last W s, that low at least 2 minutes old, AND a new
    B-second high / low; decay = -5.0 also asks that the straddle is 5 % or more below its 09:20-09:25 value."""
    def fn(c, s, sg):
        m = brk(c, B, sg) & (c.f[f"strad_up{W}"] >= up) & (c.f[f"strad_minago{W}"] >= 120) & np.isfinite(c.o[s]["ask"])
        if decay is not None:
            m &= (c.f["strad_vs_open"] - c.f[f"strad_up{W}"]) <= decay      # the LOW it turned from was that far under the open
        return m
    return _sides(c, fn)


def st_up5(c, B=600, decay=-5.0):
    """ST-up5: the straddle rose over the last 5 minutes while 5 % or more under its opening value, AND a new B-s high / low."""
    return _sides(c, lambda c, s, sg: brk(c, B, sg) & (c.f["strad_chg300"] > 0) & (c.f["strad_vs_open"] <= decay) & np.isfinite(c.o[s]["ask"]))


# ── idea 3: a gamma-rich option when the index leaves a tight range (expiry day or the day before, afternoon) ────────
def gr_break(c, W=1800, tight=None, gam=0.03, t_from=750.0, max_dte=1):
    """GR: the contract gains `gam` of delta on a 25-point move, the session is at most max_dte sessions from expiry,
    the clock is past t_from (minutes of the day; 750 = 12:30), AND the forward leaves the previous W-second range;
    tight = x also asks that this range was at most x times the implied move for W seconds (calendar clock)."""
    em = c.f["em15"] * np.sqrt(W / 900.0)
    def fn(c, s, sg):
        m = brk(c, W, sg) & (c.o[s]["gamma"] * 25.0 >= gam) & (c.mins >= t_from)
        if tight is not None:
            m &= c.f[f"rng{W}"] <= tight * em
        return m if c.dte <= max_dte else np.zeros(c.N, bool)
    return _sides(c, fn)
