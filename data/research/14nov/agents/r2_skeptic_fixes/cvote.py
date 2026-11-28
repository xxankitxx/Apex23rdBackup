"""r2_skeptic_fixes item 1: the kalman_cp CUSUM drift reversal rebuilt as the skeptic asked.

Fix 1 (feed invariance): the CUSUM runs on a series whose scale does not depend on the feed's bid-ask bounce:
  series="white": the AR(1)-whitened 15-s innovations of kalman_cp/kcp.py (zret_white: e_t = (r_t - phi r_{t-1})/(1-phi),
                  phi the causal EWMA lag-1 autocorrelation, standardised by its own causal EWMA sd)
  series="s60":   plain standardised returns sampled every 60 s (kcp.zret, s = 60, the same 10-minute vol half-life)
Fix 2 (no knife edge): instead of one threshold h = 6, a VOTE over h = 5, 5.5, 6, 6.5, 7 (k = 0.25 as before). Each
  h keeps its own Page CUSUM (both sums reset after an alarm) and its own 'flip' (an alarm whose direction differs
  from that h's previous alarm). Buy in direction sg the step at which at least 3 of the 5 detectors have flipped to
  sg within the last 600 s and not alarmed back since (majority vote). 09:25-14:55, one signal per side per 600 s,
  the champion's exit ladder. Nothing else changed from gen_cusum_flip.py. Causal: step t uses fwd[0..g[t]]."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\kalman_cp")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import kcp

H = (5.0, 5.5, 6.0, 6.5, 7.0)


def zseries(ctx, series):
    D = ctx["D"]; em = kcp._em(ctx)
    if em is None:
        return None
    if series == "white":
        g, f, z = kcp.zret_white(D, em, s=15)
        return g, z, 15
    if series == "s60":
        g, f, z = kcp.zret(D, em, s=60, hl=10)
        return g, z, 60
    if series == "raw15":
        g, f, z = kcp.zret(D, em, s=15)
        return g, z, 15
    raise KeyError(series)


def vote(ctx, series="white", k=0.25, Hs=H, need=3, win=600, gap=600, t_from=600, t_to=20400, tag=None):
    zz = zseries(ctx, series)
    if zz is None:
        return []
    g, z, s = zz
    t0c = max(1, int(300 // s))
    AL = [kcp.cusum(z, k, h, t_from=t0c) for h in Hs]
    nh = len(Hs); W = win // s
    last_al = [0] * nh; fl_dir = [0] * nh; fl_t = [-10 ** 9] * nh
    prev = {1: 0, -1: 0}; last = {1: -10 ** 9, -1: -10 ** 9}
    out = []; tag = tag or f"cv_{series}"
    for t in range(len(z)):
        for j in range(nh):
            a = int(AL[j][t])
            if a != 0:
                if last_al[j] == -a:
                    fl_dir[j] = a; fl_t[j] = t
                last_al[j] = a
        i = int(g[t])
        for sg in (1, -1):
            cnt = 0
            for j in range(nh):
                if fl_dir[j] == sg and last_al[j] == sg and t - fl_t[j] <= W:
                    cnt += 1
            if cnt >= need and prev[sg] < need and t_from <= i <= t_to and i - last[sg] >= gap:
                out.append((i, "CE" if sg > 0 else "PE", tag)); last[sg] = i
            prev[sg] = cnt
    return out
