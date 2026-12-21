"""16 Dec 2026, second pass on two years of real one-minute option bars (rules fixed here before results).
Adds to study.py: (a) next week's contracts on expiry days (out/nextweek.parquet, pulled once by REST), so the day after
expiry is tested; (b) the owner's exit; (c) Greeks at the trigger; (d) the approach (0.8 x top) as an early entry.
Setup 1 definitions are study.py's: fall >= 30 % high to later low; trigger = first minute close >= k x top after the low,
same day or the next 1-3 sessions of the same contract; bought at the next minute's open (>= 10); before 15:00.
EXITS (minute bars; inside one bar the stop is looked at before the gain, the cautious order):
  X0  +10 % before -10 % within 30 min (the yardstick of the first pass)
  X1  owner: stop -10 %; once +15 % is touched the stop moves to +10 %; else out after 60 min
  X2  stop -10 %; once +15 % is touched the stop trails 10 % under the highest price; else out after 60 min
  X3  stop -10 %; sold at +15 %; else out after 60 min
  X4  stop -10 %; sold at +20 %; else out after 60 min
GREEKS at the trigger (Black-76, forward from put-call parity, IV solved from the price): delta, gamma, and their change
over the five trading minutes before the trigger (running back into the previous session at the open)."""
import os, sys, time, math, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
P = r"D:\ApexOptions\data\research\14nov\work\h1\opt.parquet"; N = 375; FALL = 0.30; KS = (0.80, 0.90, 1.00, 1.10); MINP = 10.0; LAST_I = 345
t0 = time.time(); X = pd.read_parquet(P); X["near"] = True
nw = os.path.join(OUT, "nextweek.parquet")
if os.path.exists(nw): Y = pd.read_parquet(nw); Y["near"] = False; X = pd.concat([X, Y], ignore_index=True); print("next-week rows", len(Y), "expiry days", Y.day.nunique())
X["i"] = (pd.to_datetime(X.ts) - pd.to_datetime(X.day + " 09:15:00")).dt.total_seconds().astype(int) // 60
X = X[(X.i >= 0) & (X.i < N)]; days = sorted(X.day.unique())
def arrs(g):
    a = {k: np.full(N, np.nan) for k in "ohlcv"}; i = g.i.values
    for k in "ohlcv": a[k][i] = g[k].values
    return a
DAY = {}
for d, g in X.groupby("day"):
    con = {(e, float(s), r): arrs(q) for (e, s, r), q in g.groupby(["expiry", "strike", "right"])}; exp = g[g.near].expiry.iloc[0]; FW = {}
    for e in {k[0] for k in con}:
        ks = sorted({s for ee, s, r in con if ee == e and (e, s, "call") in con and (e, s, "put") in con}); F = np.full(N, np.nan)
        if ks:
            C = np.array([con[(e, s, "call")]["c"] for s in ks]); Pp = np.array([con[(e, s, "put")]["c"] for s in ks]); df = np.abs(C - Pp)
            ok = np.isfinite(df).any(axis=0); j = np.nanargmin(np.where(np.isfinite(df), df, np.inf)[:, ok], axis=0); cols = np.where(ok)[0]
            F[cols] = np.array(ks)[j] + C[j, cols] - Pp[j, cols]; F = pd.Series(F).ffill().bfill().values
        FW[e] = F
    DAY[d] = {"con": con, "exp": exp, "FW": FW}
del X; exps = {DAY[d]["exp"] for d in days}; print("days", len(days), "built", round(time.time() - t0), "s", flush=True)

def ncdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def greeks(price, F, K, T, right):
    """IV by bisection, then delta and gamma (Black-76). None when the price is outside what any volatility gives."""
    if not (np.isfinite(price) and np.isfinite(F)) or T <= 0 or price <= 0: return None
    intr = max(F - K, 0) if right == "call" else max(K - F, 0)
    if price <= intr + 0.05: return None
    def val(v):
        d1 = (math.log(F / K) + 0.5 * v * v * T) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
        return F * ncdf(d1) - K * ncdf(d2) if right == "call" else K * ncdf(-d2) - F * ncdf(-d1)
    lo, hi = 0.01, 5.0
    if val(hi) < price: return None
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if val(m) < price: lo = m
        else: hi = m
    v = 0.5 * (lo + hi); d1 = (math.log(F / K) + 0.5 * v * v * T) / (v * math.sqrt(T))
    return {"iv": v, "delta": abs(ncdf(d1) - (0 if right == "call" else 1)), "gamma": math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (F * v * math.sqrt(T))}
def T_of(day, exp, i):
    d = (pd.Timestamp(exp) - pd.Timestamp(day)).days; return (d * 1440 + (375 - i) + 0.0) / (365 * 1440)
