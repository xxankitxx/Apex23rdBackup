"""13 Dec, writer angle: EXPLORATORY follow-ups run AFTER the held-back days had been looked at. Nothing here is a
confirmed result; each is marked exploratory in findings.md.   py -3.13 research/oiregime13dec/writer/s7_explore.py -> out_s7.txt
 1. wall rolls split four ways (call/put wall, rolled up/down): raw move_30 after, per sample.
 2. who was the aggressor while near call OI rose and put OI did not (regime CALL_CTRL)? signed option volume, whole tape.
 3. reject / break shares at walls after defence and after capitulation, both samples pooled (37 days).
 4. the long episodes of each day (for the dated list).
"""
import numpy as np, pandas as pd
from common import *
out = open(os.path.join(HERE, "out_s7.txt"), "w", encoding="utf-8")
def P(*a):
    print(*a); print(*a, file=out)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.float_format", lambda v: f"{v:,.2f}")
P("== 1. wall rolls, four ways: raw move_30 after the roll (index points; + = index up) ==")
for w in ("disc", "held"):
    r = pd.read_csv(os.path.join(HERE, f"rolls_{w}.csv")); r["raw30"] = r["dir"] * r.after_30; r["raw_before"] = r["dir"] * r.before
    for (sd, dr), g in r.groupby(["side", "dir"]):
        P(f"  {w} {sd}-wall rolled {'UP  ' if dr > 0 else 'DOWN'} ev {len(g):3d}  before30 {g.raw_before.mean():+6.1f} | after30 " + fmt(day_stat(g.groupby('day').raw30.mean()), " pts"))
P("\n== 2. aggressor share of call volume, 30-minute sums, by regime (buy - sell)/(buy + sell); + = buyers lifting offers ==")
lab = pd.read_parquet(os.path.join(HERE, "labels.parquet"))
m = pd.read_parquet(os.path.join(os.path.dirname(HERE), "out", "minute.parquet"), columns=["day", "minute", "buy_call", "sell_call", "buy_put", "sell_put", "after_gap"]).reset_index(drop=True)
for c in ("buy_call", "sell_call", "buy_put", "sell_put"):
    m[c + "30"] = m.groupby("day")[c].transform(lambda v: v.rolling(30, min_periods=30).sum())
m["agg_c"] = (m.buy_call30 - m.sell_call30) / (m.buy_call30 + m.sell_call30); m["agg_p"] = (m.buy_put30 - m.sell_put30) / (m.buy_put30 + m.sell_put30)
z = lab.merge(m[["day", "minute", "agg_c", "agg_p"]], on=["day", "minute"]); z = z[(z.minute % 15 == 0) & (z.minute >= 45) & ~z.after_gap]
z["past30"] = z.F - lab.groupby("day").F.shift(30).reindex(z.index)
for w in ("disc", "held"):
    zz = split(z, w); base = zz.groupby("day")[["agg_c", "agg_p"]].transform("mean")
    P(f"  -- {w}")
    for r, g in zz.groupby("regime"):
        if len(g) < 10: continue
        P(f"  {r:10s} rows {len(g):4d} days {g.day.nunique():2d}  call aggressor {g.agg_c.mean():+.3f} (minus day avg {(g.agg_c - base.agg_c[g.index]).mean():+.3f})  put aggressor {g.agg_p.mean():+.3f} (minus day avg {(g.agg_p - base.agg_p[g.index]).mean():+.3f})  past30 move {g.past30.mean():+6.1f}")
P("\n== 3. walls, 37 days pooled: result within 60 minutes by what the wall's OI did at the touch ==")
ev = pd.read_parquet(os.path.join(HERE, "events.parquet")); ev["cls"] = np.where(ev.doi_rel > 0.02, "defence", np.where(ev.doi_rel < -0.02, "capitulation", "flat"))
e = ev[(ev["rank"] <= 3) & ev.full60]
for lab_, g0 in (("all days", e), ("normal", e[~e.expiry_day]), ("expiry", e[e.expiry_day])):
    t = g0.groupby("cls").result.value_counts().unstack().fillna(0).astype(int); t["n"] = t.sum(1); t["days"] = g0.groupby("cls").day.nunique()
    P(f"  {lab_}:"); P("   " + t.to_string().replace("\n", "\n   "))
P("  rupees of premium written in the 15 minutes at wall DEFENCE events (crore): " + ev[(ev["rank"] <= 3) & (ev.cls == "defence")].rupees.div(1e7).describe(percentiles=[.25, .5, .75]).round(2).to_string().replace("\n", " | "))
P("  by result (defence at walls, crore median): " + str(ev[(ev["rank"] <= 3) & (ev.cls == "defence") & ev.full60].groupby("result").rupees.median().div(1e7).round(2).to_dict()))
P("\n== 4. every episode of 45 minutes or longer (all 37 days) ==")
o = pd.read_csv(os.path.join(HERE, "onsets.csv"))
P(o[o.dur >= 45][["day", "onset", "regime", "dur", "F_on", "during", "fl_c_cr", "fl_p_cr", "S_c", "S_p", "uw_c_cr", "uw_p_cr", "move_30", "move_60", "expiry_day"]].to_string(index=False))
out.close()
