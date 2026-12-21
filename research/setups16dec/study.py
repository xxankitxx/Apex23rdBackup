"""16 Dec 2026 (owner's two setups; rules fixed here BEFORE any result was seen). Two years of real one-minute option bars
(data/research/14nov/work/h1/opt.parquet: nearest expiry only, about 12 strikes, volume and OI). Read-only.
    py -3.13 research/setups16dec/study.py

SETUP 1, explosion over a recent fall.  Per contract (expiry, strike, right):
  fall  = the day's largest fall from a high H to a LATER low B, by minute highs and lows; counted when 1 - B/H >= 30 %.
          V_fall = mean minute volume from the high to the low.
  trigger = the first minute close >= k x H after the low (k = 0.90 early, 1.00 the top, 1.10 the owner's "top plus 10-15 %"),
          the same day or on the next 1-3 sessions of the same contract; before 15:00; the newest fall wins.
  volume = mean volume of the last 5 minutes / V_fall  (the owner: "multi folds").
  trade = bought at the NEXT minute's open (10 or more).
SETUP 2, the option's own previous-day AVWAP.  Reference contracts fixed at the open: the put about 100 in the money and
  the call about 100 in the money, both with bars on the previous session.  AVWAP = sum(typical price x volume)/sum(volume)
  from the previous session's first minute.  15-minute candles: one wholly above the line sets "above", one wholly below
  sets "below", a candle that straddles it changes nothing.  Owner's rule: no call while the put is not "below";
  no put while the call is not "below".  Judged on a plain purchase of the at-the-money call and put every 15 minutes.
RESULT of every trade: +10 % before -10 % within 30 minutes by minute highs and lows (both in one minute = lost);
  also +20 % before -10 % within 60 minutes, and the plain return after 30 minutes.
BASELINES: U = at-the-money purchases every 15 minutes with no reason; M = plain burst (a new day high by close, 30 %+
  above the day's low, no fall level involved) on the same contracts."""
import os, sys, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
P = r"D:\ApexOptions\data\research\14nov\work\h1\opt.parquet"; N = 375; FALL = 0.30; KS = (0.90, 1.00, 1.10); MINP = 10.0; LAST_I = 345
t0 = time.time(); X = pd.read_parquet(P)
X["i"] = (pd.to_datetime(X.ts) - pd.to_datetime(X.day + " 09:15:00")).dt.total_seconds().astype(int) // 60
X = X[(X.i >= 0) & (X.i < N)]; days = sorted(X.day.unique()); dix = {d: n for n, d in enumerate(days)}
print("rows", len(X), "days", len(days), round(time.time() - t0), "s", flush=True)

def arrs(g):
    a = {k: np.full(N, np.nan) for k in "ohlcv"}; i = g.i.values
    for k in "ohlcv": a[k][i] = g[k].values
    return a
DAY = {}                                                   # day -> {(strike, right): arrays}, expiry, forward per minute
for d, g in X.groupby("day"):
    con = {(float(s), r): arrs(q) for (s, r), q in g.groupby(["strike", "right"])}
    ks = sorted({s for s, r in con if (s, "call") in con and (s, "put") in con}); F = np.full(N, np.nan)
    if ks:
        C = np.array([con[(s, "call")]["c"] for s in ks]); Pp = np.array([con[(s, "put")]["c"] for s in ks]); df = np.abs(C - Pp)
        ok = np.isfinite(df).any(axis=0); j = np.nanargmin(np.where(np.isfinite(df), df, np.inf)[:, ok], axis=0); cols = np.where(ok)[0]
        F[cols] = np.array(ks)[j] + C[j, cols] - Pp[j, cols]
        F = pd.Series(F).ffill().bfill().values
    DAY[d] = {"con": con, "exp": g.expiry.iloc[0], "F": F}
del X; print("days built", round(time.time() - t0), "s", flush=True)

