import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from datetime import datetime
from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

def test_level_memory(window_s=2700.0, spot_tol=10.0):
    res_all = {}
    for day in sorted(days_books):
        b = days_books[day]
        order_ = {n: i for i, n in enumerate(b)}
        members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")
        def custom_admit(trig, m, t, taken, books):
            v = cond.regime_admit(day, m, t)
            if v: return v
            if len(taken) >= 2:
                a, b_tr = taken[-2], taken[-1]
                if a["pnl_rs"] < 0 and b_tr["pnl_rs"] < 0 and cond._side_of(a) != cond._side_of(b_tr):
                    if float(trig) - float(b_tr["t_out"]) < 2700.0:
                        return "whipsaw pause"
            if len(taken) >= 1:
                dt_now = datetime.fromtimestamp(float(trig), config.IST)
                if dt_now.hour * 60 + dt_now.minute >= 14 * 60 + 15 and taken[-1]["pnl_rs"] < 0:
                    return "late brake"
            spot_now = float(t.get("spot_in") or 0.0)
            side_now = cond._side_of(t)
            if spot_now > 0 and taken:
                for prev in reversed(taken):
                    if float(trig) - float(prev.get("t_out") or 0.0) > window_s:
                        break
                    if prev["pnl_rs"] < 0 and cond._side_of(prev) == side_now:
                        prev_spot = float(prev.get("spot_in") or 0.0)
                        if prev_spot > 0 and abs(spot_now - prev_spot) <= spot_tol:
                            return f"level rejection: {side_now} at {spot_now:.1f} within {spot_tol}pts of failed trade at {prev_spot:.1f}"
            return None
        rec = account_sim.simulate_day(day, b, members, order_, admit=custom_admit)
        res_all[day] = rec
    pnl = sum(r["pnl_rs"] for r in res_all.values())
    trades = sum(r["n"] for r in res_all.values())
    losing_days = sum(1 for r in res_all.values() if r["pnl_rs"] < 0)
    win_pnl = sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] > 0)
    loss_pnl = abs(sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] < 0))
    pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99
    print(f"Level Memory (tol={spot_tol:4.1f}pt): PnL=Rs {pnl:10,.2f} | PF={pf:5.2f} | LosDays={losing_days} | Trades={trades}")
    days_check = ["2026-11-02", "2026-11-03", "2026-11-06", "2026-11-11", "2026-11-12"]
    out_s = [f"{d}: {res_all[d]['pnl_rs']:+.0f}" for d in days_check]
    print("  " + " | ".join(out_s))

if __name__ == "__main__":
    for tol in [0.0, 5.0, 8.0, 10.0, 12.0, 15.0]:
        test_level_memory(spot_tol=tol)
