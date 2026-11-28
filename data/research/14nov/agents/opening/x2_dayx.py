"""Opening theme, exploration pass 2 (FOUND split only). x1 said: fading an opening-range break loses when the break
comes in the first 20 minutes and wins when it comes after about 10:15, i.e. when the range is OLD. So: every
minute-end at which the smoothed forward closes above the session high (or below the session low) as it stood at the
previous minute-end, with the age of that old extreme, the time, the session range so far, priced as a FADE (buy the
other side) through arena.run_day, alone, with the champion's normal ladder ('base') and a 45-minute clock ('h45').
Rows <= i only."""
import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena

OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
_PC = {}
_orig = arena._price


def _memo(D, K, side, mode):
    k = (D["day"], K, side, mode)
    if k not in _PC:
        if len(_PC) > 400:
            _PC.clear()
        _PC[k] = _orig(D, K, side, mode)
    return _PC[k]


arena._price = _memo
EXITS = {"base": {}, "h45": dict(hold=2700)}


def minute_ext(fs):
    """per minute k: max / min of fs over seconds 0 .. 60k+59 and the minute where it was set."""
    nm = len(fs) // 60
    x = fs[:nm * 60].reshape(nm, 60)
    with np.errstate(all="ignore"):
        mh = np.nanmax(x, axis=1); ml = np.nanmin(x, axis=1)
    H = np.fmax.accumulate(np.where(np.isfinite(mh), mh, -np.inf)); L = np.fmin.accumulate(np.where(np.isfinite(ml), ml, np.inf))
    th = np.zeros(nm, int); tl = np.zeros(nm, int)
    for k in range(1, nm):
        th[k] = k if mh[k] >= H[k - 1] else th[k - 1]
        tl[k] = k if ml[k] <= L[k - 1] else tl[k - 1]
    return H, L, th, tl


def events(ctx):
    D = ctx["D"]; fs = D["fs"]; em = ctx["meta"]["em"]
    H, L, th, tl = minute_ext(fs)
    w = np.flatnonzero(np.isfinite(fs)); op = fs[w[0]]
    out = []; nth = {1: 0, -1: 0}
    for k in range(5, 330):
        i = 60 * k + 59
        f = fs[i]
        if f != f or not np.isfinite(H[k - 1]):
            continue
        for dirn, ref, tt in ((1, H[k - 1], th[k - 1]), (-1, L[k - 1], tl[k - 1])):
            if (f > ref) if dirn == 1 else (f < ref):
                # only the FIRST minute of a run of new extremes: the previous minute-end was not itself beyond
                prev = fs[i - 60]
                ref2 = H[k - 2] if dirn == 1 else L[k - 2]
                fresh = not ((prev > ref2) if dirn == 1 else (prev < ref2))
                if not fresh:
                    continue
                nth[dirn] += 1
                out.append(dict(i=i, k=k, dirn=dirn, age=k - 1 - tt, nth=nth[dirn], rng=(H[k - 1] - L[k - 1]) / em,
                                mv=(f - op) / em, ext=abs(f - ref) / em))
    return out


def main():
    days = arena.sessions("found")
    rows = []; t0 = time.time()
    for n, d in enumerate(days):
        if arena.is_expiry(d):
            continue
        ctx = arena.context(d)
        if ctx is None:
            continue
        for e in events(ctx):
            side = "PE" if e["dirn"] == 1 else "CE"
            for xn, ex in EXITS.items():
                tr = arena.run_day(ctx, [(e["i"], side, "dx", ex)])
                if tr:
                    t = tr[0]
                    rows.append(dict(day=d, dte=ctx["D"]["dte"], side=side, exitv=xn, ret=t["ret"], why=t["why"], i_in=t["i_in"], i_out=t["i_out"], **e))
        if n % 20 == 0:
            print(f"{n}/{len(days)} {d} {time.time() - t0:.0f}s rows {len(rows)}", flush=True)
    T = pd.DataFrame(rows); T.to_parquet(os.path.join(OUT, "x2_dayx.parquet"))
    print("done", len(T), f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
