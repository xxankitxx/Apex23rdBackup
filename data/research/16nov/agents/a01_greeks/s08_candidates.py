"""s08: the candidates that came out of s04/s07, attacked.

A  expiry day and the option's own IV fell by 0.5 vol points or more in the last five minutes   (dte == 0 and opt_iv_chg5 <= -0.5)
B  the +10 % target needs 85 % or more of the last 15 minutes' range                            (m_x10_rng15 >= 0.85)
C  the last 15 minutes' range is 35 points or less                                              (range15 <= 35)
D  the premium's own 5-minute volatility is in its lowest quarter                               (prem_rv5 <= 1.34)

For each: the blocked trades one by one (c20_9y), a threshold sweep (is the effect monotonic?), leave-one-day-out,
the same veto on every book of the family (same entries, different exits: does it survive a change of exit?), and on
the other families (different entries).
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
d = gk.load()
y = d[d.book == "c20_9y"].reset_index(drop=True)
ns = gk.namespace(y)
CAND = {"A": "(dte == 0) & (opt_iv_chg5 <= -0.5)", "B": "m_x10_rng15 >= 0.85", "C": "range15 <= 35", "D": "prem_rv5 <= 1.34"}
SWEEP = {"A": ["(dte == 0) & (opt_iv_chg5 <= %s)" % t for t in (-0.2, -0.3, -0.4, -0.5, -0.6, -0.75, -1.0, -1.5)],
         "B": ["m_x10_rng15 >= %s" % t for t in (0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 1.0, 1.1)],
         "C": ["range15 <= %s" % t for t in (25, 30, 35, 40, 45, 50)],
         "D": ["prem_rv5 <= %s" % t for t in (0.9, 1.1, 1.34, 1.6, 2.0, 2.5)]}

for k, e in CAND.items():
    m = gk.block_mask(y, e, ns)
    st = gk.veto_stats(y, m)
    print(f"\n################ {k}: {e}\n{st}")
    b = y[m]
    print(b[["day", "time_in", "rr", "strike", "entry", "ret_pct", "reason", "hold_s", "peak_pts", "w_dte", "w_opt_iv_chg5", "w_range15",
             "m_x10_rng15", "w_prem_rv5", "w_mins_open"]].to_string(index=False))
    print("by day:", {dd: (int(len(g)), int((g.ret_pct > 0).sum()), round(float(g.ret_pct.sum()), 1)) for dd, g in b.groupby("day")})
    print("threshold sweep (n / days / winners / mean / z / p):")
    for s in SWEEP[k]:
        t = gk.veto_stats(y, gk.block_mask(y, s, ns), n_perm=3000)
        print(f"   {s:42s} {t['n']:3d} / {t['days']:2d} / {t['winners']:2d} / {t['mean']:+6.2f} / {t['z']:+5.2f} / {t['p']:.3f}")
    print("leave one day out (z of the veto without that day):")
    outs = []
    for dd in sorted(set(y.day[m])):
        keep = (y.day != dd).values
        t = gk.veto_stats(y[keep], m[keep], n_perm=2000)
        outs.append(f"{dd[5:]} {t['z']:+.2f}")
    print("   " + "  ".join(outs))
    print("the same veto on each book of the family (n / winners / mean % / kept mean % / p):")
    for bk in gk.C20 + gk.TWINS[:5] + gk.OLD + ["conductor"]:
        g = d[d.book == bk].reset_index(drop=True)
        t = gk.veto_stats(g, gk.block_mask(g, e), n_perm=3000)
        print(f"   {bk:12s} {t['n']:3d} / {t['winners']:2d} / {t['mean']:+6.2f} / {t['kept_mean']:+6.2f} / {t['p']:.3f}")

# other families, per family, with the candidate's own day restriction
fam = d[~d.family.isin(["account", "c20", "c20_twin", "raw", "apex", "control", "straddle"])].reset_index(drop=True)
nsf = gk.namespace(fam)
print("\n################ other families (different entry signals)")
rows = []
for k, e in CAND.items():
    m_all = gk.block_mask(fam, e, nsf)
    scope = (fam.exp.values if k == "A" else np.ones(len(fam), bool))
    for f in list(sorted(fam.family.unique())) + ["ALL OTHER"]:
        sel = scope & ((fam.family.values == f) if f != "ALL OTHER" else True)
        m = m_all & sel
        if m.sum() < 15:
            continue
        ret, days = fam.ret_pct.values, fam.day.values
        lo = hi = 0
        for dd in np.unique(days[sel]):
            ix = sel & (days == dd)
            if (m & ix).sum() >= 3 and (~m & ix).sum() >= 3:
                if ret[m & ix].mean() < ret[~m & ix].mean():
                    lo += 1
                else:
                    hi += 1
        rows.append({"cand": k, "family": f, "in_scope": int(sel.sum()), "blocked": int(m.sum()), "blk_win": round(float((ret[m] > 0).mean()), 3),
                     "kept_win": round(float((ret[sel & ~m] > 0).mean()), 3), "blk_mean": round(float(ret[m].mean()), 2),
                     "kept_mean": round(float(ret[sel & ~m].mean()), 2), "days_blocked_worse": lo, "days_blocked_better": hi})
print(pd.DataFrame(rows).to_string(index=False))
