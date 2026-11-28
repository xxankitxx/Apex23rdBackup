"""s08: discovery on the INDEPENDENT population, then one confirmation on the live family.

Stage 1 (discovery, no c20 trade is looked at): the 14,308 trades of the non-c20 books. For every flow item, flag the
trades in its lowest 10 % / 20 % and highest 20 % / 10 % (cut-offs from the non-c20 trades themselves). Score: each
trade's return minus the mean return of the same book on the same day; the mean of that over the flagged trades of a
day; then the mean over the days, its t-statistic and the number of days it is negative. A second pass drops every
non-c20 trade whose trigger is within 5 minutes of a live-pool (c20) trigger, so that the discovery trades do not even
share the moments of the trades the veto will be applied to.

Stage 2 (confirmation): the cut-offs that stage 1 marks as loser-tails (t <= -3.05, i.e. p < 0.01 two-sided with 12
d.f., on both passes) are applied to c20_9y as a veto: blocked trades, winners, sum, shuffle p.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F

pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 500)
t0 = time.time()
df = F.data()
df = df[~df.family.isin(["account", "raw", "control", "straddle", "apex"])].copy()
ITEMS = F.NUM + F.DERIVED
trig = df["trigger_t"].fillna(df["t_in"]).to_numpy(float)
df["trig"] = trig
non = df[~df.family.isin(["c20", "c20_twin"])].copy()
live = df[df.book.isin(F.LIVE)]
# distance (s) from each non-c20 trade to the nearest live-pool trigger on the same day
near = np.full(len(non), np.inf)
for day, g in non.groupby("day"):
    lt = np.sort(live.loc[live.day == day, "trig"].to_numpy())
    if len(lt) == 0:
        continue
    x = g["trig"].to_numpy()
    k = np.searchsorted(lt, x)
    lo = np.abs(x - lt[np.clip(k - 1, 0, len(lt) - 1)])
    hi = np.abs(x - lt[np.clip(k, 0, len(lt) - 1)])
    near[non.index.get_indexer(g.index)] = np.minimum(lo, hi)
non["near_live_s"] = near
non["ret_dm"] = non["ret_pct"] - non.groupby(["day", "book"])["ret_pct"].transform("mean")
far = non[non.near_live_s > 300]
print(f"non-c20 trades {len(non)}; of them more than 5 min from any live-pool trigger: {len(far)}  ({far.day.nunique()} days)")


def day_stat(g, m):
    fl = g[m]
    if len(fl) < 30:
        return None
    sz = fl.groupby("day").size()
    pdm = fl.groupby("day")["ret_dm"].mean()[sz >= 3]
    if len(pdm) < 6 or pdm.std(ddof=1) == 0:
        return None
    return {"flag": len(fl), "mean": round(fl.ret_pct.mean(), 2), "un_mean": round(g[~m].ret_pct.mean(), 2), "wr": round((fl.ret_pct > 0).mean(), 3),
            "un_wr": round((g[~m].ret_pct > 0).mean(), 3), "dm": round(pdm.mean(), 2), "t": round(pdm.mean() / (pdm.std(ddof=1) / np.sqrt(len(pdm))), 2),
            "neg": f"{int((pdm < 0).sum())}/{len(pdm)}"}


rows = []
for it in ITEMS:
    c = "w_" + it
    x = non[c]
    for q, side in ((0.10, "<"), (0.20, "<"), (0.80, ">"), (0.90, ">")):
        thr = float(x.quantile(q))
        m = (x < thr) if side == "<" else (x > thr)
        m = m.fillna(False)
        a = day_stat(non, m.to_numpy())
        b = day_stat(far, m[far.index].to_numpy())
        if a is None:
            continue
        r = {"item": it, "side": side, "q": q, "thr": thr}
        r.update(a)
        if b:
            r.update({"far_flag": b["flag"], "far_mean": b["mean"], "far_un": b["un_mean"], "far_dm": b["dm"], "far_t": b["t"], "far_neg": b["neg"]})
        rows.append(r)
T = pd.DataFrame(rows)
T.to_csv("s08_tails.csv", index=False)
print(f"[{time.time() - t0:.0f}s] tails tested: {len(T)};  t <= -3.05: {int((T.t <= -3.05).sum())}, t >= 3.05: {int((T.t >= 3.05).sum())} "
      f"(chance expects about {0.005 * len(T):.1f} each);  |t| > 2.18: {int((T.t.abs() > 2.18).sum())} (chance {0.05 * len(T):.1f})")
print("\nthe 25 most negative tails (flagged trades do WORSE than the same book's other trades of the day):")
print(T.sort_values("t").head(25).to_string(index=False))
print("\nthe 12 most positive tails:")
print(T.sort_values("t", ascending=False).head(12).to_string(index=False))

# ── stage 2: the loser-tails of stage 1 on c20_9y ────────────────────────────────────────────────────────────────────
sel = T[(T.t <= -3.05) & (T.far_t <= -2.18)].sort_values("t")
print(f"\nstage 1 loser-tails (t <= -3.05 on all non-c20 trades and far_t <= -2.18 away from the live triggers): {len(sel)}")
y = F.book("c20_9y", df)
for _, r in sel.iterrows():
    c = "w_" + r["item"]
    m = (y[c] < r["thr"]) if r["side"] == "<" else (y[c] > r["thr"])
    s = F.veto_stats(y, m.fillna(False).to_numpy())
    print(f"  {r['item']} {r['side']} {r['thr']:.6g}: non-c20 flagged {int(r['flag'])} mean {r['mean']:+.2f} vs {r['un_mean']:+.2f}, t {r['t']}, days negative {r['neg']} | "
          f"c20_9y blocks {s['blk']} ({s['blk_w']} W, {s['blk_l']} L, sum {s['blk_sum']:+.1f}) on {s['days']} days, shuffle p {s['p']:.3f}")
