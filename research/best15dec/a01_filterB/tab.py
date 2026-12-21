"""Does a low-volatility line pick the same Leader trades as 'far from expiry' or 'slow decay'?  Leader candidates = the Leader trades the account takes under rule G alone."""
import akit as A, numpy as np, json
by, ref = A.BK.run(A.BK.CONDUCTORS["four"], A.BK.g_rule())
T = []
for d in A.DAYS:
    for x in by[d]:
        if x["src"] != "ts_c20_9y": continue
        g = lambda r: A.val(d, "ts_c20_9y", x, r)
        T.append(dict(day=d, ret=100 * (x["exit"] / x["entry"] - 1), iv=g("iv"), dte=g("dte"), th=g("theta_pct_min"), exp=d in A.BK.EXPIRY))
print("Leader trades under G alone:", len(T), "lost", sum(t["ret"] <= 0 for t in T))
def cell(S): return "%3d trades, %2d lost, %2d small wins, %2d wins 20%%+, avg %+5.1f%%" % (len(S), sum(t["ret"] <= 0 for t in S), sum(0 < t["ret"] < 20 for t in S), sum(t["ret"] >= 20 for t in S), np.mean([t["ret"] for t in S]) if S else 0)
out = {}
for nm, f in [("iv<14.53", lambda t: t["iv"] < 14.53), ("iv 14.53-15.5", lambda t: 14.53 <= t["iv"] < 15.5), ("iv 15.5-18", lambda t: 15.5 <= t["iv"] < 18), ("iv 18-25", lambda t: 18 <= t["iv"] < 25), ("iv 25+", lambda t: t["iv"] >= 25),
              ("dte>=3", lambda t: t["dte"] >= 3), ("dte 1-3", lambda t: 1 <= t["dte"] < 3), ("dte<1 (expiry day)", lambda t: t["dte"] < 1),
              ("dte>=3 & iv<14.53", lambda t: t["dte"] >= 3 and t["iv"] < 14.53), ("dte>=3 & iv 14.53-15.5", lambda t: t["dte"] >= 3 and 14.53 <= t["iv"] < 15.5), ("dte>=3 & iv>=15.5", lambda t: t["dte"] >= 3 and t["iv"] >= 15.5),
              ("dte<3 & iv<15.5", lambda t: t["dte"] < 3 and t["iv"] < 15.5),
              ("theta>-0.026 (slow decay)", lambda t: t["th"] > -0.026), ("theta>-0.026 & iv<14.53", lambda t: t["th"] > -0.026 and t["iv"] < 14.53), ("theta>-0.026 & iv>=14.53", lambda t: t["th"] > -0.026 and t["iv"] >= 14.53), ("theta<=-0.026 & iv<14.53", lambda t: t["th"] <= -0.026 and t["iv"] < 14.53)]:
    S = [t for t in T if f(t)]; out[nm] = cell(S); print("  %-28s %s" % (nm, out[nm]))
iv = np.array([t["iv"] for t in T]); dte = np.array([t["dte"] for t in T]); th = np.array([t["th"] for t in T])
out["corr iv~dte"] = float(np.corrcoef(iv, dte)[0, 1]); out["corr iv~theta"] = float(np.corrcoef(iv, th)[0, 1]); print(out["corr iv~dte"], out["corr iv~theta"])
print("days with any Leader trade under 14.53:", sorted({t["day"][5:] for t in T if t["iv"] < 14.53}))
json.dump(out, open("overlap.json", "w"), indent=1)
