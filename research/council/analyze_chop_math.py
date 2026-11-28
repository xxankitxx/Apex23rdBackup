"""Mathematical Analysis of Choppy Range Entries & Filter Formulations.
Examines trades across all lagging/choppy sessions (Nov 2, Nov 3, Nov 6, Nov 11, Nov 12)
and explores rigorous mathematical chop filters:
1. Directional Whipsaw Pause (consecutive opposite-side losses).
2. Consecutive Loss Circuit Breaker / Momentum Barrier (escalating hurdle after multiple losses).
3. Spot Range / Kaufman Efficiency Ratio / Volatility Compression.
4. Drawdown Floor / Peak Profit Preservation.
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


def examine_session(day_str, days_books, pool):
    books = days_books[day_str]
    order_ = {n: i for i, n in enumerate(books)}
    members = sorted(cond.active_entries(pool, day_str, "all"), key=lambda e: cond.priority_key(e, order_))
    members = cond.shadow_members("regime", members, order_, day_str, "policy regime")

    # Standard regime simulation
    res = account_sim.simulate_day(day_str, books, members, order_, admit=cond.offline_admit("regime"))
    print(f"\n{'='*70}\nDAY: {day_str} | Base Regime: PnL={res['pnl_rs']} Trades={res['n']} Wins={res['wins']} Losses={res['losses']}")
    for i, t in enumerate(res["trades"]):
        side = cond._side_of(t)
        pnl = t["pnl_rs"]
        ret = t.get("ret_pct", 0.0)
        src = t["src"]
        t_in = t.get("time_in")
        t_out = t.get("time_out")
        cap = t.get("capital_after")
        reason = t.get("reason")
        print(f"  [{i+1:02d}] {src:8s} {side:2s} {t_in}->{t_out} ret={ret:+6.2f}% pnl={pnl:+9.2f} cap={cap:9.2f} | {reason}")


def main():
    days_books, _meta = diary.load_days("data/paper")
    pool = cond.load_pool()
    for d in ["2026-11-02", "2026-11-03", "2026-11-06", "2026-11-11", "2026-11-12"]:
        if d in days_books:
            examine_session(d, days_books, pool)

if __name__ == "__main__":
    main()
