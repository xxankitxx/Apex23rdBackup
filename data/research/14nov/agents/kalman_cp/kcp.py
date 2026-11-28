"""kcp: Kalman filters and change-point detectors on the per-second Nifty future, as arena entry generators.

Everything is causal: a detector's state at grid second t uses fwd[0..t] only, and a signal is emitted at that
second (the harness buys at t+1).

Building blocks (all on standardised returns of the forward sampled every `s` seconds):
  zret(D, s, hl)        r_t / sigma_{t-1}; sigma = causal EWMA of r^2 (half-life hl steps), seeded from the
                        day's one-sigma move (meta em) so the first minutes are not degenerate
  kalman_vel(z, tau)    local-level Kalman filter on the drift of z (random-walk drift, unit observation noise,
                        drift noise q = 1/tau^2); returns the drift estimate and its z-score under no drift
                        (v / sqrt(K/(2-K)), K the current gain: unit sd when z is white noise)
  cusum(z, k, h)        two-sided Page CUSUM; returns alarms (+1 up-drift change, -1 down-drift change), both
                        sums reset after each alarm
  bocpd(z, lam, s0, R)  Adams-MacKay Bayesian online change point (known unit variance, N(0, s0^2) prior on the
                        segment drift, constant hazard 1/lam, run length truncated at R); returns the MAP run length
                        and the MAP segment's drift t-statistic per step
Entry families:
  kts   Kalman trend start: the drift t-stat crosses +h (or -h) having been on the other side of zero within
        the last tau steps
  cflip CUSUM flip: an alarm whose direction differs from the previous alarm (a detected reversal of drift)
  cts   CUSUM trend start: every alarm (momentum control)
  crev  stretch + change point: a W-s move of at least z0 day-sigmas arms a fade; enter only when the CUSUM, reset
        at the arm, raises an alarm AGAINST the move within amax s (fade with a change-point confirmation)
  krev  the same with the Kalman drift t-stat crossing against the move instead of the CUSUM
  bflip BOCPD: the MAP segment's drift becomes significant (|t| >= h) with the opposite sign of the previous
        significant segment
"""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
from apex import fastlab as FL

N = FL.N
DAY_S = 22500.0


def grid_fwd(D, s):
    f = FL._ffill0(np.asarray(D["fwd"], float))
    g = np.arange(0, N, s)
    return g, f[g]


def zret(D, em, s=15, hl=40):
    g, f = grid_fwd(D, s)
    r = np.diff(f, prepend=f[0])
    r[~np.isfinite(r)] = 0.0
    s0 = (em if em and em == em else 0.01 * np.nanmedian(f)) * np.sqrt(s / DAY_S)
    lam = 0.5 ** (1.0 / hl)
    v = s0 * s0
    z = np.zeros(len(r))
    for t in range(1, len(r)):
        z[t] = r[t] / np.sqrt(v)
        v = lam * v + (1 - lam) * r[t] * r[t]
        v = min(max(v, 0.25 * s0 * s0), 16 * s0 * s0)
    z = np.clip(z, -6, 6)
    return g, f, z


def kalman_vel(z, tau=40):
    q = 1.0 / (tau * tau)
    v, P = 0.0, 1.0
    out_v = np.zeros(len(z)); out_t = np.zeros(len(z))
    for t in range(len(z)):
        P = P + q
        K = P / (P + 1.0)
        v = v + K * (z[t] - v)
        P = (1 - K) * P
        out_v[t] = v; out_t[t] = v / np.sqrt(K / (2.0 - K))     # z-score of the drift under no drift (unit null sd)
    return out_v, out_t


def cusum(z, k=0.25, h=5.0, t_from=0):
    Sp = Sm = 0.0
    al = np.zeros(len(z), int)
    for t in range(t_from, len(z)):
        Sp = max(0.0, Sp + z[t] - k)
        Sm = max(0.0, Sm - z[t] - k)
        if Sp >= h:
            al[t] = 1; Sp = Sm = 0.0
        elif Sm >= h:
            al[t] = -1; Sp = Sm = 0.0
    return al


def bocpd(z, lam=60.0, s0=0.5, R=240):
    """MAP run length and the MAP segment's drift t-stat per step (known unit variance)."""
    H = 1.0 / lam
    n = np.zeros(1); sm = np.zeros(1); p = np.ones(1)
    pr0 = 1.0 / (s0 * s0)
    rmap = np.zeros(len(z), int); tmap = np.zeros(len(z))
    for t in range(len(z)):
        prec = pr0 + n
        mu = sm / prec
        var = 1.0 + 1.0 / prec
        pred = np.exp(-0.5 * (z[t] - mu) ** 2 / var) / np.sqrt(var)
        grow = p * pred * (1 - H)
        cp = (p * pred * H).sum()
        p = np.r_[cp, grow]
        n = np.r_[0.0, n + 1]
        sm = np.r_[0.0, sm + z[t]]
        if len(p) > R:
            p = p[:R]; n = n[:R]; sm = sm[:R]
        p = p / p.sum()
        k = int(np.argmax(p))
        rmap[t] = k
        tmap[t] = sm[k] / np.sqrt(pr0 + n[k]) if n[k] > 0 else 0.0
    return rmap, tmap


