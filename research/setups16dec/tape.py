"""16 Dec 2026: setup 1 on the RECORDED days, second by second, with real bid and ask (rules fixed before results).
Per contract: yesterday's (or today's earlier) fall >= 30 % from minute highs/lows of the last traded price; trigger = the
first SECOND the last traded price is >= k x top after the low (k 0.9, 1.0, 1.1). Bought at the ASK one second later
(first ask within 5 s, >= 10). Every exit is at the BID. Volume = quantity traded in the last 5 minutes (or since the
open) per minute, against the per-minute volume during the fall.
EXITS as study2.py (X0 yardstick, X1 owner's lock, X2 trail, X3 +15, X4 +20), judged each second on the bid; a stop is
filled at the bid of the second it is touched (so a gap through the stop costs what it really cost).
SUPPORT: other books' trades (all recorded books, accounts left out): entries on the trade's side in the 5 minutes before
the trigger, positions open on that side at the trigger, and the same two counts for the opposite side.
GREEKS at the trigger and 60 s / 300 s earlier (Black-76, forward from put-call parity on the tape).
BASELINE: the at-the-money call and put bought at the ask every 15 minutes, same exits.
Next week's contracts on expiry days come from out/optnext_<day>.npz (the tape holds them), so the day after expiry is in."""
import os, sys, time, math, pickle, json, glob, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); SRC = r"D:\ApexOptions\research\itm5dec\out"
MODE = os.environ.get("TAPE_MODE", "close")      # "close": trigger judged at each minute's close (as the bar test); "tick": the first second
NS = 22500; N = 375; FALL = 0.30; KS = (0.90, 1.00, 1.10); MINP = 10.0; LAST_S = 345 * 60; t0 = time.time()
days = sorted(f[4:14] for f in os.listdir(SRC) if f.startswith("opt_"))
def ncdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def greeks(price, F, K, T, right):
    if not (np.isfinite(price) and np.isfinite(F)) or T <= 0 or price <= 0: return None
    intr = max(F - K, 0) if right == 0 else max(K - F, 0)
    if price <= intr + 0.05: return None
    def val(v):
        d1 = (math.log(F / K) + 0.5 * v * v * T) / (v * math.sqrt(T)); d2 = d1 - v * math.sqrt(T)
        return F * ncdf(d1) - K * ncdf(d2) if right == 0 else K * ncdf(-d2) - F * ncdf(-d1)
    lo, hi = 0.01, 5.0
    if val(hi) < price: return None
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if val(m) < price: lo = m
        else: hi = m
    v = 0.5 * (lo + hi); d1 = (math.log(F / K) + 0.5 * v * v * T) / (v * math.sqrt(T))
    return {"iv": v, "delta": abs(ncdf(d1) - (0 if right == 0 else 1)), "gamma": math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (F * v * math.sqrt(T))}
def ff(x):
    s = pd.DataFrame(x.reshape(len(x), -1)).ffill().values; return s.reshape(x.shape)
def load(path):
    z = np.load(path, allow_pickle=True); K = z["K"].astype(float); ltp = ff(z["ltp"][:NS].astype(float)); bid = ff(z["bid"][:NS].astype(float)); ask = ff(z["ask"][:NS].astype(float)); ttq = ff(z["ttq"][:NS].astype(float)); ttq = np.cumsum(np.clip(np.diff(np.nan_to_num(ttq), axis=0, prepend=np.nan_to_num(ttq[:1])), 0, None), axis=0)   # traded quantity so far today; a reset of the exchange counter is not a sale
    m = ltp.reshape(N, 60, len(K), 2); mh = np.nanmax(np.where(np.isfinite(m), m, -np.inf), axis=1); ml = np.nanmin(np.where(np.isfinite(m), m, np.inf), axis=1)
    mh[~np.isfinite(mh)] = np.nan; ml[~np.isfinite(ml)] = np.nan; q = ttq[59::60]; mv = np.diff(np.concatenate([np.zeros((1,) + q.shape[1:]), np.nan_to_num(q)]), axis=0)
    C, P_ = ltp[:, :, 0], ltp[:, :, 1]; df = np.abs(C - P_); ok = np.isfinite(df).any(axis=1); F = np.full(NS, np.nan)
    j = np.argmin(np.where(np.isfinite(df), df, np.inf)[ok], axis=1); r = np.where(ok)[0]; F[r] = K[j] + C[r, j] - P_[r, j]; F = pd.Series(F).ffill().bfill().values
    return {"K": K, "exp": str(z["expiry"]), "t_open": float(z["t_open"]), "ltp": ltp, "bid": bid, "ask": ask, "ttq": ttq, "mh": mh, "ml": ml, "mv": mv, "F": F}
