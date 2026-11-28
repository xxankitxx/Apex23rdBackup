import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import json
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days('data/paper')
pool = cond.load_pool()

prior = account_sim.simulate(days_books, pool, asof='all', policy='v1')

def admit_pre_chop(day_str):
    def admit(trig, m, t, taken, books):
        return cond.regime_admit(day_str, m, t, closed=None, now_s=None)
    return admit

pre_chop = {}
for day in sorted(days_books):
    b = days_books[day]
    order_ = {n: i for i, n in enumerate(b)}
    members = sorted(cond.active_entries(pool, day, 'all'), key=lambda e: cond.priority_key(e, order_))
    members = cond.shadow_members('regime', members, order_, day, 'policy regime')
    pre_chop[day] = account_sim.simulate_day(day, b, members, order_, admit=admit_pre_chop(day))

quant = account_sim.simulate(days_books, pool, asof='all', policy='regime')

rows = []
for d in sorted(days_books):
    p = prior[d]
    b = pre_chop[d]
    q = quant[d]
    rows.append({
        "day": d,
        "prior_pnl": p["pnl_rs"], "prior_n": p["n"], "prior_w": p["wins"], "prior_l": p["losses"],
        "pre_pnl": b["pnl_rs"], "pre_n": b["n"], "pre_w": b["wins"], "pre_l": b["losses"],
        "quant_pnl": q["pnl_rs"], "quant_n": q["n"], "quant_w": q["wins"], "quant_l": q["losses"],
    })

print(json.dumps(rows, indent=2))
