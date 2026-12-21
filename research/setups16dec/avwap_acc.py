"""16 Dec: the owner's AVWAP side rule on REAL trades of the recorded days (rule fixed before results).
Reference options fixed at the open: the put about 100 in the money and the call about 100 in the money (nearest listed
strike with a previous session on tape; next week's contract comes from out/optnext on the day after expiry).
AVWAP = sum(last price x quantity traded)/sum(quantity) from the previous session's first second.
15-minute candles of the last traded price: wholly above the line -> "above", wholly below -> "below", else unchanged.
Rule: a CALL trade is allowed only while the PUT is "below"; a PUT trade only while the CALL is "below".
Judged on (a) the summit account's trades with the volatility rule off, (b) its five books' own trades, (c) every book."""
import os, sys, json, pickle, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); SRC = r"D:\ApexOptions\research\itm5dec\out"; NS = 22500
days = sorted(f[4:14] for f in os.listdir(SRC) if f.startswith("opt_"))
def ff(x): return pd.DataFrame(x.reshape(len(x), -1)).ffill().values.reshape(x.shape)
def load(path):
    z = np.load(path, allow_pickle=True); K = z["K"].astype(float); ltp = ff(z["ltp"][:NS].astype(float)); q = np.nan_to_num(ff(z["ttq"][:NS].astype(float)))
    dq = np.clip(np.diff(q, axis=0, prepend=q[:1]), 0, None); C, P_ = ltp[:, :, 0], ltp[:, :, 1]; df = np.abs(C - P_); ok = np.isfinite(df).any(axis=1)
    j = np.argmin(np.where(np.isfinite(df), df, np.inf)[ok], axis=1); F0 = float(K[j[0]] + C[np.where(ok)[0][0], j[0]] - P_[np.where(ok)[0][0], j[0]])
    return {"K": K, "exp": str(z["expiry"]), "t_open": float(z["t_open"]), "ltp": ltp, "dq": dq, "F0": F0}
def state(pl, pd_, tl, td):
    """per-second state today (-1 unknown, 0 below, 1 above), known from each 15-minute candle's close."""
    l = np.concatenate([pl, tl]); d = np.concatenate([pd_, td]); ok = np.isfinite(l); pv = np.cumsum(np.where(ok, l * d, 0.0)); vv = np.cumsum(np.where(ok, d, 0.0)); av = np.where(vv > 0, pv / np.maximum(vv, 1e-9), np.nan)
    st = -1; out = np.full(NS, -1)
    for b in range(0, 2 * NS, 900):
        seg = l[b:b + 900]; a = av[b + 899]
        if np.isfinite(seg).any() and np.isfinite(a):
            if np.nanmin(seg) > a: st = 1
            elif np.nanmax(seg) < a: st = 0
        if b >= NS: out[b - NS + 899:] = st
    st0 = -1                                                   # the state carried in from yesterday's last candle
    return out
S = {}; L = {}; miss = []
for n, d in enumerate(days):
    L[d] = load(os.path.join(SRC, f"opt_{d}.npz")); D = L[d]; prev = None
    if n > 0:
        p = L.get(days[n - 1])
        if p is not None and p["exp"] == D["exp"]: prev = p
        elif os.path.exists(os.path.join(OUT, f"optnext_{days[n - 1]}.npz")):
            q = load(os.path.join(OUT, f"optnext_{days[n - 1]}.npz")); prev = q if q["exp"] == D["exp"] else None
    if prev is None: miss.append(d); continue
    both = [k for k in D["K"] if k in prev["K"]]; S[d] = {"t_open": D["t_open"]}
    for r, want in ((1, D["F0"] + 100), (0, D["F0"] - 100)):
        ks = [k for k in both if (k >= D["F0"] + 25 if r == 1 else k <= D["F0"] - 25)]
        if not ks: continue
        k = min(ks, key=lambda x: abs(x - want)); j = int(np.where(D["K"] == k)[0][0]); jp = int(np.where(prev["K"] == k)[0][0])
        S[d][r] = (k, state(prev["ltp"][:, jp, r], prev["dq"][:, jp, r], D["ltp"][:, j, r], D["dq"][:, j, r]))
    if n >= 2: L.pop(days[n - 2], None)
print("days with a previous session for the reference options:", len(S), "| without:", miss)
print("reference strikes, sample:", {d: (S[d].get(0, (None,))[0], S[d].get(1, (None,))[0]) for d in list(S)[-4:]})
def tag(day, t_in, side):
    s = S.get(day)
    if s is None: return "no data"
    r_opp = 1 if side == "CE" else 0
    if r_opp not in s: return "no data"
    i = int(float(t_in) - s["t_open"])
    if not (0 <= i < NS): return "no data"
    return {0: "allowed", 1: "refused", -1: "unknown"}[int(s[r_opp][1][i])]
def show(name, rows):
    X = pd.DataFrame(rows)
    if not len(X): print(name, "none"); return
    X["tag"] = [tag(d, t, s) for d, t, s in zip(X.day, X.t_in, X.side)]; mid = sorted(X.day.unique())[X.day.nunique() // 2]
    print(f"\n{name}: {len(X)} trades, {X.day.nunique()} days")
    for g in ("allowed", "refused", "unknown", "no data"):
        q = X[X.tag == g]
        if len(q): print(f"   {g:8s} n {len(q):5d} lost {(q.ret <= 0).sum():5d} ({100*(q.ret <= 0).mean():4.1f} %) | sum {q.ret.sum():+9.1f} % avg {q.ret.mean():+5.2f} | calls {int((q.side=='CE').sum())} puts {int((q.side=='PE').sum())} | 1st half avg {q[q.day < mid].ret.mean():+5.2f} lost {100*(q[q.day < mid].ret <= 0).mean():4.1f} % | 2nd half avg {q[q.day >= mid].ret.mean():+5.2f} lost {100*(q[q.day >= mid].ret <= 0).mean():4.1f} %")
    for sd in ("CE", "PE"):
        for g in ("allowed", "refused"):
            q = X[(X.tag == g) & (X.side == sd)]
            if len(q): print(f"      {sd} {g:8s} n {len(q):5d} lost {100*(q.ret <= 0).mean():4.1f} % avg {q.ret.mean():+5.2f}")
    return X
O = json.load(open(os.path.join(HERE, "..", "summit16dec", "ivoff.json")))
show("(a) summit account, volatility rule off", [dict(day=r["day"], t_in=r["t_in"], side=r["side"], ret=r["ret_pct"], book=r["book"]) for r in O["summit_iv_off"]["refill"]["rows"]])
Dp = pickle.load(open(r"D:\ApexOptions\research\conductors13dec\trades_full.pkl", "rb"))
try: Np = pickle.load(open(r"D:\ApexOptions\research\best15dec\akit_newdays.pkl", "rb"))
except Exception: Np = {}
allr = []
for d in days:
    for b, tr in ((Dp.get(d) or Np.get(d) or {}).get("books") or {}).items():
        if b.startswith("conductor"): continue
        for t in tr:
            if t.get("exit") is None or t.get("adjustment") or not float(t["entry"]) > 0: continue
            allr.append(dict(day=d, t_in=t["t_in"], side=t["rr"], ret=100 * (float(t["exit"]) / float(t["entry"]) - 1), book=b))
A = pd.DataFrame(allr); FIVE = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"]
show("(b) the account's five books, their own trades", A[A.book.isin(FIVE)].to_dict("records"))
for b in FIVE: show(f"    {b}", A[A.book == b].to_dict("records"))
show("(c) every book", allr)
