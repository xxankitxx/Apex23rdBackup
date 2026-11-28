"""where the idea sits in the random-entry null distribution (5 official seeds + 40 extra), found and judged."""
import os, sys, glob
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\kalman_cp"
R = pd.concat([pd.read_csv(os.path.join(V, "res_tests.csv")), pd.read_csv(os.path.join(V, "res_big_tests.csv"))])
R = R.drop_duplicates(["variant", "split", "days_type"])
def comb(g):
    tr = g.trades.fillna(0)
    return pd.Series(dict(trades=tr.sum(), day_sum=g.day_sum.fillna(0).sum(),
                          per_trade=(g.per_trade.fillna(0) * tr).sum() / max(tr.sum(), 1)))
for typs in (("normal",), ("expiry",), ("normal", "expiry")):
    S = R[R.days_type.isin(typs)].groupby(["variant", "split"]).apply(comb).reset_index()
    for sp in ("found", "judged", "window"):
        s = S[S.split == sp].set_index("variant")
        idea = s.loc["idea"]
        for nm, pref in (("official5", ["null_11", "null_23", "null_37", "null_41", "null_53"]), ("all45", None)):
            n = s[s.index.str.startswith("null_")] if pref is None else s.loc[[p for p in pref if p in s.index]]
            out = [f"{'+'.join(typs):14s} {sp:6s} {nm:9s} n={len(n):2d}"]
            for c in ("per_trade", "day_sum"):
                mu, sd = n[c].mean(), n[c].std(ddof=1)
                pct = 100 * (n[c] < idea[c]).mean()
                out.append(f"{c}: idea {idea[c]:7.2f} null mean {mu:7.2f} sd {sd:6.2f} z {(idea[c]-mu)/sd:5.2f} pctile {pct:5.1f}")
            print(" | ".join(out))
