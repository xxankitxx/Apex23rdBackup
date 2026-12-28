import glob, json, os, sys, statistics
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for p in sorted(glob.glob(os.path.join(HERE, "paths", "*.npz"))):
    z = np.load(p); a = z["a"]; m = json.loads(str(z["meta"]))
    ie = int(m["t_in"]) - m["s0"]; ix = int(m["t_out"]) - m["s0"]
    if ix >= len(a) or not np.isfinite(a[ie, 0]):
        rows.append((m, None)); continue
    def near(i, px):   # closest of ltp/bid/ask within +-3 s
        best = None
        for j in range(max(i - 3, 0), min(i + 2, len(a))):
            for c in (0, 1, 3):
                v = a[j, c]
                if np.isfinite(v) and v > 0:
                    dd = abs(v / px - 1) * 100
                    if best is None or dd < best: best = dd
        return best
    rows.append((m, dict(ltp_in=a[ie, 0], bid_in=a[ie, 1], ask_in=a[ie, 3], ltp_out=a[ix, 0], bid_out=a[ix, 1], ask_out=a[ix, 3],
                         d_in=(a[ie, 0] / m["entry"] - 1) * 100, d_out=(a[ix, 0] / m["exit"] - 1) * 100,
                         n_in=near(ie, m["entry"]), n_out=near(ix, m["exit"]), age_in=a[ie, 5], age_out=a[ix, 5],
                         maxgap=float(np.nanmax(a[ie:ix + 1, 5])))))
v = "-v" in sys.argv
ok = [r for r in rows if r[1]]
for m, r in rows:
    if r is None: print(m["day"], m["n"], m["key"], "NO PATH"); continue
    if v or abs(r["d_in"]) > 2 or abs(r["d_out"]) > 2 or r["maxgap"] > 10:
        print(m["day"], m["n"], m["time_in"], m["key"][-19:], f"entry {m['entry']} ltp {r['ltp_in']:.2f} bid {r['bid_in']:.2f} ask {r['ask_in']:.2f} | exit {m['exit']} ltp {r['ltp_out']:.2f} bid {r['bid_out']:.2f} ask {r['ask_out']:.2f} | d_in {r['d_in']:+.2f}% d_out {r['d_out']:+.2f}% near {r['n_in']:.2f}/{r['n_out']:.2f} maxgap {r['maxgap']:.0f}s {m['reason']}")
for k in ("d_in", "d_out", "n_in", "n_out"):
    x = [abs(r[k]) for _, r in ok]
    print(k, "n", len(x), "median |%|", round(statistics.median(x), 3), "p90", round(float(np.percentile(x, 90)), 3), "worst", round(max(x), 3))
print("trades", len(rows), "no path", len(rows) - len(ok), "gap>10s inside trade", sum(1 for _, r in ok if r["maxgap"] > 10))