def fall_of(h, l, v):
    ok = np.isfinite(h) & np.isfinite(l)
    if ok.sum() < 30: return None
    hh = np.where(ok, h, -np.inf); runmax = np.maximum.accumulate(hh); arg = np.zeros(N, int); m = -np.inf; k0 = 0
    for i in range(N):
        if hh[i] > m: m = hh[i]; k0 = i
        arg[i] = k0
    dd = np.where(ok & (np.arange(N) > arg), 1 - l / runmax, -np.inf); i2 = int(np.argmax(dd))
    if not np.isfinite(dd[i2]) or dd[i2] < FALL: return None
    i1 = int(arg[i2]); vv = v[i1:i2 + 1]
    return {"H": float(h[i1]), "i1": i1, "i2": i2, "fall": float(dd[i2]), "vf": float(np.mean(vv)) if len(vv) else np.nan}
def exits(bid, ask, s):
    """bought at the ask one second after s."""
    e = np.nan
    for j in range(s + 1, min(NS, s + 6)):
        if np.isfinite(ask[j]) and ask[j] >= MINP: e = float(ask[j]); s0 = j; break
    if not np.isfinite(e): return None
    out = {"entry": e, "s_in": s0, "spread_pct": round(100 * (ask[s0] - bid[s0]) / e, 2) if np.isfinite(bid[s0]) else np.nan}; r10 = "N"
    st = {k: {"stop": 0.9 * e, "hit": False, "peak": e, "ret": None, "s": None} for k in ("X1", "X2", "X3", "X4")}; end = min(NS, s0 + 3600, 365 * 60); b = bid[s0:end]; peak = e
    for n_, x in enumerate(b):
        if not np.isfinite(x): continue
        if n_ <= 1800 and r10 == "N": r10 = "L" if x <= 0.9 * e else ("W" if x >= 1.1 * e else "N")
        peak = max(peak, x); live = False
        for k, q in st.items():
            if q["ret"] is not None: continue
            live = True
            if x <= q["stop"]: q["ret"] = 100 * (x / e - 1); q["s"] = n_; continue
            if k == "X3" and x >= 1.15 * e: q["ret"] = 100 * (x / e - 1); q["s"] = n_; continue
            if k == "X4" and x >= 1.20 * e: q["ret"] = 100 * (x / e - 1); q["s"] = n_; continue
            q["peak"] = max(q["peak"], x)
            if x >= 1.15 * e: q["hit"] = True
            if q["hit"] and k == "X1": q["stop"] = max(q["stop"], 1.10 * e)
            if q["hit"] and k == "X2": q["stop"] = max(q["stop"], 0.90 * q["peak"])
        if not live and r10 != "N": break
    fin = b[np.isfinite(b)]; lastb = float(fin[-1]) if len(fin) else e
    for k, q in st.items(): out[k] = round(q["ret"] if q["ret"] is not None else 100 * (lastb / e - 1), 2); out[k + "_min"] = round((q["s"] if q["s"] is not None else len(b)) / 60, 1)
    out["r10"] = r10; out["hit15"] = bool(st["X1"]["hit"]); out["peak_pct"] = round(100 * (peak / e - 1), 1); return out

# other books' trades
sys.path.insert(0, r"D:\ApexOptions")
Dp = pickle.load(open(r"D:\ApexOptions\research\conductors13dec\trades_full.pkl", "rb"))
try: Np = pickle.load(open(r"D:\ApexOptions\research\best15dec\akit_newdays.pkl", "rb"))
except Exception: Np = {}
def book_trades(d):
    src = (Dp.get(d) or Np.get(d) or {}).get("books")
    if src is None and d == "2026-12-16":
        J = json.load(open(r"D:\ApexOptions\data\paper\2026-12-16.json", encoding="utf-8")); src = {b: x.get("trades") or [] for b, x in J.items() if isinstance(x, dict) and "trades" in x}
    rows = []
    for b, tr in (src or {}).items():
        if b.startswith("conductor"): continue
        for t in tr:
            if t.get("exit") is None or t.get("adjustment"): continue
            rows.append((float(t["t_in"]), float(t["t_out"]), 0 if t["rr"] == "CE" else 1, b))
    return rows
print("pickles loaded", round(time.time() - t0), "s", flush=True)

