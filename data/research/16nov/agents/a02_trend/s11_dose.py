"""s11: dose-response of the three leads that held their sign out of sample (distance on the wrong side of VWAP,
one-minute reversals in the hour, entry at the day's extreme), in each sample; thresholds near the chosen one;
the out-of-sample set by quarter and by time of day."""
from histlib import *

df = load()
y = book(df, "c20_9y")
yn = y[~y.expiry_day.astype(bool)].reset_index(drop=True)
ye = y[y.expiry_day.astype(bool)].reset_index(drop=True)
F = hist("c20_9x")
F2 = hist("c20_9y_st15")


def bins(g, it, edges, label):
    x = num(g["w_" + it]).to_numpy(float)
    r = g.ret_pct.to_numpy(float)
    print(f"  {label}:")
    for a, b in zip(edges[:-1], edges[1:]):
        m = (x > a) & (x <= b)
        if m.sum():
            print(f"    ({a:>7}, {b:>7}]  n {int(m.sum()):3d}  winners {100 * (r[m] > 0).mean():3.0f}%  mean {r[m].mean():+6.2f}  sum {r[m].sum():+7.1f}  days {g.day[m].nunique()}")
    m = ~np.isfinite(x)
    if m.sum():
        print(f"    missing            n {int(m.sum()):3d}  winners {100 * (r[m] > 0).mean():3.0f}%  mean {r[m].mean():+6.2f}  sum {r[m].sum():+7.1f}")


INF = float("inf")
for it, edges in (("vwap_ext", [-INF, -60, -40, -26, -13, 0, 13, 26, 40, 60, 100, INF]),
                  ("vwap_z", [-INF, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3, INF]),
                  ("reversals60", [-INF, 24, 26, 28, 30, 32, 34, INF]),
                  ("pos_dir", [-INF, 0.2, 0.4, 0.6, 0.8, 0.9, 0.96, INF]),
                  ("give", [-INF, 0.05, 0.1, 0.2, 0.3, 0.5, INF])):
    print(f"\n=== {it} ===")
    bins(yn, it, edges, "discovery, c20_9y normal-day pullbacks")
    bins(F, it, edges, "OUT OF SAMPLE, c20_9x pullbacks (135 sessions before the window)")
    bins(ye, it, edges, "discovery, c20_9y expiry-day breakouts")

print("\n=== thresholds around the lead: w[vwap_ext] < T (normal days) ===")
for T in (-10, -15, -20, -26, -30, -35, -40, -50, -60):
    a = line(F, num(F.w_vwap_ext).to_numpy(float) < T)
    b = line(F2, num(F2.w_vwap_ext).to_numpy(float) < T)
    x = num(yn.w_vwap_ext).to_numpy(float) < T
    r = yn.ret_pct.to_numpy(float)
    print(f"  T {T:4d}: discovery {int(x.sum()):2d} ({int((r[x] > 0).sum())}W) sum {r[x].sum():+6.1f} | OOS c20_9x n {a['n']:3d} win {a['win']:.2f} mean {a['mean']:+5.2f} kept {a['kept_mean']:+5.2f} "
          f"sum {a['sum']:+7.1f} p {a['p_diff']:.3f} h1 {a['h1_mean']:+5.2f} h2 {a['h2_mean']:+5.2f} | st15 n {b['n']:3d} mean {b['mean']:+5.2f} sum {b['sum']:+7.1f} p {b['p_diff']:.3f}")

print("\n=== the out-of-sample lead by quarter: w[vwap_ext] < -26 ===")
F["q"] = F.day.str[:4] + "Q" + ((F.day.str[5:7].astype(int) - 1) // 3 + 1).astype(str)
m = num(F.w_vwap_ext).to_numpy(float) < -26
for q, g in F.groupby("q"):
    mm = m[g.index]
    r = g.ret_pct.to_numpy(float)
    print(f"  {q}: all {len(g):3d} mean {r.mean():+5.2f} | blocked {int(mm.sum()):2d} mean {r[mm].mean() if mm.any() else float('nan'):+6.2f} sum {r[mm].sum():+7.1f} | kept mean {r[~mm].mean():+5.2f}")

print("\n=== is it only a time-of-day effect? w[vwap_ext] < -26 by hour of entry (out of sample) ===")
mo = num(F.w_mins_open).to_numpy(float)
r = F.ret_pct.to_numpy(float)
for a, b in ((0, 60), (60, 120), (120, 180), (180, 240), (240, 400)):
    t = (mo >= a) & (mo < b)
    print(f"  minutes {a:3d}-{b:3d}: all {int(t.sum()):3d} mean {r[t].mean():+5.2f} | blocked {int((t & m).sum()):2d} mean {r[t & m].mean() if (t & m).any() else float('nan'):+6.2f} | kept {int((t & ~m).sum()):3d} mean {r[t & ~m].mean():+5.2f}")

print("\n=== by side (out of sample) ===")
for s in ("CE", "PE"):
    t = (F.side == s).to_numpy()
    print(f"  {s}: all {int(t.sum())} mean {r[t].mean():+5.2f} | blocked {int((t & m).sum())} mean {r[t & m].mean():+6.2f} | kept mean {r[t & ~m].mean():+5.2f}")

print("\n=== exits of the blocked against the kept (out of sample) ===")
print(pd.crosstab(F.why, np.where(m, "blocked", "kept"), normalize="columns").round(2).to_string())
print("peak gain of the trade, median: blocked %.1f%%, kept %.1f%%" % (np.median(F.peak[m]), np.median(F.peak[~m])))
