"""the opening-range book: predicted chance that the premium shows +X % before the stop by 15:00, against what happened."""
import math, pickle, sys, numpy as np
import fplab as L
T = pickle.load(open("out/orb_twin.pkl", "rb"))
def reg(t): return "R" if t["kind"] == "real" else ("H1" if t["day"] < "2025-11-01" else ("H2" if t["day"] < "2026-10-17" else None))
T = [t for t in T if reg(t)]
H1 = [t for t in T if reg(t) == "H1"]
sig = np.array([t["sig"] for t in H1])
print("H1 movement after an opening-range break (z = move / (sigma sqrt minutes)):")
for m in (1, 2, 5, 10, 15, 30, 60, 120):
    f = np.array([t[f"fav{m}"] for t in H1]); z = f / (sig * math.sqrt(m)); print("  %3d min: mean %+.3f sd %.3f   mean points %+.1f (%.2f sigma)" % (m, np.nanmean(z), np.nanstd(z), np.nanmean(f), np.nanmean(f / sig)))
C = float(np.mean([np.nanstd(np.array([t[f"fav{m}"] for t in H1]) / (sig * math.sqrt(m))) for m in (15, 30, 60, 120)]))
S = float(np.mean([np.nanmean(np.array([t[f"fav{m}"] for t in H1]) / sig) for m in (2, 5)]))
print("C %.3f  S %.3f" % (C, S))
def pred(t, tgt, c=1.0, s=0.0, rent_min=None):
    e = t["entry"]; fr = e - t["bid0"]; m = t["mins_left"]
    rm = 0.5 * m if rent_min is None else min(0.5 * m, rent_min)
    rent = abs(t["theta"]) * rm
    a = L.need_pts(tgt / 100 * e + fr + rent, t["delta"], t["gamma"], True)
    b = min(L.need_pts(max(0.20 * e - fr - rent, 0.5), t["delta"], t["gamma"], False), max(t["edge_pts"], 0.5))
    sh = s * t["sig"]
    return L.first_passage(max(a - sh, 0.5), b + sh, c * t["sig"], m)
MODELS = {"v1 arithmetic": dict(), "v1, rent of 15 min": dict(rent_min=15.0), "speed+bounce (ORB's own C,S)": dict(c=C, s=S), "speed+bounce, rent 15": dict(c=C, s=S, rent_min=15.0)}
for s_ in ("H1", "H2", "R"):
    rows = [t for t in T if reg(t) == s_]
    print(f"\n{s_}: n {len(rows)} (expiry-day {sum(t['dte0'] for t in rows)})  stopped {100*np.mean([t['stopped'] for t in rows]):.1f} % (by premium {100*np.mean([t['prem_stop'] for t in rows]):.1f}), median minutes left {np.median([t['mins_left'] for t in rows]):.0f}, median edge distance {np.median([t['edge_pts'] for t in rows]):.0f} pts")
    print("   happened                      : +10 %% %5.1f  +20 %% %5.1f  +30 %% %5.1f   stop %5.1f" % tuple([100 * np.mean([t["peak"] >= x for t in rows]) for x in (10, 20, 30)] + [100 * np.mean([t["stopped"] for t in rows])]))
    for nm, kw in MODELS.items():
        P = {x: np.array([pred(t, x, **kw) for t in rows]) for x in (10, 20, 30)}
        br = np.mean((P[20][:, 0] - np.array([t["peak"] >= 20 for t in rows], float)) ** 2)
        print("   %-30s: +10 %% %5.1f  +20 %% %5.1f  +30 %% %5.1f   stop(before +20) %5.1f  Brier20 %.4f" % (nm, 100 * P[10][:, 0].mean(), 100 * P[20][:, 0].mean(), 100 * P[30][:, 0].mean(), 100 * P[20][:, 1].mean(), br))
    kw = MODELS["speed+bounce, rent 15"]; p = np.array([pred(t, 20, **kw)[0] for t in rows]) * 100; y = np.array([t["peak"] >= 20 for t in rows], float); o = np.argsort(p)
    print("   +20 % in thirds by predicted: " + "  ".join("%.0f->%.0f" % (p[ix].mean(), 100 * y[ix].mean()) for ix in np.array_split(o, 3)))
    nd = [t for t in rows if not t["dte0"]]
    if nd: print("   without expiry days: n %d happened +20 %% %.1f predicted %.1f" % (len(nd), 100 * np.mean([t["peak"] >= 20 for t in nd]), 100 * np.mean([pred(t, 20, **kw)[0] for t in nd])))
