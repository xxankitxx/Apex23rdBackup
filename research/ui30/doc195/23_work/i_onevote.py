# Are contacts of different options within the same half minute one vote or several? (7.D: "never sum independent chances across eight premiums")
from lib23 import *
K = list(read(DOCS / "195K_AT_CONTACT_25DEC.csv"))
R = []
for r in K:
    up = (r["side"] == "support") == (r["outcome"] == "held")          # the option's price went up from the level
    R.append((r["session"], float(r["level_epoch"]) + float(r["contact_s"]), r["key"], 1 if up == (r["rr"] == "CE") else -1, r["rr"]))   # +1: fits a rising Nifty
R.sort(); D = sorted({r[0] for r in R})
for gap in (5, 30, 120):
    per = []
    for d in D:
        x = [r for r in R if r[0] == d]; s = n = s2 = n2 = 0
        for i in range(len(x)):
            for j in range(i + 1, len(x)):
                if x[j][1] - x[i][1] > gap: break
                if x[i][2] == x[j][2]: continue
                n += 1; s += x[i][3] == x[j][3]
        per.append((s, n))
    per = np.array(per, float); g = np.random.default_rng(23); b = per[g.integers(0, len(per), (10000, len(per)))].sum(1); lo, hi = np.nanpercentile(b[:, 0] / b[:, 1] * 100, [2.5, 97.5])
    print("two different options, contacts within %3d s: %5d pairs, said the same about Nifty in %.0f of 100 (%.0f to %.0f); unrelated would be 50" % (gap, per[:, 1].sum(), per[:, 0].sum() / per[:, 1].sum() * 100, lo, hi))
