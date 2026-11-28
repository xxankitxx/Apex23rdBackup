"""Comprehensive Evaluation of Mathematical Chop Filters across 25 Sessions.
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

# Pre-load all 25 days once
DAYS_BOOKS, _ = diary.load_days("data/paper")
POOL = cond.load_pool()

def evaluate_filters(enable_whipsaw=True, whipsaw_s=2700.0,
                     enable_loss_cool=True, loss_cool_s=1200.0,
                     enable_profit_floor=True, profit_arm_pct=15.0, profit_keep_pct=0.50,
                     enable_late_brake=True, late_brake_hm=14*60+15):
    results = {}
    for day in sorted(DAYS_BOOKS):
        b = DAYS_BOOKS[day]
        order_ = {n: i for i, n in enumerate(b)}
        members = sorted(cond.active_entries(POOL, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")

        def make_admit(day_str):
            def custom_admit(trig, m, t, taken, books):
                # 1. Base regime admission
                refusal = cond.regime_admit(day_str, m, t)
                if refusal:
                    return refusal

                # Filter 1: Whipsaw Pause (2 consecutive opposite side losses)
                if enable_whipsaw and len(taken) >= 2:
                    a, b_tr = taken[-2], taken[-1]
                    if a["pnl_rs"] < 0 and b_tr["pnl_rs"] < 0 and cond._side_of(a) != cond._side_of(b_tr):
                        dt_out = float(trig) - float(b_tr["t_out"])
                        if dt_out < whipsaw_s:
                            return f"whipsaw pause: opposite side losses, {int((whipsaw_s - dt_out)//60)}m left"

                # Filter 2: Consecutive Loss Cool-down (2 consecutive losses on same side)
                if enable_loss_cool and len(taken) >= 2:
                    a, b_tr = taken[-2], taken[-1]
                    if a["pnl_rs"] < 0 and b_tr["pnl_rs"] < 0 and cond._side_of(a) == cond._side_of(b_tr):
                        dt_out = float(trig) - float(b_tr["t_out"])
                        if dt_out < loss_cool_s:
                            # Allow if strong momentum breakout is present
                            w = t.get("weather_trig") or {}
                            mv300 = abs(float(w.get("mv300") or 0.0))
                            if mv300 < 18.0:
                                return f"consecutive loss cool-off: {int((loss_cool_s - dt_out)//60)}m left"

                # Filter 3: Late Session Chop Brake (>= 14:15) after loss
                if enable_late_brake and len(taken) >= 1:
                    dt_now = datetime.fromtimestamp(float(trig), config.IST)
                    hm = dt_now.hour * 60 + dt_now.minute
                    if hm >= late_brake_hm and taken[-1]["pnl_rs"] < 0:
                        return "late-session chop brake: preceding trade was a loss after 14:15"

                # Filter 4: Daily Peak Profit Preservation Floor
                if enable_profit_floor and taken:
                    start_cap = float(config.START_CAPITAL)
                    caps = [start_cap] + [x["capital_after"] for x in taken]
                    peak_cap = max(caps)
                    peak_gain = peak_cap - start_cap
                    if peak_gain >= (profit_arm_pct / 100.0) * start_cap:
                        floor_cap = start_cap + profit_keep_pct * peak_gain
                        if caps[-1] <= floor_cap:
                            return f"daily profit floor: protected {profit_keep_pct*100:.0f}% of peak (+Rs {peak_gain:.0f})"

                return None
            return custom_admit

        rec = account_sim.simulate_day(day, b, members, order_, admit=make_admit(day))
        results[day] = rec

    tot_pnl = sum(r["pnl_rs"] for r in results.values())
    tot_trades = sum(r["n"] for r in results.values())
    tot_wins = sum(r["wins"] for r in results.values())
    tot_losses = sum(r["losses"] for r in results.values())
    losing_days = sum(1 for r in results.values() if r["pnl_rs"] < 0)
    win_pnl = sum(r["pnl_rs"] for r in results.values() if r["pnl_rs"] > 0)
    loss_pnl = abs(sum(r["pnl_rs"] for r in results.values() if r["pnl_rs"] < 0))
    pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99

    return {
        "pnl": tot_pnl, "trades": tot_trades, "wins": tot_wins, "losses": tot_losses,
        "win_rate": round(100.0 * tot_wins / tot_trades, 1) if tot_trades else 0.0,
        "losing_days": losing_days, "profit_factor": pf,
        "days": {d: r["pnl_rs"] for d, r in results.items()}
    }

def main():
    base = evaluate_filters(enable_whipsaw=False, enable_loss_cool=False,
                            enable_profit_floor=False, enable_late_brake=False)
    print(f"1. Base Regime:         PnL=Rs {base['pnl']:10,.2f} | PF={base['profit_factor']:5.2f} | LosDays={base['losing_days']} | Trades={base['trades']}")

    # Test each filter alone
    f1 = evaluate_filters(enable_whipsaw=True, enable_loss_cool=False,
                          enable_profit_floor=False, enable_late_brake=False)
    print(f"2. + Whipsaw (45m):     PnL=Rs {f1['pnl']:10,.2f} | PF={f1['profit_factor']:5.2f} | LosDays={f1['losing_days']} | Trades={f1['trades']}")

    f2 = evaluate_filters(enable_whipsaw=False, enable_loss_cool=True,
                          enable_profit_floor=False, enable_late_brake=False)
    print(f"3. + Loss Cool (20m):   PnL=Rs {f2['pnl']:10,.2f} | PF={f2['profit_factor']:5.2f} | LosDays={f2['losing_days']} | Trades={f2['trades']}")

    f3 = evaluate_filters(enable_whipsaw=False, enable_loss_cool=False,
                          enable_profit_floor=False, enable_late_brake=True)
    print(f"4. + Late Brake (14:15):PnL=Rs {f3['pnl']:10,.2f} | PF={f3['profit_factor']:5.2f} | LosDays={f3['losing_days']} | Trades={f3['trades']}")

    f4 = evaluate_filters(enable_whipsaw=False, enable_loss_cool=False,
                          enable_profit_floor=True, enable_late_brake=False)
    print(f"5. + Daily Floor (50%): PnL=Rs {f4['pnl']:10,.2f} | PF={f4['profit_factor']:5.2f} | LosDays={f4['losing_days']} | Trades={f4['trades']}")

    # Combinations
    comb1 = evaluate_filters(enable_whipsaw=True, enable_loss_cool=False,
                             enable_profit_floor=False, enable_late_brake=True)
    print(f"6. + Whipsaw + LateBrk: PnL=Rs {comb1['pnl']:10,.2f} | PF={comb1['profit_factor']:5.2f} | LosDays={comb1['losing_days']} | Trades={comb1['trades']}")

    comb2 = evaluate_filters(enable_whipsaw=True, enable_loss_cool=True,
                             enable_profit_floor=False, enable_late_brake=True)
    print(f"7. + Whip+Cool+LateBrk: PnL=Rs {comb2['pnl']:10,.2f} | PF={comb2['profit_factor']:5.2f} | LosDays={comb2['losing_days']} | Trades={comb2['trades']}")

    comb3 = evaluate_filters(enable_whipsaw=True, enable_loss_cool=True,
                             enable_profit_floor=True, enable_late_brake=True)
    print(f"8. + ALL 4 FILTERS:     PnL=Rs {comb3['pnl']:10,.2f} | PF={comb3['profit_factor']:5.2f} | LosDays={comb3['losing_days']} | Trades={comb3['trades']}")

    # Print breakdown on lagging days
    print("\nLagging Days Performance across Configurations:")
    header = f"{'Day':12s} | {'Base':10s} | {'Whip':10s} | {'LateBrk':10s} | {'W+LB':10s} | {'ALL 4':10s}"
    print(header)
    print("-" * len(header))
    for d in ["2026-11-02", "2026-11-03", "2026-11-06", "2026-11-11", "2026-11-12"]:
        print(f"{d:12s} | {base['days'][d]:+10.2f} | {f1['days'][d]:+10.2f} | {f3['days'][d]:+10.2f} | {comb1['days'][d]:+10.2f} | {comb3['days'][d]:+10.2f}")

if __name__ == "__main__":
    main()
