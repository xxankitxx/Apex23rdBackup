"""s13: the scenario-gated admissions, in the account. Each line is one variant; the count of lines is the honest
count of gated variants tried in this script.
 Part 1  the spot pullback on normal days (lvl_trail_re as the base book, t28_dur20 and t28_tt8 as variants)
 Part 2  the expiry-day retest (lvl_trail_re)
 Part 3  the filler (t28_fill, filler trades only)
Each gate is run as a YIELDING guest (ysim) and, for comparison, as a HOLDING guest (lab.account as it is today)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, row, is_expiry, sod, idle_s
import ysim
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()
H11, H1330 = 11 * 3600, 13.5 * 3600


def idle_min(trig, taken):
    return (float(trig) - float(taken[-1]["t_out"])) / 60.0 if taken else (sod(trig) - 33300) / 60.0


PB = lambda t: t.get("ep_type") == "SPOT-PULLBACK"            # noqa: E731
FILL = lambda t: t.get("ep_type") == "SPOT-RETEST-FILL"       # noqa: E731
EXP = lambda t: is_expiry(t) and t.get("ep_type") == "SPOT-RETEST"   # noqa: E731
G = {  # name: (kind selector, extra condition on (trig, t, w, taken))
    "pullback | all": (PB, lambda trig, t, w, taken: True),
    "pullback | 11:00-13:30": (PB, lambda trig, t, w, taken: H11 <= sod(trig) < H1330),
    "pullback | before 13:30": (PB, lambda trig, t, w, taken: sod(trig) < H1330),
    "pullback | from 11:00": (PB, lambda trig, t, w, taken: sod(trig) >= H11),
    "pullback | account idle >= 15 min": (PB, lambda trig, t, w, taken: idle_min(trig, taken) >= 15),
    "pullback | not DIRECTIONAL": (PB, lambda trig, t, w, taken: w["regime"] != "DIRECTIONAL"),
    "pullback | er_day < 0.10": (PB, lambda trig, t, w, taken: w["er_day"] < 0.10),
    "expiry retest | all": (EXP, lambda trig, t, w, taken: True),
    "expiry retest | 11:00-13:30": (EXP, lambda trig, t, w, taken: H11 <= sod(trig) < H1330),
    "expiry retest | from 11:00": (EXP, lambda trig, t, w, taken: sod(trig) >= H11),
    "expiry retest | rv_ratio < 1": (EXP, lambda trig, t, w, taken: w["rv_ratio"] < 1.0),
    "expiry retest | er_day < 0.10": (EXP, lambda trig, t, w, taken: w["er_day"] < 0.10),
    "expiry retest | account idle < 15 min": (EXP, lambda trig, t, w, taken: idle_min(trig, taken) < 15),
    "filler | all": (FILL, lambda trig, t, w, taken: True),
    "filler | from 11:00": (FILL, lambda trig, t, w, taken: sod(trig) >= H11),
    "filler | account idle >= 15 min": (FILL, lambda trig, t, w, taken: idle_min(trig, taken) >= 15),
    "filler | er_day < 0.10": (FILL, lambda trig, t, w, taken: w["er_day"] < 0.10),
    "filler | straddle not DECAYING": (FILL, lambda trig, t, w, taken: w["strad_state"] != "DECAYING"),
    "filler | not DIRECTIONAL": (FILL, lambda trig, t, w, taken: w["regime"] != "DIRECTIONAL"),
}
PLAN = [("lvl_trail_re", [k for k in G if k.startswith("pullback") or k.startswith("expiry")]),
        ("t28_dur20", [k for k in G if k.startswith("pullback")]),
        ("t28_tt8", [k for k in G if k.startswith("pullback")]),
        ("t28_fill", [k for k in G if k.startswith("filler")])]
COLS = ["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "g_n", "g_days", "g_win", "g_sum", "g_mean", "g_cut", "g_days+", "g_days-", "d_last5"]
rows_y, rows_h, det = [], [], {}
n = 0
for book, gates in PLAN:
    for gname in gates:
        kind, extra = G[gname]
        cy = (lambda trig, t, w, taken, g, kind=kind, extra=extra: kind(t) and extra(trig, t, w, taken))
        res, info = ysim.run([book], cond=cy, base=base)
        r, c = ysim.line(f"{book} | {gname}", res, base, info)
        rows_y.append(r); det[r["variant"]] = c
        ch = (lambda trig, t, w, taken, kind=kind, extra=extra: kind(t) and extra(trig, t, w, taken))
        resh = lab.account(members=lab.LIVE_POOL + [book], admit=gate_for([book], ch))
        rh, _ = row(f"{book} | {gname}", resh, base, [book])
        rows_h.append(rh)
        n += 1
print("gated variants in this script:", n)
y = pd.DataFrame(rows_y)
print("\n=== YIELDING guest (sold when a c20 trigger arrives) ===")
print(y[COLS].to_string(index=False))
h = pd.DataFrame(rows_h)
print("\n=== HOLDING guest (the account as it works today) ===")
print(h[["variant", "sum", "diff", "diff_xbest", "better", "worse", "p", "worst", "x_n", "x_days", "x_win", "x_ret", "disp_n", "disp_ret", "d_last5"]].to_string(index=False))
y.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s13_gates_yield.csv", index=False)
h.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s13_gates_hold.csv", index=False)
print("\nday by day (yielding):")
for k, c in det.items():
    print(f"  {k:48s} " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items() if abs(v) > 1e-9))
