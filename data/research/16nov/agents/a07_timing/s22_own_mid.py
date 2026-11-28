"""s22: the candidates' OWN trades inside 10:15-13:30, day by day (every own trade, whether or not the account could
take it): is the window's result spread over the days or made by one or two?  Sign-flip p of the day sums."""
import sys, random
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
df = lab.trades()
for b in ("t28_fill", "spot_pb45", "c20_9y", "random_entry"):
    g = df[(df.book == b) & (df.w_mins_open >= 60) & (df.w_mins_open < 255)]
    ds = g.groupby("day").ret_pct.agg(["size", "sum"]).reindex(lab.DISCOVERY).fillna(0)
    v = ds["sum"].to_numpy()
    rnd = random.Random(7); m = abs(v.mean())
    p = sum(1 for _ in range(20000) if abs(np.mean([x if rnd.random() < 0.5 else -x for x in v])) >= m - 1e-12) / 20000
    t = g.ret_pct.mean() / (g.ret_pct.std(ddof=1) / np.sqrt(len(g)))
    print(f"{b:13s} own trades 10:15-13:30: n {len(g)}, winners {100 * (g.ret_pct > 0).mean():.0f} %, mean {g.ret_pct.mean():+.2f} % (trade t {t:+.2f}), days up {int((v > 0).sum())}/13, "
          f"sum {v.sum():+.1f}, from 3 Nov {ds['sum'][ds.index >= '2026-11-03'].sum():+.1f} ({int((ds['sum'][ds.index >= '2026-11-03'] > 0).sum())}/8 days up), day sign-flip p {p:.3f}")
    print("      " + "  ".join(f"{d[5:]} {int(n)}:{s:+.0f}" for d, (n, s) in zip(ds.index, ds.to_numpy())))
