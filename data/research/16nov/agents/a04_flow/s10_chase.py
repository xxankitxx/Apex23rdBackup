"""s10: the one direction with any life in it: "the last five minutes of futures volume were one-way WITH the trade"
(with_vol_share300 high). Not disagreement: over-agreement, i.e. buying after the run.

1. the cut-off swept on the non-c20 books (no c20 trade used), day-clustered, on all their trades and on those more
   than 5 minutes away from any live-pool trigger;
2. is it only the 5-minute price move in disguise? correlation with the move items, and the split inside move terciles;
3. the live account at each cut-off (the veto on all five pool books), and by entry mode;
4. walk-forward: the cut-off chosen from the non-c20 trades of EARLIER days only, applied to the pool on the day.
"""
import os
import time

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import fsim

pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 500)
t0 = time.time()
COLS = ["day", "book", "family", "ret_pct", "rr", "trigger_t", "t_in", "why", "w_with_vol_share300", "w_with_vol_share60", "w_mv300", "w_mv120", "w_mv60",
        "w_fmv300", "w_fmv60", "w_prem_chg5_pct", "w_er60", "w_dir60", "w_mins_open", "w_speed15", "w_vwap_ext", "w_imp_depth", "w_pos_in_range"]
df = pd.read_parquet(os.path.join(lab.HERE, "disc", "trades.parquet"), columns=COLS)
assert set(df.day.unique()) <= set(lab.DISCOVERY)
df = df[~df.family.isin(["account", "raw", "control", "straddle", "apex"])].copy()
df["trig"] = df["trigger_t"].fillna(df["t_in"]).astype(float)
non = df[~df.family.isin(["c20", "c20_twin"])].copy()
live = df[df.book.isin(F.LIVE)]
near = np.full(len(non), np.inf)
for day, g in non.groupby("day"):
    lt = np.sort(live.loc[live.day == day, "trig"].to_numpy())
    x = g["trig"].to_numpy()
    k = np.searchsorted(lt, x)
    near[non.index.get_indexer(g.index)] = np.minimum(np.abs(x - lt[np.clip(k - 1, 0, len(lt) - 1)]), np.abs(x - lt[np.clip(k, 0, len(lt) - 1)]))
non["near"] = near
non["ret_dm"] = non["ret_pct"] - non.groupby(["day", "book"])["ret_pct"].transform("mean")
print(f"non-c20 trades {len(non)}; more than 5 min from a live trigger {int((non.near > 300).sum())}  [{time.time() - t0:.0f}s]")


def day_stat(g, m, min_n=3):
    fl = g[m]
    if len(fl) < 20:
        return None
    sz = fl.groupby("day").size()
    pdm = fl.groupby("day")["ret_dm"].mean()[sz >= min_n]
    if len(pdm) < 5 or pdm.std(ddof=1) == 0:
        return None
    return {"flag": len(fl), "share": round(len(fl) / len(g), 3), "mean": round(fl.ret_pct.mean(), 2), "un_mean": round(g[~m].ret_pct.mean(), 2),
            "wr": round((fl.ret_pct > 0).mean(), 3), "un_wr": round((g[~m].ret_pct > 0).mean(), 3), "dm": round(pdm.mean(), 2),
            "t": round(pdm.mean() / (pdm.std(ddof=1) / np.sqrt(len(pdm))), 2), "neg": f"{int((pdm < 0).sum())}/{len(pdm)}"}


print("\n1. cut-off sweep on the non-c20 books: block when with_vol_share300 > cut")
rows = []
far = non[non.near > 300]
for cut in (0.50, 0.55, 0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.80):
    a = day_stat(non, (non.w_with_vol_share300 > cut).to_numpy())
    b = day_stat(far, (far.w_with_vol_share300 > cut).to_numpy())
    r = {"cut": cut}
    r.update(a or {})
    if b:
        r.update({"far_flag": b["flag"], "far_mean": b["mean"], "far_un": b["un_mean"], "far_wr": b["wr"], "far_un_wr": b["un_wr"], "far_dm": b["dm"], "far_t": b["t"], "far_neg": b["neg"]})
    rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))
print("\n   the same for the last minute: block when with_vol_share60 > cut")
rows = []
for cut in (0.6, 0.7, 0.8, 0.83, 0.9):
    a = day_stat(non, (non.w_with_vol_share60 > cut).to_numpy())
    b = day_stat(far, (far.w_with_vol_share60 > cut).to_numpy())
    r = {"cut": cut}
    r.update(a or {})
    if b:
        r.update({"far_flag": b["flag"], "far_mean": b["mean"], "far_un": b["un_mean"], "far_dm": b["dm"], "far_t": b["t"], "far_neg": b["neg"]})
    rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))
print("\n   by day, non-c20, with_vol_share300 > 0.69: flagged trades, their mean return, the unflagged mean")
m = non.w_with_vol_share300 > 0.69
bd = pd.DataFrame({"flag": non[m].groupby("day").size(), "flag_mean": non[m].groupby("day").ret_pct.mean().round(2),
                   "un_mean": non[~m].groupby("day").ret_pct.mean().round(2), "flag_dm": non[m].groupby("day").ret_dm.mean().round(2)})