def result(a, i):
    """bought at the open of minute i+1."""
    if i + 1 >= N or not np.isfinite(a["o"][i + 1]) or a["o"][i + 1] < MINP: return None
    e = a["o"][i + 1]; r10 = r20 = "N"
    for j in range(i + 1, min(N, i + 61)):
        h, l = a["h"][j], a["l"][j]
        if not np.isfinite(h): continue
        if j <= i + 30 and r10 == "N": r10 = "L" if l <= e * 0.9 else ("W" if h >= e * 1.1 else "N")
        if r20 == "N": r20 = "L" if l <= e * 0.9 else ("W" if h >= e * 1.2 else "N")
    c = a["c"][i + 1:min(N, i + 31)]; c = c[np.isfinite(c)]
    return {"entry": e, "r10": r10, "r20": r20, "ret30": round(100 * (c[-1] / e - 1), 2) if len(c) else 0.0}
def money(strike, right, F):
    x = (strike - F) if right == "put" else (F - strike)
    return "ITM" if x >= 50 else ("OTM" if x <= -50 else "ATM")
def fall_of(a):
    h, l = a["h"], a["l"]; ok = np.isfinite(h) & np.isfinite(l)
    if ok.sum() < 30: return None
    hh = np.where(ok, h, -np.inf); runmax = np.maximum.accumulate(hh); arg = np.zeros(N, int); m = -np.inf; k0 = 0
    for i in range(N):
        if hh[i] > m: m = hh[i]; k0 = i
        arg[i] = k0
    dd = np.where(ok & (np.arange(N) > arg), 1 - l / runmax, -np.inf); i2 = int(np.argmax(dd))
    if not np.isfinite(dd[i2]) or dd[i2] < FALL: return None
    i1 = int(arg[i2]); v = a["v"][i1:i2 + 1]; v = v[np.isfinite(v)]
    return {"H": float(h[i1]), "B": float(l[i2]), "i1": i1, "i2": i2, "fall": float(dd[i2]), "vf": float(v.mean()) if len(v) else np.nan}

# ---------------- setup 1 ----------------
T1 = []; M = []
for n, d in enumerate(days):
    D = DAY[d]
    for (s, r), a in D["con"].items():
        best = {}                                             # (minute, k) -> row; the newest fall wins
        for age in (3, 2, 1, 0):
            if n - age < 0: continue
            d0 = days[n - age]; D0 = DAY[d0]
            if D0["exp"] != D["exp"] or (s, r) not in D0["con"]: continue
            f = fall_of(D0["con"][(s, r)])
            if f is None or not np.isfinite(f["vf"]) or f["vf"] <= 0: continue
            for k in KS:
                lev = k * f["H"]; done = False                # already reached since the low, on the fall day or a day between?
                for b in range(age, 0, -1):
                    db = days[n - b]; ab = DAY[db]["con"].get((s, r)) if DAY[db]["exp"] == D["exp"] else None
                    if ab is None: continue
                    cc = ab["c"][f["i2"] + 1:] if b == age else ab["c"]
                    if np.nanmax(np.where(np.isfinite(cc), cc, -np.inf), initial=-np.inf) >= lev: done = True; break
                if done: continue
                c = a["c"]; start = f["i2"] + 1 if age == 0 else 0; hit = np.where(np.isfinite(c[start:LAST_I]) & (c[start:LAST_I] >= lev))[0]
                if not len(hit): continue
                i = start + int(hit[0]); res = result(a, i)
                if res is None: continue
                v5 = a["v"][max(0, i - 4):i + 1]; v5 = v5[np.isfinite(v5)]
                best[(i, k)] = dict(res, day=d, strike=s, right=r, i=i, k=k, age=age, fall=round(f["fall"], 3), H=f["H"], fall_min=f["i2"] - f["i1"],
                                    vol_x=round(float(v5.mean()) / f["vf"], 2) if len(v5) else np.nan, money=money(s, r, D["F"][i]), expday=d == D["exp"])
        T1 += list(best.values()); trig = {i for i, k in best}
        c, l = a["c"], a["l"]; ok = np.isfinite(c); hi = -np.inf; lo = np.inf; last = -99      # baseline M
        for i in range(LAST_I):
            if not ok[i]: continue
            lo = min(lo, l[i]) if np.isfinite(l[i]) else lo
            if c[i] > hi and i > 15 and c[i] >= 1.3 * lo and i - last >= 30 and i not in trig:
                res = result(a, i)
                if res: M.append(dict(res, day=d, strike=s, right=r, i=i, money=money(s, r, D["F"][i]), expday=d == D["exp"])); last = i
            hi = max(hi, c[i])
    if n % 100 == 0: print("setup 1 day", n, len(T1), round(time.time() - t0), "s", flush=True)
