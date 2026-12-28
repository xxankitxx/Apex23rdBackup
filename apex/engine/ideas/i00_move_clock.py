"""Move clock (owner, 29 Oct: "Big and good moves don't last more than 10-15 minutes").

How long the current Nifty leg has been running. A leg starts at the last swing extreme that spot has since moved
>= 0.12 % away from (zig-zag on the 1-Hz spot, last 60 minutes)."""
import numpy as np

NAME = "move_clock"
TITLE = "Move clock (10-15 min rule)"
IDEA = "Big moves last 10-15 minutes: how old is the current leg, and is it still young enough to buy?"
VERDICT = "Research 28-29 Oct: max-hold / time exits cut the best winners; shown here as a clock, not a rule."
EVERY_S = 2

SWING = 0.0012      # a 0.12 % reversal (~30 Nifty pts) starts a new leg


def zigzag(S, sw=SWING):
    """-> (direction +1/-1/0, start index, extreme index) of the current leg."""
    d, start, ext, hi, lo = 0, 0, 0, 0, 0
    if len(S) < 2:
        return d, start, ext
    # Only a new extreme changes a reversal threshold. Keep the very first index on ties.
    up, down = 1 + sw, 1 - sw
    rise, fall = S[0] * up, S[0] * down
    for i in range(1, len(S)):
        x = S[i]
        if d == 0:
            if x > S[hi]:
                hi, fall = i, x * down
            if x < S[lo]:
                lo, rise = i, x * up
            if x >= rise:
                d, start, ext, fall = 1, lo, i, x * down
            elif x <= fall:
                d, start, ext, rise = -1, hi, i, x * up
        elif d > 0:
            if x > S[ext]:
                ext, fall = i, x * down
            elif x <= fall:
                d, start, ext, rise = -1, ext, i, x * up
        else:
            if x < S[ext]:
                ext, rise = i, x * up
            elif x >= rise:
                d, start, ext, fall = 1, ext, i, x * down
    return d, start, ext


def _spot_leg(S):
    """Collapse monotone runs, retaining the first tick of every plateau.

    On positive spot prices a rising run can only start or extend an up leg.
    Its last increase leaves exactly the same extreme as visiting every tick.
    The symmetric rule holds on declines. Keep the original indices for ages.
    """
    if len(S) < 256 or S.min() < 1.0:
        return zigzag(S.tolist())
    changed = np.flatnonzero(S[1:] != S[:-1]) + 1
    if not len(changed):
        return 0, 0, 0
    up = S[changed] > S[changed - 1]
    turns = changed[:-1][up[1:] != up[:-1]]
    indices = np.concatenate(([0], turns, changed[-1:]))
    d, start, ext = zigzag(S[indices].tolist())
    return d, int(indices[start]), int(indices[ext])


class Idea:
    def update(self, env):
        T, S = env.hist.series("SPOT", secs=3600)
        ok = np.isfinite(S)
        T, S = T[ok], S[ok]
        if len(S) < 60:
            return {"state": "WARMING", "text": "needs a minute of spot"}
        d, start, ext = _spot_leg(S)
        if d == 0:
            return {"state": "NO LEG", "text": f"spot inside {SWING * 100:.2f} % for {len(S) // 60} min"}
        age = (T[-1] - T[start]) / 60.0
        pts = S[-1] - S[start]
        off_ext = S[-1] - S[ext]
        st = "YOUNG" if age < 10 else "MATURE" if age <= 15 else "OLD"
        return {"state": f"{st} LEG {'UP' if d > 0 else 'DOWN'}",
                "side": ("CE" if d > 0 else "PE") if age <= 15 else None,
                "value": age, "unit": "min",
                "text": f"{'up' if d > 0 else 'down'} {abs(pts):.0f} pts in {age:.1f} min; {abs(off_ext):.0f} pts off its "
                        f"{'high' if d > 0 else 'low'}",
                "plan": "" if age > 15 else f"{15 - age:.0f} min left by the 15-min rule"}
