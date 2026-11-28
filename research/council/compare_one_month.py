"""Comprehensive 1-Month Historical Performance Comparative Evaluation
Compares:
1. Baseline Single-Champion Book (c20_9x alone)
2. Prior Conductor Baseline (Pre-Regime Decoupling / Pre-Doc 70)
3. Current Upgraded System (Regime-Decoupled Ensemble + Sweet-Spot Trailing + Council Enhancements)
Evaluated across all 25 sessions in data/paper/ (2026-10-17 to 2026-11-20).
All-in sizing strictly preserved: qty = int(capital // (ask * 65)) * 65 on Rs 100,000 daily reset.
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


def main():
    days_books, _meta = diary.load_days("data/paper")
    pool = cond.load_pool()

    # 1. Single champion c20_9x baseline across 25 days
    c20_days = {}
    for day in sorted(days_books):
        b = days_books[day].get("c20_9x") or {}
        tr = b.get("trades") or []
        pnl = sum(float(t.get("pnl_rs") or 0.0) for t in tr)
        wins = sum(1 for t in tr if float(t.get("pnl_rs") or 0.0) > 0)
        losses = sum(1 for t in tr if float(t.get("pnl_rs") or 0.0) < 0)
        c20_days[day] = {
            "n": len(tr),
            "wins": wins,
            "losses": losses,
            "pnl_rs": round(pnl, 2),
            "win_rate": round(100.0 * wins / len(tr), 1) if tr else 0.0
        }

    # 2. Upgraded Conductor (Active System with Regime Decoupling + Sweet-Spot Trailing + Quant Chop Protection)
    upgraded_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

    # 3. Prior Conductor Baseline (policy="v1" or un-decoupled pool)
    # Simulate un-decoupled baseline where all members compete on all days without regime routing
    prior_sim = account_sim.simulate(days_books, pool, asof="all", policy="v1")

    # Aggregate summaries
    def summarize(res_dict):
        tot_n = sum(r["n"] for r in res_dict.values())
        tot_wins = sum(r["wins"] for r in res_dict.values())
        tot_losses = sum(r["losses"] for r in res_dict.values())
        tot_pnl = sum(r["pnl_rs"] for r in res_dict.values())
        losing_days = sum(1 for r in res_dict.values() if r["pnl_rs"] < 0)
        winning_days = sum(1 for r in res_dict.values() if r["pnl_rs"] > 0)
        flat_days = sum(1 for r in res_dict.values() if r["pnl_rs"] == 0)
        win_pnl = sum(r["pnl_rs"] for r in res_dict.values() if r["pnl_rs"] > 0)
        loss_pnl = abs(sum(r["pnl_rs"] for r in res_dict.values() if r["pnl_rs"] < 0))
        pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99
        max_loss = min(r["pnl_rs"] for r in res_dict.values())
        max_win = max(r["pnl_rs"] for r in res_dict.values())
        return {
            "trades": tot_n,
            "wins": tot_wins,
            "losses": tot_losses,
            "win_rate": round(100.0 * tot_wins / tot_n, 1) if tot_n else 0.0,
            "pnl_rs": round(tot_pnl, 2),
            "winning_days": winning_days,
            "losing_days": losing_days,
            "flat_days": flat_days,
            "profit_factor": pf,
            "max_day_win": max_win,
            "max_day_loss": max_loss
        }

    c20_summary = summarize(c20_days)
    prior_summary = summarize(prior_sim)
    upgraded_summary = summarize(upgraded_sim)

    # Print clean comparison table
    print("=" * 110)
    print("1-MONTH COMPREHENSIVE PERFORMANCE COMPARISON (25 TRADING SESSIONS)")
    print("=" * 110)
    print(f"{'Metric':<32} | {'c20_9x Alone':<22} | {'Prior Conductor':<22} | {'Upgraded Ensemble':<22}")
    print("-" * 110)
    print(f"{'Total Net P&L (₹)':<32} | ₹{c20_summary['pnl_rs']:>18,.2f} | ₹{prior_summary['pnl_rs']:>18,.2f} | ₹{upgraded_summary['pnl_rs']:>18,.2f}")
    print(f"{'Total Trades':<32} | {c20_summary['trades']:>20} | {prior_summary['trades']:>20} | {upgraded_summary['trades']:>20}")
    print(f"{'Trade Win Rate (%)':<32} | {c20_summary['win_rate']:>19.1f}% | {prior_summary['win_rate']:>19.1f}% | {upgraded_summary['win_rate']:>19.1f}%")
    print(f"{'Session Win/Loss Record':<32} | {c20_summary['winning_days']}W - {c20_summary['losing_days']}L ({c20_summary['flat_days']}F)    | {prior_summary['winning_days']}W - {prior_summary['losing_days']}L ({prior_summary['flat_days']}F)    | {upgraded_summary['winning_days']}W - {upgraded_summary['losing_days']}L ({upgraded_summary['flat_days']}F)   ")
    print(f"{'Session Win Rate (%)':<32} | {100.0 * c20_summary['winning_days'] / len(c20_days):>19.1f}% | {100.0 * prior_summary['winning_days'] / len(prior_sim):>19.1f}% | {100.0 * upgraded_summary['winning_days'] / len(upgraded_sim):>19.1f}%")
    print(f"{'Profit Factor (Win/Loss)':<32} | {c20_summary['profit_factor']:>20.2f} | {prior_summary['profit_factor']:>20.2f} | {upgraded_summary['profit_factor']:>20.2f}")
    print(f"{'Worst Single-Day Loss (₹)':<32} | ₹{c20_summary['max_day_loss']:>18,.2f} | ₹{prior_summary['max_day_loss']:>18,.2f} | ₹{upgraded_summary['max_day_loss']:>18,.2f}")
    print(f"{'Best Single-Day Gain (₹)':<32} | ₹{c20_summary['max_day_win']:>18,.2f} | ₹{prior_summary['max_day_win']:>18,.2f} | ₹{upgraded_summary['max_day_win']:>18,.2f}")
    print("=" * 110)

    # Print Day-by-Day comparison
    print("\n" + "=" * 110)
    print("DAY-BY-DAY PERFORMANCE COMPARISON (25 SESSIONS)")
    print("=" * 110)
    print(f"{'Date':<12} | {'c20_9x P&L (₹)':<18} | {'Prior Conductor (₹)':<22} | {'Upgraded Ensemble (₹)':<22} | {'Diff vs Prior (₹)':<18}")
    print("-" * 110)
    for day in sorted(days_books):
        p_c20 = c20_days[day]["pnl_rs"]
        p_prior = prior_sim[day]["pnl_rs"]
        p_upg = upgraded_sim[day]["pnl_rs"]
        diff = p_upg - p_prior
        diff_str = f"{diff:+,.2f}"
        print(f"{day:<12} | ₹{p_c20:>15,.2f} | ₹{p_prior:>19,.2f} | ₹{p_upg:>19,.2f} | ₹{diff_str:>16}")
    print("=" * 110)

    # Save to JSON
    out_data = {
        "c20_summary": c20_summary,
        "prior_summary": prior_summary,
        "upgraded_summary": upgraded_summary,
        "c20_days": c20_days,
        "prior_sim": prior_sim,
        "upgraded_sim": upgraded_sim
    }
    with open("research/council/one_month_comparison.json", "w", encoding="utf-8") as f:
        json.dump(out_data, f, indent=2, default=str)


if __name__ == "__main__":
    main()
