"""s17: loose ends.
 1. fade_switch by its own entry kind (FOLLOW / FADE), and six prior-motivated account variants for the busy books
 2. orbfade: the nine trades with a few photograph items (for the record: nine trades cannot carry a condition)
 3. the fade shadow accounts as recorded, day by day (conductor_fd, conductor_fo, conductor_d1, conductor_xs)
 4. the expiry-style switch's history file against the engine's own results on the four recorded expiry days"""
import json

import pandas as pd

import common as C
from common import lab

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
df = lab.trades()
df["daytype"] = df.day.map(C.daytype)

print("1. fade_switch by entry kind")
g = df[df.book == "fade_switch"].copy()
g["kind"] = g.ep_type.astype(str)
print(g.groupby("kind").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: round((s > 0).mean(), 3)), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
print(g.groupby(["kind", "daytype"]).agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("ret_pct", lambda s: round((s > 0).mean(), 3)), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
print("   spread cost: median w_spread_pct", round(g.w_spread_pct.median(), 3), "% of premium; mean trade", round(g.ret_pct.mean(), 2), "%; median hold", g.hold_s.median(), "s")
nv = 0
for label, books, f in [
    ("fade_switch FADE kind only", ["fade_switch"], lambda w, t, trig, taken: t.get("ep_type") == "FADE"),
    ("fade_switch FOLLOW kind only", ["fade_switch"], lambda w, t, trig, taken: t.get("ep_type") == "FOLLOW"),
    ("fade_switch 09:45-11:30 only", ["fade_switch"], lambda w, t, trig, taken: 30 <= C.mins_open(trig) < 135),
    ("fade_switch 09:45-11:30 and idle>=30", ["fade_switch"], lambda w, t, trig, taken: 30 <= C.mins_open(trig) < 135 and C.idle_min(w, trig, taken) >= 30),
    ("fade_switch normal days only", ["fade_switch"], lambda w, t, trig, taken: not w["expiry_day"]),
    ("premium_momentum 09:15-10:30 only", ["premium_momentum"], lambda w, t, trig, taken: C.mins_open(trig) < 75),
    ("straddle_spike before 13:00 only", ["straddle_spike"], lambda w, t, trig, taken: C.mins_open(trig) < 225),
]:
    C.acct(label, books, f)
    nv += 1
print("variants:", nv)

print("\n2. orbfade, the nine trades")
o = df[df.book == "orbfade"].sort_values("day")
cols = ["day", "daytype", "time_in", "rr", "ret_pct", "peak_pts", "w_mins_open", "w_er_day", "w_gap_pts", "w_range_now", "w_vix", "w_day_move", "w_pos_dir",
        "w_vwap_ext", "w_regime", "w_fut_buildup", "w_prem_chg5_pct", "w_iv_vs_med", "w_breadth_dir", "w_range_vs_strad"]
print(o[cols].round(2).to_string(index=False))

print("\n3. the shadow accounts as recorded, day result (compounded from their own trades), against the live account")
B = lab.books_by_day()
rows = []
for d in lab.DISCOVERY:
    r = {"day": d[5:], "type": C.daytype(d)}
    for a in ["conductor", "conductor_fd", "conductor_fo", "conductor_d1", "conductor_xs"]:
        tr = (B[d].get(a) or {}).get("trades") or []
        cap = 100000.0
        for t in sorted(tr, key=lambda t: t["t_in"]):
            cap += float(t["pnl_rs"])
        r[a] = round(100 * (cap / 100000.0 - 1), 1)
        r[a + "_n"] = len(tr)
    rows.append(r)
R = pd.DataFrame(rows)
print(R.to_string(index=False))
print("   sums:", {a: round(R[a].sum(), 1) for a in ["conductor", "conductor_fd", "conductor_fo", "conductor_d1", "conductor_xs"]})
print("   lab.account baseline by day:", {d[5:]: round(C.base()[d]["ret_day_pct"], 1) for d in lab.DISCOVERY})

print("\n4. expiry-style switch history (data/learning/expiry_switch.json) against the engine on the recorded expiry days")
x = json.load(open(r"D:\ApexOptions\data\learning\expiry_switch.json", encoding="utf-8"))
base = C.base()
for d in sorted(lab.EXPIRY):
    f3 = (B[d].get("fade3x") or {}).get("trades") or []
    cap = 1.0
    for t in f3:
        cap *= 1 + t["ret_pct"] / 100.0
    print(f"   {d}: file champ {x[d]['champ']:+7.1f} fade {x[d]['fade']:+6.1f} ({x[d]['src']}) | engine live account {base[d]['ret_day_pct']:+7.1f}, "
          f"engine fade3x {100 * (cap - 1):+6.1f} ({len(f3)} trades)")
ks = sorted(k for k in x if k < "2026-11-17")[-6:]
print("   the six expiry days before 17 Nov in the file:", ks)
print(f"   file: champ {sum(x[k]['champ'] for k in ks):+.1f}, fade {sum(x[k]['fade'] for k in ks):+.1f}  -> the switch trades the "
      f"{'champion' if sum(x[k]['champ'] for k in ks) >= sum(x[k]['fade'] for k in ks) else 'FADES'} on 17 Nov")
eng_c = {d: base[d]["ret_day_pct"] for d in lab.EXPIRY}
alt_c = sum(eng_c.get(k, x[k]["champ"]) for k in ks)
print(f"   with the engine's live-account result on the four recorded days instead: champ {alt_c:+.1f}, fade {sum(x[k]['fade'] for k in ks):+.1f}")
