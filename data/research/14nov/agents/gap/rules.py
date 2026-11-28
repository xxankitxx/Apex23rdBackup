"""gap rules on 1-minute bars B (see scan.bars). A rule returns [(k, side, tag)], k = minute index whose close
(second 60k+59) is the decision; reads bars 0..k only."""
import numpy as np


def _dir(s):
    return "CE" if s > 0 else "PE"


def go_dyn(z, a, kmin=1, kmax=60, zmax=99):
    """gap of z..zmax em; the first minute the move since the open in the gap's direction reaches a em -> go with it."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); m = s * (B["c"] - B["o"][0]) / B["em"]
        w = np.flatnonzero(m[kmin:kmax + 1] >= a)
        return [(kmin + int(w[0]), _dir(s), "go")] if len(w) else []
    return r


def fill_dyn(z, a, kmin=1, kmax=60, zmax=99):
    """gap of z..zmax em; the first minute the move since the open AGAINST the gap reaches a em -> buy toward the fill."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); m = s * (B["c"] - B["o"][0]) / B["em"]
        w = np.flatnonzero(m[kmin:kmax + 1] <= -a)
        return [(kmin + int(w[0]), _dir(-s), "fill")] if len(w) else []
    return r


def ext_fade(z, a, kmin=1, kmax=60, zmax=99):
    """gap of z..zmax em, extended a further em in its direction -> fade (buy toward the prior close)."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); m = s * (B["c"] - B["o"][0]) / B["em"]
        w = np.flatnonzero(m[kmin:kmax + 1] >= a)
        return [(kmin + int(w[0]), _dir(-s), "xfade")] if len(w) else []
    return r


def at_k(z, k, a=0.0, mode="go", zmax=99):
    """fixed time: at minute k, if the move since the open in the gap direction is >= a (go) or <= -a (fill)."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); m = s * (B["c"][k] - B["o"][0]) / B["em"]
        if mode == "go" and m >= a: return [(k, _dir(s), "atk")]
        if mode == "fill" and m <= -a: return [(k, _dir(-s), "atk")]
        if mode == "gap": return [(k, _dir(s), "atk")]
        if mode == "antigap": return [(k, _dir(-s), "atk")]
        return []
    return r


def orb(z, n, mode="with", kmax=120, zmax=99, buf=0.0):
    """opening range of the first n minutes; its first close-break (buf em beyond) up to minute kmax.
    mode: with = only a break in the gap's direction, go with it; against = only a break against the gap, go with it;
    fadewith = a break in the gap's direction, fade it; fadeagainst = a break against the gap, fade it."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); hi = B["h"][:n].max(); lo = B["l"][:n].min(); c = B["c"]; bb = buf * B["em"]
        for k in range(n, kmax + 1):
            up, dn = c[k] > hi + bb, c[k] < lo - bb
            if up or dn:
                d = 1 if up else -1
                if mode == "with" and d == s: return [(k, _dir(d), "orb")]
                if mode == "against" and d == -s: return [(k, _dir(d), "orb")]
                if mode == "fadewith" and d == s: return [(k, _dir(-d), "orb")]
                if mode == "fadeagainst" and d == -s: return [(k, _dir(-d), "orb")]
                return []
        return []
    return r


def touch(z, mode="bounce", kmin=2, kmax=180, zmax=99):
    """gap of z em; the first minute the price trades back to the prior close: bounce (back the gap's way) or
    break (keep going through it)."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        s = np.sign(g); pc = B["pc"]
        hit = (B["l"] <= pc) if s > 0 else (B["h"] >= pc)
        w = np.flatnonzero(hit[kmin:kmax + 1])
        if not len(w): return []
        k = kmin + int(w[0])
        return [(k, _dir(s) if mode == "bounce" else _dir(-s), "touch")]
    return r


def union(*rs):
    def r(B):
        out = []
        for f in rs:
            out += f(B)
        return out
    return r


def ploc(B):
    """the prior close's place in the prior day's range, measured toward the gap: 1 = closed at the extreme on the
    gap's side (a continuation gap), 0 = closed at the far extreme (a reversal gap)."""
    rng = B["ph"] - B["pl"]
    loc = (B["pc"] - B["pl"]) / rng if rng > 0 else 0.5
    return loc if B["g"] > 0 else 1.0 - loc


def revgap(z, lmax, k, mode="go", lmin=-1.0, zmax=99):
    """reversal gap: gap of z em away from where the prior day closed (prior close in the far lmax of its range)."""
    def r(B):
        g = B["g"]
        if not (z <= abs(g) < zmax):
            return []
        L = ploc(B)
        if not (lmin <= L <= lmax):
            return []
        s = np.sign(g)
        return [(k, _dir(s) if mode == "go" else _dir(-s), "revgap")]
    return r
