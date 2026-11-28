"""Leader = c20_9y with BOTH exit changes (tp on expiry days, the 15-minute stall exit on normal days). Each change acts
on its own day type only, so the combined book's trades are tp_c20_9y's on expiry days and st15_c20_9y's on the rest."""
import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
warnings.filterwarnings("ignore")

def ts_extra(B):
    return {d: {"ts_c20_9y": (B[d]["tp_c20_9y"] if d in lab.EXPIRY else B[d]["st15_c20_9y"])["trades"]} for d in B}

if __name__ == "__main__":
    B = lab.books_by_day()
    base = lab.account()
    X = ts_extra(B)
    rows = []
    for lead in (["ts_c20_9y"], ["ts_c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]):
        for fill in ([], ["t28_dur20"], ["t28_fill"], ["t28_dur20", "t28_fill"], ["t28_dur20", "lvl_trail_rx_be"], ["t28_dur20", "t28_fill", "p02_top1"],
                     ["t28_dur20", "edge_bracket_only"], ["t28_dur20", "orbfade"], ["t28_dur20", "t28_fill", "orbfade", "edge_bracket_only"]):
            for tk in (True, False):
                if not fill and not tk:
                    continue
                r = sim2.run(tier1=lead, tier2=fill, takeover=tk, extra=X)
                s = lab.summary(r); c = lab.compare(r, base, n_perm=4000, show=False)
                print(f"main {'+'.join(x.replace('c20_','').replace('_9y','') for x in lead):18} fillers {'+'.join(fill) or '-':42} take-over {'on ' if tk else 'off'} sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} p {c['p_signflip']:.2f} wo_best {s['sum_without_best_day']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} worst {s['worst_day']:+6.1f} trades {s['trades']} W {s['winners']} L {s['losers']}")
    r = sim2.run(tier1=["ts_c20_9y"], tier2=["t28_dur20"], takeover=True, extra=X)
    print("\nmain ts + filler t28_dur20, take-over on, day by day:"); sim2.summary(r); lab.compare(r, base)