def _em(ctx):
    em = ctx["meta"].get("em")
    return float(em) if em and em == em else None


def _ok_time(i, t_from, t_to):
    return t_from <= i <= t_to


# ── entry families ─────────────────────────────────────────────────────────────────────────────────────────────────
def sig_kts(ctx, s=15, tau=40, h=1.8, gap=900, t_from=600, t_to=20400, start=True, ex=None, tag="kts"):
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    g, f, z = zret(D, em, s)
    _, tv = kalman_vel(z, tau)
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for t in range(1, len(tv)):
        i = int(g[t])
        if not _ok_time(i, t_from, t_to):
            continue
        for sg in (1, -1):
            if sg * tv[t] >= h and sg * tv[t - 1] < h:
                lo = max(0, t - tau)
                if ((sg * tv[lo:t]).min() < 0 or not start) and i - last[sg] >= gap:
                    out.append((i, "CE" if sg > 0 else "PE", tag) + ((ex,) if ex else ()))
                    last[sg] = i
    return out


def sig_cusum(ctx, s=15, k=0.25, h=5.0, mode="flip", gap=600, t_from=600, t_to=20400, ex=None, tag="cus"):
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    g, f, z = zret(D, em, s)
    al = cusum(z, k, h, t_from=max(1, int(300 // s)))
    out = []; prev = 0; last = {1: -10 ** 9, -1: -10 ** 9}
    for t in np.flatnonzero(al):
        sg = int(al[t]); i = int(g[t])
        take = (mode == "all") or (mode == "flip" and prev == -sg)
        prev = sg
        if take and _ok_time(i, t_from, t_to) and i - last[sg] >= gap:
            out.append((i, "CE" if sg > 0 else "PE", tag) + ((ex,) if ex else ()))
            last[sg] = i
    return out


def sig_crev(ctx, W=1200, z0=0.5, s=15, k=0.25, h=3.0, amax=1200, det="cusum", tau=20, gap=None, t_from=600,
             t_to=20400, ex=None, tag="crev"):
    """a W-s move of z0 day-sigmas arms a fade; enter when a drift change AGAINST the move is detected."""
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    gap = W if gap is None else gap
    g, f, z = zret(D, em, s)
    fs = D["fs"]
    if det == "kalman":
        _, tv = kalman_vel(z, tau)
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    arm = None                              # [direction of the stretch, step armed, Sp, Sm]
    for t in range(1, len(g)):
        i = int(g[t])
        if i < W or i > t_to:
            continue
        a, b = fs[i], fs[i - W]
        mv = a - b if (a == a and b == b) else 0.0
        st = 1 if mv >= z0 * em else (-1 if mv <= -z0 * em else 0)
        if st != 0 and (arm is None or arm[0] != st):
            arm = [st, t, 0.0, 0.0]
            continue
        if arm is None:
            continue
        if (t - arm[1]) * s > amax:
            arm = None
            continue
        want = -arm[0]                       # we fade: the detected drift must be against the stretch
        fire = False
        if det == "cusum":
            arm[2] = max(0.0, arm[2] + z[t] - k)
            arm[3] = max(0.0, arm[3] - z[t] - k)
            fire = (arm[2] >= h) if want > 0 else (arm[3] >= h)
        else:
            fire = (want * tv[t] >= h) and (want * tv[t - 1] < h)
        if fire:
            if i >= t_from and i - last[want] >= gap:
                out.append((i, "CE" if want > 0 else "PE", tag) + ((ex,) if ex else ()))
                last[want] = i
            arm = None
    return out


def sig_bflip(ctx, s=30, lam=60.0, s0=0.5, h=3.0, mode="flip", gap=900, t_from=600, t_to=20400, ex=None, tag="bfl"):
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    g, f, z = zret(D, em, s, hl=20)
    rmap, tmap = bocpd(z, lam, s0)
    lab = np.where(tmap >= h, 1, np.where(tmap <= -h, -1, 0))
    out = []; prev = 0; cur = 0; last = {1: -10 ** 9, -1: -10 ** 9}
    for t in range(1, len(g)):
        if lab[t] != 0 and lab[t] != cur:
            sg = int(lab[t]); i = int(g[t])
            take = (mode == "start") or (mode == "flip" and prev == -sg)
            if take and _ok_time(i, t_from, t_to) and i - last[sg] >= gap:
                out.append((i, "CE" if sg > 0 else "PE", tag) + ((ex,) if ex else ()))
                last[sg] = i
            prev = sg
        cur = lab[t] if lab[t] != 0 else cur
    return out


def sig_fade_ref(ctx, W=1200, z0=0.6, ex=None, tag="fade"):
    import lab1s
    return [x + ((ex,) if ex else ()) for x in lab1s.sig_fade(ctx["D"], W // 60, z0)]


def sig_union(ctx, parts):
    """several entry rules in one book (one position at a time, the harness skips signals while a trade is open)."""
    out = []
    for f in parts:
        out += f(ctx) or []
    return sorted(out, key=lambda x: x[0])


def zret_white(D, em, s=15, hl=40, hl_ac=240):
    """as zret, but pre-whitened: the 15-s returns' lag-1 autocorrelation phi (causal EWMA, half-life hl_ac steps,
    clipped to [-0.6, 0.6]) is removed, e_t = r_t - phi r_{t-1}, and e is standardised by its own causal EWMA sd and
    rescaled by 1/(1-phi) so a steady drift reads the same whatever the feed's bid-ask bounce."""
    g, f = grid_fwd(D, s)
    r = np.diff(f, prepend=f[0]); r[~np.isfinite(r)] = 0.0
    s0 = (em if em and em == em else 0.01 * np.nanmedian(f)) * np.sqrt(s / DAY_S)
    lam = 0.5 ** (1.0 / hl); la = 0.5 ** (1.0 / hl_ac)
    c01, c00, v = 0.0, s0 * s0, s0 * s0
    z = np.zeros(len(r))
    for t in range(2, len(r)):
        phi = min(max(c01 / c00, -0.6), 0.6) if c00 > 0 else 0.0
        e = (r[t] - phi * r[t - 1]) / (1.0 - phi)
        z[t] = e / np.sqrt(v)
        v = lam * v + (1 - lam) * e * e
        v = min(max(v, 0.25 * s0 * s0), 16 * s0 * s0)
        c01 = la * c01 + (1 - la) * r[t] * r[t - 1]
        c00 = la * c00 + (1 - la) * r[t] * r[t]
    return g, f, np.clip(z, -6, 6)


def sig_cusum_w(ctx, s=15, k=0.25, h=6.0, mode="flip", gap=600, t_from=600, t_to=20400, ex=None, tag="cusw"):
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    g, f, z = zret_white(D, em, s)
    al = cusum(z, k, h, t_from=max(1, int(300 // s)))
    out = []; prev = 0; last = {1: -10 ** 9, -1: -10 ** 9}
    for t in np.flatnonzero(al):
        sg = int(al[t]); i = int(g[t])
        take = (mode == "all") or (mode == "flip" and prev == -sg)
        prev = sg
        if take and _ok_time(i, t_from, t_to) and i - last[sg] >= gap:
            out.append((i, "CE" if sg > 0 else "PE", tag) + ((ex,) if ex else ()))
            last[sg] = i
    return out


def phi_causal(D, s=60, hl=30):
    """causal EWMA lag-1 autocorrelation of the forward's s-second returns (today only), per second (step-held).
    phi < 0: the tape mean-reverts at the minute scale; phi > 0: it trends."""
    g, f = grid_fwd(D, s)
    r = np.diff(f, prepend=f[0]); r[~np.isfinite(r)] = 0.0
    la = 0.5 ** (1.0 / hl)
    c01 = c00 = 0.0
    ph = np.zeros(len(r))
    for t in range(2, len(r)):
        c01 = la * c01 + (1 - la) * r[t] * r[t - 1]
        c00 = la * c00 + (1 - la) * r[t] * r[t]
        ph[t] = c01 / c00 if c00 > 0 else 0.0
    out = np.zeros(N)
    idx = np.minimum(np.searchsorted(g, np.arange(N), side="right") - 1, len(ph) - 1)
    out[:] = ph[idx]
    return out


def sig_vr(ctx, s=15, k=0.25, h=5.0, lo=-0.1, hi=0.0, mode="switch", gap=600, t_from=1800, t_to=20400, ex=None, tag="vr"):
    """CUSUM drift alarms, traded by the regime of the minute-scale autocorrelation known at the alarm:
    mode 'switch': follow the alarm when phi >= hi, fade it when phi <= lo; 'fade': fade only; 'follow': follow only."""
    D = ctx["D"]; em = _em(ctx)
    if em is None:
        return []
    g, f, z = zret(D, em, s)
    al = cusum(z, k, h, t_from=max(1, int(300 // s)))
    ph = phi_causal(D)
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for t in np.flatnonzero(al):
        i = int(g[t]); a = int(al[t]); p = ph[i]
        if not _ok_time(i, t_from, t_to):
            continue
        if p >= hi and mode in ("switch", "follow"):
            sg = a
        elif p <= lo and mode in ("switch", "fade"):
            sg = -a
        else:
            continue
        if i - last[sg] >= gap:
            out.append((i, "CE" if sg > 0 else "PE", tag) + ((ex,) if ex else ()))
            last[sg] = i
    return out
