"""The three shadow fillers as the ENGINE will run them (pool rows, register rules, bench off), on the discovery set."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from apex import config
from apex.conductor import account_sim as sim
from apex.engine import conductor as cond
warnings.filterwarnings("ignore")
B = lab.books_by_day() if "--sealed" not in sys.argv else __import__("pickle").load(open(r"D:\ApexOptions\data\research\16nov\main\sealed_books_by_day.pkl", "rb"))
pool = cond.load_pool(); order = {n: i for i, n in enumerate(config.VARIANTS)}
def run(policy=None, bench=None):
    out = {}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        ms = sorted(cond.active_entries(pool, day, "2026-11-17"), key=lambda e: cond.priority_key(e, order))
        if policy:
            ms = cond.shadow_members(policy, ms, order, day, "conductor_" + policy)
        out[day] = sim.simulate_day(day, books, ms, order, admit=cond.offline_admit(policy) if policy else None, bench=bench,
                                    price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0))
    return out
new = run(); base = sum(r["ret_day_pct"] for r in new.values())
print(f"new pool {base:+.1f}, trades {sum(r['n'] for r in new.values())}, W {sum(r['wins'] for r in new.values())}, L {sum(r['losses'] for r in new.values())}")
for pol in list(cond.SHADOW_FILLERS) + list(cond.GUARDS) + ["main"]:
    r = run(pol); d = {x: r[x]["ret_day_pct"] - new[x]["ret_day_pct"] for x in r}
    print(f"conductor_{pol:5} {sum(x['ret_day_pct'] for x in r.values()):+8.1f} diff {sum(d.values()):+7.1f} better {sum(v > 0.005 for v in d.values())} worse {sum(v < -0.005 for v in d.values())} "
          f"trades {sum(x['n'] for x in r.values())} W {sum(x['wins'] for x in r.values())} L {sum(x['losses'] for x in r.values())}")
