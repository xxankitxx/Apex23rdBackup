"""THE CLAIM in apex/engine/strike_levels.py: "a premium that broke its day low fell a further -4.5 % over 10 min (6/6 days; a
random near-ATM premium: -0.2 %); breaks of the day high were mixed (+0.6 %, and -16 % on expiry day)".

DESIGN, written before any outcome was seen (25 Dec 2026):
  prices   research/itm5dec/out/opt_<day>.npz: last, bid, ask of every strike of the nearest expiry, once a second, 46 days
           (blank where the feed was silent, so no outcome runs across a gap that hides its end)
  near     strike within 150 points of the index at that second (the engine's own filter for writing a break)
  event A  "as the class does it": in ONE second the last price falls from at or above the day low to more than 1 % below it,
           and that low had stood 5 minutes or more
  event B  "as the words say it": the first time the last price is more than 1 % below a day low that had stood 5 minutes or
           more, by a jump or by a slide. Breaks of one contract within 60 s of each other count once
  the same two, mirrored, for the day high
  outcome  change in % from the event's print to the last price 600 s later (last print in the 5 s before that second);
           events later than 15:20 are left out. SECOND reading: middle of bid and ask at both ends (no bounce)
  random   2,000 random (near contract, second) pairs a day, 09:20 to 15:20, seed 195, the same outcome
  matched  moments that had moved as much in the last 5 minutes (within 1 point) in the same direction but were more than
           2 % away from the day's extreme: is it the LEVEL, or only the fall that came with it? (up to 20 an event, any day)
  unit     the DAY: mean of a day's events, then the mean of the days; range = 95 % of 5,000 resamples of whole days
  split    the six days the claim was made on (19-27 Oct) apart from the 40 days since; expiry days apart
  settings tried: 2 events x 2 sides x 1 horizon = 4. Horizons 60, 180, 300 s are printed for description only.
"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, json, sys
import numpy as np
O = "D:/ApexOptions/research/itm5dec/out/"; PX = "D:/ApexOptions/research/books25dec/px/"
W = os.path.dirname(os.path.abspath(__file__)); HZ = (60, 180, 300, 600)
AGE, PCT, LAST = 300, 0.01, 365 * 60                      # 15:20 = second 21,900 after 09:15


def ffill5(x):
    """the last print in the 5 s before each second (a contract may skip a second); older than that = unknown"""
    y = x.copy(); n = len(x)
    ok = np.isfinite(x); ix = np.maximum.accumulate(np.where(ok, np.arange(n), -1)); age = np.arange(n) - ix
    good = (ix >= 0) & (age <= 5); y[good] = x[ix[good]]; y[~good] = np.nan
    return y


def breaks(p, sign):
    """sign -1 = day low, +1 = day high. Returns (seconds of event A, seconds of event B, levels of A, levels of B)."""
    q = p if sign < 0 else 2e6 - p                         # never used for %, only for order; levels are taken from p
    A, B, LA, LB = [], [], [], []
    ok = np.flatnonzero(np.isfinite(p)); v = p[ok]
    lo, lt, pend, lastB = v[0], ok[0], [], -10 ** 9
    for i, x in zip(ok[1:].tolist(), v[1:].tolist()):
        out = x < lo if sign < 0 else x > lo
        if out:
            if i - lt >= AGE:
                if (x < lo * (1 - PCT)) if sign < 0 else (x > lo * (1 + PCT)):
                    A.append(i); LA.append(lo)
                pend.append(lo)
            lo, lt = x, i
        if pend:
            hit = [L for L in pend if ((x < L * (1 - PCT)) if sign < 0 else (x > L * (1 + PCT)))]
            if hit:
                if i - lastB > 60:
                    B.append(i); LB.append(hit[-1]); lastB = i
                pend = [L for L in pend if L not in hit]
    return A, B, LA, LB


def day(path):
    d = os.path.basename(path)[4:14]
    z = np.load(path); K = z["K"].astype(float); L = z["ltp"].astype(np.float64); M = (z["bid"].astype(np.float64) + z["ask"]) / 2
    x = np.load(PX + d + ".npz"); ks = [str(k) for k in x["keys"]]; j = ks.index("NIFTY|SPOT")
    n = L.shape[0]; sp = x["a"][j, 900:900 + n, 0].astype(float); sp[x["age"][j, 900:900 + n] > 5] = np.nan
    exp = str(z["expiry"]) == d; rows = []; rng = np.random.default_rng([195, int(d.replace("-", ""))])
    F, G, X5 = {}, {}, {}
    for a in range(len(K)):
        if np.nanmin(abs(sp - K[a])) > 150: continue
        for r in (0, 1): F[a, r], G[a, r] = ffill5(L[:, a, r]), ffill5(M[:, a, r])
    def out(a, r, s, src):
        f = src[a, r]; b = f[s]
        return [None if s + h >= n or not np.isfinite(f[s + h]) or not b > 0 else round(100 * (f[s + h] / b - 1), 3) for h in HZ]
    for (a, r), f in F.items():
        raw = L[:, a, r]
        if np.isfinite(raw).sum() < 1000: continue
        r5 = np.full(n, np.nan); r5[300:] = 100 * (f[300:] / f[:-300] - 1)
        for sign, side in ((-1, "low"), (1, "high")):
            A, B, LA, LB = breaks(raw, sign)
            for nm, ev, lv in (("A", A, LA), ("B", B, LB)):
                for s, l in zip(ev, lv):
                    if s > LAST or not abs(sp[s] - K[a]) <= 150: continue
                    rows.append([d, exp, side, nm, int(K[a]), "CP"[r], int(s), round(float(raw[s]), 2), round(float(l), 2),
                                 None if not np.isfinite(r5[s]) else round(float(r5[s]), 2), out(a, r, s, F), out(a, r, s, G)])
    # random moments: (contract, second), near at that second
    keys = list(F); got = 0; tries = 0
    ext = {k: (np.fmin.accumulate(np.where(np.isfinite(F[k]), F[k], np.inf)), np.fmax.accumulate(np.where(np.isfinite(F[k]), F[k], -np.inf))) for k in keys}
    while got < 2000 and tries < 60000:
        tries += 1; a, r = keys[rng.integers(len(keys))]; s = int(rng.integers(300, LAST))
        if not abs(sp[s] - K[a]) <= 150 or not np.isfinite(F[a, r][s]): continue
        p = F[a, r][s]; p0 = F[a, r][s - 300]; lo, hi = ext[a, r][0][s], ext[a, r][1][s]
        rows.append([d, exp, "rnd", "R", int(K[a]), "CP"[r], s, round(float(p), 2), None, None if not np.isfinite(p0) else round(100 * (p / p0 - 1), 2),
                     out(a, r, s, F), out(a, r, s, G), round(100 * (p / lo - 1), 2), round(100 * (hi / p - 1), 2)]); got += 1
    return rows


if __name__ == "__main__":
    fs = sorted(glob.glob(O + "opt_2026-*.npz")); a, b = int(sys.argv[1]), int(sys.argv[2])
    with open(os.path.join(W, f"s13_rows_{a:02d}.jsonl"), "w") as g:
        for p in fs[a:b]:
            R = day(p)
            for r in R: g.write(json.dumps(r) + "\n")
            print(os.path.basename(p)[4:14], {k: sum(1 for r in R if (r[2], r[3]) == k) for k in (("low", "A"), ("low", "B"), ("high", "A"), ("high", "B"), ("rnd", "R"))}, flush=True)
