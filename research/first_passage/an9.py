"""theta as a steady drag (drift against the trade of |theta| / |delta| Nifty points a minute) instead of a lump of
rent; both books. C = speed after entry / speed before; S = early bounce in sigmas."""
import json, math, pickle, sys, numpy as np
import fplab as L
FL = L.FL
def reg(t): return "R" if t["kind"] == "real" else ("H1" if t["day"] < "2025-11-01" else ("H2" if t["day"] < "2026-10-17" else None))
def fp(e, bid0, dl, gm, th, sg, mins, tgt, stop, c, s, edge=None):
    fr = max(e - bid0, 0.0)
    a = L.need_pts(tgt / 100 * e + fr, dl, gm, True); b = L.need_pts(max(stop / 100 * e - fr, 0.5), dl, gm, False)
    if edge is not None: b = min(b, max(edge, 0.5))
    sh = s * sg
    return L.first_passage(max(a - sh, 0.5), b + sh, c * sg, mins, -abs(th) / max(abs(dl), 1e-6))
def show(name, rows, f, hap):
    P = np.array([f(r) for r in rows]) * 100
    print("   %-34s +20 %% %5.1f  stop %5.1f | happened +20 %% %5.1f stop %5.1f" % (name, P[:, 0].mean(), P[:, 1].mean(), 100 * np.mean([hap(r)[0] for r in rows]), 100 * np.mean([hap(r)[1] for r in rows])))
    return P
print("== opening-range book: premium shows +X % before the stop, by 15:00 ==")
O = [t for t in pickle.load(open("out/orb_twin.pkl", "rb")) if reg(t)]
for s_ in ("H1", "H2", "R"):
    rows = [t for t in O if reg(t) == s_]; print(s_, "n", len(rows))
    for c in (1.0, 0.9):
        for X in (10, 20, 30):
            P = np.array([fp(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["sig"], t["mins_left"], X, 20.0, c, 0.0, t["edge_pts"]) for t in rows]) * 100
            y = np.array([t["peak"] >= X for t in rows], float)
            print("   c %.1f  +%d %%: predicted %5.1f happened %5.1f  Brier %.4f" % (c, X, P[:, 0].mean(), 100 * y.mean(), np.mean((P[:, 0] / 100 - y) ** 2)), end="")
            if X == 20:
                o = np.argsort(P[:, 0]); print("   thirds " + " ".join("%.0f->%.0f" % (P[ix, 0].mean(), 100 * y[ix].mean()) for ix in np.array_split(o, 3)), end="")
                ys = np.array([t["stopped"] and t["peak"] < 20 for t in rows], float); print("   stop first: predicted %.1f happened %.1f" % (P[:, 1].mean(), 100 * ys.mean()), end="")
            print()
print("\n== pullback book (+20 / -10 / 30 min) ==")
B = [t for t in pickle.load(open("out/trades_B0.pkl", "rb")) if reg(t)]
for s_ in ("H1", "H2", "R"):
    rows = [t for t in B if reg(t) == s_]; print(s_, "n", len(rows))
    for c, s in ((1.0, 0.0), (0.82, 0.24)):
        show("c %.2f s %.2f" % (c, s), rows, lambda t: fp(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["sig"], 30.0, 20.0, 10.0, c, s), lambda t: (t["why"] == "TARGET", t["why"] == "STOP"))
P10 = [t for t in pickle.load(open("out/trades_P10.pkl", "rb")) if reg(t)]; P30 = [t for t in pickle.load(open("out/trades_P30.pkl", "rb")) if reg(t)]
for X, TR in ((10, P10), (30, P30)):
    for s_ in ("H1", "H2", "R"):
        rows = [t for t in TR if reg(t) == s_]
        P = np.array([fp(t["entry"], t["bid0"], t["delta"], t["gamma"], t["theta"], t["sig"], 30.0, X, 10.0, 0.82, 0.24) for t in rows]) * 100
        print("   +%d %% target policy %s n %d: predicted %.1f happened %.1f | stop predicted %.1f happened %.1f" % (X, s_, len(rows), P[:, 0].mean(), 100 * np.mean([t["why"] == "TARGET" for t in rows]), P[:, 1].mean(), 100 * np.mean([t["why"] == "STOP" for t in rows])))
