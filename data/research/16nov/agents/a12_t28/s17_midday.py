"""s17: the one scenario that came up in every behaviour's own record (s06): the middle of the day, 11:00-13:30.
 1. the live account's own profile by time of day: trades, result, share of the time it is flat.
 2. the whole guest book restricted to triggers 11:00-13:30 (pullback on normal days + retest on expiry days),
    yielding and holding, for three variants; and neighbouring windows to see whether the edges matter.
 3. random-window control: the same book restricted to every other 2.5-hour window."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, is_expiry, sod
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()

print("=== 1. the live account by time of day (13 sessions) ===")
B = [("09:15-11:00", 9.25 * 3600, 11 * 3600), ("11:00-13:30", 11 * 3600, 13.5 * 3600), ("13:30-15:30", 13.5 * 3600, 15.5 * 3600)]
rows = []
for name, a, b in B:
    tr = [t for d in base for t in base[d]["trades"] if a <= sod(t["trigger_t"]) < b]
    held = 0.0
    for d in base:
        for t in base[d]["trades"]:
            s0, s1 = sod(t["trigger_t"]), sod(t["t_out"])
            held += max(0.0, min(s1, b) - max(s0, a))
    byday = {}
    for d in base:
        byday[d] = sum(t["ret_pct"] for t in base[d]["trades"] if a <= sod(t["trigger_t"]) < b)
    rows.append({"window": name, "trades": len(tr), "winners": sum(t["pnl_rs"] > 0 for t in tr), "sum_trade_pct": round(sum(t["ret_pct"] for t in tr), 1),
                 "mean_pct": round(sum(t["ret_pct"] for t in tr) / max(len(tr), 1), 2), "days_up": sum(v > 0 for v in byday.values()), "days_down": sum(v < 0 for v in byday.values()),
                 "days_no_trade": sum(1 for d in base if not any(a <= sod(t["trigger_t"]) < b for t in base[d]["trades"])),
                 "share_of_time_flat": round(1 - held / ((b - a) * len(base)), 2)})
print(pd.DataFrame(rows).to_string(index=False))

print("\n=== 2. the whole guest book in one clock window ===")
WIN = [("all day", 0, 86400), ("11:00-13:30", 11 * 3600, 13.5 * 3600), ("10:30-13:30", 10.5 * 3600, 13.5 * 3600), ("11:00-14:00", 11 * 3600, 14 * 3600),
       ("11:30-13:30", 11.5 * 3600, 13.5 * 3600), ("10:30-14:00", 10.5 * 3600, 14 * 3600), ("09:15-11:00", 0, 11 * 3600), ("13:30-15:30", 13.5 * 3600, 86400)]
COLS = ["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "g_n", "g_days", "g_win", "g_sum", "g_mean", "g_cut", "g_days+", "g_days-", "d_last5", "d_exp", "d_norm"]
ry, rh, det = [], [], {}
for book in ("lvl_trail_re", "t28_dur20", "t28_tt8"):
    for name, a, b in WIN:
        res, info = ysim.run([book], cond=lambda trig, t, w, taken, g, a=a, b=b: a <= sod(trig) < b, base=base)
        r, c = ysim.line(f"{book} | {name}", res, base, info, n_perm=4000)
        ry.append(r); det[r["variant"]] = c
        resh = lab.account(members=lab.LIVE_POOL + [book], admit=gate_for([book], lambda trig, t, w, taken, a=a, b=b: a <= sod(trig) < b))
        x, _ = row(f"{book} | {name}", resh, base, [book], n_perm=4000)
        rh.append(x)
y = pd.DataFrame(ry); h = pd.DataFrame(rh)
print("YIELDING guest:")
print(y[COLS].to_string(index=False))
print("HOLDING guest (the account as it works today):")
print(h[["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "x_n", "x_days", "x_win", "x_ret", "disp_n", "disp_ret", "d_last5", "d_exp", "d_norm"]].to_string(index=False))
y.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s17_midday_yield.csv", index=False)
h.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s17_midday_hold.csv", index=False)
for k in ("lvl_trail_re | 11:00-13:30", "t28_dur20 | 11:00-13:30", "t28_tt8 | 11:00-13:30"):
    print(f"  yield {k:28s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in det[k]["by_day"].items() if abs(v) > 1e-9))
