"""Can a bad day be seen before the pair's first trade? 471 older sessions. 14 readings known at that minute; a simple model refit every
20 sessions on earlier days only; trade only the days it likes. Fixed before any result: readings, model (ridge logistic), shares 75/50/25/10 %."""
import sys, json, re, sqlite3, numpy as np
R = "D:/ApexOptions/research/"; Z = np.load(R + "windays30dec/older.npz", allow_pickle=True); D = list(Z["days"]); M = Z["M"]; NX = list(Z["ex"]); m = open(R + "live23dec/M/sim.py", encoding="utf-8").read(); DB = eval(re.search(r"^DB\s*=\s*(.+)$", m, re.M).group(1))
J = {j["day"]: j for j in map(json.loads, open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8"))}; con = sqlite3.connect(DB, uri=True); X = {}; prev = []
def ser(kind, d):
    a = np.full(375, np.nan)
    for t, c in con.execute("select ts,c from bars where kind=? and interval='1minute' and expiry='' and strike=0 and right='' and ts between ? and ?", (kind, d + " 09:15", d + " 15:30")):
        k = int(t[11:13]) * 60 + int(t[14:16]) - 555
        if 0 <= k < 375: a[k] = c
    ix = np.where(np.isfinite(a), np.arange(375), 0); np.maximum.accumulate(ix, out=ix); return a[ix]
NM = ["gap size", "VIX", "VIX change since open", "minutes since open", "range so far / usual day", "straightness so far", "speed last 15 min", "speed / earlier today", "yesterday's range", "yesterday straight or choppy", "days to expiry", "trade follows the day", "price inside yesterday's range", "yesterday the pair won"]
own = M[0, 0]
for x, d in enumerate(D):
    sp, vx = ser("spot", d), ser("vix", d); tr = sorted((t["i"], b, t["rr"]) for b in ("apex_edge", "spot_orb45") for t in J[d].get(b + ":path") or [])
    if tr and prev and np.isfinite(sp[1]):
        k = max(5, tr[0][0] // 60); s = sp[:k][np.isfinite(sp[:k])]; ps = prev[-1]; df = np.abs(np.diff(s)); u = np.median([np.ptp(p) for p in prev[-20:]]); w = s[-16:]
        X[x] = [abs(s[0] - ps[-1]) / u, vx[k - 1], vx[k - 1] - vx[np.isfinite(vx)][0] if np.isfinite(vx).any() else 0, k, np.ptp(s) / u, abs(s[-1] - s[0]) / max(1, df.sum()), np.abs(np.diff(w)).mean() / u * 100, np.abs(np.diff(w)).mean() / max(.1, df.mean()), np.ptp(ps) / u, abs(ps[-1] - ps[0]) / max(1, np.ptp(ps)),
                np.busday_count(d, J[d]["exp"]), (1 if tr[0][2] == "CE" else -1) * np.sign(s[-1] - s[0]), float(ps.min() < s[-1] < ps.max()), float(own[x - 1] > 0)]
    if np.isfinite(sp).sum() > 200: prev.append(sp[np.isfinite(sp)])
I = np.array(sorted(X)); F = np.nan_to_num(np.array([X[i] for i in I], float)); print(len(I), "days with a trade and all readings")
def fit(A, y, l=10.):
    A = np.c_[np.ones(len(A)), A]; w = np.zeros(A.shape[1]); P = np.eye(len(w)) * l; P[0, 0] = 0
    for _ in range(25): p = 1 / (1 + np.exp(-A @ w)); H = (A * (p * (1 - p))[:, None]).T @ A + P; w += np.linalg.solve(H, A.T @ (y - p) - P @ w)
    return w
def auc(s, y): r = np.argsort(np.argsort(s)) + 1; n = y.sum(); return (r[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
for nm, v in (("the pair as it trades today", M[0, 0][I]), ("one trade, wait for +10, no stop", M[NX.index("wait for +10, no stop"), 1][I]), ("one trade, wait for +10, stop -30", M[NX.index("wait for +10, stop -30"), 1][I])):
    y = v > 0; h = len(I) // 2; print("\n" + nm, f"won {100*y.mean():.0f} % of days, {v.mean():+.2f} a day")
    print("   each reading alone (0.50 = useless), first half / second half:", "; ".join(f"{n} {auc(F[:h,k],y[:h]):.2f}/{auc(F[h:,k],y[h:]):.2f}" for k, n in enumerate(NM)))
    s = np.full(len(I), np.nan)
    for a in range(120, len(I), 20): mu, sd = F[:a].mean(0), F[:a].std(0) + 1e-9; w = fit((F[:a] - mu) / sd, y[:a]); e = slice(a, a + 20); s[e] = np.c_[np.ones(len(F[e])), (F[e] - mu) / sd] @ w
    o = np.isfinite(s); so, yo, vo = s[o], y[o], v[o]; rg = np.random.default_rng(1); z = [auc(so, rg.permutation(yo)) for _ in range(500)]; print(f"   model on {o.sum()} unseen days: {auc(so, yo):.2f} (chance gives up to {np.percentile(z,95):.2f})")
    for q in (1, .75, .5, .25, .1): c = so >= np.quantile(so, 1 - q) if q < 1 else np.ones(len(so), bool); print(f"   trade the best {100*q:3.0f} % of days: won {int(yo[c].sum()):3} of {c.sum():3} ({100*yo[c].mean():3.0f} %), {vo[c].mean():+.2f} a day, worst {vo[c].min():+.0f}")
