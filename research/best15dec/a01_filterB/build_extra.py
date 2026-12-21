"""a01: extra 'is volatility low' readings for each candidate trade, all read one second before the signal (nothing later).
usage: py -3.13 build_extra.py A B   (days A..B-1) writes atm_<day>.npy ; then  build_extra.py feat  writes extra.pkl"""
import sys, os, pickle, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bkit as BK, numpy as np
sys.path.insert(0, os.path.join(BK.RES, "greeks15dec"))
import feat as F
HERE = os.path.dirname(os.path.abspath(__file__)); DAYS = BK.K.DAYS
BOOKS = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "c20_9s", "fx_c20_9y"]

def atm_series(day):
    D = BK.R.fl(day); Ks = D["K"].astype(float); Fw = F.ffill(D["fwd"].astype(float)); n = len(Fw)
    ce = np.full((n, len(Ks)), np.nan); pe = ce.copy()
    lo, hi = np.nanmin(Fw) - 60, np.nanmax(Fw) + 60
    for j, k in enumerate(Ks):
        if k < lo or k > hi: continue
        S = F.series(day, k, "CE")
        if S is not None:
            ce[:, j] = S["iv"]; pe[:, j] = S["oiv"]
    F._c.clear()
    j = np.argmin(np.abs(Ks[None, :] - np.nan_to_num(Fw, nan=np.nanmedian(Fw))[:, None]), axis=1); r = np.arange(n)
    return 100 * 0.5 * (ce[r, j] + pe[r, j])

if sys.argv[1] != "feat":
    t0 = time.time()
    for d in DAYS[int(sys.argv[1]):int(sys.argv[2])]:
        if os.path.exists(os.path.join(HERE, 'atm_%s.npy' % d)): continue
        np.save(os.path.join(HERE, "atm_%s.npy" % d), atm_series(d)); print(d, round(time.time() - t0, 1), flush=True)
    sys.exit()

med = lambda a, lo, hi: float(np.nanmedian(a[lo:hi])) if np.isfinite(a[lo:hi]).any() else np.nan
ATM = {d: np.load(os.path.join(HERE, "atm_%s.npy" % d)) for d in DAYS}
OPEN = {d: med(ATM[d], 240, 301) for d in DAYS}          # 09:19-09:20
CLOSE = {d: med(ATM[d], 21900, 22201) for d in DAYS}     # 15:20-15:25
MID = {d: med(ATM[d], 300, 22201) for d in DAYS}
rows = {}
A, Bn = int(sys.argv[2]), int(sys.argv[3])
for di, d in enumerate(DAYS):
    if not (A <= di < Bn): continue
    D = BK.R.fl(d); B = BK.C.load()[d]["books"]; prev = DAYS[di - 1] if di else None; a = ATM[d]
    for b in BOOKS:
        for t in B.get(b, []):
            S = F.series(d, t["strike"], t["rr"])
            if S is None: continue
            i = int(round(float(t.get("trigger_t") or t["t_in"]) - D["t_open"])) - 1
            if i < 5 or not np.isfinite(S["iv"][i]): continue
            iv = 100 * S["iv"]; x = {"iv": iv[i], "atm": a[i]}
            x["iv_open"] = med(iv, 240, 301) if i > 301 else np.nan         # this option at 09:20
            x["iv_vs_open"] = x["iv"] - x["iv_open"]
            x["atm_vs_open"] = a[i] - OPEN[d] if i > 301 else np.nan
            x["d_iv_900"] = iv[i] - iv[i - 900] if i >= 905 else np.nan
            x["d_iv_3600"] = iv[i] - iv[i - 3600] if i >= 3605 else np.nan
            x["d_atm_900"] = a[i] - a[i - 900] if i >= 905 else np.nan
            x["d_atm_3600"] = a[i] - a[i - 3600] if i >= 3605 else np.nan
            lo, hi = np.nanmin(a[5:i + 1]), np.nanmax(a[5:i + 1]); x["atm_day_pos"] = (a[i] - lo) / (hi - lo) if hi > lo else np.nan
            x["iv_vs_daymed"] = x["iv"] - med(iv, 5, i + 1)
            x["skew_iv"] = 100 * (S["iv"][i] - S["oiv"][i]); x["iv_vs_atm"] = x["iv"] - a[i]
            x["prev_exp"] = bool(prev in BK.EXPIRY) if prev else None
            x["iv_vs_prevclose"] = x["iv"] - CLOSE[prev] if prev else np.nan
            x["atm_vs_prevclose"] = a[i] - CLOSE[prev] if prev else np.nan
            x["iv_vs_prevmid"] = x["iv"] - MID[prev] if prev else np.nan
            x["iv_vs_prevopen"] = x["iv"] - OPEN[prev] if prev else np.nan
            rows[(d, b, round(float(t["t_in"])))] = x
    F._c.clear()
pickle.dump({"rows": rows, "OPEN": OPEN, "CLOSE": CLOSE, "MID": MID}, open(os.path.join(HERE, "extra_%02d.pkl" % A), "wb"))
print(len(rows)); print({d[5:]: (round(OPEN[d], 2), round(MID[d], 2), round(CLOSE[d], 2)) for d in DAYS})
