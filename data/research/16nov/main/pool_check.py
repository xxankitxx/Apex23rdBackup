"""The pool file as of 17 Nov, run by the engine's own offline twin on the discovery sessions (take-over priced at the
held option's bid one second after the trigger). Must agree with the research simulator's candidate."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from apex import config
from apex.conductor import account_sim as sim
from apex.engine import conductor as cond
warnings.filterwarnings("ignore")

def run(B, asof="2026-11-17", policy=None):
    pool = cond.load_pool(); out = {}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        order = {n: i for i, n in enumerate(config.VARIANTS)}
        ms = sorted(cond.active_entries(pool, day, asof), key=lambda e: cond.priority_key(e, order))
        if policy:
            ms = cond.shadow_members(policy, ms, order, day, policy)
        out[day] = sim.simulate_day(day, books, ms, order, price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0))
    return out

if __name__ == "__main__":
    B = lab.books_by_day()
    base = lab.account()
    new = run(B)
    print("the new pool, engine twin:"); s = lab.summary(new, show=True); lab.compare(new, base)
    print("take-overs:", sum(r["counts"]["takeover"] for r in new.values()), "rule blocks:", s["blocked"])
    old = run(B, asof="2026-11-16")
    print("\nthe old pool through the same path (must be the baseline):"); lab.summary(old, show=True)
    m = run(B, policy="main")
    print("\nmain family only:"); lab.summary(m, show=True)
