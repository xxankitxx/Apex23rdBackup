"""28 Nov (evening): why the stop chance was overstated, and the correction.
Measured on H1 Nifty movement only (not on hit rates): after an entry Nifty moves at C x the speed of the 30 minutes
before it, and bounces S x sigma points the trade's way in the first minutes. Checked on H2, on the recorded twin (R)
and on the real apex_edge fills."""
import json, math, pickle, sys, numpy as np
import fplab as L
FL = L.FL
T = pickle.load(open("out/trades_B0.pkl", "rb"))
def reg(t): return "R" if t["kind"] == "real" else ("H1" if t["day"] < "2025-11-01" else ("H2" if t["day"] < "2026-10-17" else None))
H1 = [t for t in T if reg(t) == "H1"]
sig = np.array([t["sig"] for t in H1])
C = float(np.mean([np.nanstd(np.array([t[f"fav{m}"] for t in H1]) / (sig * math.sqrt(m))) for m in (10, 15, 20, 30)]))
S = float(np.mean([np.nanmean(np.array([t[f"fav{m}"] for t in H1]) / sig) for m in (2, 5)]))
print("measured on H1 movement: C = %.3f (speed after entry / speed before), S = %.3f sigma (early bounce, points = S x sigma)" % (C, S))
def fp(a, b, s, c=1.0, sh=0.0, mu=0.0):
    a2, b2 = max(a - sh * s, 0.5), b + sh * s
    return L.first_passage(a2, b2, c * s, 30.0, mu)
MODELS = {"v1 (as shipped)": dict(), "speed only": dict(c=C), "speed + bounce (v2)": dict(c=C, sh=S)}
def table(rows, name):
    print(f"\n{name}: n {len(rows)}")
    y = {k: 100 * np.mean([r["why"] == k for r in rows]) for k in ("TARGET", "STOP", "TIME")}
    print("   happened            : +20 %% %5.1f  stop %5.1f  clock %5.1f" % (y["TARGET"], y["STOP"], y["TIME"]))
    for nm, kw in MODELS.items():
        P = np.array([fp(r["a"], r["b"], r["sig"], **kw) for r in rows]) * 100
        ys = np.array([r["why"] == "STOP" for r in rows], float); yt = np.array([r["why"] == "TARGET" for r in rows], float)
        print("   %-20s: +20 %% %5.1f  stop %5.1f  clock %5.1f   Brier stop %.4f target %.4f" % (nm, P[:, 0].mean(), P[:, 1].mean(), P[:, 2].mean(),
              np.mean((P[:, 1] / 100 - ys) ** 2), np.mean((P[:, 0] / 100 - yt) ** 2)))
    return rows
def bins(rows, kw, what, n=4):
    P = np.array([fp(r["a"], r["b"], r["sig"], **kw) for r in rows]) * 100
    col = 1 if what == "STOP" else 0
    o = np.argsort(P[:, col]); y = np.array([r["why"] == what for r in rows], float)
    print("   " + what + " in quarters by predicted (v2): " + "  ".join("%.0f->%.0f" % (P[ix, col].mean(), 100 * y[ix].mean()) for ix in np.array_split(o, n)))
for s in ("H1", "H2", "R"):
    rows = [dict(a=t["fp_a"], b=t["fp_b"], sig=t["sig"], why=t["why"]) for t in T if reg(t) == s]
    table(rows, {"H1": "H1 year twin (where C and S were measured)", "H2": "H2 year twin (not used for the constants)", "R": "recorded-month twin (not used)"}[s])
    bins(rows, MODELS["speed + bounce (v2)"], "STOP"); bins(rows, MODELS["speed + bounce (v2)"], "TARGET")
# the real fills
A = json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json"))
for fr_mode in ("spread", "half", "none"):
    rows = []
    for t in A["source_trades"]:
        if t["book"] != "apex_edge": continue
        D = FL.load_day(t["day"])
        if D is None: continue
        i = int(round(t["tin"] - D["t_open"]))
        fw = FL._ffill0(np.asarray(D["fwd"], float)); call = t["side"] == "CE"; K = float(t["key"].split("|")[3])
        if not t.get("iv_in") or not np.isfinite(fw[i]): continue
        dl, gm, th = (float(x) for x in FL.greeks(fw[i], K, D["T"][i], float(t["iv_in"]) / 100, call))
        v = L.var_min(fw, i)
        if not v: continue
        k = int(np.argmin(np.abs(D["K"] - K))); c = 0 if call else 1
        bid = float(D["opt"][i, k, c, 0]); e = t["entry"]
        fr = max(e - bid, 0.0) if np.isfinite(bid) else 0.0
        fr = {"spread": fr, "half": 0.5 * fr, "none": 0.0}[fr_mode]
        rent = abs(th) * 15.0
        a = L.need_pts(0.20 * e + fr + rent, dl, gm, True); b = L.need_pts(max(0.10 * e - fr - rent, 0.5), dl, gm, False)
        rows.append(dict(a=a, b=b, sig=math.sqrt(v), why=t["reason"].split(" ")[0], day=t["day"], fr=fr / e * 100))
    table(rows, f"REAL apex_edge fills, spread counted as '{fr_mode}' (mean {np.mean([r['fr'] for r in rows]):.2f} % of premium)")
    if fr_mode == "spread": bins(rows, MODELS["speed + bounce (v2)"], "STOP", 2); bins(rows, MODELS["speed + bounce (v2)"], "TARGET", 2)
