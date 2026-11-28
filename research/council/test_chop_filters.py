"""Test Mathematical Chop Filters across all 25 paper sessions.
Evaluates:
1. Whipsaw Pause (2 consecutive opposite-side losses pause for 45 min / 60 min).
2. Consecutive Loss Hurdle / Cool-off (2 consecutive losses require cool-off).
3. Daily Peak Profit Preservation (locks >= 50% of peak day profit when peak >= +15%).
4. Late-session (>= 14:15) chop brake after afternoon loss.
"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from datetime import datetime
from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond


def run_experiment(whipsaw_s=2700.0, loss_cool_s=1200.0, profit_lock_ratio=0.50, profit_arm_pct=15.0):
    days_books, _meta = diary.load_days("data/paper")
    pool = cond.load_pool()

    def make_admit(day_str):
        def custom_admit(trig, m, t, taken, books):
            # Base regime admission
            day = datetime.fromtimestamp(float(trig), config.IST).date().isoformat()
            refusal = cond.regime_admit(day, m, t)
            if refusal:
                return refusal

            # Rule 1: Whipsaw Pause (2 consecutive losses on opposite sides)
            if whipsaw_s > 0 and len(taken) >= 2:
                a, b = taken[-2], taken[-1]
                if a["pnl_rs"] < 0 and b["pnl_rs"] < 0 and cond._side_of(a) != cond._side_of(b):
                    dt_out = float(trig) - float(b["t_out"])
                    if dt_out < whipsaw_s:
                        return f"whipsaw pause: opposite side losses, {int((whipsaw_s - dt_out)//60)}m left"

            # Rule 2: Consecutive Loss Cool-off (2 consecutive losses on same side)
            if loss_cool_s > 0 and len(taken) >= 2:
                a, b = taken[-2], taken[-1]
                if a["pnl_rs"] < 0 and b["pnl_rs"] < 0:
                    dt_out = float(trig) - float(b["t_out"])
                    if dt_out < loss_cool_s:
                        return f"consecutive loss cool-off: {int((loss_cool_s - dt_out)//60)}m left"

            # Rule 3: Late Session (>= 14:15) Capital Protection
            # If after 14:15, and the last trade was a loss, don't chase in dying liquidity
            dt_now = datetime.fromtimestamp(float(trig), config.IST)
            hm = dt_now.hour * 60 + dt_now.minute
            if hm >= 14 * 60 + 15 and len(taken) >= 1:
                if taken[-1]["pnl_rs"] < 0:
                    return "late-session chop brake: last trade was a loss after 14:15"

            # Rule 4: Daily Peak Profit Floor Protection
            if profit_lock_ratio > 0 and taken:
                start_cap = float(config.START_CAPITAL)
                caps = [start_cap] + [x["capital_after"] for x in taken]
                peak_cap = max(caps)
                peak_gain = peak_cap - start_cap
                if peak_gain >= (profit_arm_pct / 100.0) * start_cap:
                    floor_cap = start_cap + profit_lock_ratio * peak_gain
                    current_cap = caps[-1]
                    if current_cap <= floor_cap:
                        return f"daily profit floor: locked {profit_lock_ratio*100:.0f}% of peak (+Rs {peak_gain:.0f})"

            return None
        return custom_admit

    results = {}
    for day in sorted(days_books):
        books = days_books[day]
        order_ = {n: i for i, n in enumerate(books)}
        members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")
        rec = account_sim.simulate_day(day, books, members, order_, admit=make_admit(day))
        results[day] = rec

    # Calculate metrics
    tot_pnl = sum(r["pnl_rs"] for r in results.values())
    tot_trades = sum(r["n"] for r in results.values())
    tot_wins = sum(r["wins"] for r in results.values())
    tot_losses = sum(r["losses"] for r in results.values())
    losing_days = sum(1 for r in results.values() if r["pnl_rs"] < 0)
    winning_days = sum(1 for r in results.values() if r["pnl_rs"] > 0)
    win_pnl = sum(r["pnl_rs"] for r in results.values() if r["pnl_rs"] > 0)
    loss_pnl = abs(sum(r["pnl_rs"] for r in results.values() if r["pnl_rs"] < 0))
    pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99

    return {
        "pnl": tot_pnl,
        "trades": tot_trades,
        "wins": tot_wins,
        "losses": tot_losses,
        "win_rate": round(100.0 * tot_wins / tot_trades, 1) if tot_trades else 0.0,
        "losing_days": losing_days,
        "winning_days": winning_days,
        "profit_factor": pf,
        "days": {d: r["pnl_rs"] for d, r in results.items()}
    }

if __name__ == "__main__":
    # Test combinations
    print("Testing Parameter Configurations across 25 Sessions...")
    base = run_experiment(whipsaw_s=0, loss_cool_s=0, profit_lock_ratio=0, profit_arm_pct=0)
    print(f"Base: PnL=Rs {base['pnl']:,.2f} | PF={base['profit_factor']} | Losing Days={base['losing_days']} | WinRate={base['win_rate']}% | Trades={base['trades']}")

    exp1 = run_experiment(whipsaw_s=2700.0, loss_cool_s=0, profit_lock_ratio=0, profit_arm_pct=0)
    print(f"Exp 1 (Whipsaw 45m): PnL=Rs {exp1['pnl']:,.2f} | PF={exp1['profit_factor']} | Losing Days={exp1['losing_days']} | Trades={exp1['trades']}")

    exp2 = run_experiment(whipsaw_s=3600.0, loss_cool_s=0, profit_lock_ratio=0, profit_arm_pct=0)
    print(f"Exp 2 (Whipsaw 60m): PnL=Rs {exp2['pnl']:,.2f} | PF={exp2['profit_factor']} | Losing Days={exp2['losing_days']} | Trades={exp2['trades']}")

    exp3 = run_experiment(whipsaw_s=2700.0, loss_cool_s=1200.0, profit_lock_ratio=0, profit_arm_pct=0)
    print(f"Exp 3 (Whip 45m + Cool 20m): PnL=Rs {exp3['pnl']:,.2f} | PF={exp3['profit_factor']} | Losing Days={exp3['losing_days']} | Trades={exp3['trades']}")

    exp4 = run_experiment(whipsaw_s=2700.0, loss_cool_s=1200.0, profit_lock_ratio=0.50, profit_arm_pct=15.0)
    print(f"Exp 4 (Whip 45m + Cool 20m + Daily Floor 50%): PnL=Rs {exp4['pnl']:,.2f} | PF={exp4['profit_factor']} | Losing Days={exp4['losing_days']} | Trades={exp4['trades']}")

    # Day-by-day comparison of Base vs Exp 4 on lagging days
    print("\nLagging Days Comparison:")
    for d in ["2026-11-02", "2026-11-03", "2026-11-06", "2026-11-11", "2026-11-12"]:
        diff = exp4["days"][d] - base["days"][d]
        print(f"  {d}: Base={base['days'][d]:+10.2f} -> Exp4={exp4['days'][d]:+10.2f} (Diff: {diff:+10.2f})")