T1 = pd.DataFrame(T1); M = pd.DataFrame(M); T1.to_parquet(os.path.join(OUT, "setup1.parquet")); M.to_parquet(os.path.join(OUT, "burst.parquet"))

# ---------------- setup 2 and baseline U ----------------
def states(ap, ad):
    """AVWAP from the previous session's first minute; state after each of today's 15-minute candles (-1 unknown, 0 below, 1 above)."""
    tp = np.concatenate([(ap["h"] + ap["l"] + ap["c"]) / 3, (ad["h"] + ad["l"] + ad["c"]) / 3]); v = np.concatenate([ap["v"], ad["v"]])
    ok = np.isfinite(tp) & np.isfinite(v); pv = np.cumsum(np.where(ok, tp * v, 0.0)); vv = np.cumsum(np.where(ok, v, 0.0)); av = np.where(vv > 0, pv / np.maximum(vv, 1e-9), np.nan)
    H = np.concatenate([ap["h"], ad["h"]]); L = np.concatenate([ap["l"], ad["l"]]); st = -1; out = np.full(N, -1); line = np.full(N, np.nan)
    for b in range(0, 2 * N, 15):
        hh = H[b:b + 15]; ll = L[b:b + 15]
        if np.isfinite(hh).any() and np.isfinite(av[b + 14]):
            if np.nanmin(ll) > av[b + 14]: st = 1
            elif np.nanmax(hh) < av[b + 14]: st = 0
        if b >= N: out[b - N + 14:] = st                      # known once the candle has closed
    line[:] = av[N:]; return out, line
T2 = []
for n, d in enumerate(days):
    D = DAY[d]; con = D["con"]; F0 = D["F"][0]
    if n == 0 or not np.isfinite(F0): continue
    Dp = DAY[days[n - 1]]; ref = {}
    if Dp["exp"] == D["exp"]:
        pk = [s for s, r in con if r == "put" and s >= F0 + 75 and (s, "put") in Dp["con"]]; ck = [s for s, r in con if r == "call" and s <= F0 - 75 and (s, "call") in Dp["con"]]
        if pk: ref["put"] = states(Dp["con"][(min(pk), "put")], con[(min(pk), "put")])
        if ck: ref["call"] = states(Dp["con"][(max(ck), "call")], con[(max(ck), "call")])
    ks = sorted({s for s, r in con})
    for i in range(14, LAST_I, 15):
        F = D["F"][i]
        if not np.isfinite(F): continue
        k = min(ks, key=lambda s: abs(s - F))
        for r, other in (("call", "put"), ("put", "call")):
            if (k, r) not in con: continue
            res = result(con[(k, r)], i)
            if res is None: continue
            so = int(ref[other][0][i]) if other in ref else -2; sm = int(ref[r][0][i]) if r in ref else -2
            T2.append(dict(res, day=d, right=r, strike=k, i=i, opp=so, own=sm, expday=d == D["exp"]))
T2 = pd.DataFrame(T2); T2.to_parquet(os.path.join(OUT, "setup2.parquet"))
print("setup1 rows", len(T1), "| burst rows", len(M), "| setup2 rows", len(T2), "| secs", round(time.time() - t0))
