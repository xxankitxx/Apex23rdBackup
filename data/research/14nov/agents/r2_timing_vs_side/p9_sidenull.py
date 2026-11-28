"""pass 9 (FOUND labels only): the coin null AT THE SAME TIMING - the er20 timing account with a random side per
minute (300 draws), against which each side rule's result is ranked; and the random-timing null at the same rate."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import p6_simgrid as P
import p3_null
pd.set_option("display.width", 250)
A = P.A
rng = np.random.default_rng(11)
rows = []
for typ in ("normal", "expiry"):
    n = (A.typ == typ).sum()
    for thr in (0.25, 0.3):
        tm = lambda d, thr=thr: d.er20 >= thr
        null = []
        for _ in range(300):
            coin = pd.Series(np.where(rng.random(n) < 0.5, 1.0, -1.0))
            T = P.run(tm, lambda d, c=coin: pd.Series(c.to_numpy(), index=d.index), typ)
            s = P.arena.stats(T, P.DAYS[typ])
            null.append((s["day_sum"], s["per_trade"], s["per_day"]))
        N = np.array(null)
        r = dict(typ=typ, timing=f"er>={thr}", coin_day_sum_med=round(np.median(N[:, 0]), 1), coin_p05=round(np.quantile(N[:, 0], .05), 1),
                 coin_p95=round(np.quantile(N[:, 0], .95), 1), coin_per_trade_med=round(np.median(N[:, 1]), 2), per_day=round(np.median(N[:, 2]), 2))
        for k in ("fade20", "follow20", "fade60", "ivgap_rel", "ivgap_atm_rel", "skew_rel", "vwap_fade", "sis_lead"):
            T = P.run(tm, P.SIDE[k], typ)
            ds = P.arena.stats(T, P.DAYS[typ])["day_sum"]
            r[k] = f"{ds:+.0f} (pct {100 * np.mean(N[:, 0] < ds):.0f})"
        # random timing AND coin at the same trade rate
        nl = p3_null.null_at("found", typ, r["per_day"], reps=200)
        r.update(rand_timing_day_sum_med=nl["day_sum_med"], rand_timing_p95=nl["day_sum_p95"], rand_timing_per_trade=nl["per_trade_med"])
        rows.append(r)
        print(pd.DataFrame([r]).T.to_string(header=False), flush=True)
pd.DataFrame(rows).to_csv(os.path.join(HERE, "p9_sidenull_found.csv"), index=False)
