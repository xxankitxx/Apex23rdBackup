"""s10: one table of every class variant that was run (s02, s04, s08, s09), for the report: trades, days, winners, sum of
day results, sum without the best day, by day type, the account pooled behind the live pool and as a tier-2 filler,
and the random-minute control (the direction-of-the-day control). Writes out_s10_table.md."""
import os
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import numpy as np
import runlib as R
import slim
import ctl
import ideas, ideas2, ideas3

ALL = {}
for f in ("out_s02_v1.pkl", "out_s04_v2.pkl", "out_s08_A.pkl", "out_s08_B.pkl"):
    ALL.update(R.load(f))
ALL["sq_expand"] = R.load("out_s09_sq_expand.pkl")
C = {c.NAME: c for c in ideas.V1 + ideas2.V2 + ideas3.SET_A + ideas3.SET_B}
WHAT = {"vr": "VR v1: reclaim of the running average (TWAP) after a failed break, day 70 % on one side",
        "vr_vwap": "VR v1 on the future's true session VWAP",
        "vr_share85": "VR, day 85 % on one side",
        "vr_5min": "VR, the failed break lasted 5+ minutes",
        "sq": "SQ v1 (flawed first-cross): tight 15-min box broken with the day",
        "sq2": "SQ2 = sq_expand: tight 15-min box broken with the day (first cross)",
        "sq_expand": "the one-file class sq_expand.py (identical to sq2)",
        "l2": "L2 v1 (flawed first-cross): second leg after a 20-min shallow pause",
        "l22": "L2 v2: second leg after a 20-min pause that gave back < 38 % of the leg",
        "l22_p10": "L2 v2, 10-min pause", "l22_p30": "L2 v2, 30-min pause", "l22_ret25": "L2 v2, pause gave back < 25 %",
        "h1": "H1: first-hour range break after 10:15, BANKNIFTY and FINNIFTY beyond their own ranges",
        "h1_alone": "H1 control: the index alone, no sister agreement",
        "h1_rearm": "H1, a side may fire again after 20 min back inside",
        "h1_loose": "H1, sisters only on the trade's side of their own open",
        "nh": "NH v1 (flawed first-cross): new day extreme after noon on a trend day",
        "nh2": "NH v2: new day extreme after 12:00 (stood 10 min), day 0.17 % from the open, opposite extreme in the first hour",
        "nh2_from11": "NH v2 from 11:00", "nh2_age20": "NH v2, the extreme stood 20 min", "nh2_noearly": "NH v2 without the first-hour condition"}
ORDER = ["vr", "vr_vwap", "vr_share85", "vr_5min", "sq", "sq2", "l2", "l22", "l22_p10", "l22_p30", "l22_ret25", "h1", "h1_alone", "h1_rearm",
         "h1_loose", "nh", "nh2", "nh2_from11", "nh2_age20", "nh2_noearly"]

# the bid path of every trade (for the take-over price) for the runs made before runlib kept it
need = {d for n in ALL for d in ALL[n] for t in ALL[n][d] if "bidpath" not in t}
for d in sorted(need):
    D, L = slim.load(d)
    R.EXPIRY_OF[d] = L.expiry
    for n in ALL:
        for t in ALL[n].get(d, []):
            if "bidpath" not in t:
                t["bidpath"] = np.array(L.bid[t["i_in"]:t["i_out"] + 1, L.col[(int(t["K"]), t["side"])]], dtype=float)
    del D, L
for d in slim.days():
    if d not in R.EXPIRY_OF:
        R.EXPIRY_OF[d] = "2026-10-19" if d == "2026-10-19" else None
lines = ["| Class | What | Trades | Days (up) | Winners | Sum of days | Without best day | Normal / expiry | Account, behind the pool (days better/worse; trades taken) | Account, tier-2 filler | vs random minute with the day (z, p) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
for name in ORDER:
    by = ALL[name]
    s = R.stats(by)
    a, c, _ = R.pooled(by, "a15_" + name, show=False)
    b, c2, _ = R.pooled_tier2(by, "a15_" + name, show=False)
    k = C.get(name) or ideas2.SQ2
    q = ctl.control(by, k.T0, k.T1, k.T1X, "dir")
    row = (f"| `{name}` | {WHAT[name]} | {s['n']} | {s['days']} ({s['days_up']}) | {s['wins']} | {s['dsum']:+.1f} | {s['dsum_xbest']:+.1f} | "
           f"{s['norm']:+.1f} / {s['exp']:+.1f} | {c['sum_diff']:+.1f} ({c['better']}/{c['worse']}; {a['mine_n']}) | {c2['sum_diff']:+.1f} "
           f"({c2['better']}/{c2['worse']}; {b['takeovers']} take-overs) | {q['z']:+.2f}, {q['p']:.2f} |")
    lines.append(row)
    print(row, flush=True)
with open(os.path.join(R.HERE, "out_s10_table.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
