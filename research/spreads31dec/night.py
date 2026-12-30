"""Overnight: chains on five-minute marks, missing strikes rebuilt, every structure followed to expiry. night_*.pkl hold trade results."""
import sys, math, datetime as dt; from price import *
from multiprocessing import Pool
G = np.arange(5, 366, 5); NG = len(G); EG = {"10:00": 8, "13:00": 44, "15:15": 71}; NX = {"09:20": 0, "10:00": 8, "12:00": 32, "15:15": 71}      # marks
WHEN = ["next day " + x for x in NX] + ["second day 15:15", "expiry 15:20"]; EX = [(w, tg, sl) for w in range(6) for tg in (0, .25, .5) for sl in (0, .5, 1.)]
UND = {k: v for k, v in FLAT.items() if k != "condor 100/150"}; UND |= {f"{n} {'up' if u else 'down'}": L for u in (1, 0) for n, L in side(u).items()}; UN = list(UND)
FL = [k for k in FLAT if k != "condor 100/150"]; NSIG = ("day with", "day against", "30 min with", "30 min against", "5 days with", "5 days against"); NN = FL + [f"{n}, {g}" for g in NSIG for n in DN]
DTE = ("any day", "1 session left", "2 sessions left", "3+ sessions left"); VOL = ("", "volatility up", "volatility down")
_e = np.vectorize(math.erf, otypes=[float]); N = lambda x: .5 * (1 + _e(x / math.sqrt(2)))
def bs(F, K, w, call): d = np.log(F / K) / w + w / 2; c = F * N(d) - K * N(d - w); return c if call else c - F + K
def vol(F, K, p, call):
    lo, hi = np.full(F.shape, 1e-4), np.full(F.shape, .6)
    for _ in range(26): m = (lo + hi) / 2; up = bs(F, K, m, call) < p; lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    return (lo + hi) / 2
def rebuild(K, C, P, Kall):
    """mid prices marks x strikes for calls and puts on Kall: stored where stored, else from the nearest stored strike's volatility"""
    n = len(C); X = np.full((n, len(Kall), 2), np.nan); ix = np.searchsorted(Kall, K); X[:, ix, 0], X[:, ix, 1] = C, P; real = np.isfinite(X).copy()
    q = np.isfinite(C) & np.isfinite(P); g = np.where(q, abs(C - P), 9e9); j = g.argmin(1); r = np.arange(n); F = K[j] + C[r, j] - P[r, j]; F[~q.any(1)] = np.nan
    for i, k in enumerate(Kall):
        bad = ~real[:, i].all(1)
        if not bad.any(): continue
        call = k > np.nanmedian(F); src = C if call else P; ok = np.isfinite(src) & (src > .05); dist = np.where(ok, abs(K - k), 9e9); s = dist.argmin(1)     # volatility from the option that is out of the money on this side
        w = vol(F, K[s], src[r, s], call); o = np.maximum(bs(F, np.full(n, k), w, call), .05); m = o + (F - k) * (-1 if call else 1); both = (o, np.maximum(m, .05)) if call else (np.maximum(m, .05), o)
        for c in (0, 1): X[:, i, c] = np.where(real[:, i, c], X[:, i, c], both[c])
    return X, real, F, j
