"""The bench: a filler stays in the account, per kind of day (expiry / normal), while its OWN recent record is not
negative. Walk-forward on the 13 discovery sessions (only earlier days are read)."""
import statistics, sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
from combo import ts_extra
warnings.filterwarnings("ignore")
B = lab.books_by_day(); DAYS = sorted(B); X = ts_extra(B)

def allowed(book, day, k_norm=8, k_exp=4, n_min=5):
    kind = day in lab.EXPIRY
    prev = [d for d in DAYS if d < day and (d in lab.EXPIRY) == kind][-(k_exp if kind else k_norm):]
    r = [t["ret_pct"] for d in prev for t in B[d].get(book, {}).get("trades") or []]
    if len(r) < n_min:
        return True, len(r), None
    ok = statistics.mean(r) > 0 and (sum(r) - max(r)) > 0
    return ok, len(r), round(statistics.mean(r), 2)

def run(fillers, **kw):
    res = {}; benched = {}
    for day in DAYS:
        ok = {b: allowed(b, day, **kw) for b in fillers}
        benched[day] = [b for b in fillers if not ok[b][0]]
        res.update(sim2.run(tier1=["ts_c20_9y"], tier2=[b for b in fillers if ok[b][0]], takeover=True, days=[day], extra=X))
    return res, benched

base = lab.account()
for fillers in (["t28_dur20"], ["t28_dur20", "t28_fill"], ["t28_dur20", "t28_fill", "orbfade"], ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "spot_dc12_t12_1130", "p02_top1", "orbfade", "edge_bracket_only", "n02_relax", "spot_ft_prem10"]):
    always = sim2.run(tier1=["ts_c20_9y"], tier2=fillers, takeover=True, extra=X)
    s = lab.summary(always); c = lab.compare(always, base, n_perm=3000, show=False)
    print(f"\nfillers {fillers if len(fillers) < 4 else str(len(fillers)) + ' books'}")
    print(f"  always                 sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} wo_best {s['sum_without_best_day']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} worst {s['worst_day']:+6.1f} trades {s['trades']} L {s['losers']}")
    for kw in ({}, {"k_norm": 5, "k_exp": 3}, {"k_norm": 12, "k_exp": 6}, {"n_min": 8}):
        r, be = run(fillers, **kw)
        s = lab.summary(r); c = lab.compare(r, base, n_perm=3000, show=False)
        nb = sum(len(v) for v in be.values())
        print(f"  bench {str(kw) or 'default':22} sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} wo_best {s['sum_without_best_day']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} worst {s['worst_day']:+6.1f} trades {s['trades']} L {s['losers']} | book-days benched {nb}: " + "; ".join(f"{d[5:]}:{','.join(x[:9] for x in v)}" for d, v in be.items() if v)[:150])
