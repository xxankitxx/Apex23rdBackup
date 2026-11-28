import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

def run_sim_with_filters(block_morning_rotation=True, end_time_hm=(14, 15)):
    res_all = {}
    for day in sorted(days_books):
        b = days_books[day]
        order_ = {n: i for i, n in enumerate(b)}
        members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")

        def custom_admit(trig, m, t, taken, books, day_str=day):
            # Base regime admit (includes whipsaw, maxdd, level memory)
            v = cond.regime_admit(day_str, m, t, closed=taken, now_s=float(trig))
            if v: return v

            tin = t.get("time_in") or ""
            if tin:
                hm = (int(tin[:2]), int(tin[3:5]))
                # Filter 1: Morning counter-rotation pause (09:45 to 10:05)
                if block_morning_rotation and (9, 45) <= hm < (10, 5):
                    return "quant veto (morning rotation lull 09:45-10:05)"
                # Filter 2: Session end cut-off (no entry after 14:15)
                if end_time_hm and hm >= end_time_hm:
                    return f"quant veto (session entry cut-off {end_time_hm[0]:02d}:{end_time_hm[1]:02d})"

            return None

        res_all[day] = account_sim.simulate_day(day, b, members, order_, admit=custom_admit)

    tot_pnl = sum(r["pnl_rs"] for r in res_all.values())
    tot_n = sum(r["n"] for r in res_all.values())
    tot_w = sum(r["wins"] for r in res_all.values())
    tot_l = sum(r["losses"] for r in res_all.values())
    w_days = sum(1 for r in res_all.values() if r["pnl_rs"] > 0)
    l_days = sum(1 for r in res_all.values() if r["pnl_rs"] < 0)
    f_days = sum(1 for r in res_all.values() if r["pnl_rs"] == 0)
    win_pnl = sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] > 0)
    loss_pnl = abs(sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] < 0))
    pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99
    wr = round(100.0 * tot_w / tot_n, 1) if tot_n else 0.0
    return {
        "pnl": tot_pnl, "n": tot_n, "wins": tot_w, "losses": tot_l,
        "wr": wr, "w_days": w_days, "l_days": l_days, "pf": pf,
        "days": {d: r["pnl_rs"] for d, r in res_all.items()}
    }

base = run_sim_with_filters(block_morning_rotation=False, end_time_hm=None)
print(f"Current Quant Protected: PnL=Rs {base['pnl']:10,.2f} | Trades={base['n']} ({base['wins']}W/{base['losses']}L, {base['wr']}%) | PF={base['pf']} | LosDays={base['l_days']}")

t1 = run_sim_with_filters(block_morning_rotation=True, end_time_hm=None)
print(f"+ Morning Pause (09:45-10:05): PnL=Rs {t1['pnl']:10,.2f} | Trades={t1['n']} ({t1['wins']}W/{t1['losses']}L, {t1['wr']}%) | PF={t1['pf']} | LosDays={t1['l_days']}")

t2 = run_sim_with_filters(block_morning_rotation=False, end_time_hm=(14, 15))
print(f"+ Entry Cut-off (14:15):       PnL=Rs {t2['pnl']:10,.2f} | Trades={t2['n']} ({t2['wins']}W/{t2['losses']}L, {t2['wr']}%) | PF={t2['pf']} | LosDays={t2['l_days']}")

t3 = run_sim_with_filters(block_morning_rotation=True, end_time_hm=(14, 15))
print(f"+ Both Morning + 14:15 Cut:    PnL=Rs {t3['pnl']:10,.2f} | Trades={t3['n']} ({t3['wins']}W/{t3['losses']}L, {t3['wr']}%) | PF={t3['pf']} | LosDays={t3['l_days']}")

print("\nLagging Days Check (Nov 2, Nov 3):")
for d in ["2026-11-02", "2026-11-03", "2026-11-06", "2026-11-11", "2026-11-12"]:
    print(f"  {d}: Current={base['days'][d]:+10.2f} -> Both={t3['days'][d]:+10.2f}")
