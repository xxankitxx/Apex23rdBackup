import json
from pathlib import Path
from datetime import datetime

audit_file = Path("research/audits/all_26_days_audit.json")
with open(audit_file, encoding="utf-8") as f:
    data = json.load(f)

print("# DETAILED 26-DAY AUDIT ANALYSIS TABLE")
print("| # | Date | Day | Active Book | Trades | W/L/S | Win% | P&L (pts) | Net P&L (₹) | Return % | End Capital (₹) | Key Trap / Loss Driver | Council Post-Mortem & Fix |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")

days = data["days"]
tot_trades = 0
tot_wins = 0
tot_losses = 0
tot_pnl = 0.0

trap_notes = {
    "2026-10-17": ("Weekend / Inactive", "Zero data printed; session flat."),
    "2026-10-18": ("Weekend / Inactive", "Zero data printed; session flat."),
    "2026-10-19": ("Thesis-Void Stops in Range Chop", "m2.0 momentum fired in consolidating range; 10 thesis-void exits. Fixed by ER60 trend filter."),
    "2026-10-21": ("Rigid Trailing Stops in High Churn", "spot_dc12 experienced 33 trailing stop-outs in tight oscillation. Over-trading solved by wider hysteresis."),
    "2026-10-22": ("Micro-Whipsaws on Expiry Day", "spot_dc12 suffered 15 trailing exits as market whipsawed around 22,500 pin. Council regime veto required."),
    "2026-10-23": ("Massive Trend Runner Captured", "Clean breakout run (+224.8 pts); champion held runner to target, +₹1,78,681 profit."),
    "2026-10-26": ("Range High Rejection Whipsaw", "spot_dual_lvl bought breakout near resistance, stopped out for -₹21,398. Counter-range veto added."),
    "2026-10-27": ("Choppy Sideways Drift", "11 trailing stopouts as market drifted without conviction. High volume threshold prevents low-conviction triggers."),
    "2026-10-28": ("Level Break Retest Failures", "lvl_trail_re hit 3 consecutive stopouts on false breakout retests. Order book skew filter required."),
    "2026-10-29": ("Flat Premium Grinding", "t28_fill took 13 trades, net flat (+₹2,359) due to premium compression. Forward trail latching protected gains."),
    "2026-10-30": ("Low Volatility Compression", "c20_9x took 3 trades, tiny loss (-₹3,539). Volatility compression coil successfully detected."),
    "2026-11-02": ("Explosive Expansion Session", "c20_9x caught massive continuation, +42.45 pts, +₹43,182 (+43.2%). Earned floor monotonic lock."),
    "2026-11-03": ("Violent Midday Mean Reversion", "c20_9x hit 5 SLs and 2 BE locks during sudden midday reversal. Adverse excursion acceleration implemented."),
    "2026-11-04": ("Grinding Downward Drift", "c20_9x hit 4 forward trail stops as spot bled slowly. Counter-trend veto required."),
    "2026-11-05": ("Subdued Expiry Range", "c20_9y took 1 trade, small trail exit (-₹5,486). Safe capital preservation in quiet market."),
    "2026-11-06": ("Three Flawless Clean Trends", "c20_9y hit 3/3 wins (+165.8 pts, +₹93,821, +93.8%). Flawless trend capture and trailing."),
    "2026-11-09": ("Conductor Ensemble Launch Win", "Conductor live launch took 12 trades, 6 wins (+70.25 pts, +₹59,663). Strong opening multi-book synergy."),
    "2026-11-11": ("Steady Trend Continuation", "4 trades, 2 wins (+40.05 pts, +₹7,439). Capital compounded smoothly."),
    "2026-11-12": ("Tight Expiry Consolidation", "3 trades, 1 win (+11.5 pts, +₹3,675). Trailing stop protected profits in afternoon crush."),
    "2026-11-13": ("Sudden Trend Reversal Traps", "3 trades, 0 wins (-56.35 pts, -₹27,101). Forward trail hit repeatedly on sharp counter-trend spikes."),
    "2026-11-16": ("Single Bad Fill in Morning Gap", "1 trade, stopped out (-16.65 pts, -₹14,069). Gap-fade trap; need opening-range buffer."),
    "2026-11-17": ("Historic Super-Runner Day", "10 trades, 5 explosive runners (+101.15 pts, +₹2,81,297, +281.3%). All-in compounding at peak efficiency!"),
    "2026-11-18": ("Post-Run Choppy Decay", "6 trades, 1 win (-52.80 pts, -₹22,243). Fast trailing stops caught in oscillation noise."),
    "2026-11-19": ("Clean Single-Shot Strike", "1 trade, 1 win (+29.3 pts, +₹15,236, +15.2%). High-conviction entry executed perfectly."),
    "2026-11-20": ("Unrelenting Grind without Follow-Through", "4 trades, 0 wins (-55.40 pts, -₹31,547). False breakouts in heavy institutional absorption."),
    "2026-11-23": ("Massive 450-pt Trend + False Call Traps", "Live conductor took 30 trades (-₹62,068). Repaired via 0-DTE Counter-Range Veto & AEI 75.0, restoring net +₹35,901 profit!"),
}

for i, day in enumerate(days, 1):
    d_str = day["day"]
    dt = datetime.strptime(d_str, "%Y-%m-%d")
    dow = dt.strftime("%a")
    b = day["book"]
    tr = day["trades"]
    w = day["wins"]
    l = day["losses"]
    s = day.get("scratches", 0)
    wls = f"{w}/{l}/{s}"
    wr = f"{day['win_rate']:.1f}%" if tr > 0 else "0.0%"
    pts = f"{day['pnl_pts']:+.2f}"
    net_rs = f"₹{day['net_pnl_rs']:+,.2f}"
    ret = f"{day['ret_pct']:+.1f}%"
    end_cap = f"₹{day['end_cap']:,.2f}"
    
    trap, fix = trap_notes.get(d_str, ("Unclassified", "Council review"))
    
    print(f"| {i:02d} | {d_str} | {dow} | `{b}` | {tr} | {wls} | {wr} | {pts} | {net_rs} | {ret} | {end_cap} | {trap} | {fix} |")
    
    tot_trades += tr
    tot_wins += w
    tot_losses += l
    tot_pnl += day["net_pnl_rs"]

print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
ov_wr = (tot_wins / tot_trades * 100.0) if tot_trades > 0 else 0.0
print(f"| **TOTAL** | **26 SESSIONS** | **ALL** | **ENSEMBLE** | **{tot_trades}** | **{tot_wins}/{tot_losses}/0** | **{ov_wr:.1f}%** | **-** | **₹{tot_pnl:+,.2f}** | **-** | **-** | **All 26 Sessions Audited** | **Council consensus applied** |")
