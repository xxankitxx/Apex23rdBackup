"""levels: entry generators built on price levels. make(params) -> signals(ctx) for arena.

Every rule reads the smoothed forward fs[0..i] only; the level list is fixed before 09:20 (prior sessions, the
first-minute close, the round numbers within two day-sigmas of the open).

kinds (one per variant, or a list):
  REJ   approach a level (from >= away on the other side within W s), come within tol, fall r off the high made since
        the touch before poking pmax beyond it  -> buy AGAINST the approach
  FAIL  poke >= pmax beyond, come back c inside within ww s                -> buy against the approach (failed break)
  HF    poke >= pmax beyond and stay beyond for h s                         -> buy AGAINST the break (break fade)
  HW    same event                                                          -> buy WITH the break (break follow)
  ANC   the first time today |fs - anchor| >= z day-sigmas (anchor = open or pdc) -> buy against (stretch from anchor)
filters: lv (level names; 'r100' = round hundreds, 'r50' = round fifties), first (first episode of that level only),
         t0 / t1 (decision seconds), dmin (move since the open toward the level, in day-sigmas), m60 (60-min move
         toward the level, in day-sigmas), days ('normal' | 'expiry' | 'both'), exits (dict passed to the harness)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import lv_lib

BASE = dict(tol=5.0, away=30.0, W=1800, r=12.0, pmax=12.0, c=8.0, ww=900, h=300, t0=300, t1=345 * 60,
            lv=("pdh", "pdl", "p5h", "p5l"), first=False, dmin=None, m60=None, days="both", exits=None, z=0.75, anchor="open")


def _ffill(a):
    a = np.asarray(a, float).copy()
    ok = np.isfinite(a)
    if not ok.any():
        return a
    idx = np.where(ok, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    a = a[idx]
    a[:np.argmax(ok)] = a[np.argmax(ok)]
    return a


def level_set(L, names, em):
    out = {}
    for n in names:
        if n in ("r100", "r50"):
            st = 100.0 if n == "r100" else 50.0
            o = L["open"]
            for R in np.arange(np.floor((o - 2 * em) / st) * st, np.ceil((o + 2 * em) / st) * st + 1, st):
                if n == "r50" and R % 100 == 0:
                    continue
                out[f"{n}:{int(R)}"] = float(R)
        elif n in L:
            out[n] = float(L[n])
    return out


def episodes(S, lv, p, N):
    """events for one level approached from below on the array S (pass -S, -lv for the mirror). Causal: every
    event row is the first row at which its condition holds, computed from rows <= that row."""
    tol, away, W, r, pmax, c, ww, h = p["tol"], p["away"], p["W"], p["r"], p["pmax"], p["c"], p["ww"], p["h"]
    near = S >= lv - tol
    cross = np.flatnonzero(near[1:] & ~near[:-1]) + 1
    out = []; k = 0; busy = -1
    for t in cross:
        if t < busy or t < 60:
            continue
        lo = np.min(S[max(0, t - W):t])
        if not (lo <= lv - away):
            continue
        k += 1
        end = min(N, t + ww)
        seg = S[t:end]
        M = np.maximum.accumulate(seg)
        brk = np.flatnonzero(M >= lv + pmax)
        b0 = int(brk[0]) if len(brk) else len(seg)
        rej = np.flatnonzero((seg[:b0] <= M[:b0] - r) & (seg[:b0] < lv))
        if len(rej):
            out.append(("REJ", t + int(rej[0]), k, t)); busy = t + int(rej[0])
            continue
        if not len(brk):
            busy = end
            continue
        sb = S[t + b0:min(N, t + b0 + ww)]
        fail = np.flatnonzero(sb <= lv - c)
        ab = (sb > lv).astype(int)
        hold = np.flatnonzero(np.convolve(ab, np.ones(h, int), "valid") == h) if len(ab) >= h else np.array([], int)
        f0 = int(fail[0]) if len(fail) else 10 ** 9
        h0 = int(hold[0]) + h - 1 if len(hold) else 10 ** 9
        if f0 < h0:
            out.append(("FAIL", t + b0 + f0, k, t)); busy = t + b0 + f0
        elif h0 < 10 ** 9:
            out.append(("HOLD", t + b0 + h0, k, t)); busy = t + b0 + h0
        else:
            busy = t + b0 + len(sb)
    return out


def wall_jobs(ctx, S, names):
    """the option chain's OI walls as levels: the call wall (biggest call OI above the forward) approached from below,
    the put wall approached from above. An episode counts only when that strike WAS the wall at its touch row (the
    last minute row whose decision second is <= the touch). Needs the captured minute data (ctx["M"])."""
    want = [n for n in names if n in ("cwall", "pwall")]
    M = ctx.get("M")
    if not want or M is None or "o_wall_call_dist" not in M:
        return []
    ii = M["i"].to_numpy(int)
    Fm = S[np.clip(ii, 0, len(S) - 1)]
    out = []
    for n in want:
        dist = M["o_wall_call_dist" if n == "cwall" else "o_wall_put_dist"].to_numpy(float)
        K = np.round((Fm + dist if n == "cwall" else Fm - dist) / 50.0) * 50.0
        fb = 1 if n == "cwall" else -1
        for k_ in np.unique(K[np.isfinite(K)]):
            def valid(t, k_=k_, K=K):
                j = np.searchsorted(ii, t, side="right") - 1
                return j >= 0 and K[j] == k_
            out.append((f"{n}:{int(k_)}", float(k_), fb, valid))
    return out


def make(params):
    if "parts" in params:                         # a union of variants: every part's signals, one position at a time
        gs = [make(q) for q in params["parts"]]
        return lambda ctx: sorted([s for g in gs for s in (g(ctx) or [])], key=lambda s: s[0])
    p = dict(BASE, **params)
    kinds = p["kind"] if isinstance(p["kind"], (list, tuple)) else [p["kind"]]

    def signals(ctx):
        import arena
        D = ctx["D"]
        expd = bool(D["dte0"])
        if (p["days"] == "normal" and expd) or (p["days"] == "expiry" and not expd):
            return []
        S = _ffill(D["fs"]); N = len(S)
        L = lv_lib.levels(ctx["day"], S, rec=ctx["day"] in arena.REC)
        if L is None or not np.isfinite(L["em"]) or L["em"] <= 0:
            return []
        em = L["em"]; o = L["open"]
        ev = []
        if "ANC" in kinds:
            a = o if p["anchor"] == "open" else L["pdc"]
            d = (S - a) / em
            for sg in (1, -1):
                w = np.flatnonzero((sg * d >= p["z"]) & (np.arange(N) >= p["t0"]))
                if len(w):
                    ev.append((int(w[0]), "PE" if sg > 0 else "CE", f"ANC_{p['anchor']}", "ANC", 1))
        lk = [k for k in kinds if k in ("REJ", "FAIL", "HF", "HW")]
        if lk:
            jobs = [(name, lv, fb, None) for name, lv in level_set(L, p["lv"], em).items() for fb in (1, -1)]
            jobs += wall_jobs(ctx, S, p["lv"])
            for name, lv, fb, valid in jobs:
                if True:
                    for kind, e, k, t in episodes(fb * S, fb * lv, p, N):
                        if valid is not None and not valid(t):
                            continue
                        if kind == "HOLD":
                            kk = [x for x in ("HF", "HW") if x in lk]
                            if not kk:
                                continue
                            kind = kk[0]
                        elif kind not in lk:
                            continue
                        if p["first"] and k > 1:
                            continue
                        if p["dmin"] is not None and fb * (S[e] - o) / em < p["dmin"]:
                            continue
                        if p["m60"] is not None and (e < 3600 or fb * (S[e] - S[e - 3600]) / em < p["m60"]):
                            continue
                        sg = -fb if kind in ("REJ", "FAIL", "HF") else fb
                        ev.append((e, "CE" if sg > 0 else "PE", f"{kind}_{name.split(':')[0]}", kind, k))
        out = []
        for e, side, tag, kind, k in sorted(ev):
            if e < p["t0"] or e > p["t1"]:
                continue
            out.append((e, side, tag, p["exits"]) if p["exits"] else (e, side, tag))
        return out
    return signals
