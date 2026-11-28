import sys, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from datetime import datetime
from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

def parse_spot(t):
    if t.get("spot_in"): return float(t["spot_in"])
    w = t.get("why", "")
    m = re.search(r"spot (\d+\.\d+)", w)
    if m: return float(m.group(1))
    return 0.0

prior_sim = account_sim.simulate(days_books, pool, asof="all", policy="v1")
base_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

quant_res = {}
for day in sorted(days_books):
    b = days_books[day]
    order_ = {n: i for i, n in enumerate(b)}
    members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
    members = cond.shadow_members("regime", members, order_, day, "policy regime")
    def custom_admit(trig, m, t, taken, books, day_str=day):
        v = cond.regime_admit(day_str, m, t)
        if v: return v
        if taken:
            cur_cap = taken[-1]["capital_after"]
            if cur_cap <= float(config.START_CAPITAL) * 0.80:
                return "daily max loss brake: capital <= -20%"
        if len(taken) >= 2:
            a, b_tr = taken[-2], taken[-1]
            if a["pnl_rs"] < 0 and b_tr["pnl_rs"] < 0 and cond._side_of(a) != cond._side_of(b_tr):
                if float(trig) - float(b_tr["t_out"]) < 2700.0:
                    return "whipsaw pause"
        if len(taken) >= 1:
            dt_now = datetime.fromtimestamp(float(trig), config.IST)
            if dt_now.hour * 60 + dt_now.minute >= 14 * 60 + 15 and taken[-1]["pnl_rs"] < 0:
                return "late brake"
        spot_now = parse_spot(t)
        side_now = cond._side_of(t)
        if spot_now > 0 and taken:
            for prev in reversed(taken):
                if float(trig) - float(prev.get("t_out") or 0.0) > 2700.0:
                    break
                if prev["pnl_rs"] < 0 and cond._side_of(prev) == side_now:
                    prev_spot = parse_spot(prev)
                    if prev_spot > 0 and abs(spot_now - prev_spot) <= 5.0:
                        return f"level rejection: {side_now} at {spot_now:.1f} within 5pts of failed trade at {prev_spot:.1f}"
        return None
    quant_res[day] = account_sim.simulate_day(day, b, members, order_, admit=custom_admit)

header = f"{'Day':12s} | {'Prior Conductor':15s} | {'Base Upgraded':15s} | {'Quant Protected':15s} | {'Diff vs Prior':14s}"
print(header)
print("-" * len(header))
for d in sorted(days_books):
    p_pnl = prior_sim[d]["pnl_rs"]
    b_pnl = base_sim[d]["pnl_rs"]
    q_pnl = quant_res[d]["pnl_rs"]
    diff = q_pnl - p_pnl
    print(f"{d:12s} | Rs {p_pnl:11,.2f} | Rs {b_pnl:11,.2f} | Rs {q_pnl:11,.2f} | {diff:+14,.2f}")

print("-" * len(header))
p_tot = sum(prior_sim[d]["pnl_rs"] for d in days_books)
b_tot = sum(base_sim[d]["pnl_rs"] for d in days_books)
q_tot = sum(quant_res[d]["pnl_rs"] for d in days_books)
print(f"{'TOTAL':12s} | Rs {p_tot:11,.2f} | Rs {b_tot:11,.2f} | Rs {q_tot:11,.2f} | {q_tot - p_tot:+14,.2f}")
