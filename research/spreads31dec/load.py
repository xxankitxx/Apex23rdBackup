"""days.pkl: per session the minute closes of every stored strike of the nearest expiry, Nifty, VIX. slip.txt: the measured bid-ask gap."""
import sqlite3, pickle, numpy as np, glob, os, collections
R = "D:/ApexOptions/research/"; DB = "file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"
def mi(ts): return int(ts[11:13]) * 60 + int(ts[14:16]) - 555
if __name__ == "__main__":
    c = sqlite3.connect(DB, uri=True); D = {}
    for e, k, r, ts, p in c.execute("select expiry,strike,right,ts,c from bars where kind='opt' and interval='1minute'"):
        d = ts[:10]; m = mi(ts)
        if 0 <= m < 375 and d < "2026-10-17": D.setdefault((d, e), {}).setdefault(k, np.full((375, 2), np.nan))[m, 0 if r == "call" else 1] = p
    best = {}
    for (d, e) in D:
        if e >= d and (d not in best or e < best[d]): best[d] = e
    S = {q: collections.defaultdict(lambda: np.full(375, np.nan)) for q in ("spot", "vix")}
    for q in S:
        for ts, p in c.execute("select ts,c from bars where kind=? and interval='1minute'", (q,)):
            m = mi(ts)
            if 0 <= m < 375: S[q][ts[:10]][m] = p
    out = {}
    for d, e in sorted(best.items()):
        q = D[(d, e)]; K = np.array(sorted(q)); P = np.stack([q[k] for k in K], 1)          # minute, strike, call/put
        if np.isfinite(S["spot"][d]).sum() < 300 or np.isfinite(P).any((1, 2)).sum() < 300: continue
        for n in range(1, 375): P[n] = np.where(np.isfinite(P[n]), P[n], P[n - 1])          # the last trade stands
        out[d] = dict(expiry=e, K=K, P=P, spot=S["spot"][d], vix=S["vix"][d])
    pickle.dump(out, open(OUT + "days.pkl", "wb")); n = [len(v["K"]) for v in out.values()]
    print(len(out), "sessions", min(out), max(out), "expiry days", sum(d == v["expiry"] for d, v in out.items()), "strikes a day", min(n), int(np.median(n)), max(n))
    g = collections.defaultdict(list)
    for f in sorted(glob.glob(R + "itm5dec/out/opt_*.npz")):
        z = np.load(f, allow_pickle=True); b, a = z["bid"][300::600], z["ask"][300::600]; mid = (a + b) / 2; w = (a - b); ok = np.isfinite(w) & (b > 0) & (w >= 0)
        for lo, hi in ((0, 5), (5, 20), (20, 50), (50, 100), (100, 200), (200, 400), (400, 900)):
            s = ok & (mid >= lo) & (mid < hi); g[(lo, hi)] += list(w[s])
    for k, v in g.items(): print("premium", k, "bid-ask gap: usual", round(np.median(v), 2), "average", round(np.mean(v), 2), "of", len(v))
