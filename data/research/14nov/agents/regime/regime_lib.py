"""regime_lib: the volatility-regime switch (theme 'regime', 14 Nov 2026).

Idea. A 2-state Gaussian hidden Markov model on the session's 1-minute returns (in units of the day's one-sigma move
em) says, at every minute, how likely the market is in its BUSY (high-volatility) state rather than its CALM one. The
forward filter uses minutes <= now only (no smoothing, no refit). A stretch (a 10-minute move of 0.2 em, the first per
side per 10 minutes) means different things in the two states:
  calm  (P(busy) < 0.3)  a slow drift with little energy behind it: it tends to come back -> FADE it (buy the other side)
  busy  (P(busy) >= 0.7) an impulse in an energetic tape: on expiry days it tends to carry on -> FOLLOW it
  between: no view, no trade.
HMM parameters are set by hand, not fitted: a random walk with day sigma em has a 1-minute sd of em / sqrt(375) =
0.052 em, so the calm state is 0.035 em, the busy state 2.2 x that, stay probability 0.97 (the plateau check moved
each one: stay 0.95-0.99, ratio 1.8-2.6, calm sd 0.035-0.04 all keep the result).

Inputs at the decision second i = 60*m + 59: the smoothed forward D["fs"] at seconds 60*k + 59 for k <= m and
ctx["meta"]["em"] (from the prior 20 sessions). Nothing later. Exits: the arena's default ladder for the day type."""
import numpy as np

S_LO, RATIO, STAY = 0.035, 2.2, 0.97


def closes(D):
    """the forward at each minute's last second (minute k -> second 60k+59); NaN until the first quote (no back-fill)."""
    fs = np.asarray(D["fs"], float)
    idx = np.minimum(np.arange(375) * 60 + 59, len(fs) - 1)
    c = fs[idx].copy()
    last = np.nan
    for k in range(len(c)):                      # forward-fill only
        if c[k] == c[k]:
            last = c[k]
        else:
            c[k] = last
    return c


def p_busy(c, em, s_lo=S_LO, ratio=RATIO, stay=STAY):
    """P(busy | minutes <= k) for each minute k; NaN at k = 0 and before the first quote."""
    s = np.array([s_lo, s_lo * ratio])
    A = np.array([[stay, 1 - stay], [1 - stay, stay]])
    p = np.array([0.5, 0.5])
    out = np.full(len(c), np.nan)
    for k in range(1, len(c)):
        v = c[k] - c[k - 1]
        if v != v:
            continue
        x = v / em
        p = A.T @ p
        p = p * (np.exp(-0.5 * (x / s) ** 2) / s)
        tot = p.sum()
        p = p / tot if tot > 0 else np.array([0.5, 0.5])
        out[k] = p[1]
    return out


def stretches(c, em, W, z, m1=344):
    """[(m, +1/-1)]: a W-minute move of at least z*em at minute m, the first per side per W minutes."""
    out = []; last = {1: -999, -1: -999}
    for m in range(max(W, 20), min(m1, len(c) - 1) + 1):
        a, b = c[m], c[m - W]
        if a != a or b != b:
            continue
        mv = a - b
        if abs(mv) < z * em:
            continue
        s = 1 if mv > 0 else -1
        if m - last[s] < W:
            continue
        last[s] = m
        out.append((m, s))
    return out


def make(parts):
    """parts = [(W, z, lo, hi, day_types)]: below lo FADE, at or above hi FOLLOW, between nothing."""
    def signals(ctx):
        D = ctx["D"]
        em = ctx["meta"].get("em")
        if not em or em != em:
            return []
        typ = "expiry" if D["dte0"] else "normal"
        c = closes(D)
        pb = p_busy(c, em)
        out = []
        for W, z, lo, hi, types in parts:
            if typ not in types:
                continue
            for m, s in stretches(c, em, W, z):
                v = pb[m]
                if v != v:
                    continue
                fam = "fade" if v < lo else ("follow" if v >= hi else None)
                if fam is None:
                    continue
                sg = s if fam == "follow" else -s
                out.append((60 * m + 59, "CE" if sg > 0 else "PE", f"hmm_{fam}{W}"))
        return sorted(out)
    return signals
