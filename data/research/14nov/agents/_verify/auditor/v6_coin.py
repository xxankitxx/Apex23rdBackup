"""analytic coin-side null at the idea's own entry second (one trade a day, so a day's return is the trade's return):
each day the null takes the idea's trade or its flip with p = 0.5. Also margins vs the uniform-time null in sd units."""
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
I = pd.read_parquet(os.path.join(HERE, "v1_tr_idea.parquet"))[["day", "split", "typ", "ret"]]
F = pd.read_parquet(os.path.join(HERE, "v1_tr_flip.parquet"))[["day", "ret"]].rename(columns={"ret": "fret"})
m = I.merge(F, on="day", how="inner")
rng = np.random.default_rng(5)
for (sp, typ), g in m.groupby(["split", "typ"]):
    a, b = g.ret.to_numpy(), g.fret.to_numpy()
    sims = np.where(rng.random((20000, len(a))) < 0.5, a, b).sum(1)
    print(f"{sp:6s} {typ:6s} n={len(a):3d} idea {a.sum():7.1f} flip {b.sum():7.1f} coin-null mean {sims.mean():7.1f} sd {sims.std():6.1f} "
          f"z {(a.sum() - sims.mean()) / sims.std():5.2f} p(null>=idea) {(sims >= a.sum()).mean():.3f}")
R = pd.read_csv(os.path.join(HERE, "v2_res.csv"))
N = R[R.run.isin(["n11", "n23", "n37", "n41", "n53"])].groupby(["split", "days"]).agg(pt=("per_trade", "mean"), pts=("per_trade", "std"),
                                                                                 ds=("day_sum", "mean"), dss=("day_sum", "std"))
I2 = R[R.run == "idea"].set_index(["split", "days"])
print("\nmargin vs uniform-time null (primary 5 seeds), in null-sd units")
for k, r in I2.iterrows():
    n = N.loc[k]
    print(k, f"per_trade {r.per_trade:+.2f} vs {n.pt:+.2f} (z {(r.per_trade - n.pt) / n.pts:+.2f})  day_sum {r.day_sum:+.1f} vs {n.ds:+.1f} (z {(r.day_sum - n.ds) / n.dss:+.2f})")
