"""One pricing path for both kinds of data: bid and ask per minute, strike, side. Rupees for 2 lots after gap and charges."""
import sys, pickle, os, glob, numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"; R = "D:/ApexOptions/research/"; Q = 130; END = 365                       # 15:20
GX, GY = [2.5, 12, 35, 75, 150, 300, 650], [.05, .06, .10, .18, .32, .74, 2.23]                                                   # slip.txt, averages
ENT = {"09:20": 5, "09:30": 15, "10:00": 45, "11:00": 105, "12:00": 165, "13:00": 225, "14:00": 285}
EXITS = [(tg, st, h) for h in (0, 60) for tg in (0, .25, .5) for st in (0, .25, .5, 1.)]                                          # share of the premium; minutes held (0 = 15:20)
def exname(e): return f"{'take '+str(int(e[0]*100))+' %' if e[0] else 'no target'}, {'stop '+str(int(e[1]*100))+' %' if e[1] else 'no stop'}, {'60 min' if e[2] else 'to 15:20'}"
FLAT = {f"iron fly {w}": [(-1, 0, 0), (-1, 0, 1), (1, w, 0), (1, -w, 1)] for w in (100, 150, 200)}                                  # (sign, distance, 0 call / 1 put)
FLAT |= {f"condor {s}/{w}": [(-1, s, 0), (-1, -s, 1), (1, s + w, 0), (1, -s - w, 1)] for s, w in ((50, 100), (100, 100), (50, 150), (100, 150))}
FLAT |= {f"BUY fly {w}": [(-a, b, c) for a, b, c in FLAT[f"iron fly {w}"]] for w in (150, 200)}
def side(up): c, s = (0, 1) if up else (1, -1); return {                                                                        # directional: up = gains when Nifty rises
    **{f"credit {o}/100": [(-1, -s * o, 1 - c), (1, -s * (o + 100), 1 - c)] for o in (0, 50, 100)},
    **{f"debit 0/{w}": [(1, 0, c), (-1, s * w, c)] for w in (50, 100, 150)}, "debit -50/50": [(1, -s * 50, c), (-1, s * 50, c)]}
DN = list(side(1)); SIG = ("day with", "day against", "30 min with", "30 min against"); NAMES = list(FLAT) + [f"{n}, {g}" for g in SIG for n in DN]
FN = ("all days", "expiry day", "not expiry", "expiry and eve", "calm so far", "lively so far")
def fee(v, buy): return 1.18 * (20 + v * .0003563) + v * (.00003 if buy else .0015)
def path(D, legs, k0, m, gap=1.):
    """net rupees if closed at each minute from m, and the premium in rupees; None when a strike is not stored"""
    K, B, A = D["K"], D["bid"], D["ask"]; net = np.zeros(376 - m - 1); prem = 0.
    for s, dk, c in legs:
        i = np.flatnonzero(K == k0 + dk)
        if not len(i): return None
        b, a = B[:, i[0], c], A[:, i[0], c]
        if gap != 1: mid, h = (a + b) / 2, (a - b) / 2 * gap; b, a = mid - h, mid + h
        e = a[m] if s > 0 else b[m]; x = np.maximum((b if s > 0 else a)[m:], 0.05)
        if not np.isfinite(e) or e <= 0: return None
        net += s * (x - e) * Q - fee(e * Q, s > 0) - fee(x * Q, s < 0); prem += s * e * Q
    return (net, abs(prem)) if np.isfinite(net[1:]).all() else None
def leave(p, e, m):
    net, prem = p; tg, st, h = e; last = min(END - m, h or 999); hit = np.zeros(last, bool); v = net[:last]
    if tg: hit |= v >= tg * prem
    if st: hit |= v <= -st * prem
    hit[0] = False; n = int(np.argmax(hit)) if hit.any() else last; n = min(n + 1, last) if hit.any() else last; return net[n], m + n
def oneday(a, gap=1.):
    d, D, eve, pair = a; sp = D["spot"]; f = np.isfinite(sp); out = np.full((len(NAMES), len(ENT), len(EXITS)), np.nan, "f4"); fl = np.zeros((len(ENT), 6), bool); K = D["K"]
    ff = np.where(f, np.arange(375), 0); np.maximum.accumulate(ff, out=ff); s = sp[ff]; op = s[np.argmax(np.isfinite(s))]
    for j, m in enumerate(ENT.values()):
        k0 = K[np.argmin(abs(K - s[m - 1]))]; i = np.flatnonzero(K == k0)[0]; strad = np.nansum((D["bid"][m - 1, i] + D["ask"][m - 1, i]) / 2)
        r = np.nanmax(s[:m]) - np.nanmin(s[:m]); ex = d == D["expiry"]; calm = r < .4 * strad; fl[j] = (True, ex, not ex, ex or eve, calm, not calm)
        mv = {"day with": s[m - 1] - op, "30 min with": s[m - 1] - s[m - 31] if m > 31 else 0}; mv |= {g + " against": -mv[g + " with"] for g in ("day", "30 min")}
        S = [FLAT[n] for n in FLAT] + [side(mv[g] > 0)[n] if mv[g] else None for g in SIG for n in DN]
        for n, L in enumerate(S):
            p = path(D, L, k0, m, gap) if L else None
            if p is not None:
                for e, x in enumerate(EXITS): out[n, j, e] = leave(p, x, m)[0]
    pr = np.zeros((2, len(DN), len(EXITS), 3), "f4")                                                                              # the pair's signals: day money, trades, lost
    for w in (0, 1):
        for n, nm in enumerate(DN):
            for e, x in enumerate(EXITS):
                free = -1
                for t, up in pair:
                    m = t // 60 + 1
                    if m <= free or m > 345: continue
                    p = path(D, side(up == (w == 0))[nm], K[np.argmin(abs(K - s[m - 1]))], m, gap)
                    if p is None: continue
                    v, free = leave(p, x, m); pr[w, n, e] += (v, 1, v <= 0)
    return d, out, fl, pr
def older():
    P = pickle.load(open(OUT + "days.pkl", "rb")); O = pickle.load(open(R + "sweet50/old.pkl", "rb"))["data"]; ds = sorted(P); J = []
    for n, d in enumerate(ds):
        D = P[d]; g = np.interp(np.nan_to_num(D["P"]), GX, GY); D["bid"], D["ask"] = D["P"] - g / 2, D["P"] + g / 2
        J.append((d, D, n + 1 < len(ds) and P[ds[n + 1]]["expiry"] == ds[n + 1] and D["expiry"] == ds[n + 1], [(r[0], r[2] == "CE") for r in O[d]["rows"]] if d in O else []))
    return J
def run(J, gap=1.):
    from multiprocessing import Pool; from functools import partial
    with Pool(10) as p: Z = p.map(partial(oneday, gap=gap), J, chunksize=6)
    return dict(days=[z[0] for z in Z], x=np.stack([z[1] for z in Z]), f=np.stack([z[2] for z in Z]), pair=np.stack([z[3] for z in Z]))
if __name__ == "__main__":
    J = older(); print("sessions with the pair's signals", sum(bool(j[3]) for j in J))
    for g in (1., 2.): pickle.dump(run(J, g), open(OUT + f"older{int(g)}.pkl", "wb"))
