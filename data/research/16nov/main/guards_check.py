"""Re-run the five guards myself: on the old pool (must match the agents' numbers) and on the new pool."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from apex import config
from apex.conductor import account_sim as sim
from apex.engine import conductor as cond
warnings.filterwarnings("ignore")
CLAIM = {"g1": 985.1, "g2": 1082.5, "g3": 1189.1, "g4": 1023.2, "g5": 956.0}

def run(B, asof, guard=None, bench=None):
    pool = cond.load_pool(); out = {}
    order = {n: i for i, n in enumerate(config.VARIANTS)}
    for day in sorted(B):
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        ms = sorted(cond.active_entries(pool, day, asof), key=lambda e: cond.priority_key(e, order))
        out[day] = sim.simulate_day(day, books, ms, order, admit=cond.offline_admit(guard) if guard else None,
                                    price_at=lambda held, when, day=day: sim2.bid_at(day, held, when + 1.0), bench=bench)
    return out

if __name__ == "__main__":
    B = lab.books_by_day()
    old = run(B, "2026-11-16"); new = run(B, "2026-11-17")
    so, sn = lab.summary(old), lab.summary(new)
    print(f"old pool {so['sum_pct']:+.1f} (L {so['losers']})   new pool {sn['sum_pct']:+.1f} (trades {sn['trades']}, W {sn['winners']}, L {sn['losers']})")
    print("new pool with the bench switched on:", lab.summary(run(B, "2026-11-17", bench={}))["sum_pct"])
    for g, rid in cond.GUARDS.items():
        a = run(B, "2026-11-16", g); b = run(B, "2026-11-17", g)
        sa, sb = lab.summary(a), lab.summary(b)
        ca = lab.compare(a, old, n_perm=3000, show=False); cb = lab.compare(b, new, n_perm=3000, show=False)
        print(f"{g} {rid}: on the OLD pool {sa['sum_pct']:+8.1f} (agent said {CLAIM[g]:+.1f}) diff {ca['sum_diff']:+7.1f} b/w {ca['better']}/{ca['worse']} L {sa['losers']} blocked {sa['blocked']}"
              f" | on the NEW pool {sb['sum_pct']:+8.1f} diff {cb['sum_diff']:+7.1f} b/w {cb['better']}/{cb['worse']} trades {sb['trades']} W {sb['winners']} L {sb['losers']} last5 {sum(list(sb['by_day'].values())[-5:]):+.1f} (new pool alone {sum(list(sn['by_day'].values())[-5:]):+.1f})")
