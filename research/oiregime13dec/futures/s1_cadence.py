"""13 Dec, futures desk, step 1: how good is the futures tape. Prints and writes out_cadence.csv.

Per day from aux_<day>.npz (per second): share of seconds with a futures packet, seconds between changes of the
futures open interest, share of traded quantity that got a sign, top-of-book size against the resting totals, and the
"overnight" step = first OI of the day minus the last OI of the session before (same contract only).
    py -3.13 research/oiregime13dec/futures/s1_cadence.py
"""
import os
import numpy as np
import pandas as pd
import lib

m = lib.load()
rows = []
prev = None
for day in sorted(m.day.unique()):
    a = lib.aux(day)
    f = a["fut"]
    oi = f[:, 6]
    ok = np.isfinite(oi)
    x = oi[ok]
    sec = np.where(ok)[0]
    ch = np.where(np.diff(x) != 0)[0]
    gaps = np.diff(sec[ch + 1]) if len(ch) > 2 else np.array([np.nan])
    ttq = x_t = f[:, 7][np.isfinite(f[:, 7])]
    vol = ttq[-1] - ttq[0]
    sg = float(a["fbuy"].sum() + a["fsell"].sum())
    q = m[m.day == day]
    row = dict(day=day, fexp=q.fexp.iloc[0], sess_left=int(q.sess_left.iloc[0]), pkt_share=float(ok.mean()), oi_changes=len(ch),
               oi_gap_med_s=float(np.nanmedian(gaps)), oi_gap_p90_s=float(np.nanpercentile(gaps, 90)),
               signed_share=sg / vol if vol else np.nan, vol_units=vol, vol_lots=vol / lib.LOT,
               top_bidq=float(np.nanmedian(f[:, 2])), top_askq=float(np.nanmedian(f[:, 4])),
               tbq_med=float(np.nanmedian(f[:, 8])), tsq_med=float(np.nanmedian(f[:, 9])),
               spread_med=float(np.nanmedian(f[:, 3] - f[:, 1])),
               oi_open=x[0], oi_close=x[-1], oi_day_chg=x[-1] - x[0],
               abs_oi_min_chg=float(np.abs(np.diff(q.fut_oi)).sum()))
    row["overnight_step"] = x[0] - prev[1] if prev and prev[0] == row["fexp"] else np.nan
    prev = (row["fexp"], x[-1])
    rows.append(row)
df = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 99)
print(df.round(3).to_string())
print("\nmedians:", df[["pkt_share", "oi_gap_med_s", "oi_gap_p90_s", "signed_share", "top_bidq", "top_askq", "tbq_med", "tsq_med", "spread_med"]].median().round(3).to_dict())
x = df.dropna(subset=["overnight_step"])
print("overnight step (same contract), units: n", len(x), "median", x.overnight_step.median(), "share negative", (x.overnight_step < 0).mean())
print("corr(day OI change, next overnight step):", np.corrcoef(x.overnight_step.values, df.oi_day_chg.shift(1).loc[x.index].values)[0, 1].round(3))
nr = x[x.sess_left > 4]
print("non-roll: n", len(nr), "median step", nr.overnight_step.median(), "median |day chg|", df.oi_day_chg.abs().median())
df.to_csv(os.path.join(lib.HERE, "out_cadence.csv"), index=False)
