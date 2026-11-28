"""s23: last checks. (1) the window written on the photograph (105 <= mins_open < 255) is the same set of trades as
the clock test used in the scripts; (2) the window as a VETO on lvl_trail_re's own trades (lab.veto_test: the trades
outside it, shuffled within the day); (3) the own-trade record inside / outside the window by day type;
(4) the three headline accounts once more, with the time of the run."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, sod
import ysim
import pandas as pd

base = lab.account()
df = lab.trades()
g = df[df.book == "lvl_trail_re"].copy()
clock = g.trigger_t.fillna(g.t_in).map(lambda ts: 11 * 3600 <= sod(ts) < 13.5 * 3600)
photo = (g.w_mins_open >= 105) & (g.w_mins_open < 255)
print("lvl_trail_re trades:", len(g), "| in the window by the clock:", int(clock.sum()), "| by w_mins_open:", int(photo.sum()), "| disagree:", int((clock != photo).sum()))
allb = df[df.family.isin(["t28", "lvl", "edge"])]
c2 = allb.trigger_t.fillna(allb.t_in).map(lambda ts: 11 * 3600 <= sod(ts) < 13.5 * 3600)
p2 = (allb.w_mins_open >= 105) & (allb.w_mins_open < 255)
print("all t28 / lvl / edge trades:", len(allb), "| disagree:", int((c2 != p2).sum()), "| mins_open missing:", int(allb.w_mins_open.isna().sum()))

print("\nthe window as a veto on lvl_trail_re's own trades (block = trigger outside 11:00-13:30):")
lab.veto_test(lambda r: not (105 <= r["w_mins_open"] < 255), books=["lvl_trail_re"])
g["inwin"] = photo.map({True: "11:00-13:30", False: "outside"})
for (exp, w), gg in g.groupby([g.expiry_day.map({True: "expiry retest", False: "pullback"}), "inwin"]):
    bd = gg.groupby("day").ret_pct.sum()
    print(f"  own trades | {exp:14s} | {w:12s}: {len(gg):3d} trades on {gg.day.nunique()} days, win {gg.win.mean():.2f}, mean {gg.ret_pct.mean():+.2f} %, sum {gg.ret_pct.sum():+.1f}, "
          f"days up {(bd > 0).sum()} down {(bd < 0).sum()}")

print("\nheadline accounts:")
W = lambda trig, t, w, taken: 105 <= w["mins_open"] < 255          # noqa: E731
V = lambda trig, t, w, taken: bool(w["vwap_side_with"]) is True    # noqa: E731
for name, cond in (("lvl_trail_re, photograph window 105 <= mins_open < 255", W), ("lvl_trail_re, vwap_side_with", V), ("lvl_trail_re, no gate", None)):
    resh = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], cond) if cond else None)
    resy, info = ysim.run(["lvl_trail_re"], cond=(lambda trig, t, w, taken, gg, cond=cond: cond(trig, t, w, taken)) if cond else None, base=base)
    print(name)
    print("  holding: ", end=""); ch = lab.compare(resh, base)
    print("  yielding:", end=""); cy = lab.compare(resy, base)
    sh, sy = lab.summary(resh), lab.summary(resy)
    print(f"  holding sum {sh['sum_pct']:+.1f} (W {sh['winners']} L {sh['losers']}, worst {sh['worst_day']:+.1f}, without best day {sh['sum_without_best_day']:+.1f}); "
          f"yielding sum {sy['sum_pct']:+.1f} (W {sy['winners']} L {sy['losers']}, worst {sy['worst_day']:+.1f}, without best day {sy['sum_without_best_day']:+.1f})")
print("baseline", lab.summary(base)["sum_pct"], "| run at", time.strftime("%Y-%m-%d %H:%M:%S"))