def exits(a, i):
    if i + 1 >= N or not np.isfinite(a["o"][i + 1]) or a["o"][i + 1] < MINP: return None
    e = a["o"][i + 1]; out = {"entry": e}; r10 = "N"; st = {k: {"stop": 0.9 * e, "hit": False, "peak": e, "ret": None} for k in ("X1", "X2", "X3", "X4")}; lastc = e
    for j in range(i + 1, min(N, i + 61)):
        h, l, c = a["h"][j], a["l"][j], a["c"][j]
        if not np.isfinite(h): continue
        lastc = c
        if j <= i + 30 and r10 == "N": r10 = "L" if l <= e * 0.9 else ("W" if h >= e * 1.1 else "N")
        for k, s in st.items():
            if s["ret"] is not None: continue
            if l <= s["stop"]: s["ret"] = 100 * (s["stop"] / e - 1); continue
            if k == "X3" and h >= 1.15 * e: s["ret"] = 15.0; continue
            if k == "X4" and h >= 1.20 * e: s["ret"] = 20.0; continue
            s["peak"] = max(s["peak"], h)
            if h >= 1.15 * e: s["hit"] = True
            if s["hit"] and k == "X1": s["stop"] = max(s["stop"], 1.10 * e)
            if s["hit"] and k == "X2": s["stop"] = max(s["stop"], 0.90 * s["peak"])
    for k, s in st.items(): out[k] = round(s["ret"] if s["ret"] is not None else 100 * (lastc / e - 1), 2)
    out["r10"] = r10; out["hit15"] = bool(st["X1"]["hit"]); return out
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
def money(strike, right, F):
    x = (strike - F) if right == "put" else (F - strike); return "ITM" if x >= 50 else ("OTM" if x <= -50 else "ATM")
def gk_at(n, key, i):
    """Greeks of the contract at minute i of day n, and five trading minutes earlier (previous session if needed)."""
    d = days[n]; D = DAY[d]; e, s, r = key; a = D["con"][key]; g1 = greeks(a["c"][i], D["FW"][e][i], s, T_of(d, e, i), r); g0 = None
    if i >= 5: g0 = greeks(a["c"][i - 5], D["FW"][e][i - 5], s, T_of(d, e, i - 5), r)
    elif n > 0 and key in DAY[days[n - 1]]["con"] and e in DAY[days[n - 1]]["FW"]:
        dp = days[n - 1]; ap = DAY[dp]["con"][key]; j = N - 5 + i; g0 = greeks(ap["c"][j], DAY[dp]["FW"][e][j], s, T_of(dp, e, j), r)
    return g1, g0

T1 = []; U = []
for n, d in enumerate(days):
    D = DAY[d]; near = D["exp"]; F = D["FW"].get(near)
    for key, a in D["con"].items():
        e, s, r = key
        if e != near: continue
        best = {}
        for age in (3, 2, 1, 0):
            if n - age < 0: continue
            D0 = DAY[days[n - age]]
            if key not in D0["con"]: continue
            f = fall_of(D0["con"][key])
            if f is None or not np.isfinite(f["vf"]) or f["vf"] <= 0: continue
            for k in KS:
                lev = k * f["H"]; done = False
                for b in range(age, 0, -1):
                    ab = DAY[days[n - b]]["con"].get(key)
                    if ab is None: continue
                    cc = ab["c"][f["i2"] + 1:] if b == age else ab["c"]
                    if np.nanmax(np.where(np.isfinite(cc), cc, -np.inf), initial=-np.inf) >= lev: done = True; break
                if done: continue
                c = a["c"]; start = f["i2"] + 1 if age == 0 else 0; hit = np.where(np.isfinite(c[start:LAST_I]) & (c[start:LAST_I] >= lev))[0]
                if not len(hit): continue
                i = start + int(hit[0]); res = exits(a, i)
                if res is None: continue
                v5 = a["v"][max(0, i - 4):i + 1]; v5 = v5[np.isfinite(v5)]; top30 = bool(np.nanmax(np.where(np.isfinite(a["h"][i + 1:i + 31]), a["h"][i + 1:i + 31], -np.inf), initial=-np.inf) >= f["H"])
                best[(i, k)] = dict(res, day=d, strike=s, right=r, i=i, k=k, age=age, fall=round(f["fall"], 3), H=f["H"], n=n, top30=top30,
                                    vol_x=round(float(v5.mean()) / f["vf"], 2) if len(v5) else np.nan, money=money(s, r, F[i]), expday=d == near, after_exp=n > 0 and days[n - 1] in exps and days[n - 1] != near)
        for (i, k), row in best.items():
            g1, g0 = gk_at(n, key, i)
            if g1: row.update(delta=round(g1["delta"], 3), gamma=g1["gamma"], iv=round(g1["iv"], 4))
            if g1 and g0: row.update(d_delta=round(g1["delta"] - g0["delta"], 3), gamma_x=round(g1["gamma"] / g0["gamma"], 3) if g0["gamma"] > 0 else np.nan, d_iv=round(g1["iv"] - g0["iv"], 4))
            T1.append(row)
    if F is not None:                                                             # baseline U with the same exits
        ks = sorted({s for e, s, r in D["con"] if e == near})
        for i in range(14, LAST_I, 15):
            if not np.isfinite(F[i]): continue
            k = min(ks, key=lambda s: abs(s - F[i]))
            for r in ("call", "put"):
                if (near, k, r) in D["con"]:
                    res = exits(D["con"][(near, k, r)], i)
                    if res: U.append(dict(res, day=d, right=r, i=i, expday=d == near))
    if n % 100 == 0: print("day", n, len(T1), round(time.time() - t0), "s", flush=True)
T1 = pd.DataFrame(T1); U = pd.DataFrame(U); T1.to_parquet(os.path.join(OUT, "s1b.parquet")); U.to_parquet(os.path.join(OUT, "u_b.parquet"))
print("setup 1 rows", len(T1), "| no-reason rows", len(U), "| secs", round(time.time() - t0))
