"""s12: (1) the flow picture of the 16 Nov losing trade against c20_9y's 88 trades: where each item sat, which of the
44 natural "flow disagrees" conditions it tripped, and what the trades that tripped the same condition did before.
(2) faults in the flow measurements themselves: values outside their possible range, frozen or quantised items.
"""
import os

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import s03_hypotheses as S3

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)
RY = F.rows("c20_9y")
FY = F.frame(RY)
today = [(d, b, t) for d, b, t in RY if d == "2026-11-16"]
assert len(today) == 1
t16 = today[0][2]
w16 = t16["weather_trig"]
print(f"16 Nov trade: {t16.get('time_in')} {t16.get('rr')} {t16.get('strike')} entry {t16.get('entry')} ret {t16.get('ret_pct')} reason {t16.get('reason')}")
prior = [r for r in RY if r[0] < "2026-11-16"]
FP = F.frame(prior)
print("\n1a. each flow item on the 16 Nov trade and its percentile among the 87 earlier c20_9y trades (winners' median, losers' median):")
rows = []
for it in F.ITEMS:
    v = w16.get(it)
    xs = [(r[2].get("weather_trig") or {}).get(it) for r in prior]
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        arr = np.array([np.nan if (x is None or isinstance(x, (str, bool))) else float(x) for x in xs])
        ok = np.isfinite(arr)
        pct = float((arr[ok] < v).mean())
        win = FP.ret_pct.to_numpy() > 0
        rows.append({"item": it, "value": v, "pctile": round(pct, 2), "win_med": round(float(np.median(arr[ok & win])), 4), "loss_med": round(float(np.median(arr[ok & ~win])), 4)})
    else:
        rows.append({"item": it, "value": v})
print(pd.DataFrame(rows).to_string(index=False))

print("\n1b. the natural 'flow disagrees' conditions the 16 Nov trade tripped, and what the EARLIER trades that tripped them did:")
n_trip = 0
for name, blk, mir in S3.H:
    try:
        hit = bool(blk(w16, t16))
    except (KeyError, TypeError):
        hit = False
    if not hit:
        continue
    n_trip += 1
    m = F.mask(blk, prior)
    r = FP.ret_pct.to_numpy()[m]
    print(f"   {name:28s}: earlier trades tripping it {int(m.sum())} of 87, winners {int((r > 0).sum())}, sum {r.sum():+.1f} %, mean {r.mean():+.2f} %")
print(f"   tripped {n_trip} of 44.  For comparison, how many of the 44 each earlier trade tripped:")
cnt = np.zeros(len(prior), int)
for name, blk, mir in S3.H:
    cnt += F.mask(blk, prior)
r = FP.ret_pct.to_numpy()
print(f"   winners: median {np.median(cnt[r > 0]):.0f} (mean {cnt[r > 0].mean():.1f});  losers: median {np.median(cnt[r <= 0]):.0f} (mean {cnt[r <= 0].mean():.1f});  "
      f"correlation of the count with the return {np.corrcoef(cnt, r)[0, 1]:+.3f}")
for lo, hi in ((0, 12), (13, 16), (17, 20), (21, 44)):
    sel = (cnt >= lo) & (cnt <= hi)
    if sel.any():
        print(f"      {lo:2d}-{hi:2d} conditions tripped: {int(sel.sum())} trades, winners {int((r[sel] > 0).sum())}, mean {r[sel].mean():+.2f} %")

print("\n2. measurement faults (all books, all 13 sessions):")
cols = ["day", "book", "family"] + ["w_" + i for i in F.ITEMS]
df = pd.read_parquet(os.path.join(lab.HERE, "disc", "trades.parquet"), columns=cols)
df = df[~df.family.isin(["account", "raw"])]
n = len(df)
for it, lo, hi in (("cp_vol_tilt60", 0.0, 1.0), ("with_vol_share60", 0.0, 1.0), ("with_vol_share300", 0.0, 1.0), ("own_oi_share", 0.0, 1.0),
                   ("fut_imb_q", -1.0, 1.0), ("fut_imb_o", -1.0, 1.0), ("agg_net", -1.0, 1.0), ("opt_book_imb", -1.0, 1.0), ("fut_lead", -1.0, 1.0)):
    x = df["w_" + it]
    bad = ((x < lo) | (x > hi)).sum()
    print(f"   {it:18s} possible range [{lo}, {hi}]: outside on {int(bad)} of {int(x.notna().sum())} trades ({100 * bad / max(x.notna().sum(), 1):.1f} %); min {x.min():.3f}, max {x.max():.3f}")
for it in ("fut_oi_chg5", "fut_oi_chg30", "oi_own_chg5", "oi_other_chg5", "oi_net_help5", "pcr_chg30", "fut_imb_t_chg30", "opt_imb_chg30", "fut_lead", "opt_lead", "kyle_lambda"):
    x = df["w_" + it].dropna()
    print(f"   {it:18s} exactly zero on {100 * (x == 0).mean():.1f} % of {len(x)} trades; missing on {100 * (1 - len(x) / n):.1f} %; 1 %..99 % {x.quantile(.01):.4g}..{x.quantile(.99):.4g}, max |x| {x.abs().max():.4g}")
x = df["w_fut_oi_chg30"].dropna()
print(f"   fut_oi_chg30 above 1,000,000 contracts (a jump no 30 minutes produce): {int((x.abs() > 1e6).sum())} trades on days {sorted(df.loc[df.w_fut_oi_chg30.abs() > 1e6, 'day'].unique())}")
for it in ("rest_with_rs", "rest_opp_rs"):
    x = df["w_" + it].dropna()
    top = x.round(-4).value_counts().head(3)
    print(f"   {it}: median {x.median():,.0f}; share at or under Rs 20 lakh (about one lot at the touch) {100 * (x <= 2.0e6).mean():.0f} %; most common values {dict(top)}")
vc = df["w_fut_buildup_with"].astype("boolean").value_counts(dropna=False)
print(f"   fut_buildup_with: {dict(vc)}")
for fam, g in df.groupby("family"):
    b = g["w_fut_buildup_with"].astype("boolean")
    print(f"      {fam:10s} share of entries with fut_buildup_with False: {100 * (b == False).mean():.0f} %  (n {len(g)})")  # noqa: E712
print("   fut_opp_q classes:", dict(df["w_fut_opp_q"].value_counts(dropna=False)))
print("   by-day share of trades with agg_net exactly +1 or -1 (all volume on one side of a mid-tick rule):", round(float((df.w_agg_net.abs() >= 0.999).mean()), 3))