L = {}; T = []; U = []
for n, d in enumerate(days):
    L[d] = load(os.path.join(SRC, f"opt_{d}.npz")); D = L[d]; prev = None
    if n > 0:
        p = L.get(days[n - 1])
        if p is not None and p["exp"] == D["exp"]: prev = p
        elif os.path.exists(os.path.join(OUT, f"optnext_{days[n - 1]}.npz")):
            q = load(os.path.join(OUT, f"optnext_{days[n - 1]}.npz")); prev = q if q["exp"] == D["exp"] else None
    bt = book_trades(d); tt = D["t_open"]; after_exp = n > 0 and L[days[n - 1]]["exp"] == days[n - 1]
    dte = (pd.Timestamp(D["exp"]) - pd.Timestamp(d)).days
    for j, K in enumerate(D["K"]):
        for r in (0, 1):
            ltp = D["ltp"][:, j, r]; best = {}
            for age, src in ((1, prev), (0, D)):
                if src is None or K not in src["K"]: continue
                jj = int(np.where(src["K"] == K)[0][0]); f = fall_of(src["mh"][:, jj, r], src["ml"][:, jj, r], src["mv"][:, jj, r])
                if f is None or not np.isfinite(f["vf"]) or f["vf"] <= 0: continue
                for k in KS:
                    lev = k * f["H"]; start = (f["i2"] + 1) * 60 if age == 0 else 0
                    if age == 1:
                        cc = src["ltp"][(f["i2"] + 1) * 60:, jj, r]
                        if np.nanmax(np.where(np.isfinite(cc), cc, -np.inf), initial=-np.inf) >= lev: continue
                    if MODE == "close":
                        cs = np.arange(max(59, ((start + 59) // 60) * 60 + 59), LAST_S, 60); hit = np.where(np.isfinite(ltp[cs]) & (ltp[cs] >= lev))[0]
                        if not len(hit): continue
                        s = int(cs[hit[0]])
                    else:
                        hit = np.where(np.isfinite(ltp[start:LAST_S]) & (ltp[start:LAST_S] >= lev))[0]
                        if not len(hit): continue
                        s = start + int(hit[0])
                    res = exits(D["bid"][:, j, r], D["ask"][:, j, r], s)
                    if res is None: continue
                    q = D["ttq"][:, j, r]; w = max(60, min(300, s + 1)); v = (q[s] - (q[s - w] if s - w >= 0 else 0.0)) / (w / 60)
                    x = (K - D["F"][s]) if r == 1 else (D["F"][s] - K); ts = tt + s
                    row = dict(res, day=d, strike=K, right="PE" if r else "CE", s=s, k=k, age=age, fall=round(f["fall"], 3), H=f["H"], vol_x=round(v / f["vf"], 2), ltp=float(ltp[s]),
                               money="ITM" if x >= 50 else ("OTM" if x <= -50 else "ATM"), expday=d == D["exp"], after_exp=after_exp,
                               same_in5=sum(1 for a, b_, rr, _ in bt if rr == r and ts - 300 <= a <= ts), same_open=len({bk for a, b_, rr, bk in bt if rr == r and a <= ts < b_}),
                               opp_in5=sum(1 for a, b_, rr, _ in bt if rr != r and ts - 300 <= a <= ts), opp_open=len({bk for a, b_, rr, bk in bt if rr != r and a <= ts < b_}))
                    Tm = lambda sec: (dte * 1440 + (22500 - sec) / 60) / (365 * 1440)
                    g1 = greeks(ltp[s], D["F"][s], K, Tm(s), r)
                    if g1:
                        row.update(delta=round(g1["delta"], 3), gamma=g1["gamma"], iv=round(g1["iv"], 4))
                        for back in (60, 300):
                            if s >= back:
                                g0 = greeks(ltp[s - back], D["F"][s - back], K, Tm(s - back), r)
                                if g0: row.update({f"d_delta{back}": round(g1["delta"] - g0["delta"], 3), f"gamma_x{back}": round(g1["gamma"] / g0["gamma"], 3), f"d_iv{back}": round(g1["iv"] - g0["iv"], 4)})
                    best[(s, k)] = row
            T += list(best.values())
    for s in range(14 * 60, LAST_S, 900):                                           # baseline: ATM call and put every 15 min
        if not np.isfinite(D["F"][s]): continue
        j = int(np.argmin(np.abs(D["K"] - D["F"][s])))
        for r in (0, 1):
            res = exits(D["bid"][:, j, r], D["ask"][:, j, r], s)
            if res: U.append(dict(res, day=d, right="PE" if r else "CE", s=s, expday=d == D["exp"]))
    if n >= 4: L.pop(days[n - 4], None)
    print(d, "exp", D["exp"], "prev", bool(prev), "triggers", len(T), "books' trades", len(bt), round(time.time() - t0), "s", flush=True)
T = pd.DataFrame(T); U = pd.DataFrame(U); T.to_parquet(os.path.join(OUT, f"tape_s1_{MODE}.parquet")); U.to_parquet(os.path.join(OUT, f"tape_u_{MODE}.parquet"))
print("tape triggers", len(T), "| no-reason", len(U), "| secs", round(time.time() - t0))