def expiry(a):
    """one expiry's sessions -> for each entry: results of every structure and exit"""
    e, S, last, gap = a; Kall = np.array(sorted(set().union(*[set(s["K"]) for s in S]))); Kall = np.arange(Kall[0] - 300, Kall[-1] + 301, 50.); B, A, R_, out = [], [], [], []; miss = tot = 0
    for s in S:
        q = np.isfinite(s["bid"]) & np.isfinite(s["ask"]); mid = np.where(q, (s["bid"] + s["ask"]) / 2, np.nan)[G]; hw = np.where(q, (s["ask"] - s["bid"]) / 2, np.nan)[G]; onK = np.isin(s["K"], Kall)
        X, real, F, j = rebuild(s["K"][onK], mid[:, onK, 0], mid[:, onK, 1], Kall); H = np.interp(X, GX, GY) / 2; ix = np.searchsorted(Kall, s["K"][onK]); h = hw[:, onK]; H[:, ix] = np.where(np.isfinite(h), h, H[:, ix]); H *= gap
        B.append(X - H); A.append(X + H); R_.append(real); s["F"] = F
        if s["day"] < e:                                                                                                             # at-the-money volatility a year, for the filter
            m = 44; k = s["K"][onK][j[m]]; st = mid[m][onK][j[m]].sum(); s["iv"] = st / F[m] / math.sqrt(max(.2, (dt.date.fromisoformat(e) - dt.date.fromisoformat(s["day"])).days + .1))
    B, A, RR = np.concatenate(B), np.concatenate(A), np.concatenate(R_)
    for d, s in enumerate(S):
        if s["day"] >= e or last != e: continue
        left = len(S) - 1 - d
        if left < 1: continue
        sp = s["spot"]; f = np.where(np.isfinite(sp), np.arange(375), 0); np.maximum.accumulate(f, out=f); sp = sp[f]; op = sp[np.isfinite(sp)][0]
        for en, g in EG.items():
            m = G[g]; k0 = Kall[np.argmin(abs(Kall - sp[m - 1]))]; t = d * NG + g; res = np.full((len(UN), len(EX)), np.nan, "f4"); end = np.zeros((len(UN), len(EX)), "i4"); prem_ = np.full(len(UN), np.nan)
            for n, L in enumerate(UND.values()):
                net = np.zeros(len(B) - t); pr = 0.; ok = True
                for sg, dk, c in L:
                    i = int(np.searchsorted(Kall, k0 + dk))
                    if not RR[t, i, c]: ok = False; break
                    b, a_ = B[t:, i, c], A[t:, i, c]; p0 = a_[0] if sg > 0 else b[0]; x = np.maximum(b if sg > 0 else a_, .05); net += sg * (x - p0) * Q - fee(p0 * Q, sg > 0) - fee(x * Q, sg < 0); pr += sg * p0 * Q
                    miss += (~RR[t + 1:, i, c]).sum(); tot += len(B) - t - 1
                if not ok: continue
                pr = abs(pr); nx = (d + 1) * NG - t; prem_[n] = pr; assert np.isfinite(net).all(), (s["day"], en, UN[n])
                T = [nx + v for v in NX.values()] + [nx + (NG + 71 if left > 1 else NG - 1), len(net) - 1]
                for q, (w, tg, sl) in enumerate(EX):
                    u = T[w]; v = net[nx:u]; hit = np.zeros(len(v), bool)
                    if tg: hit |= v >= tg * pr
                    if sl: hit |= v <= -sl * pr
                    if hit.any(): u = nx + int(hit.argmax()) + 1
                    res[n, q] = net[u]; end[n, q] = u + t
            out.append(dict(day=s["day"], e=e, en=en, left=left, res=res, end=end, t=t, prem=prem_, day_mv=sp[m - 1] - op, m30=sp[m - 1] - sp[m - 31], px=sp[m - 1]))
    return e, out, [(s["day"], s["F"][-2], s.get("iv", np.nan)) for s in S], miss, tot
def nofee(): globals().update(fee=lambda v, buy: 0.)
def chain(J):
    E = {}
    for d, D, *_ in J: E.setdefault(D["expiry"], []).append(dict(day=d, K=D["K"], bid=D["bid"], ask=D["ask"], spot=D["spot"]))
    return E
def build(J, gap, name):
    E = chain(J)
    with Pool(10) as p: Z = p.map(expiry, [(e, sorted(S, key=lambda s: s["day"]), max(s["day"] for s in S), gap) for e, S in sorted(E.items())], chunksize=2)
    rows = [r for z in Z for r in z[1]]; days = sorted(x for z in Z for x in z[2]); print(name, "expiries", len(Z), "entries", len(rows), "| leg prices rebuilt", f"{sum(z[3] for z in Z)/max(1,sum(z[4] for z in Z)):.1%}", "| expiries without their expiry day (left out)", sum(not z[1] and len(E[z[0]]) > 1 for z in Z))
    pickle.dump((rows, days), open(OUT + f"night_{name}.pkl", "wb"))
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "quotes":
        import quotes; T = pickle.load(open(R + "windays30dec/table.pkl", "rb")); build([quotes.one(d, [], 0) for d in T["days"]], 1., "quotes")
    else: build(older(), float(w), "older" + w)