print(bd.T.to_string())

print("\n2. is it the price move in disguise?  Spearman correlation of with_vol_share300 with other items (non-c20 trades):")
for c in ("w_mv300", "w_fmv300", "w_mv120", "w_mv60", "w_prem_chg5_pct", "w_with_vol_share60", "w_er60", "w_dir60", "w_speed15", "w_vwap_ext", "w_pos_in_range"):
    q = non[[c, "w_with_vol_share300"]].dropna()
    print(f"   {c[2:]:18s} {q.corr(method='spearman').iloc[0, 1]:+.2f}  (n {len(q)})")
for prox in ("w_mv300", "w_fmv300", "w_prem_chg5_pct"):
    q = non[non[prox].notna()].copy()
    q["terc"] = pd.qcut(q[prox], 3, labels=["low", "mid", "high"])
    print(f"   inside terciles of {prox[2:]} (non-c20): with_vol_share300 > 0.69 flagged against unflagged")
    for tc, g in q.groupby("terc", observed=True):
        s = day_stat(g, (g.w_with_vol_share300 > 0.69).to_numpy())
        print(f"      {tc:4s}: n {len(g)}, {s}")
    print(f"   and the move item itself, top decile of {prox[2:]} flagged: {day_stat(q, (q[prox] > q[prox].quantile(0.9)).to_numpy())}")
    print(f"                              top 20 % flagged: {day_stat(q, (q[prox] > q[prox].quantile(0.8)).to_numpy())}")

print(f"\n3. the live account at each cut-off (veto on all five pool books)  [{time.time() - t0:.0f}s]")
PL = fsim.Pool()
print(f"   simulator copy against lab.account: largest day difference {PL.check():.4f}")
wv = np.array([(p["t"].get("weather_trig") or {}).get("with_vol_share300") for p in PL.P], dtype=object)
wvf = np.array([np.nan if v is None else float(v) for v in wv])
is_y = np.array([p["book"] == "c20_9y" for p in PL.P])
exp = np.array([lab.DISCOVERY[p["day"]] in lab.EXPIRY for p in PL.P])
ry = np.array([p["ret"] for p in PL.P])
for cut in (0.55, 0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.80):
    mk = wvf > cut
    b = ry[mk & is_y]
    ln, res, diff = PL.line(mk, f"   > {cut:.2f}")
    print(f"{ln} | c20_9y blocked {len(b)} ({int((b > 0).sum())} W, sum {b.sum():+.1f}, days {len(set(PL.day_of[mk & is_y]))})")
for cut in (0.63, 0.69):
    for nm, sc in (("expiry days only", exp), ("normal days only", ~exp)):
        mk = (wvf > cut) & sc
        b = ry[mk & is_y]
        ln, res, diff = PL.line(mk, f"   > {cut:.2f} {nm}")
        print(f"{ln} | c20_9y blocked {len(b)} ({int((b > 0).sum())} W, sum {b.sum():+.1f})")
mk = wvf > 0.63
ln, res, diff = PL.line(mk, "   > 0.63")
print("   > 0.63 diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in zip(lab.DISCOVERY, diff)))
mk = wvf > 0.69
ln, res, diff = PL.line(mk, "   > 0.69")
print("   > 0.69 diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in zip(lab.DISCOVERY, diff)))

print("\n4. walk-forward: on each day the cut-off is the LOWEST of (0.60 .. 0.78) whose flagged non-c20 trades of the EARLIER days had a negative\n"
      "   mean (return minus the book's day mean) overall and on at least two thirds of those days; no earlier day or no such cut-off = no veto.")
CUTS = (0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.78)
blocked = np.zeros(PL.n, bool)
chosen = {}
for di, day in enumerate(lab.DISCOVERY):
    prev = non[non.day < day]
    cut_d = None
    if prev.day.nunique() >= 3:
        for cut in CUTS:
            fl = prev[prev.w_with_vol_share300 > cut]
            if len(fl) < 50:
                continue
            pdm = fl.groupby("day").ret_dm.mean()
            if fl.ret_dm.mean() < 0 and (pdm < 0).mean() >= 2 / 3:
                cut_d = cut
                break
    chosen[day] = cut_d
    if cut_d is not None:
        blocked |= (PL.day_of == di) & (wvf > cut_d)
print("   cut-off used by day: " + "  ".join(f"{d[5:]} {c}" for d, c in chosen.items()))
ln, res, diff = PL.line(blocked, "   walk-forward")
print(ln)
print("   diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in zip(lab.DISCOVERY, diff)))
b = ry[blocked & is_y]
print(f"   c20_9y trades blocked {len(b)} ({int((b > 0).sum())} W, {int((b <= 0).sum())} L, sum {b.sum():+.1f}) on {len(set(PL.day_of[blocked & is_y]))} days")
print(f"[{time.time() - t0:.0f}s]")
